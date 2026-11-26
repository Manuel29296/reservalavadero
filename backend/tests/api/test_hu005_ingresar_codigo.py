"""HU-005 (SPEC-001 v1.4): el operario ingresa el código de invitación (RF-008, BR-008, BR-009, BR-010).

AC P1: AC-013 (a, b, c, d) con POST /v1/codigos/canje (ARQ-001 12B).
Mínimo para que AC-013 sea correcto (DEC-539): rechazo de código inexistente, ya usado o
vencido (409 "codigo_no_valido") y de quien ya tiene rol de trabajo en el lavadero
(409 "ya_tiene_rol"), sin cambios. Las pruebas de aceptación completas de AC-015, AC-029
y AC-080 (P2) quedan para su pasada.
El reloj es el RelojFijo del conftest (ADR-007); no se depende del reloj real.
Datos ficticios; ids de Telegram de la serie 7000005xx.
"""

from datetime import datetime

import pytest
from sqlalchemy import func, select

from app.persistencia.modelos import (
    AsociacionCliente,
    CodigoInvitacion,
    RegistroAuditoria,
    Vinculacion,
)
from app.reloj import ZONA_BOGOTA
from tests.fabricas import (
    crear_asociacion,
    crear_codigo_pendiente,
    crear_codigo_usado,
    crear_lavadero,
    crear_usuario,
    crear_vinculacion,
)

pytestmark = pytest.mark.p1

DIEZ_AM = datetime(2026, 11, 20, 10, 0, 0, tzinfo=ZONA_BOGOTA)


def _tg(telegram_id: int) -> dict[str, str]:
    return {"X-Telegram-Id": str(telegram_id)}


def _vinculaciones(sesion, usuario_id: int) -> list[tuple[int, str, str]]:
    return list(
        sesion.execute(
            select(Vinculacion.lavadero_id, Vinculacion.rol, Vinculacion.estado)
            .where(Vinculacion.usuario_id == usuario_id)
            .order_by(Vinculacion.id)
        ).tuples()
    )


def _canjear(cliente, usuario, codigo: str):
    return cliente.post("/v1/codigos/canje", headers=_tg(usuario.telegram_id), json={"codigo": codigo})


@pytest.fixture
def escenario(sesion, reloj):
    """Lavadero A con su administradora Ana y un código Pendiente generado el 2026-11-20 a las 10:00.
    El reloj queda a las 10:30 del mismo día (código no vencido)."""
    reloj.fijar(datetime(2026, 11, 20, 10, 30, tzinfo=ZONA_BOGOTA))
    a = crear_lavadero(sesion, DIEZ_AM, nombre="Lavadero El Sol", direccion="Calle 1 # 1-01")
    ana = crear_usuario(sesion, DIEZ_AM, telegram_id=700000501, nombre="Ana Ríos")
    crear_vinculacion(sesion, DIEZ_AM, ana.id, a.id, "administrador")
    codigo = crear_codigo_pendiente(sesion, DIEZ_AM, a.id, ana.id)
    return {"a": a, "ana": ana, "codigo": codigo}


# ---------------------------------------------------------------- AC-013


