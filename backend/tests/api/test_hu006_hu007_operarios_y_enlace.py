"""HU-006 y HU-007 (SPEC-001 v1.4): ver y desvincular operarios, enlace del lavadero y permisos.

AC P1: AC-016 (c, d, f), AC-017 (a y b en ver operarios, desvincular y enlace), AC-032 y AC-084.
- AC-016 a y la parte "generar código" de AC-017 están en test_hu004_generar_codigo.py.
- AC-016 b y e y las partes "anular Z" y "consultar códigos" de AC-017 quedan omitidas: sus
  endpoints (RF-018, RF-019) aún no existen; se activan con AC-033 y AC-048 (DEC-550).
- DEC-503: las pruebas P2 de HU-006 (AC-008, AC-018, AC-019, AC-020) van en su pasada; aquí solo
  hay pruebas mínimas de la lógica nueva (lista, desvinculación y rechazo del administrador).
- La cobertura de TODAS las operaciones de administrador está en
  test_guardia_operaciones_administrador.py.
Datos ficticios; ids de Telegram de la serie 7000005xx.
"""

from datetime import datetime

import pytest
from sqlalchemy import select

from app.config import obtener_configuracion
from app.persistencia.modelos import CodigoInvitacion, RegistroAuditoria, Vinculacion
from app.reloj import ZONA_BOGOTA
from tests.fabricas import (
    crear_asociacion,
    crear_codigo_pendiente,
    crear_lavadero,
    crear_usuario,
    crear_vinculacion,
)

pytestmark = pytest.mark.p1

MENSAJE_BR_002 = "No tiene permiso para esa operación."
MOTIVO_RF_018_019 = "Se activa con RF-018 y RF-019 (AC-033, AC-048, P2): el endpoint aún no existe (DEC-550)"


def _tg(telegram_id: int) -> dict[str, str]:
    return {"X-Telegram-Id": str(telegram_id)}


def _elegir(sesion, usuario, lavadero_id, rol) -> None:
    usuario.lavadero_elegido_id = lavadero_id
    usuario.rol_elegido = rol
    sesion.flush()


def _estado(sesion, vinculacion) -> str:
    sesion.expire_all()
    return sesion.get(Vinculacion, vinculacion.id).estado


@pytest.fixture
def escenario(sesion, reloj):
    """Lavadero A con administradora Ana (también cliente de A) y operario Beto; Carlos cliente de A;
    Pía sin rol. Lavadero B con administrador Bruno, operaria Carla y código Pendiente Z."""
    ahora = reloj.ahora()
    a = crear_lavadero(sesion, ahora, nombre="Lavadero El Sol", direccion="Calle 1 # 1-01")
    b = crear_lavadero(sesion, ahora, nombre="Lavadero La Luna", direccion="Calle 2 # 2-02")

    ana = crear_usuario(sesion, ahora, telegram_id=700000501, nombre="Ana Ríos")
    crear_vinculacion(sesion, ahora, ana.id, a.id, "administrador")
    crear_asociacion(sesion, ahora, ana.id, a.id)
    _elegir(sesion, ana, a.id, "administrador")

    beto = crear_usuario(sesion, ahora, telegram_id=700000502, nombre="Beto Pérez")
    v_beto = crear_vinculacion(sesion, ahora, beto.id, a.id, "operario")
    _elegir(sesion, beto, a.id, "operario")

    carlos = crear_usuario(sesion, ahora, telegram_id=700000503, nombre="Carlos Mejía")
    crear_asociacion(sesion, ahora, carlos.id, a.id)
    _elegir(sesion, carlos, a.id, "cliente")

    pia = crear_usuario(sesion, ahora, telegram_id=700000504, nombre="Pía Salas")

    bruno = crear_usuario(sesion, ahora, telegram_id=700000505, nombre="Bruno Toro")
    crear_vinculacion(sesion, ahora, bruno.id, b.id, "administrador")

    carla = crear_usuario(sesion, ahora, telegram_id=700000506, nombre="Carla Mora")
    v_carla = crear_vinculacion(sesion, ahora, carla.id, b.id, "operario")

    z = crear_codigo_pendiente(sesion, ahora, b.id, bruno.id)
    return {
        "a": a,
        "b": b,
        "ana": ana,
        "beto": beto,
        "v_beto": v_beto,
        "carlos": carlos,
        "pia": pia,
        "bruno": bruno,
        "carla": carla,
        "v_carla": v_carla,
        "z": z,
    }


