"""HU-004 (SPEC-001 v1.4): el administrador genera códigos de invitación para su lavadero.

AC P1: AC-012 (a, b). Además, la parte "generar un código" de AC-016 a y AC-017 a y b (P1),
que ahora se pueden probar con el endpoint real (DEC-503: el resto va con HU-006).
- POST /v1/lavaderos/{id}/codigos (ARQ-001 12B), guardia autorizar() con el rol administrador.
- El reloj es el RelojFijo del conftest (ADR-007); no se depende del reloj real.
Datos ficticios; ids de Telegram de la serie 7000004xx.
"""

import re
from datetime import datetime

import pytest
from sqlalchemy import func, select

from app.persistencia.modelos import ALFABETO_CODIGOS, CodigoInvitacion, RegistroAuditoria
from app.reloj import ZONA_BOGOTA
from tests.fabricas import crear_asociacion, crear_lavadero, crear_usuario, crear_vinculacion

pytestmark = pytest.mark.p1

FORMATO_CODIGO = re.compile(f"^[{ALFABETO_CODIGOS}]{{8}}$")
MENSAJE_BR_002 = "No tiene permiso para esa operación."


def _tg(telegram_id: int) -> dict[str, str]:
    return {"X-Telegram-Id": str(telegram_id)}


def _codigos_de(sesion, lavadero_id: int) -> int:
    return sesion.scalar(
        select(func.count())
        .select_from(CodigoInvitacion)
        .where(CodigoInvitacion.lavadero_id == lavadero_id)
    )


def _elegir(sesion, usuario, lavadero_id, rol) -> None:
    usuario.lavadero_elegido_id = lavadero_id
    usuario.rol_elegido = rol
    sesion.flush()


@pytest.fixture
def escenario(sesion, reloj):
    """Lavadero A (Activo) con su administradora Ana, que tiene A y el rol administrador elegidos;
    Beto, operario de A; Carlos, cliente de A; Pía, sin rol; Bruno, administrador de B."""
    ahora = reloj.ahora()
    a = crear_lavadero(sesion, ahora, nombre="Lavadero El Sol", direccion="Calle 1 # 1-01")
    b = crear_lavadero(sesion, ahora, nombre="Lavadero La Luna", direccion="Calle 2 # 2-02")

    ana = crear_usuario(sesion, ahora, telegram_id=700000401, nombre="Ana Ríos")
    crear_vinculacion(sesion, ahora, ana.id, a.id, "administrador")
    crear_asociacion(sesion, ahora, ana.id, a.id)
    _elegir(sesion, ana, a.id, "administrador")

    beto = crear_usuario(sesion, ahora, telegram_id=700000402, nombre="Beto Pérez")
    crear_vinculacion(sesion, ahora, beto.id, a.id, "operario")

    carlos = crear_usuario(sesion, ahora, telegram_id=700000403, nombre="Carlos Mejía")
    crear_asociacion(sesion, ahora, carlos.id, a.id)

    pia = crear_usuario(sesion, ahora, telegram_id=700000404, nombre="Pía Salas")

    bruno = crear_usuario(sesion, ahora, telegram_id=700000405, nombre="Bruno Toro")
    crear_vinculacion(sesion, ahora, bruno.id, b.id, "administrador")

    return {"a": a, "b": b, "ana": ana, "beto": beto, "carlos": carlos, "pia": pia, "bruno": bruno}


# ---------------------------------------------------------------- AC-012


