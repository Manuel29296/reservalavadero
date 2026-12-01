"""HU-204 (SPEC-003 v1.2): el sistema respeta el máximo de reservas activas y evita reservas repetidas.

AC P1: AC-214 a a d y AC-216 a a d (aquí); AC-222 y AC-223 (concurrencia contra PostgreSQL real, en
tests/concurrencia/test_ac_222_223_cliente.py). Orden de validación de BR-209 (DEC-217).
Datos ficticios; ids de Telegram de la serie 7000204xx.
"""

import pytest
from sqlalchemy import func, select

from app.persistencia.modelos import Lavadero, Reserva, Tarifa
from tests.api.test_hu200_disponibilidad import LUNES_7_00, bogota
from tests.fabricas import crear_cliente, crear_lavadero_con_oferta, crear_reserva, crear_servicio

pytestmark = pytest.mark.p1


def _tg(usuario) -> dict[str, str]:
    return {"X-Telegram-Id": str(usuario.telegram_id)}


@pytest.fixture
def escenario(sesion, reloj):
    reloj.fijar(LUNES_7_00)
    a = crear_lavadero_con_oferta(sesion, reloj.ahora(), puestos=3)
    b = crear_lavadero_con_oferta(sesion, reloj.ahora(), nombre="Lavadero La Peña", direccion="Carrera 23 # 60-15")
    carlos = crear_cliente(sesion, reloj.ahora(), 700020401, a["lavadero"].id, "Carlos Mejía")
    from tests.fabricas import crear_asociacion

    crear_asociacion(sesion, reloj.ahora(), carlos.id, b["lavadero"].id)
    otro = crear_servicio(sesion, a["lavadero"].id, "Polichado")
    sesion.add(Tarifa(lavadero_id=a["lavadero"].id, servicio_id=otro.id, tipo_vehiculo_id=a["tipo"].id,
                      duracion_min=60, precio=80000))
    sesion.flush()
    return {"a": a, "b": b, "carlos": carlos, "polichado": otro}


def _dar(sesion, e, inicio, servicio=None, lavadero="a"):
    d = e[lavadero]
    return crear_reserva(
        sesion, LUNES_7_00, lavadero_id=d["lavadero"].id, cliente_id=e["carlos"].id,
        servicio_id=(servicio or d["servicio"]).id, tipo_vehiculo_id=d["tipo"].id,
        puesto_id=d["puestos"][0].id if inicio.hour % 2 else d["puestos"][1].id, inicio=inicio,
    )


def _reservar(cliente, sesion, e, inicio, servicio=None, lavadero="a"):
    d = e[lavadero]
    if lavadero == "b":  # para reservar en B el cliente debe tener B elegido (BR-200)
        e["carlos"].lavadero_elegido_id = d["lavadero"].id
        sesion.flush()
    return cliente.post(
        f"/v1/lavaderos/{d['lavadero'].id}/reservas",
        json={"servicio_id": (servicio or d["servicio"]).id, "tipo_vehiculo_id": d["tipo"].id, "inicio": inicio},
        headers=_tg(e["carlos"]),
    )


def _reservas_de(sesion, e) -> int:
    return sesion.scalar(select(func.count()).select_from(Reserva).where(Reserva.cliente_id == e["carlos"].id))


# ---------------------------------------------------------------- AC-214


def test_ac_214_a_con_3_activas_la_cuarta_en_a_se_rechaza_indicando_el_maximo(cliente, sesion, escenario):
    for dia in (8, 9, 10):
        _dar(sesion, escenario, bogota(12, dia, 9))

    respuesta = _reservar(cliente, sesion, escenario, "2026-12-11T09:00:00-05:00")

    assert respuesta.status_code == 409
    assert respuesta.json()["codigo"] == "maximo_alcanzado"
    assert respuesta.json()["datos"] == {"maximo": 3}
    assert "3 reservas activas" in respuesta.json()["mensaje"]
    assert _reservas_de(sesion, escenario) == 3


def test_ac_214_a_la_consulta_tampoco_ofrece_horas_en_el_maximo(cliente, sesion, escenario):
    for dia in (8, 9, 10):
        _dar(sesion, escenario, bogota(12, dia, 9))
    a = escenario["a"]
    respuesta = cliente.get(
        f"/v1/lavaderos/{a['lavadero'].id}/disponibilidad",
        params={"servicio_id": a["servicio"].id, "tipo_vehiculo_id": a["tipo"].id, "fecha": "2026-12-11"},
        headers=_tg(escenario["carlos"]),
    )
    assert (respuesta.json()["horas"], respuesta.json()["maximo_alcanzado"], respuesta.json()["maximo"]) == ([], True, 3)


