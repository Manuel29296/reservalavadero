"""HU-206 (SPEC-003 v1.2): al desactivar un puesto se reasignan sus reservas futuras (con reacomodo)
y no se permite con una reserva en curso.

AC P1: AC-227, AC-228 (= AC-109 a de SPEC-002 con reservas reales, DEC-553), AC-231, AC-233.
AC-234 (concurrencia, = AC-110 de SPEC-002) está en tests/concurrencia/test_ac_234_desactivar_y_reservar.py.
Datos ficticios; ids de Telegram de la serie 7000206xx.
"""

import pytest
from sqlalchemy import func, select

from app.persistencia.modelos import Puesto, RegistroAuditoria, Reserva
from tests.api.test_hu200_disponibilidad import LUNES_7_00, bogota
from tests.fabricas import crear_cliente, crear_lavadero_con_oferta, crear_reserva, crear_usuario, crear_vinculacion

pytestmark = pytest.mark.p1


@pytest.fixture
def armar(sesion, reloj):
    reloj.fijar(LUNES_7_00)

    def preparar(puestos: int, dadas: list[tuple[int, object, int]]) -> dict:
        ahora = reloj.ahora()
        e = crear_lavadero_con_oferta(sesion, ahora, puestos=puestos)
        ana = crear_usuario(sesion, ahora, 700020601, nombre="Ana Ríos")
        crear_vinculacion(sesion, ahora, ana.id, e["lavadero"].id, "administrador")
        ana.lavadero_elegido_id, ana.rol_elegido = e["lavadero"].id, "administrador"
        carlos = crear_cliente(sesion, ahora, 700020602, e["lavadero"].id, "Carlos Mejía")
        e["ana"] = ana
        e["reservas"] = [
            crear_reserva(
                sesion, ahora, lavadero_id=e["lavadero"].id, cliente_id=(ana if otro else carlos).id, servicio_id=e["servicio"].id,
                tipo_vehiculo_id=e["tipo"].id, puesto_id=e["puestos"][idx].id, inicio=inicio, duracion_min=dur,
            )
            for idx, inicio, dur, *otro in dadas
        ]
        return e

    return preparar


def _desactivar(cliente, e, idx=0):
    return cliente.post(
        f"/v1/lavaderos/{e['lavadero'].id}/puestos/{e['puestos'][idx].id}/desactivacion",
        headers={"X-Telegram-Id": str(e["ana"].telegram_id)},
    )


def _puestos(sesion, e) -> list[int]:
    sesion.expire_all()
    return [sesion.get(Reserva, r.id).puesto_id for r in e["reservas"]]


def _estados(sesion, e) -> list[str]:
    return [sesion.get(Puesto, p.id).estado for p in e["puestos"]]


def test_ac_227_la_reserva_del_puesto_pasa_al_otro_sin_avisar(cliente, sesion, armar, notificador):
    e = armar(2, [(0, bogota(12, 7, 9), 60), (1, bogota(12, 7, 10), 60)])
    p1, p2 = (p.id for p in e["puestos"])

    respuesta = _desactivar(cliente, e)

    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.json()["reasignadas"] == 1
    assert _puestos(sesion, e) == [p2, p2]
    assert _estados(sesion, e) == ["Inactivo", "Activo"]
    assert [sesion.get(Reserva, r.id).version for r in e["reservas"]] == [1, 1]  # ADR-011
    assert notificador.enviados == []


def test_ac_228_reasignacion_imposible_rechaza_informa_1_y_lista_las_2(cliente, sesion, armar):
    e = armar(2, [(0, bogota(12, 7, 9), 60), (1, bogota(12, 7, 9, 30), 60)])
    antes = _puestos(sesion, e)
    auditorias = sesion.scalar(select(func.count()).select_from(RegistroAuditoria))

    respuesta = _desactivar(cliente, e)

    assert respuesta.status_code == 409
    assert respuesta.json()["codigo"] == "cambio_rechazado"
    assert respuesta.json()["datos"] == {
        "motivo": "capacidad",
        "cantidad": 1,
        "reservas": [{"inicio": "2026-12-07T09:00:00-05:00"}, {"inicio": "2026-12-07T09:30:00-05:00"}],
    }
    assert _puestos(sesion, e) == antes
    assert _estados(sesion, e) == ["Activo", "Activo"]
    assert sesion.scalar(select(func.count()).select_from(RegistroAuditoria)) == auditorias


def test_ac_231_reasignacion_con_reacomodo(cliente, sesion, armar, notificador):
    # P1: R1 9:00-10:30; P2: A 9:00-9:30 y B 10:00-10:30; P3: C 9:30-10:00.
    e = armar(3, [(0, bogota(12, 7, 9), 90), (1, bogota(12, 7, 9), 30, "otro"), (1, bogota(12, 7, 10), 30),
                  (2, bogota(12, 7, 9, 30), 30)])
    _, p2, p3 = (p.id for p in e["puestos"])

    respuesta = _desactivar(cliente, e)

    assert respuesta.status_code == 200, respuesta.text
    # R1 pasa a P3, A y B siguen en P2, C pasa a P2.
    assert _puestos(sesion, e) == [p3, p2, p2, p2]
    assert _estados(sesion, e) == ["Inactivo", "Activo", "Activo"]
    assert notificador.enviados == []


def test_ac_233_con_reserva_en_curso_se_rechaza_informando_el_fin(cliente, sesion, armar, reloj):
    e = armar(2, [(0, bogota(12, 7, 10), 60)])
    reloj.fijar(bogota(12, 7, 10, 30))

    respuesta = _desactivar(cliente, e)

    assert respuesta.status_code == 409
    assert respuesta.json()["codigo"] == "reserva_en_curso"
    assert respuesta.json()["datos"] == {"fin": "2026-12-07T11:00:00-05:00"}
    assert "11:00" in respuesta.json()["mensaje"]
    assert _estados(sesion, e) == ["Activo", "Activo"]
    assert _puestos(sesion, e) == [e["puestos"][0].id]


def test_ac_233_con_ahora_igual_al_fin_ya_no_esta_en_curso(cliente, sesion, armar, reloj):
    e = armar(2, [(0, bogota(12, 7, 10), 60)])
    reloj.fijar(bogota(12, 7, 11))

    respuesta = _desactivar(cliente, e)

    assert respuesta.status_code == 200, respuesta.text
    assert _estados(sesion, e) == ["Inactivo", "Activo"]
    assert _puestos(sesion, e) == [e["puestos"][0].id]  # ya terminó: no se mueve


@pytest.mark.parametrize("rol", ["cliente", "operario"])
def test_ac_200_g_cliente_u_operario_no_desactivan_un_puesto(cliente, sesion, armar, reloj, rol):
    e = armar(2, [])
    otro = crear_usuario(sesion, reloj.ahora(), 700020609, nombre="Otro Usuario")
    if rol == "cliente":
        from tests.fabricas import crear_asociacion

        crear_asociacion(sesion, reloj.ahora(), otro.id, e["lavadero"].id)
    else:
        crear_vinculacion(sesion, reloj.ahora(), otro.id, e["lavadero"].id, "operario")
    otro.lavadero_elegido_id, otro.rol_elegido = e["lavadero"].id, rol
    sesion.flush()

    respuesta = cliente.post(
        f"/v1/lavaderos/{e['lavadero'].id}/puestos/{e['puestos'][0].id}/desactivacion",
        headers={"X-Telegram-Id": str(otro.telegram_id)},
    )

    assert respuesta.status_code == 403
    assert _estados(sesion, e) == ["Activo", "Activo"]