def test_ac_013_a_usuario_sin_rol_queda_operario_solo_de_a_y_el_codigo_queda_usado(
    cliente, sesion, reloj, escenario
):
    """AC-013 a, RF-008, RF-013, BR-006, BR-010."""
    a, codigo = escenario["a"], escenario["codigo"]
    otro = crear_lavadero(sesion, DIEZ_AM, nombre="Lavadero La Luna", direccion="Calle 2 # 2-02")
    pia = crear_usuario(sesion, DIEZ_AM, telegram_id=700000502, nombre="Pía Salas")
    reloj.fijar(datetime(2026, 11, 20, 11, 0, tzinfo=ZONA_BOGOTA))

    respuesta = _canjear(cliente, pia, codigo.codigo)

    assert respuesta.status_code == 201
    datos = respuesta.json()
    assert datos["lavadero"] == {"id": a.id, "nombre": "Lavadero El Sol"}
    assert datos["vinculacion"]["rol"] == "operario" and datos["vinculacion"]["estado"] == "Activa"
    # Operario solo en el lavadero A.
    assert _vinculaciones(sesion, pia.id) == [(a.id, "operario", "Activa")]
    assert all(r["lavadero_id"] != otro.id for r in datos["yo"]["roles"])
    # DEC-505: era su única opción, así que queda elegida.
    assert datos["yo"]["eleccion"]["rol"] == "operario"
    assert datos["yo"]["eleccion"]["lavadero_id"] == a.id

    sesion.refresh(codigo)
    assert codigo.estado == "Usado"
    assert codigo.usado_por == pia.id
    assert codigo.usado_en == datetime(2026, 11, 20, 11, 0, tzinfo=ZONA_BOGOTA)
    vinculacion = sesion.scalars(select(Vinculacion).where(Vinculacion.usuario_id == pia.id)).one()
    assert vinculacion.codigo_id == codigo.id

    # RF-013: uso del código y vinculación, con fecha, hora y responsable.
    acciones = sesion.execute(
        select(RegistroAuditoria.accion, RegistroAuditoria.responsable_id, RegistroAuditoria.creado_en)
        .where(RegistroAuditoria.lavadero_id == a.id)
        .order_by(RegistroAuditoria.id)
    ).all()
    instante = datetime(2026, 11, 20, 11, 0, tzinfo=ZONA_BOGOTA)
    assert [tuple(f) for f in acciones] == [
        ("codigo_usado", pia.id, instante),
        ("operario_vinculado", pia.id, instante),
    ]


def test_ac_013_a_usuario_con_rol_en_otro_lavadero_conserva_ese_rol_y_su_eleccion(
    cliente, sesion, escenario
):
    """AC-013 a, BR-009, BR-018: con roles en otros lavaderos; no cambia su elección (DEC-524)."""
    a, codigo = escenario["a"], escenario["codigo"]
    b = crear_lavadero(sesion, DIEZ_AM, nombre="Lavadero La Luna", direccion="Calle 2 # 2-02")
    bruno = crear_usuario(sesion, DIEZ_AM, telegram_id=700000503, nombre="Bruno Toro")
    crear_vinculacion(sesion, DIEZ_AM, bruno.id, b.id, "administrador")
    bruno.lavadero_elegido_id, bruno.rol_elegido = b.id, "administrador"
    sesion.flush()

    respuesta = _canjear(cliente, bruno, codigo.codigo)

    assert respuesta.status_code == 201
    assert _vinculaciones(sesion, bruno.id) == [
        (b.id, "administrador", "Activa"),
        (a.id, "operario", "Activa"),
    ]
    assert respuesta.json()["yo"]["eleccion"]["lavadero_id"] == b.id


def test_ac_013_b_un_segundo_antes_del_vencimiento_todavia_sirve(cliente, sesion, reloj):
    """AC-013 b, CL-015: generado el 2026-11-20 a las 10:00:00 (con la API) e ingresado
    el 2026-11-21 a las 09:59:59."""
    a = crear_lavadero(sesion, DIEZ_AM, nombre="Lavadero El Sol", direccion="Calle 1 # 1-01")
    ana = crear_usuario(sesion, DIEZ_AM, telegram_id=700000504, nombre="Ana Ríos")
    crear_vinculacion(sesion, DIEZ_AM, ana.id, a.id, "administrador")
    reloj.fijar(DIEZ_AM)
    generado = cliente.post(f"/v1/lavaderos/{a.id}/codigos", headers=_tg(ana.telegram_id)).json()
    pia = crear_usuario(sesion, DIEZ_AM, telegram_id=700000505, nombre="Pía Salas")
    reloj.fijar(datetime(2026, 11, 21, 9, 59, 59, tzinfo=ZONA_BOGOTA))

    respuesta = _canjear(cliente, pia, generado["codigo"])

    assert respuesta.status_code == 201
    assert _vinculaciones(sesion, pia.id) == [(a.id, "operario", "Activa")]
    estado = sesion.scalar(select(CodigoInvitacion.estado).where(CodigoInvitacion.id == generado["id"]))
    assert estado == "Usado"