def test_ac_012_a_genera_codigo_pendiente_que_vence_a_las_24_horas_y_se_audita(
    cliente, sesion, reloj, escenario
):
    """AC-012 a, RF-007, RF-013, BR-006, BR-010: confirma el 2026-11-20 a las 10:00."""
    ana, a = escenario["ana"], escenario["a"]
    reloj.fijar(datetime(2026, 11, 20, 10, 0, tzinfo=ZONA_BOGOTA))

    respuesta = cliente.post(f"/v1/lavaderos/{a.id}/codigos", headers=_tg(ana.telegram_id))

    assert respuesta.status_code == 201
    datos = respuesta.json()
    assert FORMATO_CODIGO.match(datos["codigo"])  # aleatorio de 8 caracteres (TQ-006)
    assert datos["estado"] == "Pendiente"
    assert datos["lavadero_id"] == a.id
    # Se le muestra con su vencimiento: 2026-11-21 a las 10:00 (hora de Bogotá, DEC-535).
    assert datos["generado_en"] == "2026-11-20T10:00:00-05:00"
    assert datos["vence_en"] == "2026-11-21T10:00:00-05:00"

    codigo = sesion.scalars(select(CodigoInvitacion).where(CodigoInvitacion.id == datos["id"])).one()
    assert (codigo.lavadero_id, codigo.codigo, codigo.estado) == (a.id, datos["codigo"], "Pendiente")
    assert codigo.generado_por == ana.id
    assert codigo.vence_en == datetime(2026, 11, 21, 10, 0, tzinfo=ZONA_BOGOTA)

    # RF-013: fecha, hora y administrador.
    registro = sesion.scalars(
        select(RegistroAuditoria).where(
            RegistroAuditoria.accion == "codigo_generado",
            RegistroAuditoria.entidad_id == codigo.id,
        )
    ).one()
    assert registro.responsable_id == ana.id
    assert registro.lavadero_id == a.id
    assert registro.entidad == "codigo_invitacion"
    assert registro.creado_en == datetime(2026, 11, 20, 10, 0, tzinfo=ZONA_BOGOTA)


def test_ac_012_a_cada_generacion_crea_un_codigo_distinto(cliente, sesion, escenario):
    """AC-012 a, BR-010: un lavadero puede tener varios códigos; cada uno es aleatorio y único."""
    ana, a = escenario["ana"], escenario["a"]

    codigos = {
        cliente.post(f"/v1/lavaderos/{a.id}/codigos", headers=_tg(ana.telegram_id)).json()["codigo"]
        for _ in range(3)
    }

    assert len(codigos) == 3
    assert _codigos_de(sesion, a.id) == 3


def test_ac_012_b_lavadero_en_configuracion_tambien_genera_codigo(cliente, sesion, reloj):
    """AC-012 b, CL-031: el estado En configuración solo limita a los clientes."""
    ahora = reloj.ahora()
    lavadero = crear_lavadero(
        sesion, ahora, nombre="Lavadero Nuevo", direccion="Calle 5 # 5-05", estado="En configuración"
    )
    dueno = crear_usuario(sesion, ahora, telegram_id=700000410, nombre="Dora Gil")
    crear_vinculacion(sesion, ahora, dueno.id, lavadero.id, "administrador")
    _elegir(sesion, dueno, lavadero.id, "administrador")

    respuesta = cliente.post(f"/v1/lavaderos/{lavadero.id}/codigos", headers=_tg(dueno.telegram_id))

    assert respuesta.status_code == 201
    codigo = sesion.scalars(
        select(CodigoInvitacion).where(CodigoInvitacion.lavadero_id == lavadero.id)
    ).one()
    assert codigo.estado == "Pendiente"


# ---------------------------------------------------------------- AC-016 a y AC-017 a, b (generar)


