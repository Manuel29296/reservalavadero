"""HU-205 (SPEC-003 v1.2): el cliente ve sus reservas activas agrupadas por lavadero.

AC-225 (P1) y AC-226 (P2); RF-211 (solo con el rol cliente elegido) y BR-200 (solo las propias).
Datos ficticios; ids de Telegram de la serie 7000205xx.
"""

import pytest

from app.dominio.opciones_menu import MIS_RESERVAS_ACTIVAS, opciones_menu
from tests.api.test_hu200_disponibilidad import LUNES_7_00, bogota
from tests.fabricas import crear_asociacion, crear_cliente, crear_lavadero_con_oferta, crear_reserva, crear_vinculacion

pytestmark = pytest.mark.p1
RUTA = "/v1/yo/reservas-activas"


def _tg(usuario) -> dict[str, str]:
    return {"X-Telegram-Id": str(usuario.telegram_id)}


@pytest.fixture
def escenario(sesion, reloj):
    reloj.fijar(LUNES_7_00)
    ahora = reloj.ahora()
    a = crear_lavadero_con_oferta(sesion, ahora, nombre="Lavadero El Sol")
    b = crear_lavadero_con_oferta(sesion, ahora, nombre="Lavadero La Peña", direccion="Carrera 23 # 60-15")
    x = crear_cliente(sesion, ahora, 700020501, a["lavadero"].id, "Ximena Ruiz")
    crear_asociacion(sesion, ahora, x.id, b["lavadero"].id)
    y = crear_cliente(sesion, ahora, 700020502, a["lavadero"].id, "Yesid Gómez")
    return {"a": a, "b": b, "x": x, "y": y}


def _dar(sesion, e, lav, cliente, inicio, puesto=0, precio=30000, estado="Confirmada"):
    d = e[lav]
    return crear_reserva(
        sesion, LUNES_7_00, lavadero_id=d["lavadero"].id, cliente_id=cliente.id, servicio_id=d["servicio"].id,
        tipo_vehiculo_id=d["tipo"].id, puesto_id=d["puestos"][puesto].id, inicio=inicio, precio=precio, estado=estado,
    )


def test_ac_225_solo_las_no_iniciadas_agrupadas_y_ordenadas(cliente, sesion, escenario, reloj):
    e, x = escenario, escenario["x"]
    _dar(sesion, e, "a", x, bogota(12, 7, 9))  # empezará antes de consultar
    _dar(sesion, e, "b", x, bogota(12, 10, 10))
    _dar(sesion, e, "a", x, bogota(12, 9, 16), precio=45000)
    _dar(sesion, e, "b", x, bogota(12, 8, 11))
    _dar(sesion, e, "a", x, bogota(12, 9, 9), puesto=1, estado="Cancelada")  # no activa
    reloj.fijar(bogota(12, 7, 9, 30))  # la del 7/12 a las 9:00 ya empezó

    respuesta = cliente.get(RUTA, headers=_tg(x))

    assert respuesta.status_code == 200, respuesta.text
    grupos = respuesta.json()["lavaderos"]
    # Agrupadas por lavadero; el primer grupo es el de la reserva más próxima (B, 8/12).
    assert [g["lavadero"] for g in grupos] == ["Lavadero La Peña", "Lavadero El Sol"]
    assert [r["inicio"] for r in grupos[0]["reservas"]] == ["2026-12-08T11:00:00-05:00", "2026-12-10T10:00:00-05:00"]
    (unica_a,) = grupos[1]["reservas"]
    assert unica_a == {
        "id": unica_a["id"], "servicio_id": e["a"]["servicio"].id, "servicio": "Lavado básico",
        "tipo_vehiculo_id": e["a"]["tipo"].id, "tipo_vehiculo": "Automóvil", "fecha": "2026-12-09",
        "inicio": "2026-12-09T16:00:00-05:00", "fin": "2026-12-09T17:00:00-05:00", "duracion_min": 60,
        "precio": 45000, "estado": "Confirmada", "version": 1,
    }
    assert "puesto" not in respuesta.text  # BR-204: el cliente no ve el puesto


def test_ac_226_cada_cliente_ve_solo_las_propias(cliente, sesion, escenario):
    e, x, y = escenario, escenario["x"], escenario["y"]
    _dar(sesion, e, "a", x, bogota(12, 9, 9))
    _dar(sesion, e, "a", x, bogota(12, 10, 10))
    _dar(sesion, e, "b", x, bogota(12, 8, 11))
    _dar(sesion, e, "a", y, bogota(12, 9, 14), puesto=1)

    de_x = cliente.get(RUTA, headers=_tg(x)).json()["lavaderos"]
    de_y = cliente.get(RUTA, headers=_tg(y)).json()["lavaderos"]

    assert sum(len(g["reservas"]) for g in de_x) == 3
    assert {g["lavadero"]: len(g["reservas"]) for g in de_x} == {"Lavadero El Sol": 2, "Lavadero La Peña": 1}
    assert [(g["lavadero"], [r["inicio"] for r in g["reservas"]]) for g in de_y] == [
        ("Lavadero El Sol", ["2026-12-09T14:00:00-05:00"])
    ]


def test_ac_225_sin_reservas_activas_lista_vacia(cliente, escenario):
    respuesta = cliente.get(RUTA, headers=_tg(escenario["y"]))
    assert (respuesta.status_code, respuesta.json()) == (200, {"lavaderos": []})


def test_rf_211_con_el_rol_operario_elegido_se_rechaza_sin_datos(cliente, sesion, escenario, reloj):
    x = escenario["x"]
    _dar(sesion, escenario, "a", x, bogota(12, 9, 9))
    crear_vinculacion(sesion, reloj.ahora(), x.id, escenario["b"]["lavadero"].id, "operario")
    x.lavadero_elegido_id, x.rol_elegido = escenario["b"]["lavadero"].id, "operario"
    sesion.flush()

    respuesta = cliente.get(RUTA, headers=_tg(x))

    assert respuesta.status_code == 403
    assert respuesta.json()["codigo"] == "sin_permiso"
    assert "Lavadero" not in respuesta.text


def test_rf_211_el_menu_del_cliente_ofrece_mis_reservas_activas_y_el_de_otros_roles_no():
    assert MIS_RESERVAS_ACTIVAS in opciones_menu("cliente", 1)
    assert MIS_RESERVAS_ACTIVAS not in opciones_menu("operario", 1)
    assert MIS_RESERVAS_ACTIVAS not in opciones_menu("administrador", 1)