def test_ac_013_b_desde_el_instante_del_vencimiento_ya_no_sirve(cliente, sesion, reloj, escenario):
    """CL-015 (otro lado del límite de AC-013 b; AC-029 a completo es P2): a las 10:00:00 del
    día siguiente se rechaza, no se asigna rol y el código no pasa a Usado."""
    codigo = escenario["codigo"]
    pia = crear_usuario(sesion, DIEZ_AM, telegram_id=700000506, nombre="Pía Salas")
    reloj.fijar(datetime(2026, 11, 21, 10, 0, 0, tzinfo=ZONA_BOGOTA))

    respuesta = _canjear(cliente, pia, codigo.codigo)

    assert respuesta.status_code == 409
    assert respuesta.json()["codigo"] == "codigo_no_valido"
    assert _vinculaciones(sesion, pia.id) == []
    sesion.refresh(codigo)
    assert codigo.estado == "Pendiente"  # Vencido es derivado (ARQ-001 sección 11)


def test_ac_013_c_operario_desvinculado_obtiene_vinculacion_nueva_y_la_anterior_sigue_desvinculada(
    cliente, sesion, reloj, escenario
):
    """AC-013 c, CL-029: Beto, operario desvinculado de A, ingresa un código nuevo de A."""
    a, ana, codigo = escenario["a"], escenario["ana"], escenario["codigo"]
    beto = crear_usuario(sesion, DIEZ_AM, telegram_id=700000507, nombre="Beto Pérez")
    viejo = crear_codigo_usado(sesion, DIEZ_AM, a.id, ana.id, beto.id)
    anterior = crear_vinculacion(
        sesion, DIEZ_AM, beto.id, a.id, "operario", codigo_id=viejo.id, estado="Desvinculada"
    )
    reloj.fijar(datetime(2026, 11, 20, 12, 0, tzinfo=ZONA_BOGOTA))

    respuesta = _canjear(cliente, beto, codigo.codigo)

    assert respuesta.status_code == 201
    assert _vinculaciones(sesion, beto.id) == [
        (a.id, "operario", "Desvinculada"),
        (a.id, "operario", "Activa"),
    ]
    sesion.refresh(anterior)
    assert anterior.estado == "Desvinculada"
    assert respuesta.json()["vinculacion"]["id"] != anterior.id


def test_ac_013_d_cliente_de_a_queda_operario_y_conserva_su_asociacion(cliente, sesion, escenario):
    """AC-013 d, BR-009: el cliente de A sin rol de trabajo en A conserva su asociación."""
    a, codigo = escenario["a"], escenario["codigo"]
    carlos = crear_usuario(sesion, DIEZ_AM, telegram_id=700000508, nombre="Carlos Mejía")
    crear_asociacion(sesion, DIEZ_AM, carlos.id, a.id)

    respuesta = _canjear(cliente, carlos, codigo.codigo)

    assert respuesta.status_code == 201
    assert _vinculaciones(sesion, carlos.id) == [(a.id, "operario", "Activa")]
    asociaciones = sesion.scalar(
        select(func.count())
        .select_from(AsociacionCliente)
        .where(AsociacionCliente.usuario_id == carlos.id, AsociacionCliente.lavadero_id == a.id)
    )
    assert asociaciones == 1
    roles = {(r["lavadero_id"], r["rol"]) for r in respuesta.json()["yo"]["roles"]}
    assert roles == {(a.id, "operario"), (a.id, "cliente")}


# ---------------------------------------------------------------- Rechazos mínimos (DEC-539)


def test_codigo_inexistente_se_rechaza_sin_asignar_rol(cliente, sesion, escenario):
    """CL-024, BR-010 (E5)."""
    pia = crear_usuario(sesion, DIEZ_AM, telegram_id=700000509, nombre="Pía Salas")

    respuesta = _canjear(cliente, pia, "ABCD2345")

    assert respuesta.status_code == 409
    assert respuesta.json()["codigo"] == "codigo_no_valido"
    assert _vinculaciones(sesion, pia.id) == []


def test_rnf_004_un_codigo_usado_no_sirve_otra_vez(cliente, sesion, escenario):
    """RNF-004, BR-010: un solo uso. La segunda persona recibe "código no válido"."""
    codigo = escenario["codigo"]
    pia = crear_usuario(sesion, DIEZ_AM, telegram_id=700000510, nombre="Pía Salas")
    tito = crear_usuario(sesion, DIEZ_AM, telegram_id=700000511, nombre="Tito Ruiz")

    assert _canjear(cliente, pia, codigo.codigo).status_code == 201
    segunda = _canjear(cliente, tito, codigo.codigo)

    assert segunda.status_code == 409
    assert segunda.json()["codigo"] == "codigo_no_valido"
    assert _vinculaciones(sesion, tito.id) == []
    sesion.refresh(codigo)
    assert codigo.usado_por == pia.id


