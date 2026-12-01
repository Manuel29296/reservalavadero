"""RNF-001, RF-010, BR-002, BR-003, BR-018 (SPEC-001 v1.4): TODAS las operaciones de administrador
pasan por la guardia de permisos (pedido del estudiante, DEC-548).

- La lista de operaciones sale de las rutas registradas en la app y se compara con la clasificación
  central de app/api/operaciones.py. Si alguien agrega una ruta sin clasificarla, o una ruta sobre un
  lavadero ({lavadero_id}) como "registrado", la prueba falla.
- Cada operación de administrador se envía directamente a la API con cada usuario sin permiso
  (AC-016 i a iv y AC-017 a): debe responder 403 con el mensaje de BR-002, sin datos ajenos y sin
  cambiar NINGUNA fila de la base. Si una operación nueva no llama a autorizar(), la prueba falla.
- Control positivo: con Ana (administradora de A con A y el rol administrador elegidos) la
  operación sí pasa la guardia y se comprueba que llamó a autorizar() con A y el rol administrador.
Datos ficticios; ids de Telegram de la serie 7000006xx.
"""

import re
from datetime import datetime

import pytest
from sqlalchemy import select

from app.api import operaciones
from app.main import crear_app
from app.persistencia.modelos import Base
from app.reloj import ZONA_BOGOTA
from app.servicios import permisos
from tests.fabricas import (
    crear_asociacion,
    crear_codigo_pendiente,
    crear_lavadero,
    crear_puesto,
    crear_reserva,
    crear_servicio,
    crear_tarifa,
    crear_tipo_vehiculo,
    crear_usuario,
    crear_vinculacion,
)

pytestmark = pytest.mark.p1

MENSAJE_BR_002 = "No tiene permiso para esa operación."
OPERACIONES_ADMIN = operaciones.operaciones_de_administrador()
# Cuerpo de ejemplo de las operaciones de administrador que lo necesiten (SPEC-002, AC-100).
# Sin él, la validación del cuerpo respondería 422 antes de llegar a la guardia.
CUERPOS_DE_EJEMPLO: dict[tuple[str, str], dict | list] = {
    ("PATCH", "/v1/lavaderos/{lavadero_id}"): {"telefono": "3001112233"},
    ("PUT", "/v1/lavaderos/{lavadero_id}/horario"): [
        {"dia_semana": 0, "apertura": "08:00", "cierre": "17:00"}
    ],
    ("POST", "/v1/lavaderos/{lavadero_id}/puestos"): {"nombre": "Puesto nuevo"},
    ("POST", "/v1/lavaderos/{lavadero_id}/tipos-vehiculo"): {"nombre": "Camioneta"},
    ("POST", "/v1/lavaderos/{lavadero_id}/servicios"): {"nombre": "Polichado"},
    ("PUT", "/v1/lavaderos/{lavadero_id}/tarifas/{servicio_id}/{tipo_id}"): {"duracion_min": 30, "precio": 20000},
    ("PATCH", "/v1/lavaderos/{lavadero_id}/parametros"): {"intervalo_min": 15},
    # SPEC-004 RF-303 (ADR-011: versión esperada).
    ("POST", "/v1/lavaderos/{lavadero_id}/reservas/{reserva_id}/cancelacion-lavadero"): {"version_esperada": 1},
}


def _tg(telegram_id: int) -> dict[str, str]:
    return {"X-Telegram-Id": str(telegram_id)}


def _rutas_de_la_app() -> set[tuple[str, str]]:
    """Rutas registradas, leídas del esquema OpenAPI de la app (incluye todos los routers,
    también en las versiones de FastAPI que agrupan los routers incluidos)."""
    rutas = crear_app().openapi()["paths"]
    return {
        (metodo.upper(), ruta)
        for ruta, metodos in rutas.items()
        if ruta.startswith("/v1/")
        for metodo in metodos
        if metodo.upper() not in ("HEAD", "OPTIONS")
    }


def _foto_de_la_base(sesion) -> dict[str, list[tuple]]:
    """Todas las filas de todas las tablas, para comprobar que nada cambió."""
    sesion.flush()
    return {
        tabla.name: [
            tuple(fila)
            for fila in sesion.execute(select(tabla).order_by(*tabla.primary_key.columns)).all()
        ]
        for tabla in Base.metadata.sorted_tables
    }


def _elegir(sesion, usuario, lavadero_id, rol) -> None:
    usuario.lavadero_elegido_id = lavadero_id
    usuario.rol_elegido = rol
    sesion.flush()


