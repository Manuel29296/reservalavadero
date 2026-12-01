"""Escenario común de SPEC-004 v1.3 (sección 11): lavadero A Activo, de lunes a viernes de 8:00 a 17:00,
intervalo 30, anticipación 1 h, horizonte 30 días, plazo 2 h, máximo 3, puestos P1 y P2, servicio de
60 minutos (Lavado básico, Automóvil, 30000), ahora lunes 7/12/2026 7:00 en Bogotá. Administradora Ana,
operarios Beto y Carla, cliente Carlos (teléfono 3001234567) y cliente Diana (sin teléfono).
Lavadero B con Bruno (administrador). Datos ficticios; ids de Telegram de la serie 7000300xx.
"""

import pytest

from tests.api.test_hu200_disponibilidad import LUNES_7_00, bogota
from tests.fabricas import (
    crear_asociacion,
    crear_cliente,
    crear_lavadero_con_oferta,
    crear_reserva,
    crear_usuario,
    crear_vinculacion,
)

__all__ = ["LUNES_7_00", "bogota", "escenario4", "dar", "tg", "elegir"]


def tg(usuario) -> dict[str, str]:
    return {"X-Telegram-Id": str(usuario.telegram_id)}


def elegir(sesion, usuario, lavadero_id, rol) -> None:
    usuario.lavadero_elegido_id, usuario.rol_elegido = lavadero_id, rol
    sesion.flush()


@pytest.fixture
def escenario4(sesion, reloj):
    reloj.fijar(LUNES_7_00)
    ahora = reloj.ahora()
    a = crear_lavadero_con_oferta(sesion, ahora, nombre="Lavadero El Sol")
    b = crear_lavadero_con_oferta(sesion, ahora, nombre="Lavadero La Peña", direccion="Carrera 23 # 60-15")
    la, lb = a["lavadero"].id, b["lavadero"].id
    a["lavadero"].plazo_h = 2
    ana = crear_usuario(sesion, ahora, 700030001, nombre="Ana Ríos")
    crear_vinculacion(sesion, ahora, ana.id, la, "administrador")
    elegir(sesion, ana, la, "administrador")
    beto = crear_usuario(sesion, ahora, 700030002, nombre="Beto Pérez")
    vinculacion_beto = crear_vinculacion(sesion, ahora, beto.id, la, "operario")
    elegir(sesion, beto, la, "operario")
    carla = crear_usuario(sesion, ahora, 700030003, nombre="Carla Mora")
    crear_vinculacion(sesion, ahora, carla.id, la, "operario")
    elegir(sesion, carla, la, "operario")
    carlos = crear_cliente(sesion, ahora, 700030004, la, "Carlos Mejía")
    carlos.telefono = "3001234567"
    crear_asociacion(sesion, ahora, carlos.id, lb)
    diana = crear_cliente(sesion, ahora, 700030005, la, "Diana López")
    bruno = crear_usuario(sesion, ahora, 700030006, nombre="Bruno Toro")
    crear_vinculacion(sesion, ahora, bruno.id, lb, "administrador")
    elegir(sesion, bruno, lb, "administrador")
    sesion.flush()
    return {
        "a": a, "b": b, "la": la, "lb": lb, "ana": ana, "beto": beto, "carla": carla, "carlos": carlos,
        "diana": diana, "bruno": bruno, "vinculacion_beto": vinculacion_beto,
    }


def dar(sesion, e, cliente, inicio, puesto=0, lavadero="a", duracion_min=60, precio=30000, estado="Confirmada",
        servicio=None):
    """Reserva insertada directo en la base (el "Dado" de los AC)."""
    d = e[lavadero]
    return crear_reserva(
        sesion, LUNES_7_00, lavadero_id=d["lavadero"].id, cliente_id=e[cliente].id,
        servicio_id=(servicio or d["servicio"]).id, tipo_vehiculo_id=d["tipo"].id, puesto_id=d["puestos"][puesto].id,
        inicio=inicio, duracion_min=duracion_min, precio=precio, estado=estado,
    )