# Usuarios sin permiso de AC-016: i) persona sin rol; ii) cliente de A; iii) operario de A;
# iv) Ana con el rol cliente de A elegido.
SIN_PERMISO_AC_016 = [
    pytest.param("pia", None, "sin_permiso", id="i-persona-sin-rol"),
    pytest.param("carlos", "cliente", "sin_permiso", id="ii-cliente-de-a"),
    pytest.param("beto", "operario", "sin_permiso", id="iii-operario-de-a"),
    pytest.param("ana", "cliente", "requiere_rol_administrador", id="iv-ana-con-rol-cliente"),
]


def _preparar(sesion, escenario, quien, eleccion):
    usuario = escenario[quien]
    if eleccion:
        _elegir(sesion, usuario, escenario["a"].id, eleccion)
    return usuario


def _rechazo(respuesta, codigo_error="sin_permiso"):
    assert respuesta.status_code == 403
    cuerpo = respuesta.json()
    assert cuerpo["codigo"] == codigo_error
    assert cuerpo["mensaje"].startswith(MENSAJE_BR_002)  # BR-002
    assert cuerpo["datos"] == {}  # no entrega ningún dato


# ---------------------------------------------------------------- AC-016


@pytest.mark.parametrize(("quien", "eleccion", "codigo_error"), SIN_PERMISO_AC_016)
def test_ac_016_c_desvincular_a_beto_sin_permiso_beto_sigue_activo(
    cliente, sesion, escenario, quien, eleccion, codigo_error
):
    """AC-016 c, RF-010, BR-018, CL-003."""
    usuario = _preparar(sesion, escenario, quien, eleccion)
    a, v_beto = escenario["a"], escenario["v_beto"]

    respuesta = cliente.post(
        f"/v1/lavaderos/{a.id}/operarios/{v_beto.id}/desvinculacion", headers=_tg(usuario.telegram_id)
    )

    _rechazo(respuesta, codigo_error)
    assert "Beto" not in respuesta.text
    assert _estado(sesion, v_beto) == "Activa"


@pytest.mark.parametrize(("quien", "eleccion", "codigo_error"), SIN_PERMISO_AC_016)
def test_ac_016_d_ver_operarios_sin_permiso_no_muestra_ninguno(
    cliente, sesion, escenario, quien, eleccion, codigo_error
):
    """AC-016 d, RF-010, BR-018, CL-003."""
    usuario = _preparar(sesion, escenario, quien, eleccion)

    respuesta = cliente.get(
        f"/v1/lavaderos/{escenario['a'].id}/operarios", headers=_tg(usuario.telegram_id)
    )

    _rechazo(respuesta, codigo_error)
    assert "operarios" not in respuesta.json()
    assert "Beto" not in respuesta.text


@pytest.mark.parametrize(("quien", "eleccion", "codigo_error"), SIN_PERMISO_AC_016)
def test_ac_016_f_enlace_sin_permiso_no_entrega_enlace_ni_codigo(
    cliente, sesion, escenario, quien, eleccion, codigo_error
):
    """AC-016 f, RF-010, RF-017, BR-018, CL-003."""
    usuario = _preparar(sesion, escenario, quien, eleccion)
    a = escenario["a"]

    respuesta = cliente.get(f"/v1/lavaderos/{a.id}/enlace", headers=_tg(usuario.telegram_id))

    _rechazo(respuesta, codigo_error)
    assert a.codigo_publico not in respuesta.text
    assert "t.me" not in respuesta.text


@pytest.mark.skip(reason=MOTIVO_RF_018_019)
def test_ac_016_b_anular_codigo_sin_permiso_x_sigue_pendiente():
    """AC-016 b: POST /v1/lavaderos/{id}/codigos/{codigo_id}/anulacion (RF-018)."""


