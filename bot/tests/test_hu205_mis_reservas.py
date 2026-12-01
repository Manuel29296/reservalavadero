"""HU-205 (SPEC-003 v1.2) en el bot: Mis reservas activas.

AC verificados del lado del bot: AC-225 (agrupadas por lavadero, en el orden de la API, con
lavadero, servicio, tipo, fecha, hora de inicio y fin, precio y estado; sin puesto) y RF-211
(opción del menú). API falsa; datos ficticios.
"""

import httpx

from bot import teclados, textos
from bot.handlers import reservas
from test_codigos import _callbacks
from test_hu100_horario import contexto_de, pulsar
from test_inicio import ApiFalsa

RUTA = ("GET", "/v1/yo/reservas-activas")


def _reserva(inicio: str, fin: str, servicio="Lavado básico", precio=30000):
    return {"id": 1, "servicio": servicio, "tipo_vehiculo": "Automóvil", "fecha": inicio[:10], "inicio": inicio,
            "fin": fin, "duracion_min": 60, "precio": precio, "estado": "Confirmada", "version": 1}


def test_ac_225_agrupadas_por_lavadero_con_todos_los_datos():
    cuerpo = {
        "lavaderos": [
            {"lavadero_id": 11, "lavadero": "Lavadero La Peña",
             "reservas": [_reserva("2026-12-08T11:00:00-05:00", "2026-12-08T12:00:00-05:00")]},
            {"lavadero_id": 10, "lavadero": "Lavadero El Sol",
             "reservas": [_reserva("2026-12-09T16:00:00-05:00", "2026-12-09T17:00:00-05:00", precio=45000)]},
        ]
    }
    api = ApiFalsa({RUTA: httpx.Response(200, json=cuerpo)})

    consulta, _ = pulsar(reservas.ver_mis_reservas, contexto_de(api), "op:mis_reservas_activas")

    texto, teclado = consulta.editados[-1]
    assert texto.splitlines() == [
        "🗓️ Mis reservas activas:",
        "",
        "🏪 Lavadero La Peña",
        "• mar 8 dic 2026, 11:00 a. m. a 12:00 p. m.",
        "  Lavado básico · Automóvil · $ 30.000",
        "  Estado: Confirmada",
        "",
        "🏪 Lavadero El Sol",
        "• mié 9 dic 2026, 4:00 p. m. a 5:00 p. m.",
        "  Lavado básico · Automóvil · $ 45.000",
        "  Estado: Confirmada",
    ]
    assert "puesto" not in texto.lower()
    assert _callbacks(teclado) == ["menu"]


def test_ac_225_sin_reservas_activas():
    api = ApiFalsa({RUTA: httpx.Response(200, json={"lavaderos": []})})

    consulta, _ = pulsar(reservas.ver_mis_reservas, contexto_de(api), "op:mis_reservas_activas")

    assert consulta.editados[-1][0] == textos.SIN_RESERVAS_ACTIVAS


def test_rf_211_sin_rol_cliente_el_rechazo_de_la_api():
    api = ApiFalsa({RUTA: httpx.Response(403, json={"codigo": "sin_permiso", "mensaje": "", "datos": {}})})

    consulta, _ = pulsar(reservas.ver_mis_reservas, contexto_de(api), "op:mis_reservas_activas")

    assert consulta.editados[-1][0] == textos.error_api("sin_permiso")


def test_rf_211_la_opcion_esta_implementada_y_tiene_boton():
    assert "mis_reservas_activas" in teclados.OPCIONES_IMPLEMENTADAS
    assert len(textos.BOTONES_OPCION["mis_reservas_activas"]) <= 24
