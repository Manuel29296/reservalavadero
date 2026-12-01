"""HU-301 (SPEC-004 v1.3): el cliente cambia la fecha y la hora de su reserva dentro del plazo.

AC P1: AC-303 c, AC-306, AC-308, AC-309, AC-312. Lógica P2 ya implementada con pruebas mínimas:
AC-307, AC-310 a, f y g, AC-311. Concurrencia (AC-325 b y c, AC-327 a AC-331) en
tests/concurrencia/test_ac_325_331_spec004.py.
"""

import pytest
from sqlalchemy import func, select

from app.persistencia.modelos import Lavadero, RegistroAuditoria, Reserva, Servicio, Tarifa
from tests.api.escenario_spec004 import bogota, dar, escenario4, tg  # noqa: F401

pytestmark = pytest.mark.p1


def _modificar(cliente, e, r, nuevo: str, version=1, quien="carlos"):
    return cliente.post(
        f"/v1/lavaderos/{r.lavadero_id}/reservas/{r.id}/modificacion",
        json={"version_esperada": version, "nuevo_inicio": nuevo}, headers=tg(e[quien]),
    )


def _fila(sesion, r) -> tuple:
    sesion.expire_all()
    x = sesion.get(Reserva, r.id)
    return x.inicio, x.puesto_id, x.estado, x.version


def _horas(cliente, e, fecha, quien="diana"):
    a = e["a"]
    return cliente.get(
        f"/v1/lavaderos/{e['la']}/disponibilidad",
        params={"servicio_id": a["servicio"].id, "tipo_vehiculo_id": a["tipo"].id, "fecha": fecha},
        headers=tg(e[quien]),
    ).json()["horas"]


def test_ac_306_modificacion_exitosa(cliente, sesion, escenario4, notificador):
    e = escenario4
    r = dar(sesion, e, "carlos", bogota(12, 9, 10), puesto=0)
    dar(sesion, e, "diana", bogota(12, 9, 10), puesto=1)
    assert "2026-12-09T10:00:00-05:00" not in _horas(cliente, e, "2026-12-09")

    respuesta = _modificar(cliente, e, r, "2026-12-10T14:00:00-05:00")

    assert respuesta.status_code == 200, respuesta.text
    cuerpo = respuesta.json()
    assert cuerpo["anterior"] == {"inicio": "2026-12-09T10:00:00-05:00", "fin": "2026-12-09T11:00:00-05:00"}
    assert (cuerpo["inicio"], cuerpo["fin"], cuerpo["precio"], cuerpo["estado"], cuerpo["version"]) == (
        "2026-12-10T14:00:00-05:00", "2026-12-10T15:00:00-05:00", 30000, "Confirmada", 2
    )
    assert sesion.scalar(select(func.count()).select_from(Reserva).where(Reserva.cliente_id == e["carlos"].id)) == 1
    assert sesion.scalars(select(RegistroAuditoria).where(RegistroAuditoria.accion == "reserva_modificada")).one()
    assert notificador.enviados == []
    assert "2026-12-09T10:00:00-05:00" in _horas(cliente, e, "2026-12-09")


def test_ac_303_c_modificar_fuera_de_plazo(cliente, sesion, escenario4, reloj):
    e = escenario4
    r = dar(sesion, e, "carlos", bogota(12, 9, 10))
    reloj.fijar(bogota(12, 9, 8, 1))

    respuesta = _modificar(cliente, e, r, "2026-12-10T14:00:00-05:00")

    assert (respuesta.status_code, respuesta.json()["codigo"]) == (409, "fuera_de_plazo")
    assert _fila(sesion, r) == (bogota(12, 9, 10), r.puesto_id, "Confirmada", 1)


def test_ac_308_sin_cupo_todo_o_nada(cliente, sesion, escenario4):
    e = escenario4
    r = dar(sesion, e, "carlos", bogota(12, 9, 10), puesto=0)
    dar(sesion, e, "diana", bogota(12, 10, 14), puesto=0)
    dar(sesion, e, "ana", bogota(12, 10, 14), puesto=1)  # otro cliente
    antes = _fila(sesion, r)

    respuesta = _modificar(cliente, e, r, "2026-12-10T14:00:00-05:00")

    assert (respuesta.status_code, respuesta.json()["codigo"]) == (409, "cupo_agotado")
    libres = respuesta.json()["datos"]["horas_libres"]
    assert "2026-12-10T13:00:00-05:00" in libres and "2026-12-10T14:00:00-05:00" not in libres
    assert _fila(sesion, r) == antes