@pytest.mark.skip(reason=MOTIVO_RF_018_019)
def test_ac_016_e_consultar_codigos_sin_permiso_no_muestra_ninguno():
    """AC-016 e: GET /v1/lavaderos/{id}/codigos (RF-019)."""


# ---------------------------------------------------------------- AC-017


def _datos_de_b(escenario) -> list[str]:
    return [escenario["b"].nombre, escenario["b"].codigo_publico, "Carla", "Bruno", escenario["z"].codigo]


def _b_sin_cambios(sesion, escenario) -> None:
    assert _estado(sesion, escenario["v_carla"]) == "Activa"
    z = sesion.get(CodigoInvitacion, escenario["z"].id)
    assert z.estado == "Pendiente"
    auditoria_b = sesion.scalars(
        select(RegistroAuditoria).where(RegistroAuditoria.lavadero_id == escenario["b"].id)
    ).all()
    assert auditoria_b == []


@pytest.mark.parametrize(
    ("operacion",),
    [
        pytest.param("desvincular_carla", id="desvincular-a-carla"),
        pytest.param("ver_operarios", id="ver-operarios-de-b"),
        pytest.param("ver_enlace", id="ver-enlace-de-b"),
    ],
)
def test_ac_017_a_administrador_de_a_no_opera_sobre_b(cliente, sesion, escenario, operacion):
    """AC-017 a, BR-003, CL-004: Ana (administradora de A, sin rol en B) envía la operación
    directamente al backend; se rechaza, B no cambia y el mensaje no tiene datos de B."""
    ana, b, v_carla = escenario["ana"], escenario["b"], escenario["v_carla"]
    rutas = {
        "desvincular_carla": ("POST", f"/v1/lavaderos/{b.id}/operarios/{v_carla.id}/desvinculacion"),
        "ver_operarios": ("GET", f"/v1/lavaderos/{b.id}/operarios"),
        "ver_enlace": ("GET", f"/v1/lavaderos/{b.id}/enlace"),
    }
    metodo, ruta = rutas[operacion]

    respuesta = cliente.request(metodo, ruta, headers=_tg(ana.telegram_id))

    _rechazo(respuesta)
    assert not any(dato in respuesta.text for dato in _datos_de_b(escenario))
    _b_sin_cambios(sesion, escenario)


def test_ac_017_a_desvincular_a_carla_usando_el_lavadero_a_en_la_ruta_tampoco_sirve(
    cliente, sesion, escenario
):
    """AC-017 a, BR-003 (QA): Ana pasa la guardia con A, pero la vinculación de Carla es de B:
    se rechaza sin decir de qué lavadero es (DEC-547) y Carla sigue Activa."""
    ana, a, v_carla = escenario["ana"], escenario["a"], escenario["v_carla"]

    respuesta = cliente.post(
        f"/v1/lavaderos/{a.id}/operarios/{v_carla.id}/desvinculacion", headers=_tg(ana.telegram_id)
    )

    assert respuesta.status_code == 404
    assert respuesta.json()["codigo"] == "vinculacion_no_encontrada"
    assert not any(dato in respuesta.text for dato in _datos_de_b(escenario))
    _b_sin_cambios(sesion, escenario)


@pytest.mark.skip(reason=MOTIVO_RF_018_019)
def test_ac_017_a_administrador_de_a_no_anula_z_ni_consulta_codigos_de_b():
    """AC-017 a: anular Z y consultar códigos de B (RF-018, RF-019)."""


def test_ac_017_b_operario_de_a_no_ve_los_operarios_de_b(cliente, sesion, escenario):
    """AC-017 b: el operario de A pide ver los operarios de B."""
    beto, b = escenario["beto"], escenario["b"]

    respuesta = cliente.get(f"/v1/lavaderos/{b.id}/operarios", headers=_tg(beto.telegram_id))

    _rechazo(respuesta)
    assert "Carla" not in respuesta.text and b.nombre not in respuesta.text
    _b_sin_cambios(sesion, escenario)


def test_ac_017_b_operario_de_a_no_desvincula_a_carla(cliente, sesion, escenario):
    """AC-017 b: el operario de A pide desvincular a Carla."""
    beto, b, v_carla = escenario["beto"], escenario["b"], escenario["v_carla"]

    respuesta = cliente.post(
        f"/v1/lavaderos/{b.id}/operarios/{v_carla.id}/desvinculacion", headers=_tg(beto.telegram_id)
    )

    _rechazo(respuesta)
    assert "Carla" not in respuesta.text
    _b_sin_cambios(sesion, escenario)


