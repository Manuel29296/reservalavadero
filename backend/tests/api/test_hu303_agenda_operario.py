"""HU-303 (SPEC-004 v1.3): agenda del operario (completa SPEC-001 BR-015 y AC-027 a).

AC P1: AC-300 d, e e i, AC-316 (a, b y c), AC-321 (agenda "Confirmada, sin atención registrada").
"""

import pytest

from app.persistencia.modelos import TipoVehiculo
from tests.api.escenario_spec004 import bogota, dar, escenario4, tg  # noqa: F401
from tests.fabricas import crear_servicio, crear_tarifa

pytestmark = pytest.mark.p1


def _agenda(cliente, e, quien, fecha=None, lavadero="la"):
    return cliente.get(
        f"/v1/lavaderos/{e[lavadero]}/agenda", params={"fecha": fecha} if fecha else None, headers=tg(e[quien])
    )


@pytest.fixture
def ac316(sesion, escenario4):
    """AC-316: el 9/12/2026 en A R1, R2 (Diana, Moto, Polichado), R3 y R4 Cancelada; en B una de Carlos y otra."""
    e = escenario4
    la = e["la"]
    moto = TipoVehiculo(lavadero_id=la, nombre="Moto", nombre_norm="moto", estado="Activo")
    sesion.add(moto)
    sesion.flush()
    polichado = crear_servicio(sesion, la, "Polichado")
    crear_tarifa(sesion, la, polichado.id, moto.id, 60, 25000)
    e["r1"] = dar(sesion, e, "carlos", bogota(12, 9, 9), puesto=0)
    from tests.fabricas import crear_reserva

    e["r2"] = crear_reserva(
        sesion, bogota(12, 7, 7), lavadero_id=la, cliente_id=e["diana"].id, servicio_id=polichado.id,
        tipo_vehiculo_id=moto.id, puesto_id=e["a"]["puestos"][1].id, inicio=bogota(12, 9, 9),
    )
    e["r3"] = dar(sesion, e, "carlos", bogota(12, 9, 10), puesto=0)
    e["r4"] = dar(sesion, e, "diana", bogota(12, 9, 11), puesto=0, estado="Cancelada")
    dar(sesion, e, "carlos", bogota(12, 9, 9), lavadero="b")
    dar(sesion, e, "bruno", bogota(12, 9, 10), lavadero="b")
    return e


def test_ac_316_a_agenda_del_operario(cliente, ac316):
    e = ac316

    respuesta = _agenda(cliente, e, "beto", "2026-12-09")

    assert respuesta.status_code == 200, respuesta.text
    reservas = respuesta.json()["reservas"]
    assert [r["id"] for r in reservas] == [e["r1"].id, e["r2"].id, e["r3"].id]
    assert {k: reservas[1][k] for k in ("cliente", "tipo_vehiculo", "servicio", "inicio", "fin", "puesto", "estado")} == {
        "cliente": "Diana López", "tipo_vehiculo": "Moto", "servicio": "Polichado", "inicio": "2026-12-09T09:00:00-05:00",
        "fin": "2026-12-09T10:00:00-05:00", "puesto": "P2", "estado": "Confirmada",
    }
    assert "telefono" not in reservas[0] and "3001234567" not in respuesta.text
    assert "cambios" not in reservas[0]
    assert "Lavadero La Peña" not in respuesta.text


def test_ac_316_b_sin_fecha_es_hoy(cliente, ac316, reloj):
    reloj.fijar(bogota(12, 9, 8))
    respuesta = _agenda(cliente, ac316, "beto")
    assert (respuesta.json()["fecha"], len(respuesta.json()["reservas"])) == ("2026-12-09", 3)


@pytest.mark.parametrize("fecha", ["2026-12-07", "2026-12-10"])
def test_ac_316_c_otras_fechas(cliente, ac316, fecha):
    respuesta = _agenda(cliente, ac316, "beto", fecha)
    assert (respuesta.status_code, respuesta.json()["reservas"]) == (200, [])


@pytest.mark.parametrize("quien", ["carlos", "diana", "bruno"])
def test_ac_300_d_e_cliente_o_administrador_de_b_no_consultan_la_agenda_de_a(cliente, ac316, quien):
    respuesta = _agenda(cliente, ac316, quien, "2026-12-09")
    assert (respuesta.status_code, respuesta.json()["datos"]) == (403, {})
    assert "Carlos" not in respuesta.text


def test_ac_300_i_el_operario_no_recibe_telefonos_ni_responsables(cliente, ac316):
    respuesta = _agenda(cliente, ac316, "beto", "2026-12-09")
    assert all("telefono" not in r and "cambios" not in r for r in respuesta.json()["reservas"])


def test_ac_321_confirmada_sin_atencion_registrada(cliente, sesion, escenario4, reloj):
    e = escenario4
    r = dar(sesion, e, "carlos", bogota(12, 9, 10))
    reloj.fijar(bogota(12, 9, 10, 30))
    assert cliente.get("/v1/yo/reservas-activas", headers=tg(e["carlos"])).json()["lavaderos"] == []

    reloj.fijar(bogota(12, 9, 11, 30))
    (fila,) = _agenda(cliente, e, "beto", "2026-12-09").json()["reservas"]
    assert (fila["id"], fila["estado"], fila["estado_visible"]) == (r.id, "Confirmada", "Confirmada, sin atención registrada")
    historial = cliente.get("/v1/yo/historial", headers=tg(e["carlos"])).json()["lavaderos"]
    assert [x["id"] for g in historial for x in g["reservas"]] == [r.id]

    reloj.fijar(bogota(12, 9, 11, 35))
    assert set(_agenda(cliente, e, "beto", "2026-12-09").json()["reservas"][0]["acciones"]) == {"Finalizada", "No asistió"}