def test_ac_214_b_el_maximo_es_por_lavadero_en_b_se_acepta(cliente, sesion, escenario):
    for dia in (8, 9, 10):
        _dar(sesion, escenario, bogota(12, dia, 9))

    respuesta = _reservar(cliente, sesion, escenario, "2026-12-11T09:00:00-05:00", lavadero="b")

    assert respuesta.status_code == 201, respuesta.text


def test_ac_214_c_maximo_2_con_2_activas_la_tercera_se_rechaza(cliente, sesion, escenario):
    sesion.get(Lavadero, escenario["a"]["lavadero"].id).max_reservas_activas = 2
    for dia in (8, 9):
        _dar(sesion, escenario, bogota(12, dia, 9))

    respuesta = _reservar(cliente, sesion, escenario, "2026-12-10T09:00:00-05:00")

    assert respuesta.status_code == 409
    assert respuesta.json()["datos"] == {"maximo": 2}


def test_ac_214_d_la_reserva_que_ya_empezo_no_cuenta(cliente, sesion, escenario, reloj):
    _dar(sesion, escenario, bogota(12, 7, 9))  # empieza a las 9:00 de hoy
    _dar(sesion, escenario, bogota(12, 8, 9))
    _dar(sesion, escenario, bogota(12, 9, 9))
    reloj.fijar(bogota(12, 7, 9, 30))  # la primera ya empezó: tiene 2 activas

    respuesta = _reservar(cliente, sesion, escenario, "2026-12-10T09:00:00-05:00")

    assert respuesta.status_code == 201, respuesta.text


# ---------------------------------------------------------------- AC-216


def test_ac_216_a_solicitud_identica_ya_tienes_esa_reserva_y_una_sola(cliente, sesion, escenario):
    primera = _reservar(cliente, sesion, escenario, "2026-12-09T09:00:00-05:00")
    repetida = _reservar(cliente, sesion, escenario, "2026-12-09T09:00:00-05:00")

    assert primera.status_code == 201
    assert repetida.status_code == 409
    assert (repetida.json()["codigo"], repetida.json()["mensaje"]) == ("ya_tienes_esa_reserva", "ya tienes esa reserva")
    assert _reservas_de(sesion, escenario) == 1


@pytest.mark.parametrize("cambio", ["otra-hora", "otro-servicio"])
def test_ac_216_b_otra_hora_u_otro_servicio_es_otra_reserva(cliente, sesion, escenario, cambio):
    assert _reservar(cliente, sesion, escenario, "2026-12-09T09:00:00-05:00").status_code == 201
    if cambio == "otra-hora":
        respuesta = _reservar(cliente, sesion, escenario, "2026-12-09T11:00:00-05:00")
    else:
        respuesta = _reservar(cliente, sesion, escenario, "2026-12-09T09:00:00-05:00", servicio=escenario["polichado"])
    assert respuesta.status_code == 201, respuesta.text
    assert _reservas_de(sesion, escenario) == 2


def test_ac_216_c_reservas_propias_que_se_cruzan_con_capacidad_libre(cliente, sesion, escenario):
    assert _reservar(cliente, sesion, escenario, "2026-12-09T09:00:00-05:00").status_code == 201
    respuesta = _reservar(cliente, sesion, escenario, "2026-12-09T09:30:00-05:00", servicio=escenario["polichado"])
    assert respuesta.status_code == 201, respuesta.text


def test_ac_216_d_en_el_maximo_la_repetida_recibe_ya_tienes_esa_reserva(cliente, sesion, escenario):
    _dar(sesion, escenario, bogota(12, 9, 9))
    _dar(sesion, escenario, bogota(12, 10, 9))
    _dar(sesion, escenario, bogota(12, 11, 9))

    respuesta = _reservar(cliente, sesion, escenario, "2026-12-09T09:00:00-05:00")

    assert respuesta.status_code == 409
    assert respuesta.json()["codigo"] == "ya_tienes_esa_reserva"  # paso 3 antes que el paso 4 (DEC-217)
