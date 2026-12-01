"""HU-300 (SPEC-004 v1.3): el cliente cancela su reserva dentro del plazo.

AC P1: AC-300 a, b y c (cancelar), AC-301, AC-302 a y b, AC-303 a, b y d, AC-313 (cancelar).
AC-325 a (concurrencia) en tests/concurrencia/test_ac_325_331_spec004.py.
"""

import pytest
from sqlalchemy import select

from app.persistencia.modelos import CambioEstadoReserva, RegistroAuditoria, Reserva
from tests.api.escenario_spec004 import bogota, dar, elegir, escenario4, tg  # noqa: F401

pytestmark = pytest.mark.p1


def _cancelar(cliente, e, quien, reserva, version=1):
    return cliente.post(
        f"/v1/lavaderos/{reserva.lavadero_id}/reservas/{reserva.id}/cancelacion",
        json={"version_esperada": version}, headers=tg(e[quien]),
    )


def _estado(sesion, reserva) -> str:
    sesion.expire_all()
    return sesion.get(Reserva, reserva.id).estado


def test_ac_301_cancelacion_por_el_cliente(cliente, sesion, escenario4, reloj, notificador):
    e = escenario4
    r = dar(sesion, e, "carlos", bogota(12, 9, 10))
    reloj.fijar(bogota(12, 8, 15))

    respuesta = _cancelar(cliente, e, "carlos", r)

    assert respuesta.status_code == 200, respuesta.text
    cuerpo = respuesta.json()
    assert (cuerpo["estado"], cuerpo["cancelado_por"], cuerpo["inicio"]) == (
        "Cancelada", "cliente", "2026-12-09T10:00:00-05:00"
    )
    assert cuerpo["version"] == 2
    cambio = sesion.scalars(
        select(CambioEstadoReserva).where(CambioEstadoReserva.reserva_id == r.id, CambioEstadoReserva.estado_nuevo == "Cancelada")
    ).one()
    assert (cambio.responsable_id, cambio.creado_en) == (e["carlos"].id, bogota(12, 8, 15))
    assert sesion.scalars(select(RegistroAuditoria).where(RegistroAuditoria.accion == "reserva_cancelada")).one()
    assert notificador.enviados == []  # Ana y Beto no reciben aviso
    activas = cliente.get("/v1/yo/reservas-activas", headers=tg(e["carlos"])).json()["lavaderos"]
    assert activas == []
    historial = cliente.get("/v1/yo/historial", headers=tg(e["carlos"])).json()["lavaderos"]
    assert [r_["estado"] for g in historial for r_ in g["reservas"]] == ["Cancelada"]


def test_ac_302_a_la_cancelacion_libera_la_capacidad(cliente, sesion, escenario4):
    e = escenario4
    propia = dar(sesion, e, "carlos", bogota(12, 9, 9), puesto=0)
    dar(sesion, e, "diana", bogota(12, 9, 9), puesto=1)
    a = e["a"]
    consulta = lambda: cliente.get(  # noqa: E731
        f"/v1/lavaderos/{e['la']}/disponibilidad",
        params={"servicio_id": a["servicio"].id, "tipo_vehiculo_id": a["tipo"].id, "fecha": "2026-12-09"},
        headers=tg(e["diana"]),
    ).json()["horas"]
    assert "2026-12-09T09:00:00-05:00" not in consulta()

    assert _cancelar(cliente, e, "carlos", propia).status_code == 200

    assert "2026-12-09T09:00:00-05:00" in consulta()


def test_ac_302_b_con_3_activas_cancela_una_y_puede_crear_otra(cliente, sesion, escenario4):
    e = escenario4
    reservas = [dar(sesion, e, "carlos", bogota(12, dia, 9)) for dia in (8, 9, 10)]
    a = e["a"]
    nueva = lambda: cliente.post(  # noqa: E731
        f"/v1/lavaderos/{e['la']}/reservas",
        json={"servicio_id": a["servicio"].id, "tipo_vehiculo_id": a["tipo"].id, "inicio": "2026-12-11T09:00:00-05:00"},
        headers=tg(e["carlos"]),
    )
    assert nueva().json()["codigo"] == "maximo_alcanzado"

    assert _cancelar(cliente, e, "carlos", reservas[0]).status_code == 200

    assert nueva().status_code == 201


