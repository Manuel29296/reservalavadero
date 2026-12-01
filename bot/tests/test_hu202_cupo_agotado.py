"""HU-202 (SPEC-003 v1.2) en el bot: cupo agotado al confirmar.

AC verificados del lado del bot: AC-218 a (muestra las horas libres que entrega la API, del mismo
servicio y tipo, como botones que llevan al resumen) y AC-218 b (invita a elegir otra fecha).
AC-220 se prueba contra PostgreSQL real en el backend. API falsa; datos ficticios.
"""

import httpx

from bot import textos
from bot.handlers import reservas
from test_codigos import _callbacks, _emojis_del_cuerpo
from test_hu100_horario import contexto_de, pulsar
from test_inicio import ApiFalsa, _es_trato_de_tu

RUTA_CREAR = ("POST", "/v1/lavaderos/10/reservas")
DATA_SI = "res:si:10:7:5:202612070900"


def _cupo_agotado(horas):
    datos = {"fecha": "2026-12-07", "servicio_id": 5, "tipo_vehiculo_id": 7, "horas_libres": horas, "otra_fecha": not horas}
    return httpx.Response(409, json={"codigo": "cupo_agotado", "mensaje": "", "datos": datos})


def test_ac_218_a_muestra_las_horas_libres_del_mismo_servicio_y_tipo():
    horas = ["2026-12-07T09:30:00-05:00", "2026-12-07T10:00:00-05:00", "2026-12-07T10:30:00-05:00"]
    api = ApiFalsa({RUTA_CREAR: _cupo_agotado(horas)})

    _, mensaje = pulsar(reservas.confirmar_reserva, contexto_de(api), DATA_SI)

    texto, teclado = mensaje.enviados[-1]
    assert texto == textos.CUPO_AGOTADO_HORAS
    assert [b.text for b in teclado.inline_keyboard[0]] == ["9:30 a. m.", "10:00 a. m.", "10:30 a. m."]
    assert _callbacks(teclado) == [
        "res:h:10:7:5:202612070930", "res:h:10:7:5:202612071000", "res:h:10:7:5:202612071030",
        "res:s:10:7:5", "menu",
    ]


def test_ac_218_b_sin_horas_invita_a_elegir_otra_fecha():
    api = ApiFalsa({RUTA_CREAR: _cupo_agotado([])})

    _, mensaje = pulsar(reservas.confirmar_reserva, contexto_de(api), DATA_SI)

    texto, teclado = mensaje.enviados[-1]
    assert texto == textos.CUPO_AGOTADO_OTRA_FECHA
    assert _callbacks(teclado) == ["res:s:10:7:5", "menu"]


def test_guia_de_estilo_textos_de_cupo_agotado():
    for texto in (textos.CUPO_AGOTADO_HORAS, textos.CUPO_AGOTADO_OTRA_FECHA):
        lineas = texto.splitlines()
        assert lineas[0].startswith("❌") and lineas[1].startswith("👉")
        assert _emojis_del_cuerpo(texto) == 2 and not _es_trato_de_tu(texto)
