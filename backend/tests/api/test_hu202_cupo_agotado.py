"""HU-202 (SPEC-003 v1.2): si otra persona toma el último cupo antes de confirmar, el sistema lo dice
y muestra las horas libres actualizadas de esa fecha y servicio (sin repetir tipo ni servicio), o
invita a elegir otra fecha.

AC P1: AC-218 a y b (aquí) y AC-220 (concurrencia contra PostgreSQL real, en
tests/concurrencia/test_ac_220_ultimo_cupo.py). Datos ficticios; ids de Telegram 7000203xx.
"""

from datetime import time

import pytest
from sqlalchemy import select

from app.persistencia.modelos import Reserva, Tarifa
from tests.api.test_hu200_disponibilidad import LUNES_7_00, bogota
from tests.fabricas import crear_cliente, crear_lavadero_con_oferta, crear_reserva, crear_usuario

pytestmark = pytest.mark.p1


def _tg(usuario) -> dict[str, str]:
    return {"X-Telegram-Id": str(usuario.telegram_id)}


def _escenario(sesion, reloj, cierre: time, duracion: int) -> dict:
    """1 puesto, lunes de 8:00 al cierre, y una reserva de otro cliente de 8:00 a 9:00."""
    reloj.fijar(LUNES_7_00)
    e = crear_lavadero_con_oferta(sesion, reloj.ahora(), puestos=1, cierre=cierre, duracion_min=duracion)
    la = e["lavadero"].id
    e["carlos"] = crear_cliente(sesion, reloj.ahora(), 700020301, la, "Carlos Mejía")
    e["diana"] = crear_cliente(sesion, reloj.ahora(), 700020302, la, "Diana Ruiz")
    otro = crear_usuario(sesion, reloj.ahora(), 700020303)
    crear_reserva(
        sesion, reloj.ahora(), lavadero_id=la, cliente_id=otro.id, servicio_id=e["servicio"].id,
        tipo_vehiculo_id=e["tipo"].id, puesto_id=e["puestos"][0].id, inicio=bogota(12, 7, 8),
    )
    return e


def _consultar(cliente, e) -> list[str]:
    respuesta = cliente.get(
        f"/v1/lavaderos/{e['lavadero'].id}/disponibilidad",
        params={"servicio_id": e["servicio"].id, "tipo_vehiculo_id": e["tipo"].id, "fecha": "2026-12-07"},
        headers=_tg(e["carlos"]),
    )
    return [h[11:16] for h in respuesta.json()["horas"]]


def _confirmar(cliente, e, quien, hora="09:00"):
    return cliente.post(
        f"/v1/lavaderos/{e['lavadero'].id}/reservas",
        json={"servicio_id": e["servicio"].id, "tipo_vehiculo_id": e["tipo"].id, "inicio": f"2026-12-07T{hora}:00-05:00"},
        headers=_tg(e[quien]),
    )


def test_ac_218_a_cupo_agotado_muestra_las_horas_libres_actualizadas(cliente, sesion, reloj):
    e = _escenario(sesion, reloj, cierre=time(11), duracion=30)
    assert _consultar(cliente, e) == ["09:00", "09:30", "10:00", "10:30"]  # Carlos ve las 9:00
    assert _confirmar(cliente, e, "diana").status_code == 201  # otra persona toma el último cupo

    respuesta = _confirmar(cliente, e, "carlos")

    assert respuesta.status_code == 409
    cuerpo = respuesta.json()
    assert cuerpo["codigo"] == "cupo_agotado"
    assert cuerpo["datos"]["horas_libres"] == [
        "2026-12-07T09:30:00-05:00", "2026-12-07T10:00:00-05:00", "2026-12-07T10:30:00-05:00",
    ]
    assert cuerpo["datos"]["otra_fecha"] is False
    # Mismo servicio y tipo, para no repetirlos (HU-202).
    assert (cuerpo["datos"]["servicio_id"], cuerpo["datos"]["tipo_vehiculo_id"], cuerpo["datos"]["fecha"]) == (
        e["servicio"].id, e["tipo"].id, "2026-12-07",
    )
    assert sesion.scalars(select(Reserva).where(Reserva.cliente_id == e["carlos"].id)).all() == []


def test_ac_218_b_sin_horas_ese_dia_invita_a_otra_fecha(cliente, sesion, reloj):
    e = _escenario(sesion, reloj, cierre=time(10), duracion=60)
    assert "09:00" in _consultar(cliente, e)
    assert _confirmar(cliente, e, "diana").status_code == 201

    respuesta = _confirmar(cliente, e, "carlos")

    assert respuesta.status_code == 409
    datos = respuesta.json()["datos"]
    assert (datos["horas_libres"], datos["otra_fecha"]) == ([], True)
    assert "elija otra fecha" in respuesta.json()["mensaje"]


def test_cl_203_la_consulta_no_retuvo_el_cupo_y_se_usan_los_valores_vigentes(cliente, sesion, reloj):
    """BR-210, CL-203: entre la consulta y la confirmación cambió la tarifa: se usa la vigente."""
    e = _escenario(sesion, reloj, cierre=time(11), duracion=30)
    _consultar(cliente, e)
    tarifa = sesion.scalars(select(Tarifa).where(Tarifa.servicio_id == e["servicio"].id)).one()
    tarifa.precio = 35000
    sesion.flush()

    respuesta = _confirmar(cliente, e, "carlos")

    assert respuesta.status_code == 201 and respuesta.json()["precio"] == 35000