@pytest.mark.parametrize(
    ("ahora", "plazo", "codigo"),
    [
        pytest.param(bogota(12, 9, 8), 2, None, id="a-8-00-se-permite"),
        pytest.param(bogota(12, 9, 8, 1), 2, "fuera_de_plazo", id="b-8-01-fuera-de-plazo"),
        pytest.param(bogota(12, 9, 9, 59), 0, None, id="d-plazo-0-a-las-9-59"),
        pytest.param(bogota(12, 9, 10), 0, "reserva_iniciada", id="d-plazo-0-a-las-10-00"),
    ],
)
def test_ac_303_bordes_del_plazo_y_reserva_iniciada(cliente, sesion, escenario4, reloj, ahora, plazo, codigo):
    e = escenario4
    e["a"]["lavadero"].plazo_h = plazo
    r = dar(sesion, e, "carlos", bogota(12, 9, 10))
    reloj.fijar(ahora)

    respuesta = _cancelar(cliente, e, "carlos", r)

    if codigo is None:
        assert respuesta.status_code == 200, respuesta.text
        return
    assert respuesta.status_code == 409
    assert respuesta.json()["codigo"] == codigo
    assert respuesta.json()["datos"]["telefono"] == e["a"]["lavadero"].telefono
    if codigo == "fuera_de_plazo":
        assert respuesta.json()["datos"]["plazo_h"] == 2
        assert respuesta.json()["datos"]["hora_limite"] == "2026-12-09T08:00:00-05:00"
    assert _estado(sesion, r) == "Confirmada"


@pytest.mark.parametrize(("estado", "codigo"), [("Confirmada", "reserva_iniciada"), ("En atención", "estado_no_permite")])
def test_ac_313_reserva_iniciada_o_en_otro_estado(cliente, sesion, escenario4, reloj, estado, codigo):
    e = escenario4
    r = dar(sesion, e, "carlos", bogota(12, 9, 10), estado=estado)
    reloj.fijar(bogota(12, 9, 10, 30))

    respuesta = _cancelar(cliente, e, "carlos", r)

    assert (respuesta.status_code, respuesta.json()["codigo"]) == (409, codigo)
    if estado == "En atención":
        assert respuesta.json()["datos"]["estado"] == "En atención"
    assert _estado(sesion, r) == estado


@pytest.mark.parametrize("quien", ["diana", "carlos-con-b", "beto"])
def test_ac_300_a_b_c_otros_no_cancelan_la_reserva_de_carlos(cliente, sesion, escenario4, quien):
    e = escenario4
    r = dar(sesion, e, "carlos", bogota(12, 9, 10))
    if quien == "carlos-con-b":
        elegir(sesion, e["carlos"], e["lb"], "cliente")
        quien = "carlos"

    respuesta = _cancelar(cliente, e, quien, r)

    assert (respuesta.status_code, respuesta.json()["codigo"], respuesta.json()["datos"]) == (403, "sin_permiso", {})
    assert e["a"]["lavadero"].nombre not in respuesta.text
    assert _estado(sesion, r) == "Confirmada"


def test_adr_011_version_vieja_se_rechaza_informando_el_estado(cliente, sesion, escenario4):
    e = escenario4
    r = dar(sesion, e, "carlos", bogota(12, 9, 10))
    assert _cancelar(cliente, e, "carlos", r).status_code == 200

    otra = _cancelar(cliente, e, "carlos", r, version=1)

    assert (otra.status_code, otra.json()["codigo"], otra.json()["datos"]["estado"]) == (409, "reserva_cambio", "Cancelada")
