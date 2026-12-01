"""HU-105 (SPEC-002 v1.1): el cliente consulta servicios, tarifas, duraciones y horario.

AC P1: AC-106 y AC-101 (separación entre lavaderos).
Prueba mínima P2 de lógica implementada (DEC-554): AC-107 (lavadero En configuración).
Datos ficticios; ids de Telegram de la serie 7000015xx.
"""

from datetime import time

import pytest

from tests.fabricas import (
    crear_asociacion,
    crear_horario,
    crear_lavadero,
    crear_puesto,
    crear_servicio,
    crear_tarifa,
    crear_tipo_vehiculo,
    crear_usuario,
    crear_vinculacion,
)

pytestmark = pytest.mark.p1

LUNES, DOMINGO = 0, 6


def _tg(telegram_id: int) -> dict[str, str]:
    return {"X-Telegram-Id": str(telegram_id)}


@pytest.fixture
def escenario(sesion, reloj):
    """A Activo (lunes de 8 a 17, domingo cerrado) con dos combinaciones ofrecidas y una de un
    servicio Inactivo; B con otra configuración. Carlos es cliente de A; Ana administra A."""
    ahora = reloj.ahora()
    a = crear_lavadero(sesion, ahora, nombre="Lavadero El Sol")
    b = crear_lavadero(sesion, ahora, nombre="Lavadero La Luna", direccion="Calle 2 # 2-02")
    crear_horario(sesion, a.id, LUNES, time(8), time(17))
    crear_puesto(sesion, ahora, a.id, "Puesto 1")
    auto = crear_tipo_vehiculo(sesion, a.id, "Automóvil")
    moto = crear_tipo_vehiculo(sesion, a.id, "Moto")
    basico = crear_servicio(sesion, a.id, "Lavado básico")
    polichado = crear_servicio(sesion, a.id, "Polichado", estado="Inactivo")
    crear_tarifa(sesion, a.id, basico.id, auto.id, 45, 30000)
    crear_tarifa(sesion, a.id, basico.id, moto.id, 30, 15000)
    crear_tarifa(sesion, a.id, polichado.id, auto.id, 90, 80000)

    crear_horario(sesion, b.id, DOMINGO, time(9), time(12))
    camion = crear_tipo_vehiculo(sesion, b.id, "Camión")
    tapiceria = crear_servicio(sesion, b.id, "Tapicería")
    crear_tarifa(sesion, b.id, tapiceria.id, camion.id, 120, 150000)

    carlos = crear_usuario(sesion, ahora, telegram_id=700001501, nombre="Carlos Mejía")
    crear_asociacion(sesion, ahora, carlos.id, a.id)
    carlos.lavadero_elegido_id, carlos.rol_elegido = a.id, "cliente"
    ana = crear_usuario(sesion, ahora, telegram_id=700001502, nombre="Ana Ríos")
    crear_vinculacion(sesion, ahora, ana.id, a.id, "administrador")
    ana.lavadero_elegido_id, ana.rol_elegido = a.id, "administrador"
    sesion.flush()
    return {"a": a, "b": b, "carlos": carlos, "ana": ana}


DATOS_DE_B = ["Lavadero La Luna", "Camión", "Tapicería", "150000"]


def test_ac_106_el_cliente_ve_lo_ofrecido_y_el_horario_de_a_y_nada_de_b(cliente, escenario):
    respuesta = cliente.get(
        f"/v1/lavaderos/{escenario['a'].id}/configuracion", headers=_tg(escenario["carlos"].telegram_id)
    )

    assert respuesta.status_code == 200, respuesta.text
    cuerpo = respuesta.json()
    assert cuerpo["rol"] == "cliente"
    assert [(o["servicio"], o["tipo_vehiculo"], o["duracion_min"], o["precio"]) for o in cuerpo["ofertas"]] == [
        ("Lavado básico", "Automóvil", 45, 30000),
        ("Lavado básico", "Moto", 30, 15000),
    ]  # el Polichado Inactivo no se ofrece (BR-104)
    assert cuerpo["horario"][LUNES] == {"dia_semana": 0, "atiende": True, "apertura": "08:00", "cierre": "17:00"}
    assert cuerpo["horario"][DOMINGO]["atiende"] is False
    # Solo su parte: sin puestos, parámetros, teléfono ni datos internos (DEC-109).
    assert set(cuerpo) == {"rol", "lavadero", "horario", "ofertas"}
    assert not any(dato in respuesta.text for dato in DATOS_DE_B)


def test_ac_106_el_cliente_no_puede_consultar_otro_lavadero(cliente, escenario):
    respuesta = cliente.get(
        f"/v1/lavaderos/{escenario['b'].id}/configuracion", headers=_tg(escenario["carlos"].telegram_id)
    )
    assert respuesta.status_code == 403
    assert respuesta.json()["codigo"] == "sin_permiso"
    assert not any(dato in respuesta.text for dato in DATOS_DE_B)


def test_ac_101_el_administrador_de_a_solo_ve_la_configuracion_de_a(cliente, escenario):
    respuesta = cliente.get(
        f"/v1/lavaderos/{escenario['a'].id}/configuracion", headers=_tg(escenario["ana"].telegram_id)
    )

    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert cuerpo["lavadero"]["nombre"] == "Lavadero El Sol"
    assert [s["nombre"] for s in cuerpo["servicios"]] == ["Lavado básico", "Polichado"]
    assert [t["nombre"] for t in cuerpo["tipos_vehiculo"]] == ["Automóvil", "Moto"]
    assert not any(dato in respuesta.text for dato in DATOS_DE_B)


def test_rf_109_el_menu_del_cliente_ofrece_servicios_y_horario(cliente, escenario):
    opciones = cliente.get("/v1/yo", headers=_tg(escenario["carlos"].telegram_id)).json()["opciones"]
    # RF-211 (SPEC-003): desde el Inc 3 la primera opción del cliente es reservar.
    assert opciones[:5] == ["reservar", "mis_reservas_activas", "modificar_cancelar", "historial", "ver_servicios_horario"]  # HU-205


@pytest.mark.p2
def test_ac_107_lavadero_en_configuracion_no_esta_disponible_para_el_cliente(cliente, sesion, escenario):
    escenario["a"].estado = "En configuración"
    sesion.flush()
    respuesta = cliente.get(
        f"/v1/lavaderos/{escenario['a'].id}/configuracion", headers=_tg(escenario["carlos"].telegram_id)
    )
    assert respuesta.status_code == 409
    assert respuesta.json()["codigo"] == "lavadero_no_disponible"