# ---------------------------------------------------------------- AC-084


def test_ac_084_operario_de_a_pide_ver_operarios_de_a_sin_nombres_ni_datos_ajenos(
    cliente, sesion, reloj, escenario
):
    """AC-084, BR-002: lavadero A con los operarios Ana y Beto (aquí Ana Operaria, para no
    confundirla con la administradora) y otros lavaderos con datos propios."""
    a = escenario["a"]
    ana_operaria = crear_usuario(sesion, reloj.ahora(), telegram_id=700000507, nombre="Ana Operaria")
    crear_vinculacion(sesion, reloj.ahora(), ana_operaria.id, a.id, "operario")
    beto = escenario["beto"]  # operario de A con el rol operario de A elegido

    respuesta = cliente.get(f"/v1/lavaderos/{a.id}/operarios", headers=_tg(beto.telegram_id))

    _rechazo(respuesta)
    assert respuesta.json()["mensaje"] == MENSAJE_BR_002
    for dato in ("Ana", "Beto", "Carla", "Bruno", escenario["b"].nombre, escenario["b"].codigo_publico):
        assert dato not in respuesta.text


# ---------------------------------------------------------------- AC-032


def test_ac_032_administrador_de_a_obtiene_el_enlace_y_el_codigo_de_a(
    cliente, escenario, monkeypatch
):
    """AC-032, RF-017, TQ-006: enlace https://t.me/<usuario_del_bot>?start=LAV-XXXXXX."""
    monkeypatch.setenv("TELEGRAM_BOT_USUARIO", "@ReservaLavaderoPruebaBot")
    obtener_configuracion.cache_clear()
    ana, a = escenario["ana"], escenario["a"]
    try:
        respuesta = cliente.get(f"/v1/lavaderos/{a.id}/enlace", headers=_tg(ana.telegram_id))
    finally:
        obtener_configuracion.cache_clear()

    assert respuesta.status_code == 200
    assert respuesta.json() == {
        "lavadero_id": a.id,
        "lavadero_nombre": "Lavadero El Sol",
        "codigo_publico": a.codigo_publico,
        "enlace": f"https://t.me/ReservaLavaderoPruebaBot?start={a.codigo_publico}",
    }


def test_ac_032_sin_usuario_del_bot_configurado_entrega_el_codigo_y_enlace_nulo(
    cliente, escenario, monkeypatch
):
    """AC-032, DEC-549: sin TELEGRAM_BOT_USUARIO la API entrega el código y el bot arma el enlace."""
    monkeypatch.delenv("TELEGRAM_BOT_USUARIO", raising=False)
    obtener_configuracion.cache_clear()
    ana, a = escenario["ana"], escenario["a"]
    try:
        datos = cliente.get(f"/v1/lavaderos/{a.id}/enlace", headers=_tg(ana.telegram_id)).json()
    finally:
        obtener_configuracion.cache_clear()

    assert datos["codigo_publico"] == a.codigo_publico
    assert datos["enlace"] is None


def test_ac_032_lavadero_en_configuracion_tambien_entrega_su_enlace(cliente, sesion, reloj):
    """AC-032, CL-031 (paso 14): el estado En configuración no impide que el administrador opere."""
    ahora = reloj.ahora()
    nuevo = crear_lavadero(
        sesion, ahora, nombre="Lavadero Nuevo", direccion="Calle 5 # 5-05", estado="En configuración"
    )
    dora = crear_usuario(sesion, ahora, telegram_id=700000510, nombre="Dora Gil")
    crear_vinculacion(sesion, ahora, dora.id, nuevo.id, "administrador")

    respuesta = cliente.get(f"/v1/lavaderos/{nuevo.id}/enlace", headers=_tg(dora.telegram_id))

    assert respuesta.status_code == 200
    assert respuesta.json()["codigo_publico"] == nuevo.codigo_publico


# ---------------------------------------------------------------- pruebas mínimas de la lógica nueva (HU-006)


