"""HU-104 (SPEC-002 v1.1): activar el lavadero cuando está configurado.

AC P1: AC-113 (a a e) y AC-114. AC-100 para activar: test_guardia_operaciones_administrador.py.
Prueba mínima P2 de lógica que ya cumple la regla (DEC-554): AC-127 (elementos Inactivos no cuentan).
Datos ficticios; ids de Telegram de la serie 7000014xx.
"""

from datetime import time

import pytest
from sqlalchemy import select

from app.persistencia.modelos import HorarioDia, Lavadero, Puesto, RegistroAuditoria, Servicio, Tarifa, TipoVehiculo
from tests.fabricas import (
    crear_horario,
    crear_lavadero,
    crear_puesto,
    crear_servicio,
    crear_tarifa,
    crear_tipo_vehiculo,
    crear_usuario,
    crear_vinculacion,
)

pytestmark = pytest.mark.p1


def _tg(telegram_id: int) -> dict[str, str]:
    return {"X-Telegram-Id": str(telegram_id)}


@pytest.fixture
def escenario(sesion, reloj):
    """Lavadero A En configuración con todo lo de BR-105: un puesto Activo, el lunes de 8 a 17,
    un tipo Activo y un servicio Activo con duración y tarifa para ese tipo."""
    ahora = reloj.ahora()
    a = crear_lavadero(sesion, ahora, nombre="Lavadero El Sol", estado="En configuración")
    ana = crear_usuario(sesion, ahora, telegram_id=700001401, nombre="Ana Ríos")
    crear_vinculacion(sesion, ahora, ana.id, a.id, "administrador")
    ana.lavadero_elegido_id, ana.rol_elegido = a.id, "administrador"
    puesto = crear_puesto(sesion, ahora, a.id, "Puesto 1")
    dia = crear_horario(sesion, a.id, 0, time(8), time(17))
    tipo = crear_tipo_vehiculo(sesion, a.id, "Automóvil")
    servicio = crear_servicio(sesion, a.id, "Lavado básico")
    tarifa = crear_tarifa(sesion, a.id, servicio.id, tipo.id, 45, 30000)
    return {
        "a": a, "ana": ana, "h": _tg(ana.telegram_id),
        "puesto": puesto, "dia": dia, "tipo": tipo, "servicio": servicio, "tarifa": tarifa,
    }


def _activar(cliente, escenario):
    return cliente.post(f"/v1/lavaderos/{escenario['a'].id}/activacion", headers=escenario["h"])


def _estado(sesion, escenario) -> str:
    sesion.expire_all()
    return sesion.get(Lavadero, escenario["a"].id).estado


def _quitar(sesion, *filas) -> None:
    for fila in filas:  # en orden: primero la tarifa, que referencia al servicio y al tipo
        sesion.delete(fila)
        sesion.flush()


@pytest.mark.parametrize(
    ("quitar", "faltante"),
    [
        pytest.param(("puesto",), "puesto_activo", id="a-sin-puestos"),
        pytest.param(("dia",), "dia_atencion", id="b-sin-dia-de-atencion"),
        pytest.param(("tarifa", "tipo"), "tipo_vehiculo_activo", id="c-sin-tipos"),
        pytest.param(("tarifa", "servicio"), "servicio_activo", id="d-sin-servicios"),
        pytest.param(("tarifa",), "combinacion_ofrecida", id="e-sin-duracion-y-tarifa"),
    ],
)
def test_ac_113_activacion_rechazada_indica_lo_que_falta_y_sigue_en_configuracion(
    cliente, sesion, escenario, quitar, faltante
):
    _quitar(sesion, *(escenario[clave] for clave in quitar))

    respuesta = _activar(cliente, escenario)

    assert respuesta.status_code == 409
    assert respuesta.json()["codigo"] == "faltan_condiciones"
    assert respuesta.json()["datos"] == {"faltantes": [faltante]}
    assert _estado(sesion, escenario) == "En configuración"
    # La consulta del administrador también lo indica (el bot lo usa antes de pedir confirmar).
    consulta = cliente.get(f"/v1/lavaderos/{escenario['a'].id}/configuracion", headers=escenario["h"]).json()
    assert consulta["faltantes_activacion"] == [faltante]


def test_ac_113_sin_nada_configurado_indica_todo_lo_que_falta(cliente, sesion, escenario):
    for modelo in (Tarifa, Puesto, HorarioDia, TipoVehiculo, Servicio):
        for fila in sesion.scalars(select(modelo)).all():
            sesion.delete(fila)
        sesion.flush()

    respuesta = _activar(cliente, escenario)

    assert respuesta.json()["datos"]["faltantes"] == [
        "puesto_activo", "dia_atencion", "tipo_vehiculo_activo", "servicio_activo",
    ]


def test_ac_114_activacion_exitosa_aparece_para_clientes_y_queda_auditada(cliente, sesion, escenario, reloj):
    lista_antes = cliente.get("/v1/lavaderos/activos", headers=escenario["h"]).json()
    assert escenario["a"].id not in [lav["id"] for lav in lista_antes]

    respuesta = _activar(cliente, escenario)

    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.json()["estado"] == "Activo"
    assert _estado(sesion, escenario) == "Activo"
    # SPEC-001 AC-026: aparece en la lista de lavaderos para clientes.
    lista = cliente.get("/v1/lavaderos/activos", headers=escenario["h"]).json()
    assert {"id": escenario["a"].id, "nombre": "Lavadero El Sol"} in lista
    # RF-112, BR-110: fecha, hora y responsable.
    registro = sesion.scalars(
        select(RegistroAuditoria).where(RegistroAuditoria.accion == "configuracion_cambiada")
    ).one()
    assert registro.datos == {"cambio": "activacion"}
    assert registro.responsable_id == escenario["ana"].id
    assert registro.creado_en == reloj.ahora()


def test_rf_108_el_menu_ofrece_activar_solo_mientras_esta_en_configuracion(cliente, escenario):
    antes = cliente.get("/v1/yo", headers=escenario["h"]).json()["opciones"]
    _activar(cliente, escenario)
    despues = cliente.get("/v1/yo", headers=escenario["h"]).json()["opciones"]
    assert "activar_lavadero" in antes and "activar_lavadero" not in despues


def test_dec_561_activar_un_lavadero_ya_activo_no_cambia_nada(cliente, sesion, escenario):
    _activar(cliente, escenario)
    respuesta = _activar(cliente, escenario)
    assert respuesta.status_code == 200
    assert len(sesion.scalars(select(RegistroAuditoria)).all()) == 1


@pytest.mark.p2
@pytest.mark.parametrize(
    ("clave", "faltante"),
    [("puesto", "puesto_activo"), ("tipo", "tipo_vehiculo_activo"), ("servicio", "servicio_activo")],
)
def test_ac_127_elementos_inactivos_no_cuentan_para_activar(cliente, sesion, escenario, clave, faltante):
    escenario[clave].estado = "Inactivo"
    sesion.flush()
    assert _activar(cliente, escenario).json()["datos"]["faltantes"] == [faltante]
    escenario[clave].estado = "Activo"
    sesion.flush()
    assert _activar(cliente, escenario).status_code == 200
