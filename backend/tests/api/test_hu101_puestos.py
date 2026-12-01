"""HU-101 (SPEC-002 v1.1): puestos y capacidad real.

AC P1: AC-118 (capacidad = puestos Activos; reactivar sin confirmación).
- AC-100 para crear, desactivar y reactivar puestos: test_guardia_operaciones_administrador.py.
- La regla de capacidad frente a reservas futuras (AC-109, BR-107 a) llega con HU-106.
- Pruebas mínimas de lógica implementada con prioridad P2 (DEC-554): AC-115 (duplicado),
  AC-126 a (último puesto con el lavadero Activo) y BR-101 (puesto de otro lavadero).
Datos ficticios; ids de Telegram de la serie 7000011xx.
"""

import pytest
from sqlalchemy import select

from app.persistencia.modelos import Puesto, RegistroAuditoria
from tests.fabricas import crear_lavadero, crear_puesto, crear_usuario, crear_vinculacion

pytestmark = pytest.mark.p1


def _tg(telegram_id: int) -> dict[str, str]:
    return {"X-Telegram-Id": str(telegram_id)}


@pytest.fixture
def escenario(sesion, reloj):
    ahora = reloj.ahora()
    a = crear_lavadero(sesion, ahora, nombre="Lavadero El Sol", estado="En configuración")
    b = crear_lavadero(sesion, ahora, nombre="Lavadero La Luna", direccion="Calle 2 # 2-02")
    ana = crear_usuario(sesion, ahora, telegram_id=700001101, nombre="Ana Ríos")
    crear_vinculacion(sesion, ahora, ana.id, a.id, "administrador")
    ana.lavadero_elegido_id, ana.rol_elegido = a.id, "administrador"
    sesion.flush()
    return {"a": a, "b": b, "ana": ana, "h": _tg(ana.telegram_id)}


def _capacidad(cliente, escenario) -> int:
    return cliente.get(f"/v1/lavaderos/{escenario['a'].id}/configuracion", headers=escenario["h"]).json()[
        "capacidad"
    ]


def test_ac_118_capacidad_es_el_numero_de_puestos_activos_y_sube_al_reactivar(cliente, sesion, escenario, reloj):
    ahora = reloj.ahora()
    a = escenario["a"]
    crear_puesto(sesion, ahora, a.id, "Puesto 1")
    crear_puesto(sesion, ahora, a.id, "Puesto 2")
    tercero = crear_puesto(sesion, ahora, a.id, "Puesto 3", estado="Inactivo")

    consulta = cliente.get(f"/v1/lavaderos/{a.id}/configuracion", headers=escenario["h"]).json()
    assert consulta["capacidad"] == 2
    assert [(p["nombre"], p["estado"]) for p in consulta["puestos"]] == [
        ("Puesto 1", "Activo"),
        ("Puesto 2", "Activo"),
        ("Puesto 3", "Inactivo"),
    ]

    # Reactivar no pide confirmación: una sola llamada lo deja Activo.
    respuesta = cliente.post(f"/v1/lavaderos/{a.id}/puestos/{tercero.id}/reactivacion", headers=escenario["h"])

    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.json() == {"id": tercero.id, "nombre": "Puesto 3", "estado": "Activo", "capacidad": 3}
    assert _capacidad(cliente, escenario) == 3


def test_ac_118_crear_y_desactivar_cambian_la_capacidad_y_quedan_auditados(cliente, sesion, escenario):
    a = escenario["a"]
    creado = cliente.post(f"/v1/lavaderos/{a.id}/puestos", headers=escenario["h"], json={"nombre": " Puesto 1 "})
    assert creado.status_code == 201, creado.text
    assert creado.json()["nombre"] == "Puesto 1"
    assert creado.json()["capacidad"] == 1
    cliente.post(f"/v1/lavaderos/{a.id}/puestos", headers=escenario["h"], json={"nombre": "Puesto 2"})

    respuesta = cliente.post(
        f"/v1/lavaderos/{a.id}/puestos/{creado.json()['id']}/desactivacion", headers=escenario["h"]
    )

    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.json()["estado"] == "Inactivo"
    assert respuesta.json()["capacidad"] == 1
    cambios = sesion.scalars(
        select(RegistroAuditoria.datos).where(RegistroAuditoria.accion == "configuracion_cambiada")
    ).all()
    assert [c["cambio"] for c in cambios] == ["puesto_creado", "puesto_creado", "puesto_desactivado"]


def test_dec_557_reactivar_un_puesto_activo_no_cambia_nada(cliente, sesion, escenario, reloj):
    puesto = crear_puesto(sesion, reloj.ahora(), escenario["a"].id, "Puesto 1")
    respuesta = cliente.post(
        f"/v1/lavaderos/{escenario['a'].id}/puestos/{puesto.id}/reactivacion", headers=escenario["h"]
    )
    assert respuesta.status_code == 200
    assert sesion.scalars(select(RegistroAuditoria)).all() == []


# ---------------------------------------------------------------- lógica P2 implementada (DEC-554)


@pytest.mark.p2
def test_ac_115_puesto_con_nombre_repetido_se_rechaza(cliente, sesion, escenario, reloj):
    crear_puesto(sesion, reloj.ahora(), escenario["a"].id, "Puesto Básico")
    respuesta = cliente.post(
        f"/v1/lavaderos/{escenario['a'].id}/puestos", headers=escenario["h"], json={"nombre": "  puesto basico "}
    )
    assert respuesta.status_code == 409
    assert respuesta.json()["codigo"] == "nombre_duplicado"


@pytest.mark.p2
@pytest.mark.parametrize(("nombre", "codigo"), [("   ", 422), ("x" * 101, 422), ("x" * 100, 201)])
def test_ac_115_nombre_vacio_o_de_101_caracteres_se_rechaza(cliente, escenario, nombre, codigo):
    respuesta = cliente.post(
        f"/v1/lavaderos/{escenario['a'].id}/puestos", headers=escenario["h"], json={"nombre": nombre}
    )
    assert respuesta.status_code == codigo


@pytest.mark.p2
def test_ac_126_a_con_el_lavadero_activo_no_se_desactiva_el_unico_puesto(cliente, sesion, escenario, reloj):
    escenario["a"].estado = "Activo"
    puesto = crear_puesto(sesion, reloj.ahora(), escenario["a"].id, "Puesto 1")

    respuesta = cliente.post(
        f"/v1/lavaderos/{escenario['a'].id}/puestos/{puesto.id}/desactivacion", headers=escenario["h"]
    )

    assert respuesta.status_code == 409
    assert respuesta.json()["codigo"] == "ultimo_puesto"
    sesion.expire_all()
    assert sesion.get(Puesto, puesto.id).estado == "Activo"


@pytest.mark.p2
def test_br_101_puesto_de_otro_lavadero_no_se_encuentra_ni_cambia(cliente, sesion, escenario, reloj):
    ajeno = crear_puesto(sesion, reloj.ahora(), escenario["b"].id, "Puesto de B")

    respuesta = cliente.post(
        f"/v1/lavaderos/{escenario['a'].id}/puestos/{ajeno.id}/desactivacion", headers=escenario["h"]
    )

    assert respuesta.status_code == 404
    assert "Puesto de B" not in respuesta.text
    sesion.expire_all()
    assert sesion.get(Puesto, ajeno.id).estado == "Activo"
