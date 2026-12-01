"""HU-105 y HU-107 (SPEC-002 v1.1) en el bot: el cliente consulta servicios, tarifas, duraciones y
horario; el operario consulta servicios, duraciones, horario y puestos activos (AC-123, P2).

AC verificados del lado del bot: AC-106 (muestra lo que entrega la API: combinaciones ofrecidas,
lunes de 8:00 a 17:00 y domingo cerrado). API falsa; datos ficticios.
"""

import httpx
import pytest
from telegram.ext import ApplicationBuilder, CallbackQueryHandler

from bot import teclados, textos
from bot.handlers import configuracion
from bot.main import registrar_handlers
from test_codigos import SOL, _callbacks, _emojis_del_cuerpo
from test_hu100_horario import contexto_de, horario_api, pulsar
from test_inicio import ApiFalsa

YO_CLIENTE = {
    "id": 3,
    "nombre": "Carlos Mejía",
    "alias": None,
    "eleccion": {**SOL, "rol": "cliente"},
    "requiere_eleccion": False,
    "roles": [{**SOL, "rol": "cliente"}],
    "opciones": ["ver_servicios_horario", "asociarse_lavadero", "registrar_lavadero", "ingresar_codigo"],
}
CONFIG_CLIENTE = {
    "rol": "cliente",
    "lavadero": {"id": 10, "nombre": "Lavadero El Sol", "estado": "Activo"},
    "horario": horario_api({0: ("08:00", "17:00")}),
    "ofertas": [
        {"servicio_id": 5, "servicio": "Lavado básico", "tipo_vehiculo_id": 7, "tipo_vehiculo": "Automóvil",
         "duracion_min": 45, "precio": 30000},
        {"servicio_id": 5, "servicio": "Lavado básico", "tipo_vehiculo_id": 8, "tipo_vehiculo": "Moto",
         "duracion_min": 30, "precio": 15000},
    ],
}


def test_ac_106_el_cliente_ve_servicios_tarifas_duraciones_y_horario():
    api = ApiFalsa(
        {
            ("GET", "/v1/yo"): httpx.Response(200, json=YO_CLIENTE),
            ("GET", "/v1/lavaderos/10/configuracion"): httpx.Response(200, json=CONFIG_CLIENTE),
        }
    )

    consulta, _ = pulsar(configuracion.ver_servicios_horario, contexto_de(api), "op:ver_servicios_horario")

    texto, teclado = consulta.editados[-1]
    assert texto.splitlines() == [
        "💲 Servicios de Lavadero El Sol:",
        "Lavado básico:",
        "  Automóvil: 45 min, $ 30.000",
        "  Moto: 30 min, $ 15.000",
        "🕒 Horario de atención:",
        "lun: 8:00 a. m. a 5:00 p. m.",
        "mar: cerrado",
        "mié: cerrado",
        "jue: cerrado",
        "vie: cerrado",
        "sáb: cerrado",
        "dom: cerrado",
    ]
    assert _callbacks(teclado) == ["menu"]
    assert _emojis_del_cuerpo(texto) == 2


def test_ac_106_rechazo_de_la_api_se_muestra_sin_datos():
    api = ApiFalsa(
        {
            ("GET", "/v1/yo"): httpx.Response(200, json=YO_CLIENTE),
            ("GET", "/v1/lavaderos/10/configuracion"): httpx.Response(
                409, json={"codigo": "lavadero_no_disponible", "mensaje": "", "datos": {}}
            ),
        }
    )
    consulta, _ = pulsar(configuracion.ver_servicios_horario, contexto_de(api), "op:ver_servicios_horario")
    assert consulta.editados[-1][0] == textos.error_api("lavadero_no_disponible")


def test_sin_servicios_ofrecidos_lo_dice():
    assert "Todavía no hay servicios ofrecidos." in textos.servicios_y_horario({**CONFIG_CLIENTE, "ofertas": []})


@pytest.mark.parametrize("data", ["op:ver_servicios_horario"])
def test_hu_105_el_boton_llega_a_su_handler(data):
    aplicacion = ApplicationBuilder().token("123:ABC").build()
    registrar_handlers(aplicacion)
    atendidos = [
        h.callback
        for h in aplicacion.handlers[0]
        if isinstance(h, CallbackQueryHandler) and h.pattern is not None and h.pattern.match(data)
    ]
    assert atendidos == [configuracion.ver_servicios_horario]
    assert "ver_servicios_horario" in teclados.OPCIONES_IMPLEMENTADAS
    assert len(textos.BOTONES_OPCION["ver_servicios_horario"]) <= 24


# ---------------------------------------------------------------- HU-107: consulta del operario

YO_OPERARIO = {**YO_CLIENTE, "eleccion": {**SOL, "rol": "operario"}, "roles": [{**SOL, "rol": "operario"}]}
CONFIG_OPERARIO = {
    "rol": "operario",
    "lavadero": CONFIG_CLIENTE["lavadero"],
    "horario": CONFIG_CLIENTE["horario"],
    "ofertas": [{k: v for k, v in o.items() if k != "precio"} for o in CONFIG_CLIENTE["ofertas"]],
    "puestos": [{"id": 1, "nombre": "Puesto Norte"}, {"id": 2, "nombre": "Puesto Sur"}],
}


def test_ac_123_el_operario_ve_servicios_duraciones_horario_y_puestos_activos_sin_tarifas():
    api = ApiFalsa(
        {
            ("GET", "/v1/yo"): httpx.Response(200, json=YO_OPERARIO),
            ("GET", "/v1/lavaderos/10/configuracion"): httpx.Response(200, json=CONFIG_OPERARIO),
        }
    )

    consulta, _ = pulsar(configuracion.ver_servicios_horario, contexto_de(api), "op:ver_servicios_horario")

    texto, teclado = consulta.editados[-1]
    lineas = texto.splitlines()
    assert lineas[2:4] == ["  Automóvil: 45 min", "  Moto: 30 min"]
    assert lineas[-1] == "Puestos activos: Puesto Norte, Puesto Sur"
    assert "$" not in texto
    # AC-100: el operario no tiene botones para modificar nada.
    assert _callbacks(teclado) == ["menu"]
