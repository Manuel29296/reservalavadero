"""HU-406 (SPEC-005 v1.4, adelantada al Inc 4 por ARQ-001 12E): historial de un cliente para el
administrador del lavadero.

AC P1: AC-428 a, b, c y d (el bot llega desde el reporte de clientes, Inc 5) y AC-429 (permisos), que
se completa en el Inc 5 junto con el reporte de clientes. Datos ficticios (serie 7000300xx).
"""

import pytest

from app.persistencia.modelos import Lavadero
from tests.api.escenario_spec004 import bogota, dar, elegir, escenario4, tg  # noqa: F401
from tests.fabricas import crear_asociacion, crear_cliente, crear_usuario

pytestmark = pytest.mark.p1


def _historial(cliente, e, de, quien="ana", lavadero="la", pagina=1):
    return cliente.get(
        f"/v1/lavaderos/{e[lavadero]}/clientes/{e[de].id}/historial", params={"pagina": pagina}, headers=tg(e[quien])
    )


@pytest.fixture
def ac428(sesion, escenario4, reloj):
    e = escenario4
    dar(sesion, e, "carlos", bogota(11, 30, 9), estado="Finalizada")  # R9
    dar(sesion, e, "carlos", bogota(12, 1, 9), estado="Finalizada")  # R1
    dar(sesion, e, "carlos", bogota(12, 4, 9), estado="Cancelada")  # R4, canceló el cliente
    dar(sesion, e, "carlos", bogota(12, 14, 9))  # R6, Confirmada sin atención registrada
    dar(sesion, e, "carlos", bogota(12, 2, 9), lavadero="b", estado="Finalizada", precio=20000)
    e["hernan"] = crear_cliente(sesion, reloj.ahora(), 700030010, e["la"], "Hernán Ruiz")
    dar(sesion, e, "hernan", bogota(12, 22, 9))  # R8, futura
    reloj.fijar(bogota(12, 15, 8))
    return e


def test_ac_428_a_historial_de_carlos_solo_en_a(cliente, ac428):
    respuesta = _historial(cliente, ac428, "carlos")

    assert respuesta.status_code == 200, respuesta.text
    cuerpo = respuesta.json()
    assert cuerpo["cliente"] == "Carlos Mejía"
    (grupo,) = cuerpo["lavaderos"]
    assert grupo["lavadero"] == "Lavadero El Sol"
    assert [(r["fecha"], r["estado_visible"], r["cancelado_por"]) for r in grupo["reservas"]] == [
        ("2026-12-14", "Confirmada, sin atención registrada", None),
        ("2026-12-04", "Cancelada", "cliente"),
        ("2026-12-01", "Finalizada", None),
        ("2026-11-30", "Finalizada", None),
    ]
    assert all(r["precio"] == 30000 and r["servicio"] == "Lavado básico" for r in grupo["reservas"])
    assert "Lavadero La Peña" not in respuesta.text


def test_ac_428_b_bruno_ve_solo_la_de_b(cliente, ac428):
    respuesta = _historial(cliente, ac428, "carlos", quien="bruno", lavadero="lb")

    (grupo,) = respuesta.json()["lavaderos"]
    assert [(r["fecha"], r["estado"], r["precio"]) for r in grupo["reservas"]] == [("2026-12-02", "Finalizada", 20000)]


def test_ac_428_c_hernan_sin_reservas_pasadas(cliente, ac428):
    respuesta = _historial(cliente, ac428, "hernan")
    assert (respuesta.status_code, respuesta.json()["lavaderos"], respuesta.json()["total"]) == (200, [], 0)


def test_ac_428_d_paginas_de_10(cliente, sesion, ac428, reloj):
    e = ac428
    e["ivan"] = crear_cliente(sesion, reloj.ahora(), 700030011, e["la"], "Iván Mora")
    dias = [d for d in range(2, 18) if bogota(11, d, 9).weekday() < 5][:12]
    for dia in dias:
        dar(sesion, e, "ivan", bogota(11, dia, 9), estado="Finalizada")

    uno = _historial(cliente, e, "ivan").json()
    dos = _historial(cliente, e, "ivan", pagina=2).json()

    assert [r["fecha"] for r in uno["lavaderos"][0]["reservas"]] == [
        "2026-11-17", "2026-11-16", "2026-11-13", "2026-11-12", "2026-11-11", "2026-11-10", "2026-11-09",
        "2026-11-06", "2026-11-05", "2026-11-04",
    ]
    assert [r["fecha"] for r in dos["lavaderos"][0]["reservas"]] == ["2026-11-03", "2026-11-02"]


@pytest.mark.parametrize("quien", ["beto", "carlos", "bruno"])
def test_ac_429_a_b_d_otros_no_consultan_el_historial_en_a(cliente, ac428, quien):
    respuesta = _historial(cliente, ac428, "carlos", quien=quien)
    assert (respuesta.status_code, respuesta.json()["datos"]) == (403, {})
    assert "Carlos" not in respuesta.text


def test_ac_429_e_persona_sin_rol_no_consulta_el_historial(cliente, sesion, ac428, reloj):
    """AC-429 e: una persona sin rol pide el historial de Carlos en A: 403 sin datos."""
    ac428["sin_rol"] = crear_usuario(sesion, reloj.ahora(), 700030099, nombre="Persona Sin Rol")
    respuesta = _historial(cliente, ac428, "carlos", quien="sin_rol")
    assert (respuesta.status_code, respuesta.json()["datos"]) == (403, {})
    assert "Carlos" not in respuesta.text


def test_ac_429_f_ana_no_consulta_el_historial_de_carlos_en_b(cliente, ac428):
    """AC-429 f: Ana, con A y administrador elegidos, pide el historial de Carlos en B: 403 sin datos de B."""
    respuesta = _historial(cliente, ac428, "carlos", quien="ana", lavadero="lb")
    assert (respuesta.status_code, respuesta.json()["datos"]) == (403, {})
    assert "Lavadero La Peña" not in respuesta.text and "20000" not in respuesta.text


def test_ac_429_c_ana_con_rol_cliente_requiere_administrador(cliente, sesion, ac428, reloj):
    e = ac428
    crear_asociacion(sesion, reloj.ahora(), e["ana"].id, e["la"])
    elegir(sesion, e["ana"], e["la"], "cliente")
    respuesta = _historial(cliente, e, "carlos")
    assert respuesta.json()["codigo"] == "requiere_rol_administrador"


def test_ac_429_g_sin_reservas_en_a_o_inexistente_misma_respuesta(cliente, sesion, ac428, reloj):
    e = ac428
    e["julia"] = crear_usuario(sesion, reloj.ahora(), 700030012, nombre="Julia Paz")
    sin_reservas = _historial(cliente, e, "julia")
    inexistente = cliente.get(f"/v1/lavaderos/{e['la']}/clientes/99999999/historial", headers=tg(e["ana"]))
    assert sin_reservas.status_code == inexistente.status_code == 403
    assert sin_reservas.json() == inexistente.json()
    assert "Julia" not in sin_reservas.text


def test_br_406_lavadero_en_configuracion(cliente, sesion, ac428):
    sesion.get(Lavadero, ac428["la"]).estado = "En configuración"
    sesion.flush()
    respuesta = _historial(cliente, ac428, "carlos")
    assert (respuesta.status_code, respuesta.json()["codigo"]) == (409, "lavadero_no_activo")