@pytest.fixture
def escenario(sesion, reloj):
    """Lavadero A: Ana (administradora, también cliente), Beto (operario), Carlos (cliente),
    código Pendiente X. Lavadero B: Bruno (administrador), Carla (operaria). Pía sin rol.
    Cada usuario tiene su elección guardada, así la guardia no fija ninguna sola (DEC-514)."""
    ahora = reloj.ahora()
    a = crear_lavadero(sesion, ahora, nombre="Lavadero El Sol", direccion="Calle 1 # 1-01")
    b = crear_lavadero(sesion, ahora, nombre="Lavadero La Luna", direccion="Calle 2 # 2-02")

    ana = crear_usuario(sesion, ahora, telegram_id=700000601, nombre="Ana Ríos")
    crear_vinculacion(sesion, ahora, ana.id, a.id, "administrador")
    crear_asociacion(sesion, ahora, ana.id, a.id)
    _elegir(sesion, ana, a.id, "administrador")

    beto = crear_usuario(sesion, ahora, telegram_id=700000602, nombre="Beto Pérez")
    vinculacion_beto = crear_vinculacion(sesion, ahora, beto.id, a.id, "operario")
    _elegir(sesion, beto, a.id, "operario")

    carlos = crear_usuario(sesion, ahora, telegram_id=700000603, nombre="Carlos Mejía")
    crear_asociacion(sesion, ahora, carlos.id, a.id)
    _elegir(sesion, carlos, a.id, "cliente")

    pia = crear_usuario(sesion, ahora, telegram_id=700000604, nombre="Pía Salas")

    bruno = crear_usuario(sesion, ahora, telegram_id=700000605, nombre="Bruno Toro")
    crear_vinculacion(sesion, ahora, bruno.id, b.id, "administrador")
    _elegir(sesion, bruno, b.id, "administrador")

    carla = crear_usuario(sesion, ahora, telegram_id=700000606, nombre="Carla Mora")
    crear_vinculacion(sesion, ahora, carla.id, b.id, "operario")

    codigo_x = crear_codigo_pendiente(sesion, ahora, a.id, ana.id)
    # SPEC-002: configuración mínima de A para las operaciones de configuración (AC-100).
    puesto_1 = crear_puesto(sesion, ahora, a.id, "Puesto 1")
    crear_puesto(sesion, ahora, a.id, "Puesto 2")
    automovil = crear_tipo_vehiculo(sesion, a.id, "Automóvil")
    moto = crear_tipo_vehiculo(sesion, a.id, "Moto")
    basico = crear_servicio(sesion, a.id, "Lavado básico")
    completo = crear_servicio(sesion, a.id, "Lavado completo")
    crear_tarifa(sesion, a.id, basico.id, automovil.id, 45, 30000)
    # Otra combinación ofrecida: así desactivar "Lavado básico" o "Automóvil" no choca con BR-105.
    crear_tarifa(sesion, a.id, completo.id, moto.id, 60, 25000)
    # SPEC-004 y SPEC-005 RF-410: una reserva futura de Carlos en A (cancelación del lavadero e historial).
    reserva = crear_reserva(
        sesion, ahora, lavadero_id=a.id, cliente_id=carlos.id, servicio_id=basico.id, tipo_vehiculo_id=automovil.id,
        puesto_id=puesto_1.id, inicio=datetime(2026, 12, 7, 9, tzinfo=ZONA_BOGOTA), duracion_min=45,
    )
    return {
        "a": a,
        "b": b,
        "ana": ana,
        "beto": beto,
        "carlos": carlos,
        "pia": pia,
        "bruno": bruno,
        "carla": carla,
        "codigo_x": codigo_x,
        # Valores de ejemplo de los parámetros de ruta, todos del lavadero A.
        "parametros": {
            "lavadero_id": a.id,
            "vinculacion_id": vinculacion_beto.id,
            "codigo_id": codigo_x.id,
            "puesto_id": puesto_1.id,
            "tipo_id": automovil.id,
            "servicio_id": basico.id,
            "reserva_id": reserva.id,
            "usuario_id": carlos.id,
            "tipo": "estados",  # SPEC-005: reportes
        },
    }


def _ruta_con_valores(plantilla: str, parametros: dict[str, int]) -> str:
    def reemplazar(coincidencia: re.Match) -> str:
        nombre = coincidencia.group(1)
        if nombre not in parametros:
            pytest.fail(
                f"Falta un valor de ejemplo para {{{nombre}}} en el escenario de esta prueba."
            )
        return str(parametros[nombre])

    return re.sub(r"\{(\w+)\}", reemplazar, plantilla)


def _datos_ajenos(escenario) -> list[str]:
    """Nada de esto puede aparecer en un rechazo (BR-002)."""
    return [
        escenario["a"].nombre,
        escenario["b"].nombre,
        escenario["a"].codigo_publico,
        escenario["b"].codigo_publico,
        escenario["codigo_x"].codigo,
        "Ana",
        "Beto",
        "Carla",
        "Bruno",
    ]


# ---------------------------------------------------------------- la lista está completa


def test_rnf_001_todas_las_rutas_de_la_api_estan_clasificadas():
    """Una ruta nueva sin clasificar en app/api/operaciones.py hace fallar la prueba."""
    rutas = _rutas_de_la_app()
    clasificadas = set(operaciones.PERMISO_POR_OPERACION)

    assert rutas - clasificadas == set(), "Rutas sin clasificar en app/api/operaciones.py"
    assert clasificadas - rutas == set(), "Operaciones clasificadas que ya no existen en la API"


