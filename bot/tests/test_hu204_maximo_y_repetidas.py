"""HU-204 (SPEC-003 v1.2) en el bot: máximo de reservas activas y solicitud repetida.

AC verificados del lado del bot: AC-214 (rechazo indicando el máximo, al confirmar y al consultar
horas) y AC-216 a y d ("ya tienes esa reserva", texto literal de RF-206). API falsa; datos ficticios.
"""

import httpx

from bot import textos
from bot.handlers import reservas
from test_codigos import _callbacks, _emojis_del_cuerpo
from test_hu100_horario import contexto_de, pulsar
from test_hu200_reservar import _api as _api_reservar, disponibilidad
from test_inicio import ApiFalsa

RUTA_CREAR = ("POST", "/v1/lavaderos/10/reservas")
DATA_SI = "res:si:10:7:5:202612090900"


def _error(codigo, datos=None):
    return httpx.Response(409, json={"codigo": codigo, "mensaje": "", "datos": datos or {}})


def test_ac_214_al_confirmar_se_indica_el_maximo():
    api = ApiFalsa({RUTA_CREAR: _error("maximo_alcanzado", {"maximo": 3})})

    _, mensaje = pulsar(reservas.confirmar_reserva, contexto_de(api), DATA_SI)

    texto = mensaje.enviados[-1][0]
    assert texto.splitlines()[0] == "❌ Ya tiene el máximo de 3 reservas activas en este lavadero."
    assert texto.splitlines()[1].startswith("👉")


def test_ac_214_al_consultar_horas_en_el_maximo_lo_dice():
    cuerpo = {**disponibilidad([]), "maximo_alcanzado": True, "maximo": 2}
    api = _api_reservar({("GET", "/v1/lavaderos/10/disponibilidad"): httpx.Response(200, json=cuerpo)})

    consulta, _ = pulsar(reservas.ver_horas, contexto_de(api), "res:f:10:7:5:20261209")

    texto, teclado = consulta.editados[-1]
    assert texto == textos.maximo_alcanzado(2)
    assert _callbacks(teclado) == ["menu"]


def test_ac_216_a_d_ya_tienes_esa_reserva_texto_literal():
    api = ApiFalsa({RUTA_CREAR: _error("ya_tienes_esa_reserva")})

    _, mensaje = pulsar(reservas.confirmar_reserva, contexto_de(api), DATA_SI)

    texto = mensaje.enviados[-1][0]
    assert texto == textos.YA_TIENES_ESA_RESERVA
    assert "ya tienes esa reserva" in texto.lower()  # RF-206: texto literal de la SPEC
    assert _emojis_del_cuerpo(texto) == 2