@pytest.mark.parametrize("rol", ["administrador", "operario"])
def test_quien_ya_tiene_rol_de_trabajo_en_a_es_rechazado_y_el_codigo_sigue_pendiente(
    cliente, sesion, escenario, rol
):
    """BR-008, BR-009, CL-007, CL-014 (E6): no se crea otra vinculación y el código sigue Pendiente."""
    a, codigo = escenario["a"], escenario["codigo"]
    usuario = escenario["ana"] if rol == "administrador" else crear_usuario(
        sesion, DIEZ_AM, telegram_id=700000512, nombre="Beto Pérez"
    )
    if rol == "operario":
        crear_vinculacion(sesion, DIEZ_AM, usuario.id, a.id, "operario")
    antes = _vinculaciones(sesion, usuario.id)

    respuesta = _canjear(cliente, usuario, codigo.codigo)

    assert respuesta.status_code == 409
    assert respuesta.json()["codigo"] == "ya_tiene_rol"
    assert _vinculaciones(sesion, usuario.id) == antes
    sesion.refresh(codigo)
    assert codigo.estado == "Pendiente"


def test_dec_536_el_codigo_se_acepta_con_minusculas_y_espacios_en_los_extremos(
    cliente, sesion, escenario
):
    """DEC-536: igual que DEC-521, el código se compara sin espacios en los extremos y en mayúsculas."""
    codigo = escenario["codigo"]
    pia = crear_usuario(sesion, DIEZ_AM, telegram_id=700000513, nombre="Pía Salas")

    respuesta = _canjear(cliente, pia, f"  {codigo.codigo.lower()} ")

    assert respuesta.status_code == 201


# ---------------------------------------------------------------- QA: el canje da rol operario SOLO en A (RNF-001)


def _generar(cliente, usuario, lavadero_id: int):
    return cliente.post(f"/v1/lavaderos/{lavadero_id}/codigos", headers=_tg(usuario.telegram_id))


def _auditoria(sesion) -> int:
    return sesion.scalar(select(func.count()).select_from(RegistroAuditoria))


def test_ac_013_a_el_operario_nuevo_no_obtiene_permisos_de_administrador_ni_roles_en_otro_lavadero(
    cliente, sesion, escenario
):
    """AC-013 a, RNF-001, BR-018 (QA): tras el canje, Pía es solo operaria de A. No puede generar
    códigos en A (rol operario) ni en B, y su menú no ofrece generar códigos."""
    a, codigo = escenario["a"], escenario["codigo"]
    b = crear_lavadero(sesion, DIEZ_AM, nombre="Lavadero La Luna", direccion="Calle 2 # 2-02")
    bruno = crear_usuario(sesion, DIEZ_AM, telegram_id=700000520, nombre="Bruno Toro")
    crear_vinculacion(sesion, DIEZ_AM, bruno.id, b.id, "administrador")
    pia = crear_usuario(sesion, DIEZ_AM, telegram_id=700000521, nombre="Pía Salas")

    assert _canjear(cliente, pia, codigo.codigo).status_code == 201
    yo = cliente.get("/v1/yo", headers=_tg(pia.telegram_id)).json()

    assert [(r["lavadero_id"], r["rol"]) for r in yo["roles"]] == [(a.id, "operario")]
    assert "generar_codigo" not in yo["opciones"]
    codigos_antes = sesion.scalar(select(func.count()).select_from(CodigoInvitacion))
    for lavadero_id in (a.id, b.id):
        respuesta = _generar(cliente, pia, lavadero_id)
        assert respuesta.status_code == 403
        assert respuesta.json()["codigo"] == "sin_permiso"
        assert "La Luna" not in respuesta.text
    assert sesion.scalar(select(func.count()).select_from(CodigoInvitacion)) == codigos_antes