def test_ac_309_la_propia_reserva_no_cuenta(cliente, sesion, escenario4):
    e = escenario4
    e["a"]["puestos"][1].estado = "Inactivo"
    r = dar(sesion, e, "carlos", bogota(12, 9, 10), puesto=0)

    respuesta = _modificar(cliente, e, r, "2026-12-09T10:30:00-05:00")

    assert respuesta.status_code == 200, respuesta.text
    assert (respuesta.json()["inicio"], respuesta.json()["fin"]) == ("2026-12-09T10:30:00-05:00", "2026-12-09T11:30:00-05:00")


def test_ac_312_reacomodo_al_modificar(cliente, sesion, escenario4, notificador):
    e = escenario4
    p1, p2 = (p.id for p in e["a"]["puestos"])
    r1 = dar(sesion, e, "diana", bogota(12, 10, 10), puesto=0)
    r2 = dar(sesion, e, "diana", bogota(12, 10, 11), puesto=1)
    r3 = dar(sesion, e, "carlos", bogota(12, 11, 9), puesto=0)

    respuesta = _modificar(cliente, e, r3, "2026-12-10T10:30:00-05:00")

    assert respuesta.status_code == 200, respuesta.text
    assert [_fila(sesion, x)[1] for x in (r1, r2, r3)] == [p1, p1, p2]
    assert _fila(sesion, r2)[3] == 1  # el reacomodo no sube la versión (ADR-011)
    assert notificador.enviados == []


def test_ac_307_conserva_duracion_y_precio_guardados(cliente, sesion, escenario4):
    e = escenario4
    r = dar(sesion, e, "carlos", bogota(12, 9, 10), duracion_min=45, precio=30000)
    tarifa = sesion.scalars(select(Tarifa).where(Tarifa.lavadero_id == e["la"])).one()
    tarifa.duracion_min, tarifa.precio = 60, 35000
    sesion.flush()

    respuesta = _modificar(cliente, e, r, "2026-12-10T09:00:00-05:00")

    assert (respuesta.json()["fin"], respuesta.json()["precio"]) == ("2026-12-10T09:45:00-05:00", 30000)


@pytest.mark.parametrize(
    ("nuevo", "codigo"),
    [
        pytest.param("2026-12-09T08:15:00-05:00", "franja_invalida", id="a-franja"),
        pytest.param("2026-12-09T16:30:00-05:00", "fuera_de_horario", id="b-cierre"),
        pytest.param("2026-12-13T08:00:00-05:00", "dia_cerrado", id="c-domingo"),
        pytest.param("2026-12-09T10:00:00-05:00", "ya_tienes_esa_reserva", id="g-misma-hora"),
    ],
)
def test_ac_310_validacion_de_la_hora_nueva(cliente, sesion, escenario4, nuevo, codigo):
    e = escenario4
    r = dar(sesion, e, "carlos", bogota(12, 9, 10))
    antes = _fila(sesion, r)

    respuesta = _modificar(cliente, e, r, nuevo)

    assert (respuesta.status_code, respuesta.json()["codigo"]) == (409, codigo)
    assert _fila(sesion, r) == antes


def test_ac_310_f_servicio_inactivo_solo_cancelar(cliente, sesion, escenario4):
    e = escenario4
    r = dar(sesion, e, "carlos", bogota(12, 9, 10))
    sesion.get(Servicio, e["a"]["servicio"].id).estado = "Inactivo"
    sesion.flush()

    respuesta = _modificar(cliente, e, r, "2026-12-10T14:00:00-05:00")

    assert (respuesta.status_code, respuesta.json()["codigo"]) == (409, "solo_cancelar")
    cancelar = cliente.post(
        f"/v1/lavaderos/{e['la']}/reservas/{r.id}/cancelacion", json={"version_esperada": 1}, headers=tg(e["carlos"])
    )
    assert cancelar.status_code == 200


def test_ac_311_el_maximo_no_se_recuenta(cliente, sesion, escenario4):
    e = escenario4
    reservas = [dar(sesion, e, "carlos", bogota(12, dia, 9)) for dia in (8, 9, 10)]
    sesion.get(Lavadero, e["la"]).max_reservas_activas = 2
    sesion.flush()

    respuesta = _modificar(cliente, e, reservas[0], "2026-12-11T09:00:00-05:00")

    assert respuesta.status_code == 200, respuesta.text
