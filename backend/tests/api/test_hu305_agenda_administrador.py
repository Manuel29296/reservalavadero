"""HU-305 (SPEC-004 v1.3): agenda del administrador con teléfono y responsables.

AC P1: AC-317. Lógica P2 con prueba mínima: AC-322 a y b (responsable desvinculado con su nombre vigente).
"""

import pytest

from tests.api.escenario_spec004 import bogota, dar, escenario4, tg  # noqa: F401

pytestmark = pytest.mark.p1


def _agenda(cliente, e, quien="ana"):
    return cliente.get(f"/v1/lavaderos/{e['la']}/agenda", params={"fecha": "2026-12-09"}, headers=tg(e[quien])).json()


def _en_atencion(cliente, e, r, quien="beto"):
    return cliente.post(
        f"/v1/lavaderos/{e['la']}/reservas/{r.id}/estado",
        json={"nuevo_estado": "En atención", "version_esperada": 1}, headers=tg(e[quien]),
    )


def test_ac_317_agenda_del_administrador(cliente, sesion, escenario4, reloj):
    e = escenario4
    r1 = dar(sesion, e, "carlos", bogota(12, 9, 9), puesto=0)
    r2 = dar(sesion, e, "diana", bogota(12, 9, 9), puesto=1)
    r3 = dar(sesion, e, "carlos", bogota(12, 9, 10), puesto=0)
    dar(sesion, e, "diana", bogota(12, 9, 11), puesto=0, estado="Cancelada")
    reloj.fijar(bogota(12, 9, 9))
    assert _en_atencion(cliente, e, r1).status_code == 200
    reloj.fijar(bogota(12, 9, 9, 30))

    reservas = _agenda(cliente, e)["reservas"]

    assert [r["id"] for r in reservas] == [r1.id, r2.id, r3.id]
    assert [r["telefono"] for r in reservas] == ["3001234567", None, "3001234567"]
    assert reservas[0]["estado"] == "En atención"
    assert reservas[0]["cambios"] == [
        {"estado": "En atención", "fecha_hora": "2026-12-09T09:00:00-05:00", "responsable": "Beto Pérez"}
    ]
    assert reservas[1]["cambios"] == [] and reservas[2]["cambios"] == []
    assert reservas[0]["acciones"] == ["Finalizada"]  # ya empezó: el administrador no la cancela (BR-305)


def test_ac_322_a_b_responsable_desvinculado_con_nombre_vigente(cliente, sesion, escenario4, reloj):
    e = escenario4
    r1 = dar(sesion, e, "carlos", bogota(12, 9, 9))
    reloj.fijar(bogota(12, 9, 9))
    assert _en_atencion(cliente, e, r1).status_code == 200
    e["vinculacion_beto"].estado = "Desvinculada"
    e["beto"].nombre = "Alberto"
    sesion.flush()

    cambios = _agenda(cliente, e)["reservas"][0]["cambios"]

    assert cambios[0]["responsable"] == "Alberto (desvinculado)"
