"""HU-304 (SPEC-004 v1.3): el operario o el administrador registran la atención.

AC P1: AC-300 d y e (registrar), AC-318 a, b y c, AC-319 a a f, AC-320 a a e. Lógica P2 con prueba
mínima: AC-322 c (otro operario finaliza la reserva de un operario desvinculado).
AC-326 (concurrencia) en tests/concurrencia/test_ac_325_331_spec004.py.
"""

import pytest
from sqlalchemy import select

from app.persistencia.modelos import CambioEstadoReserva, Reserva
from tests.api.escenario_spec004 import bogota, dar, escenario4, tg  # noqa: F401

pytestmark = pytest.mark.p1


def _estado(cliente, e, r, nuevo, quien="beto", version=None):
    return cliente.post(
        f"/v1/lavaderos/{r.lavadero_id}/reservas/{r.id}/estado",
        json={"nuevo_estado": nuevo, "version_esperada": version if version is not None else r.version},
        headers=tg(e[quien]),
    )


def _leer(sesion, r) -> Reserva:
    sesion.expire_all()
    return sesion.get(Reserva, r.id)


@pytest.mark.parametrize(
    ("ahora", "codigo", "motivo"),
    [
        pytest.param(bogota(12, 9, 9, 59), "transicion_no_permitida", "aun_no_empieza", id="a-9-59"),
        pytest.param(bogota(12, 9, 10), None, None, id="b-10-00"),
        pytest.param(bogota(12, 9, 11), "transicion_no_permitida", "ya_termino", id="c-11-00"),
    ],
)
def test_ac_318_momento_de_en_atencion(cliente, sesion, escenario4, reloj, ahora, codigo, motivo):
    e = escenario4
    r = dar(sesion, e, "carlos", bogota(12, 9, 10))
    reloj.fijar(ahora)

    respuesta = _estado(cliente, e, r, "En atención")

    if codigo is None:
        assert respuesta.status_code == 200, respuesta.text
        cambio = sesion.scalars(
            select(CambioEstadoReserva).where(CambioEstadoReserva.reserva_id == r.id, CambioEstadoReserva.estado_nuevo == "En atención")
        ).one()
        assert (cambio.responsable_id, cambio.creado_en) == (e["beto"].id, ahora)
        return
    assert (respuesta.status_code, respuesta.json()["codigo"], respuesta.json()["datos"]["motivo"]) == (409, codigo, motivo)
    if motivo == "ya_termino":
        assert _estado(cliente, e, r, "Finalizada").status_code == 200


def _horas(cliente, e, fecha="2026-12-09"):
    a = e["a"]
    return cliente.get(
        f"/v1/lavaderos/{e['la']}/disponibilidad",
        params={"servicio_id": a["servicio"].id, "tipo_vehiculo_id": a["tipo"].id, "fecha": fecha},
        headers=tg(e["diana"]),
    ).json()["horas"]


@pytest.fixture
def ac319(sesion, escenario4):
    e = escenario4
    lav = e["a"]["lavadero"]
    lav.intervalo_min, lav.anticipacion_h = 15, 0
    e["r"] = dar(sesion, e, "carlos", bogota(12, 9, 10), puesto=0)
    dar(sesion, e, "ana", bogota(12, 9, 10), puesto=1)
    return e


def test_ac_319_a_finalizada_antes_del_fin_no_libera_el_puesto(cliente, sesion, ac319, reloj):
    e, r = ac319, ac319["r"]
    reloj.fijar(bogota(12, 9, 10))
    assert _estado(cliente, e, r, "En atención").status_code == 200
    reloj.fijar(bogota(12, 9, 10, 40))

    assert _estado(cliente, e, r, "Finalizada", version=2).status_code == 200

    horas = _horas(cliente, e)
    assert "2026-12-09T10:45:00-05:00" not in horas and "2026-12-09T11:00:00-05:00" in horas


@pytest.mark.parametrize(
    ("ahora", "nuevo", "aceptado"),
    [
        pytest.param(bogota(12, 9, 10, 30), "Finalizada", True, id="b-confirmada-a-finalizada"),
        pytest.param(bogota(12, 9, 10, 20), "No asistió", True, id="c-no-asistio"),
        pytest.param(bogota(12, 9, 9, 59), "Finalizada", False, id="d-finalizada-antes"),
        pytest.param(bogota(12, 9, 9, 59), "No asistió", False, id="d-no-asistio-antes"),
        pytest.param(bogota(12, 10, 9), "Finalizada", True, id="e-dia-siguiente"),
    ],
)
def test_ac_319_b_a_e_finalizada_y_no_asistio(cliente, sesion, ac319, reloj, ahora, nuevo, aceptado):
    e, r = ac319, ac319["r"]
    reloj.fijar(ahora)

    respuesta = _estado(cliente, e, r, nuevo)

    assert (respuesta.status_code == 200) is aceptado, respuesta.text
    if nuevo == "No asistió" and aceptado:
        assert "2026-12-09T10:45:00-05:00" not in _horas(cliente, e)