@pytest.mark.parametrize(
    ("quien", "eleccion", "codigo_error"),
    [
        pytest.param("pia", None, "sin_permiso", id="i-persona-sin-rol"),
        pytest.param("carlos", "cliente", "sin_permiso", id="ii-cliente-de-a"),
        pytest.param("beto", "operario", "sin_permiso", id="iii-operario-de-a"),
        pytest.param("ana", "cliente", "requiere_rol_administrador", id="iv-ana-con-rol-cliente"),
    ],
)
def test_ac_016_a_generar_codigo_sin_permiso_no_crea_codigo(
    cliente, sesion, escenario, quien, eleccion, codigo_error
):
    """AC-016 a, BR-002, BR-018, CL-003: se rechaza con el mensaje de BR-002 y no se crea código."""
    usuario, a = escenario[quien], escenario["a"]
    if eleccion:
        _elegir(sesion, usuario, a.id, eleccion)

    respuesta = cliente.post(f"/v1/lavaderos/{a.id}/codigos", headers=_tg(usuario.telegram_id))

    assert respuesta.status_code == 403
    assert respuesta.json()["codigo"] == codigo_error
    assert respuesta.json()["mensaje"].startswith(MENSAJE_BR_002)
    assert _codigos_de(sesion, a.id) == 0


def test_ac_017_a_administrador_de_otro_lavadero_no_genera_codigo_para_a(cliente, sesion, escenario):
    """AC-017 a, BR-003, CL-004: Bruno (administrador de B, sin rol en A) envía la solicitud
    directamente al backend; se rechaza sin cambios y sin datos de A."""
    bruno, a = escenario["bruno"], escenario["a"]
    _elegir(sesion, bruno, escenario["b"].id, "administrador")

    respuesta = cliente.post(f"/v1/lavaderos/{a.id}/codigos", headers=_tg(bruno.telegram_id))

    assert respuesta.status_code == 403
    assert respuesta.json()["codigo"] == "sin_permiso"
    assert "El Sol" not in respuesta.text and "Ana" not in respuesta.text
    assert _codigos_de(sesion, a.id) == 0


def test_ac_017_b_cliente_de_otro_lavadero_no_genera_codigo(cliente, sesion, escenario):
    """AC-017 b: el cliente de A pide generar un código para B; se rechaza sin cambios."""
    carlos, a, b = escenario["carlos"], escenario["a"], escenario["b"]
    _elegir(sesion, carlos, a.id, "cliente")

    respuesta = cliente.post(f"/v1/lavaderos/{b.id}/codigos", headers=_tg(carlos.telegram_id))

    assert respuesta.status_code == 403
    assert respuesta.json()["codigo"] == "sin_permiso"
    assert "La Luna" not in respuesta.text
    assert _codigos_de(sesion, b.id) == 0


# ---------------------------------------------------------------- QA: permisos y separación (RNF-001)


def _auditoria_de_codigos(sesion) -> int:
    return sesion.scalar(
        select(func.count())
        .select_from(RegistroAuditoria)
        .where(RegistroAuditoria.accion == "codigo_generado")
    )


@pytest.mark.parametrize(
    ("quien", "eleccion", "codigo_error"),
    [
        pytest.param("pia", None, "sin_permiso", id="sin-rol"),
        pytest.param("carlos", "cliente", "sin_permiso", id="cliente-de-a"),
        pytest.param("beto", "operario", "sin_permiso", id="operario-de-a"),
        pytest.param("bruno", "administrador-b", "sin_permiso", id="admin-de-b"),
        pytest.param("ana", "cliente", "requiere_rol_administrador", id="ana-con-rol-cliente"),
    ],
)
def test_ac_012_a_rechazo_de_la_generacion_no_deja_codigo_ni_auditoria(
    cliente, sesion, escenario, quien, eleccion, codigo_error
):
    """AC-012 a, RNF-001, BR-006, BR-018 (QA): solo el administrador de A con A y el rol
    administrador elegidos genera; en los demás casos no queda código ni fila de auditoría."""
    usuario, a = escenario[quien], escenario["a"]
    if eleccion == "administrador-b":
        _elegir(sesion, usuario, escenario["b"].id, "administrador")
    elif eleccion:
        _elegir(sesion, usuario, a.id, eleccion)
    auditoria_antes = _auditoria_de_codigos(sesion)

    respuesta = cliente.post(f"/v1/lavaderos/{a.id}/codigos", headers=_tg(usuario.telegram_id))

    assert respuesta.status_code == 403
    assert respuesta.json()["codigo"] == codigo_error
    assert "vence_en" not in respuesta.json() and "id" not in respuesta.json()
    assert _codigos_de(sesion, a.id) == 0
    assert _auditoria_de_codigos(sesion) == auditoria_antes


