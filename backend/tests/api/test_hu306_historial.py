"""HU-306 (SPEC-004 v1.3): historial del cliente.

AC P1: AC-321 (cubierto en test_hu303_agenda_operario.py), AC-300 g (el operario no consulta el
historial de un cliente). Lógica P2 con prueba mínima: AC-323 y AC-324.
"""

import pytest

from tests.api.escenario_spec004 import bogota, dar, escenario4, tg  # noqa: F401

pytestmark = pytest.mark.p1


def _historial(cliente, e, quien="carlos", pagina=1):
    return cliente.get("/v1/yo/historial", params={"pagina": pagina}, headers=tg(e[quien]))


def test_ac_323_historial_del_cliente(cliente, sesion, escenario4, reloj):
    e = escenario4
    dar(sesion, e, "carlos", bogota(11, 30, 9), estado="En atención")
    dar(sesion, e, "carlos", bogota(12, 1, 9), estado="Finalizada")
    dar(sesion, e, "carlos", bogota(12, 2, 10), estado="No asistió")
    c = dar(sesion, e, "carlos", bogota(12, 3, 11), estado="Cancelada")
    c.cancelado_por = "lavadero"
    dar(sesion, e, "carlos", bogota(12, 4, 9))
    dar(sesion, e, "carlos", bogota(12, 2, 14), lavadero="b", estado="Cancelada")
    dar(sesion, e, "carlos", bogota(12, 9, 9))  # activa
    dar(sesion, e, "carlos", bogota(12, 7, 10), puesto=1)  # en curso
    dar(sesion, e, "diana", bogota(12, 1, 10), estado="Finalizada")
    sesion.flush()
    reloj.fijar(bogota(12, 7, 10, 30))

    cuerpo = _historial(cliente, e).json()

    assert (cuerpo["total"], cuerpo["hay_mas"]) == (6, False)
    grupos = {g["lavadero"]: g["reservas"] for g in cuerpo["lavaderos"]}
    assert [r["fecha"] for r in grupos["Lavadero El Sol"]] == [
        "2026-12-04", "2026-12-03", "2026-12-02", "2026-12-01", "2026-11-30"
    ]
    assert [r["estado_visible"] for r in grupos["Lavadero El Sol"]] == [
        "Confirmada, sin atención registrada", "Cancelada", "No asistió", "Finalizada", "En atención"
    ]
    assert grupos["Lavadero El Sol"][1]["cancelado_por"] == "lavadero"
    assert [(r["fecha"], r["cancelado_por"]) for r in grupos["Lavadero La Peña"]] == [("2026-12-02", "cliente")]
    primera = grupos["Lavadero El Sol"][0]
    assert {"servicio", "tipo_vehiculo", "inicio", "fin", "precio"} <= set(primera)


def test_ac_324_paginas_de_10(cliente, sesion, escenario4):
    e = escenario4
    for dia in range(16, 28):  # 12 reservas Finalizadas en noviembre, alternando A y B
        dar(sesion, e, "carlos", bogota(11, dia, 9), lavadero="a" if dia % 2 else "b", estado="Finalizada")

    uno, dos = _historial(cliente, e, pagina=1).json(), _historial(cliente, e, pagina=2).json()

    assert (uno["total"], uno["hay_mas"], dos["hay_mas"]) == (12, True, False)
    assert sum(len(g["reservas"]) for g in uno["lavaderos"]) == 10
    assert [r["fecha"] for g in dos["lavaderos"] for r in g["reservas"]] == ["2026-11-17", "2026-11-16"]


@pytest.mark.parametrize("quien", ["beto", "ana"])
def test_ac_300_g_operario_o_administrador_no_usan_el_historial_de_cliente(cliente, escenario4, quien):
    respuesta = _historial(cliente, escenario4, quien)
    assert (respuesta.status_code, respuesta.json()["codigo"]) == (403, "sin_permiso")


def test_ac_300_g_el_operario_no_consulta_el_historial_de_carlos(cliente, sesion, escenario4):
    e = escenario4
    dar(sesion, e, "carlos", bogota(12, 1, 9), estado="Finalizada")
    respuesta = cliente.get(f"/v1/lavaderos/{e['la']}/clientes/{e['carlos'].id}/historial", headers=tg(e["beto"]))
    assert (respuesta.status_code, respuesta.json()["datos"]) == (403, {})