def test_rf_012_lista_de_operarios_solo_de_a_con_su_estado(cliente, sesion, reloj, escenario):
    """RF-012, BR-003 (mínima; AC-018 es P2): Ana ve a Beto y a un desvinculado, no a Carla."""
    a = escenario["a"]
    dario = crear_usuario(sesion, reloj.ahora(), telegram_id=700000508, nombre="Darío Ruiz")
    crear_vinculacion(sesion, reloj.ahora(), dario.id, a.id, "operario", estado="Desvinculada")

    respuesta = cliente.get(f"/v1/lavaderos/{a.id}/operarios", headers=_tg(escenario["ana"].telegram_id))

    assert respuesta.status_code == 200
    operarios = [(o["nombre"], o["estado"]) for o in respuesta.json()["operarios"]]
    assert operarios == [("Beto Pérez", "Activa"), ("Darío Ruiz", "Desvinculada")]


def test_rf_009_desvincular_a_beto_queda_desvinculado_con_fecha_y_responsable(
    cliente, sesion, reloj, escenario
):
    """RF-009, RF-013, BR-006 (mínima; AC-019 es P2)."""
    ana, a, v_beto = escenario["ana"], escenario["a"], escenario["v_beto"]
    reloj.fijar(datetime(2026, 11, 20, 11, 0, tzinfo=ZONA_BOGOTA))

    respuesta = cliente.post(
        f"/v1/lavaderos/{a.id}/operarios/{v_beto.id}/desvinculacion", headers=_tg(ana.telegram_id)
    )

    assert respuesta.status_code == 200
    assert respuesta.json() == {"vinculacion_id": v_beto.id, "nombre": "Beto Pérez", "estado": "Desvinculada"}
    sesion.expire_all()
    vinculacion = sesion.get(Vinculacion, v_beto.id)
    assert vinculacion.estado == "Desvinculada"
    assert vinculacion.desvinculado_en == datetime(2026, 11, 20, 11, 0, tzinfo=ZONA_BOGOTA)
    assert vinculacion.desvinculado_por == ana.id
    registro = sesion.scalars(
        select(RegistroAuditoria).where(RegistroAuditoria.accion == "operario_desvinculado")
    ).one()
    assert (registro.responsable_id, registro.entidad_id) == (ana.id, v_beto.id)
    # RF-009: desde ese momento pierde el acceso de operario en A.
    yo = cliente.get("/v1/yo", headers=_tg(escenario["beto"].telegram_id)).json()
    assert yo["roles"] == []


def test_br_008_el_administrador_no_se_puede_desvincular(cliente, sesion, escenario):
    """BR-008 (mínima; AC-020 es P2): Ana intenta desvincularse a sí misma."""
    ana, a = escenario["ana"], escenario["a"]
    v_ana = sesion.scalars(
        select(Vinculacion).where(Vinculacion.usuario_id == ana.id, Vinculacion.lavadero_id == a.id)
    ).one()

    respuesta = cliente.post(
        f"/v1/lavaderos/{a.id}/operarios/{v_ana.id}/desvinculacion", headers=_tg(ana.telegram_id)
    )

    assert respuesta.status_code == 409
    assert respuesta.json()["codigo"] == "no_se_puede_desvincular_administrador"
    assert _estado(sesion, v_ana) == "Activa"


def test_desvincular_dos_veces_la_segunda_se_rechaza(cliente, sesion, escenario):
    """DEC-547: la vinculación Desvinculada es estado final; la segunda solicitud no cambia nada."""
    ana, a, v_beto = escenario["ana"], escenario["a"], escenario["v_beto"]
    ruta = f"/v1/lavaderos/{a.id}/operarios/{v_beto.id}/desvinculacion"
    cliente.post(ruta, headers=_tg(ana.telegram_id))

    respuesta = cliente.post(ruta, headers=_tg(ana.telegram_id))

    assert respuesta.status_code == 409
    assert respuesta.json()["codigo"] == "vinculacion_no_activa"
    registros = sesion.scalars(
        select(RegistroAuditoria).where(RegistroAuditoria.accion == "operario_desvinculado")
    ).all()
    assert len(registros) == 1
