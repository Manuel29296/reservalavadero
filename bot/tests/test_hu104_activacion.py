"""HU-104 (SPEC-002 v1.1) en el bot: activar el lavadero.

AC verificados del lado del bot: AC-113 (indica lo que falta, sin pedir confirmación), AC-114
(resumen, confirmación y resultado con el menú vigente) y BR-111 (cancelar no llama a la API).
API falsa; datos ficticios.
"""

import httpx
import pytest
from telegram.ext import ApplicationBuilder, CallbackQueryHandler

from bot import teclados, textos
from bot.handlers import configuracion
from bot.main import registrar_handlers
from test_codigos import _callbacks, _emojis_del_cuerpo
from test_hu100_horario import YO_ADMIN, contexto_de, horario_api, pulsar
from test_inicio import ApiFalsa, _es_trato_de_tu

CONFIG_LISTO = {
    "rol": "administrador",
    "lavadero": {"id": 10, "nombre": "Lavadero El Sol", "estado": "En configuración"},
    "horario": horario_api({0: ("08:00", "17:00"), 4: ("08:00", "17:00")}),
    "capacidad": 2,
    "ofertas": [{"servicio": "Lavado básico", "tipo_vehiculo": "Automóvil", "duracion_min": 45, "precio": 30000}],
    "faltantes_activacion": [],
}
RUTA_CONFIG = ("GET", "/v1/lavaderos/10/configuracion")
RUTA_ACTIVAR = ("POST", "/v1/lavaderos/10/activacion")


def _abrir(config):
    api = ApiFalsa({("GET", "/v1/yo"): httpx.Response(200, json=YO_ADMIN), RUTA_CONFIG: httpx.Response(200, json=config)})
    consulta, _ = pulsar(configuracion.resumen_activar, contexto_de(api), "op:activar_lavadero")
    return api, consulta


@pytest.mark.parametrize(
    ("faltantes", "linea"),
    [
        (["puesto_activo"], "• al menos un puesto activo"),
        (["dia_atencion"], "• al menos un día de atención"),
        (["tipo_vehiculo_activo"], "• al menos un tipo de vehículo activo"),
        (["servicio_activo"], "• al menos un servicio activo"),
        (["combinacion_ofrecida"], "• duración y tarifa de un servicio activo para un tipo de vehículo activo"),
    ],
)
def test_ac_113_indica_lo_que_falta_y_no_ofrece_confirmar(faltantes, linea):
    api, consulta = _abrir({**CONFIG_LISTO, "faltantes_activacion": faltantes})

    texto, teclado = consulta.editados[-1]
    assert texto.splitlines() == [
        "❌ Todavía no se puede activar el lavadero. Falta:",
        linea,
        "👉 Complete lo que falta y vuelva a intentarlo.",
    ]
    assert _callbacks(teclado) == ["menu"]
    assert RUTA_ACTIVAR not in api.rutas()


def test_ac_114_resumen_confirmacion_y_resultado():
    api, consulta = _abrir(CONFIG_LISTO)
    texto, teclado = consulta.editados[-1]
    assert texto.splitlines() == [
        "📍 Confirme que quiere activar «Lavadero El Sol»:",
        "Puestos activos: 2",
        "Días de atención: 2",
        "Servicios ofrecidos: 1",
        "Al activarlo, los clientes podrán encontrarlo y reservar.",
    ]
    assert _callbacks(teclado) == ["act:si:10", "act:no"]
    assert RUTA_ACTIVAR not in api.rutas()

    yo_activo = {**YO_ADMIN, "opciones": [o for o in YO_ADMIN["opciones"] if o != "activar_lavadero"]}
    api = ApiFalsa(
        {
            RUTA_ACTIVAR: httpx.Response(200, json={"id": 10, "nombre": "Lavadero El Sol", "estado": "Activo"}),
            ("GET", "/v1/yo"): httpx.Response(200, json=yo_activo),
        }
    )
    consulta, mensaje = pulsar(configuracion.confirmar_activar, contexto_de(api), "act:si:10")

    assert consulta.botones_quitados
    texto, teclado = mensaje.enviados[0]
    assert texto.splitlines()[0] == "✅ Lavadero «Lavadero El Sol» activo: ya aparece para los clientes."
    assert "op:activar_lavadero" not in _callbacks(teclado)


def test_ac_113_si_al_confirmar_falta_algo_la_api_lo_indica():
    api = ApiFalsa(
        {
            RUTA_ACTIVAR: httpx.Response(
                409, json={"codigo": "faltan_condiciones", "mensaje": "", "datos": {"faltantes": ["puesto_activo"]}}
            )
        }
    )
    _, mensaje = pulsar(configuracion.confirmar_activar, contexto_de(api), "act:si:10")
    assert mensaje.enviados[0][0].splitlines()[1] == "• al menos un puesto activo"


def test_br_111_cancelar_la_activacion_no_llama_a_la_api():
    api = ApiFalsa({})
    consulta, _ = pulsar(configuracion.cancelar_activar, contexto_de(api), "act:no")
    assert consulta.editados[-1][0] == textos.ACTIVACION_CANCELADA
    assert api.rutas() == []


def test_guia_de_estilo_textos_de_activacion():
    assert len(textos.BOTONES_OPCION["activar_lavadero"]) <= 24
    for texto in (
        textos.faltan_condiciones(["puesto_activo"]),
        textos.resumen_activacion(CONFIG_LISTO),
        textos.lavadero_activado("Lavadero El Sol"),
        textos.ACTIVACION_CANCELADA,
    ):
        assert not _es_trato_de_tu(texto)
        assert 1 <= _emojis_del_cuerpo(texto) <= 2


@pytest.mark.parametrize(
    ("data", "esperado"),
    [
        ("op:activar_lavadero", configuracion.resumen_activar),
        ("act:si:10", configuracion.confirmar_activar),
        ("act:no", configuracion.cancelar_activar),
    ],
)
def test_hu_104_los_botones_llegan_a_su_handler(data, esperado):
    aplicacion = ApplicationBuilder().token("123:ABC").build()
    registrar_handlers(aplicacion)
    atendidos = [
        h.callback
        for h in aplicacion.handlers[0]
        if isinstance(h, CallbackQueryHandler) and h.pattern is not None and h.pattern.match(data)
    ]
    assert atendidos == [esperado]
    assert "activar_lavadero" in teclados.OPCIONES_IMPLEMENTADAS