def test_ac_319_f_finalizada_sigue_ocupando_para_desactivar(cliente, sesion, ac319, reloj):
    e, r = ac319, ac319["r"]
    reloj.fijar(bogota(12, 9, 10, 40))
    assert _estado(cliente, e, r, "Finalizada").status_code == 200
    reloj.fijar(bogota(12, 9, 10, 45))

    respuesta = cliente.post(
        f"/v1/lavaderos/{e['la']}/puestos/{e['a']['puestos'][0].id}/desactivacion", headers=tg(e["ana"])
    )

    assert (respuesta.status_code, respuesta.json()["codigo"]) == (409, "reserva_en_curso")
    assert respuesta.json()["datos"]["fin"] == "2026-12-09T11:00:00-05:00"


@pytest.mark.parametrize(
    ("actual", "nuevo"),
    [
        pytest.param("Finalizada", "En atención", id="a-finalizada"),
        pytest.param("No asistió", "En atención", id="b-no-asistio"),
        pytest.param("Cancelada", "En atención", id="c-cancelada"),
        pytest.param("En atención", "No asistió", id="d-en-atencion-a-no-asistio"),
    ],
)
def test_ac_320_transiciones_no_permitidas(cliente, sesion, escenario4, reloj, actual, nuevo):
    e = escenario4
    r = dar(sesion, e, "carlos", bogota(12, 9, 10), estado=actual)
    reloj.fijar(bogota(12, 9, 10, 30))

    respuesta = _estado(cliente, e, r, nuevo)

    assert (respuesta.status_code, respuesta.json()["codigo"]) == (409, "transicion_no_permitida")
    assert respuesta.json()["datos"]["estado"] == actual
    assert _leer(sesion, r).estado == actual


@pytest.mark.parametrize("quien", ["carlos", "ana"])
def test_ac_320_e_en_atencion_a_cancelada_indica_el_estado(cliente, sesion, escenario4, reloj, quien):
    e = escenario4
    r = dar(sesion, e, "carlos", bogota(12, 9, 10), estado="En atención")
    reloj.fijar(bogota(12, 9, 10, 30))
    ruta = "cancelacion" if quien == "carlos" else "cancelacion-lavadero"

    respuesta = cliente.post(
        f"/v1/lavaderos/{e['la']}/reservas/{r.id}/{ruta}", json={"version_esperada": 1}, headers=tg(e[quien])
    )

    assert respuesta.status_code == 409
    assert respuesta.json()["datos"]["estado"] == "En atención"


@pytest.mark.parametrize("quien", ["carlos", "bruno"])
def test_ac_300_d_e_cliente_o_administrador_de_b_no_registran_la_atencion(cliente, sesion, escenario4, reloj, quien):
    e = escenario4
    r = dar(sesion, e, "carlos", bogota(12, 9, 10))
    reloj.fijar(bogota(12, 9, 10, 30))

    respuesta = _estado(cliente, e, r, "En atención", quien=quien)

    assert (respuesta.status_code, respuesta.json()["datos"]) == (403, {})
    assert _leer(sesion, r).estado == "Confirmada"


def test_ac_322_c_desvinculado_no_registra_y_otro_operario_finaliza(cliente, sesion, escenario4, reloj):
    e = escenario4
    r = dar(sesion, e, "carlos", bogota(12, 9, 10))
    reloj.fijar(bogota(12, 9, 10))
    assert _estado(cliente, e, r, "En atención").status_code == 200
    e["vinculacion_beto"].estado = "Desvinculada"
    sesion.flush()
    reloj.fijar(bogota(12, 9, 10, 20))
    assert _estado(cliente, e, r, "Finalizada", version=2).status_code == 403

    reloj.fijar(bogota(12, 9, 10, 50))
    assert _estado(cliente, e, r, "Finalizada", quien="carla", version=2).status_code == 200

    agenda = cliente.get(f"/v1/lavaderos/{e['la']}/agenda", params={"fecha": "2026-12-09"}, headers=tg(e["ana"])).json()
    assert [(c["estado"], c["responsable"]) for c in agenda["reservas"][0]["cambios"]] == [
        ("En atención", "Beto Pérez (desvinculado)"), ("Finalizada", "Carla Mora")
    ]