def test_ac_012_a_administrador_de_a_y_c_con_c_elegido_no_genera_para_a(cliente, sesion, reloj, escenario):
    """AC-012 a, BR-009, DEC-515 (QA): Ana administra A y C (un administrador por lavadero),
    tiene C elegido y pide un código para A. Se rechaza indicando que debe elegir el rol
    administrador (de A) y no se crea nada en A ni en C."""
    ana, a = escenario["ana"], escenario["a"]
    c = crear_lavadero(sesion, reloj.ahora(), nombre="Lavadero Cumbre", direccion="Calle 3 # 3-03")
    crear_vinculacion(sesion, reloj.ahora(), ana.id, c.id, "administrador")
    _elegir(sesion, ana, c.id, "administrador")

    respuesta = cliente.post(f"/v1/lavaderos/{a.id}/codigos", headers=_tg(ana.telegram_id))

    assert respuesta.status_code == 403
    assert respuesta.json()["codigo"] == "requiere_rol_administrador"
    assert _codigos_de(sesion, a.id) == 0
    assert _codigos_de(sesion, c.id) == 0


def test_ac_012_a_el_codigo_se_genera_solo_para_el_lavadero_pedido(cliente, sesion, escenario):
    """AC-012 a, RNF-001 (QA): Ana genera para A; B no recibe ningún código."""
    ana, a, b = escenario["ana"], escenario["a"], escenario["b"]

    respuesta = cliente.post(f"/v1/lavaderos/{a.id}/codigos", headers=_tg(ana.telegram_id))

    assert respuesta.status_code == 201
    assert (_codigos_de(sesion, a.id), _codigos_de(sesion, b.id)) == (1, 0)


def test_ac_012_a_lavadero_inexistente_responde_igual_que_uno_ajeno(cliente, sesion, escenario):
    """AC-012 a, BR-002, BR-003, DEC-515 (QA): 403 "sin_permiso", no 404, sin crear nada."""
    ana = escenario["ana"]

    respuesta = cliente.post("/v1/lavaderos/999999999/codigos", headers=_tg(ana.telegram_id))

    assert respuesta.status_code == 403
    assert respuesta.json()["codigo"] == "sin_permiso"
    assert _auditoria_de_codigos(sesion) == 0


def test_ac_012_a_persona_sin_registrar_no_genera_codigo(cliente, sesion, escenario):
    """AC-012 a, BR-001, RNF-001 (QA): sin registro, 403 "aviso_requerido" y ningún código."""
    a = escenario["a"]

    respuesta = cliente.post(f"/v1/lavaderos/{a.id}/codigos", headers=_tg(700000499))

    assert respuesta.status_code == 403
    assert respuesta.json()["codigo"] == "aviso_requerido"
    assert _codigos_de(sesion, a.id) == 0


def test_ac_012_a_vencimiento_exacto_a_las_24_horas_cruzando_el_dia(cliente, sesion, reloj, escenario):
    """AC-012 a, BR-010, DEC-535 (QA): generado el 2026-11-20 a las 23:59:59 vence el
    2026-11-21 a las 23:59:59, en hora de Bogotá."""
    ana, a = escenario["ana"], escenario["a"]
    reloj.fijar(datetime(2026, 11, 20, 23, 59, 59, tzinfo=ZONA_BOGOTA))

    datos = cliente.post(f"/v1/lavaderos/{a.id}/codigos", headers=_tg(ana.telegram_id)).json()

    assert datos["generado_en"] == "2026-11-20T23:59:59-05:00"
    assert datos["vence_en"] == "2026-11-21T23:59:59-05:00"
