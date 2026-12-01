"""HU-302 a HU-305 (SPEC-004 v1.3) en el bot: agenda, registro de la atención y cancelación por el
administrador. API falsa; datos ficticios.

AC verificados del lado del bot: AC-314 (resumen, confirmación y resultado con el aviso), AC-316
(agenda del operario tal como la entrega la API, sin teléfono), AC-317 (teléfono y responsables del
administrador), AC-318 b (En atención sin confirmación), AC-305 e (Finalizada pide confirmación y no
confirmar no cambia nada) y AC-300 h (opciones del menú).
"""

import httpx

from bot import teclados, textos
from bot.handlers import agenda
from test_codigos import SOL, _callbacks
from test_hu100_horario import contexto_de, pulsar
from test_inicio import ApiFalsa

RUTA_AGENDA = ("GET", "/v1/lavaderos/10/agenda")
R1 = {"id": 31, "cliente": "Carlos Mejía", "tipo_vehiculo": "Automóvil", "servicio": "Lavado básico",
      "inicio": "2026-12-09T09:00:00-05:00", "fin": "2026-12-09T10:00:00-05:00", "puesto": "P1",
      "estado": "Confirmada", "estado_visible": "Confirmada", "version": 1, "acciones": ["En atención", "Finalizada", "No asistió"]}
R2 = {**R1, "id": 32, "cliente": "Diana López", "tipo_vehiculo": "Moto", "servicio": "Polichado", "puesto": "P2",
      "acciones": []}
AGENDA_OPERARIO = {"lavadero_id": 10, "fecha": "2026-12-09", "rol": "operario", "reservas": [R1, R2]}


def _yo(rol, opciones):
    return {"id": 1, "nombre": "Beto", "alias": None, "eleccion": {**SOL, "rol": rol}, "requiere_eleccion": False,
            "roles": [{**SOL, "rol": rol}], "opciones": opciones}


def test_ac_300_h_opciones_implementadas():
    assert {"agenda", "cancelar_reserva"} <= teclados.OPCIONES_IMPLEMENTADAS


def test_ac_316_agenda_del_operario_sin_telefono():
    api = ApiFalsa({("GET", "/v1/yo"): httpx.Response(200, json=_yo("operario", ["agenda"])),
                    RUTA_AGENDA: httpx.Response(200, json=AGENDA_OPERARIO)})

    consulta, _ = pulsar(agenda.abrir, contexto_de(api), "op:agenda")

    texto, teclado = consulta.editados[-1]
    assert texto.splitlines() == [
        "📋 Agenda del mié 9 dic 2026:",
        "• 9:00 a. m. a 10:00 a. m. · P1 · Carlos Mejía",
        "  Automóvil · Lavado básico · Confirmada",
        "• 9:00 a. m. a 10:00 a. m. · P2 · Diana López",
        "  Moto · Polichado · Confirmada",
    ]
    assert "Tel." not in texto
    assert _callbacks(teclado) == ["ag:r:10:31:20261209", "ag:r:10:32:20261209", "ag:d:10:20261208", "ag:d:10:20261210", "menu"]


def test_ac_317_agenda_del_administrador_con_telefono_y_responsable():
    r1 = {**R1, "estado": "En atención", "estado_visible": "En atención", "telefono": "3001234567",
          "cambios": [{"estado": "En atención", "fecha_hora": "2026-12-09T09:00:00-05:00", "responsable": "Beto Pérez"}]}
    texto = textos.agenda({"fecha": "2026-12-09", "reservas": [r1]})
    assert texto.splitlines()[3:] == ["  Tel. 3001234567", "  En atención, 9/12/2026 9:00 a. m., Beto Pérez"]


def test_ac_318_b_en_atencion_sin_confirmacion():
    api = ApiFalsa({RUTA_AGENDA: httpx.Response(200, json=AGENDA_OPERARIO)})
    consulta, _ = pulsar(agenda.ver, contexto_de(api), "ag:r:10:31:20261209")
    assert _callbacks(consulta.editados[-1][1]) == ["ag:e:10:31:1:A", "ag:q:10:31:1:F", "ag:q:10:31:1:N", "ag:d:10:20261209", "menu"]

    hecho = {**R1, "estado": "En atención", "lavadero": "Lavadero El Sol"}
    api = ApiFalsa({("POST", "/v1/lavaderos/10/reservas/31/estado"): httpx.Response(200, json=hecho),
                    ("GET", "/v1/yo"): httpx.Response(200, json=_yo("operario", ["agenda"]))})
    _, mensaje = pulsar(agenda.registrar_estado, contexto_de(api), "ag:e:10:31:1:A")
    assert api.llamadas[0][2] == {"nuevo_estado": "En atención", "version_esperada": 1}
    assert mensaje.enviados[0][0].startswith("✅ Estado registrado: En atención.")


def test_ac_305_e_finalizada_pide_confirmacion_y_no_confirmar_no_cambia():
    api = ApiFalsa({})
    consulta, _ = pulsar(agenda.pedir_confirmacion, contexto_de(api), "ag:q:10:31:1:F")
    texto, teclado = consulta.editados[-1]
    assert texto == "⚠️ Confirme que quiere pasar esta reserva a Finalizada."
    assert _callbacks(teclado) == ["ag:e:10:31:1:F", "ag:no"]
    consulta, _ = pulsar(agenda.no_confirmar, contexto_de(api), "ag:no")
    assert consulta.editados[-1][0] == textos.AGENDA_SIN_CAMBIOS
    assert api.llamadas == []


def test_ac_314_cancelacion_por_el_administrador():
    api = ApiFalsa({})
    consulta, _ = pulsar(agenda.resumen_cancelar, contexto_de(api), "ag:c:10:31:1")
    assert _callbacks(consulta.editados[-1][1]) == ["ag:cs:10:31:1", "ag:no"]

    hecho = {**R1, "estado": "Cancelada", "aviso_entregado": True}
    api = ApiFalsa({("POST", "/v1/lavaderos/10/reservas/31/cancelacion-lavadero"): httpx.Response(200, json=hecho),
                    ("GET", "/v1/yo"): httpx.Response(200, json=_yo("administrador", ["agenda"]))})
    consulta, mensaje = pulsar(agenda.confirmar_cancelar, contexto_de(api), "ag:cs:10:31:1")
    assert consulta.botones_quitados
    assert mensaje.enviados[0][0].splitlines() == [
        "✅ Reserva cancelada: Lavado básico · mié 9 dic 2026, 9:00 a. m.",
        "Se avisó al cliente.",
    ]