def test_ac_013_a_el_canje_no_cambia_los_roles_del_administrador_de_otro_lavadero(
    cliente, sesion, escenario
):
    """AC-013 a, RNF-001 (QA): Bruno, administrador de B, canjea un código de A. Sigue generando
    en B con B elegido, y no puede generar en A (allí solo es operario)."""
    a, codigo = escenario["a"], escenario["codigo"]
    b = crear_lavadero(sesion, DIEZ_AM, nombre="Lavadero La Luna", direccion="Calle 2 # 2-02")
    bruno = crear_usuario(sesion, DIEZ_AM, telegram_id=700000522, nombre="Bruno Toro")
    crear_vinculacion(sesion, DIEZ_AM, bruno.id, b.id, "administrador")
    bruno.lavadero_elegido_id, bruno.rol_elegido = b.id, "administrador"
    sesion.flush()

    assert _canjear(cliente, bruno, codigo.codigo).status_code == 201

    assert _generar(cliente, bruno, b.id).status_code == 201
    en_a = _generar(cliente, bruno, a.id)
    assert en_a.status_code == 403 and en_a.json()["codigo"] == "sin_permiso"
    assert sesion.scalar(
        select(func.count()).select_from(CodigoInvitacion).where(CodigoInvitacion.lavadero_id == a.id)
    ) == 1  # solo el código canjeado


def _anular(sesion, codigo, responsable_id: int) -> None:
    codigo.estado, codigo.anulado_por, codigo.anulado_en = "Anulado", responsable_id, DIEZ_AM
    sesion.flush()


def test_dec_539_codigo_anulado_se_rechaza_sin_asignar_rol(cliente, sesion, escenario):
    """DEC-539, BR-010, CL-024 (E5) (QA): un código Anulado se rechaza y sigue Anulado."""
    codigo = escenario["codigo"]
    _anular(sesion, codigo, escenario["ana"].id)
    pia = crear_usuario(sesion, DIEZ_AM, telegram_id=700000523, nombre="Pía Salas")

    respuesta = _canjear(cliente, pia, codigo.codigo)

    assert respuesta.status_code == 409
    assert respuesta.json()["codigo"] == "codigo_no_valido"
    assert _vinculaciones(sesion, pia.id) == []
    sesion.refresh(codigo)
    assert codigo.estado == "Anulado"


@pytest.mark.parametrize("caso", ["inexistente", "vencido", "usado", "anulado", "ya_tiene_rol"])
def test_dec_539_rechazos_del_canje_no_escriben_nada(cliente, sesion, reloj, escenario, caso):
    """DEC-539, BR-006, BR-010 (QA): ningún rechazo crea vinculación, cambia el código ni
    deja filas de auditoría; tampoco revela el nombre del lavadero."""
    a, ana, codigo = escenario["a"], escenario["ana"], escenario["codigo"]
    usuario = crear_usuario(sesion, DIEZ_AM, telegram_id=700000524, nombre="Pía Salas")
    texto = codigo.codigo
    if caso == "inexistente":
        texto = "ABCD2345" if codigo.codigo != "ABCD2345" else "ABCD2346"
    elif caso == "vencido":
        reloj.fijar(datetime(2026, 11, 21, 10, 1, tzinfo=ZONA_BOGOTA))
    elif caso == "usado":
        otra = crear_usuario(sesion, DIEZ_AM, telegram_id=700000525, nombre="Tito Ruiz")
        assert _canjear(cliente, otra, codigo.codigo).status_code == 201
    elif caso == "anulado":
        _anular(sesion, codigo, ana.id)
    else:
        crear_vinculacion(sesion, DIEZ_AM, usuario.id, a.id, "operario")
    sesion.refresh(codigo)
    estado_antes = (codigo.estado, codigo.usado_por)
    vinculaciones_antes = _vinculaciones(sesion, usuario.id)
    auditoria_antes = _auditoria(sesion)

    respuesta = _canjear(cliente, usuario, texto)

    assert respuesta.status_code == 409
    assert respuesta.json()["codigo"] == ("ya_tiene_rol" if caso == "ya_tiene_rol" else "codigo_no_valido")
    assert "El Sol" not in respuesta.text
    assert _vinculaciones(sesion, usuario.id) == vinculaciones_antes
    assert _auditoria(sesion) == auditoria_antes
    sesion.refresh(codigo)
    assert (codigo.estado, codigo.usado_por) == estado_antes