def test_rnf_001_las_rutas_sobre_un_lavadero_exigen_un_rol():
    """BR-003, BR-018: una ruta que actúa sobre un lavadero ({lavadero_id}) no puede quedar
    abierta a cualquier usuario registrado."""
    abiertas = [
        (metodo, ruta)
        for (metodo, ruta), permiso in operaciones.PERMISO_POR_OPERACION.items()
        if "{lavadero_id}" in ruta
        and permiso in (operaciones.REGISTRADO, operaciones.SIN_REGISTRAR)
    ]
    assert abiertas == []


def test_rnf_001_hay_operaciones_de_administrador_para_probar():
    assert len(OPERACIONES_ADMIN) >= 4  # generar código, ver operarios, desvincular, enlace


# ---------------------------------------------------------------- rechazo sin cambios


USUARIOS_SIN_PERMISO = [
    # AC-016 i a iv (CL-003)
    pytest.param("pia", "sin_permiso", id="i-persona-sin-rol"),
    pytest.param("carlos", "sin_permiso", id="ii-cliente-de-a"),
    pytest.param("beto", "sin_permiso", id="iii-operario-de-a"),
    pytest.param("ana-cliente", "requiere_rol_administrador", id="iv-ana-con-rol-cliente"),
    # AC-017 a (CL-004): administrador de otro lavadero, sin rol en A.
    pytest.param("bruno", "sin_permiso", id="admin-de-b"),
]


@pytest.mark.parametrize(("metodo", "plantilla"), OPERACIONES_ADMIN)
@pytest.mark.parametrize(("quien", "codigo_error"), USUARIOS_SIN_PERMISO)
def test_ac_016_ac_017_cada_operacion_de_administrador_rechaza_sin_cambios(
    cliente, sesion, escenario, metodo, plantilla, quien, codigo_error
):
    """AC-016, AC-017, RNF-001, BR-002: 403 con el mensaje de BR-002, sin datos ajenos y sin
    cambiar ninguna fila de la base."""
    if quien == "ana-cliente":
        usuario = escenario["ana"]
        _elegir(sesion, usuario, escenario["a"].id, "cliente")
    else:
        usuario = escenario[quien]
    ruta = _ruta_con_valores(plantilla, escenario["parametros"])
    antes = _foto_de_la_base(sesion)

    respuesta = cliente.request(
        metodo, ruta, headers=_tg(usuario.telegram_id), json=CUERPOS_DE_EJEMPLO.get((metodo, plantilla))
    )

    assert respuesta.status_code == 403, f"{metodo} {plantilla} no pasó por la guardia"
    cuerpo = respuesta.json()
    assert cuerpo["codigo"] == codigo_error
    assert cuerpo["mensaje"].startswith(MENSAJE_BR_002)
    assert cuerpo["datos"] == {}
    assert not any(dato in respuesta.text for dato in _datos_ajenos(escenario))
    sesion.expire_all()
    assert _foto_de_la_base(sesion) == antes


@pytest.mark.parametrize(("metodo", "plantilla"), OPERACIONES_ADMIN)
def test_rnf_001_persona_sin_registrar_recibe_el_aviso_sin_cambios(
    cliente, sesion, escenario, metodo, plantilla
):
    """BR-001, AC-031 b: sin registro, 403 "aviso_requerido" y nada cambia."""
    ruta = _ruta_con_valores(plantilla, escenario["parametros"])
    antes = _foto_de_la_base(sesion)

    respuesta = cliente.request(
        metodo, ruta, headers=_tg(700000699), json=CUERPOS_DE_EJEMPLO.get((metodo, plantilla))
    )

    assert respuesta.status_code == 403
    assert respuesta.json()["codigo"] == "aviso_requerido"
    sesion.expire_all()
    assert _foto_de_la_base(sesion) == antes


@pytest.mark.parametrize(("metodo", "plantilla"), OPERACIONES_ADMIN)
def test_rnf_001_cada_operacion_de_administrador_llama_a_la_guardia(
    cliente, sesion, escenario, monkeypatch, metodo, plantilla
):
    """Control positivo: con Ana (A y el rol administrador elegidos) la operación pasa la guardia,
    y la guardia se llamó con el lavadero de la ruta y el rol administrador."""
    llamadas: list[tuple[int, str]] = []
    original = permisos.autorizar

    def espia(sesion_, usuario_, lavadero_id, rol_requerido):
        llamadas.append((lavadero_id, rol_requerido))
        return original(sesion_, usuario_, lavadero_id, rol_requerido)

    monkeypatch.setattr(permisos, "autorizar", espia)
    ruta = _ruta_con_valores(plantilla, escenario["parametros"])

    respuesta = cliente.request(
        metodo,
        ruta,
        headers=_tg(escenario["ana"].telegram_id),
        json=CUERPOS_DE_EJEMPLO.get((metodo, plantilla)),
    )

    assert respuesta.status_code < 300, respuesta.text
    assert (escenario["a"].id, permisos.ROL_ADMINISTRADOR) in llamadas
