"""HU-206 (SPEC-003 v1.2) en el bot: desactivar un puesto con reservas.

AC verificados del lado del bot: AC-227 (informa cuántas reservas pasaron a otros puestos) y
AC-233 (con reserva en curso, dice a qué hora termina). API falsa; datos ficticios.
"""

import httpx

from bot.handlers import configuracion
from test_hu100_horario import contexto_de, pulsar
from test_hu101_puestos import TRES_PUESTOS, config_con_puestos
from test_inicio import ApiFalsa

RUTA = ("POST", "/v1/lavaderos/10/puestos/1/desactivacion")


def test_ac_227_informa_las_reservas_reasignadas():
    despues = config_con_puestos([{**TRES_PUESTOS[0], "estado": "Inactivo"}, *TRES_PUESTOS[1:]], 1)
    api = ApiFalsa(
        {
            RUTA: httpx.Response(200, json={"id": 1, "nombre": "Puesto 1", "estado": "Inactivo", "capacidad": 1,
                                            "reasignadas": 2}),
            ("GET", "/v1/lavaderos/10/configuracion"): httpx.Response(200, json=despues),
        }
    )

    _, mensaje = pulsar(configuracion.confirmar_desactivar_puesto, contexto_de(api), "pue:si:10:1")

    assert mensaje.enviados[0][0].splitlines()[:2] == [
        "✅ Puesto «Puesto 1» desactivado.",
        "2 reservas pasaron a otros puestos.",
    ]


def test_ac_233_con_reserva_en_curso_dice_a_que_hora_termina():
    api = ApiFalsa(
        {RUTA: httpx.Response(409, json={"codigo": "reserva_en_curso", "mensaje": "",
                                         "datos": {"fin": "2026-12-07T11:00:00-05:00"}})}
    )

    _, mensaje = pulsar(configuracion.confirmar_desactivar_puesto, contexto_de(api), "pue:si:10:1")

    assert mensaje.enviados[0][0].splitlines() == [
        "❌ El puesto tiene una reserva en curso que termina a las 11:00 a. m.",
        "👉 Intente de nuevo cuando termine.",
    ]
