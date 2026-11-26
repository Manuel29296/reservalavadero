"""HU-008 (SPEC-001 v1.4): elegir con qué lavadero y rol se trabaja (RF-011, BR-009, RNF-001, CL-013).

AC P1: AC-021 (a, b, c).
- AC-021 a: PUT /v1/yo/eleccion, contra la API real.
- AC-021 b y c: "generar un código" es HU-004 (RF-007) y aún no existe. Por DEC-510 (ver DEC-512)
  la guardia autorizar() se prueba con una operación de administrador de prueba, montada solo en
  este archivo, que deja una fila de auditoría como efecto observable. Las pruebas extremo a
  extremo con POST /v1/lavaderos/{id}/codigos quedan omitidas hasta HU-004.
- DEC-505: con una sola opción, la API la toma como elegida; nunca sale un menú vacío.
Datos ficticios; ids de Telegram de la serie 7000008xx.
"""

from collections.abc import Iterator

import pytest
from fastapi import APIRouter, Depends
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from app.api.dependencias import (
    RelojActual,
    SesionBD,
    UsuarioRegistrado,
    obtener_reloj,
    verificar_clave_servicio,
)
from app.config import obtener_configuracion
from app.main import crear_app
from app.persistencia.modelos import (
    AsociacionCliente,
    CodigoInvitacion,
    RegistroAuditoria,
    Usuario,
    Vinculacion,
)
from app.persistencia.sesion import obtener_sesion
from app.servicios import auditoria, permisos
from tests.fabricas import crear_asociacion, crear_lavadero, crear_usuario, crear_vinculacion

pytestmark = pytest.mark.p1

MENSAJE_BR_002 = "No tiene permiso para esa operación."
OPERACION_ADMIN = "/v1/prueba/lavaderos/{}/operacion-administrador"


def _tg(telegram_id: int) -> dict[str, str]:
    return {"X-Telegram-Id": str(telegram_id)}


def _contar(sesion, modelo, *condiciones) -> int:
    return sesion.scalar(select(func.count()).select_from(modelo).where(*condiciones))


def _elegir(usuario: Usuario, lavadero_id: int | None, rol: str | None, sesion) -> None:
    usuario.lavadero_elegido_id = lavadero_id
    usuario.rol_elegido = rol
    sesion.flush()


# Operación de administrador de prueba: solo existe en estas pruebas (no en la API real).
_router_prueba = APIRouter(prefix="/v1/prueba", dependencies=[Depends(verificar_clave_servicio)])


@_router_prueba.post("/lavaderos/{lavadero_id}/operacion-administrador", status_code=201)
def _operacion_de_administrador(
    lavadero_id: int, usuario: UsuarioRegistrado, sesion: SesionBD, reloj: RelojActual
) -> dict[str, bool]:
    permisos.autorizar(sesion, usuario, lavadero_id, "administrador")
    auditoria.registrar(
        sesion,
        accion="operacion_de_prueba",
        ahora=reloj.ahora(),
        responsable_id=usuario.id,
        lavadero_id=lavadero_id,
    )
    sesion.commit()
    return {"hecho": True}


@pytest.fixture
def cliente_con_guardia(sesion, reloj) -> Iterator[TestClient]:
    app = crear_app()
    app.include_router(_router_prueba)
    app.dependency_overrides[obtener_sesion] = lambda: sesion
    app.dependency_overrides[obtener_reloj] = lambda: reloj
    with TestClient(
        app, headers={"X-Clave-Servicio": obtener_configuracion().api_clave_servicio}
    ) as cliente_http:
        yield cliente_http


@pytest.fixture
def escenario(sesion, reloj):
    """Lavaderos A, B y C. Ana: administradora y clienta de A, con el rol cliente de A elegido (CL-013).
    Carlos: cliente de A y de C, con A elegido. Beto: operario de A. Bruno: administrador de B.
    Pía: persona sin rol."""
    ahora = reloj.ahora()
    a = crear_lavadero(sesion, ahora, nombre="Lavadero El Sol", direccion="Calle 1 # 1-01")
    b = crear_lavadero(sesion, ahora, nombre="Lavadero La Luna", direccion="Calle 2 # 2-02")
    c = crear_lavadero(sesion, ahora, nombre="Lavadero Estrella", direccion="Calle 3 # 3-03")

    ana = crear_usuario(sesion, ahora, telegram_id=700000801, nombre="Ana Ríos")
    crear_vinculacion(sesion, ahora, ana.id, a.id, "administrador")
    crear_asociacion(sesion, ahora, ana.id, a.id)
    _elegir(ana, a.id, "cliente", sesion)

    carlos = crear_usuario(sesion, ahora, telegram_id=700000802, nombre="Carlos Mejía")
    crear_asociacion(sesion, ahora, carlos.id, a.id)
    crear_asociacion(sesion, ahora, carlos.id, c.id)
    _elegir(carlos, a.id, "cliente", sesion)

    beto = crear_usuario(sesion, ahora, telegram_id=700000803, nombre="Beto Pérez")
    crear_vinculacion(sesion, ahora, beto.id, a.id, "operario")
    _elegir(beto, a.id, "operario", sesion)

    bruno = crear_usuario(sesion, ahora, telegram_id=700000804, nombre="Bruno Toro")
    crear_vinculacion(sesion, ahora, bruno.id, b.id, "administrador")
    _elegir(bruno, b.id, "administrador", sesion)

    pia = crear_usuario(sesion, ahora, telegram_id=700000805, nombre="Pía Salas")

    return {"a": a, "b": b, "c": c, "ana": ana, "carlos": carlos, "beto": beto, "bruno": bruno,
            "pia": pia}


# ---------------------------------------------------------------- AC-021 a


def test_ac_021_a_cliente_de_a_y_c_elige_trabajar_con_c(cliente, sesion, escenario):
    carlos, a, c = escenario["carlos"], escenario["a"], escenario["c"]

    respuesta = cliente.put(
        "/v1/yo/eleccion", headers=_tg(carlos.telegram_id), json={"lavadero_id": c.id, "rol": "cliente"}
    )

    assert respuesta.status_code == 200
    datos = respuesta.json()
    # Indica que trabaja como cliente en C.
    assert datos["eleccion"] == {
        "lavadero_id": c.id,
        "lavadero_nombre": "Lavadero Estrella",
        "rol": "cliente",
    }
    assert datos["requiere_eleccion"] is False
    assert "cambiar_contexto" in datos["opciones"]  # BR-019: tiene más de una opción
    # Las asociaciones con A y con C siguen existiendo (BR-009).
    asociados = set(
        sesion.scalars(
            select(AsociacionCliente.lavadero_id).where(AsociacionCliente.usuario_id == carlos.id)
        )
    )
    assert asociados == {a.id, c.id}
    sesion.refresh(carlos)
    assert (carlos.lavadero_elegido_id, carlos.rol_elegido) == (c.id, "cliente")
    # La elección guardada se mantiene en la siguiente consulta.
    assert cliente.get("/v1/yo", headers=_tg(carlos.telegram_id)).json()["eleccion"]["rol"] == "cliente"


@pytest.mark.parametrize(
    ("quien", "lavadero", "rol"),
    [
        pytest.param("carlos", "a", "administrador", id="rol-que-no-tiene-en-su-lavadero"),
        pytest.param("carlos", "b", "cliente", id="lavadero-donde-no-tiene-rol"),
        pytest.param("beto", "b", "administrador", id="rol-de-otro-usuario"),
        pytest.param("pia", "a", "cliente", id="persona-sin-rol"),
        pytest.param("carlos", None, "cliente", id="lavadero-inexistente"),
    ],
)
def test_ac_021_a_solo_se_elige_entre_lo_propio(cliente, sesion, escenario, quien, lavadero, rol):
    """AC-021 a, BR-018 (elegir lavadero y rol: solo entre sus propias vinculaciones y asociaciones).
    El rechazo es el mismo exista o no el lavadero y no revela datos ajenos (BR-002); no cambia nada."""
    usuario = escenario[quien]
    lavadero_id = escenario[lavadero].id if lavadero else 999999999
    antes = (usuario.lavadero_elegido_id, usuario.rol_elegido)

    respuesta = cliente.put(
        "/v1/yo/eleccion", headers=_tg(usuario.telegram_id), json={"lavadero_id": lavadero_id, "rol": rol}
    )

    assert respuesta.status_code == 403
    assert respuesta.json() == {"codigo": "sin_permiso", "mensaje": MENSAJE_BR_002, "datos": {}}
    assert "La Luna" not in respuesta.text and "El Sol" not in respuesta.text
    sesion.refresh(usuario)
    assert (usuario.lavadero_elegido_id, usuario.rol_elegido) == antes


def test_ac_021_a_rol_desconocido_es_dato_invalido(cliente, escenario):
    carlos, c = escenario["carlos"], escenario["c"]
    respuesta = cliente.put(
        "/v1/yo/eleccion", headers=_tg(carlos.telegram_id), json={"lavadero_id": c.id, "rol": "jefe"}
    )
    assert respuesta.status_code == 422
    assert respuesta.json()["datos"]["campo"] == "rol"


def test_ac_021_a_persona_sin_registrar_recibe_aviso_requerido(cliente, escenario):
    respuesta = cliente.put(
        "/v1/yo/eleccion", headers=_tg(700000899), json={"lavadero_id": escenario["a"].id, "rol": "cliente"}
    )
    assert respuesta.status_code == 403
    assert respuesta.json()["codigo"] == "aviso_requerido"


# ---------------------------------------------------------------- AC-021 b y c (guardia)


def test_ac_021_b_administrador_con_rol_cliente_elegido_es_rechazado(
    cliente_con_guardia, sesion, escenario
):
    """AC-021 b, CL-013, BR-009: Ana es administradora y clienta de A con el rol cliente de A elegido.
    La operación de administrador se rechaza indicando que requiere el rol administrador, sin efectos."""
    ana, a = escenario["ana"], escenario["a"]
    efectos_antes = _contar(sesion, RegistroAuditoria)

    respuesta = cliente_con_guardia.post(OPERACION_ADMIN.format(a.id), headers=_tg(ana.telegram_id))

    assert respuesta.status_code == 403
    assert respuesta.json()["codigo"] == "requiere_rol_administrador"
    assert "requiere elegir el rol administrador" in respuesta.json()["mensaje"].lower()
    assert respuesta.json()["mensaje"].startswith(MENSAJE_BR_002)
    assert _contar(sesion, RegistroAuditoria) == efectos_antes
    sesion.refresh(ana)
    assert (ana.lavadero_elegido_id, ana.rol_elegido) == (a.id, "cliente")


def test_ac_021_c_al_elegir_el_rol_administrador_la_operacion_se_ejecuta(
    cliente_con_guardia, sesion, escenario
):
    """AC-021 c: Ana elige el rol administrador en A (API real) y luego la operación se ejecuta."""
    ana, a = escenario["ana"], escenario["a"]
    efectos_antes = _contar(sesion, RegistroAuditoria)

    eleccion = cliente_con_guardia.put(
        "/v1/yo/eleccion", headers=_tg(ana.telegram_id), json={"lavadero_id": a.id, "rol": "administrador"}
    )
    respuesta = cliente_con_guardia.post(OPERACION_ADMIN.format(a.id), headers=_tg(ana.telegram_id))

    assert eleccion.status_code == 200
    assert eleccion.json()["eleccion"]["rol"] == "administrador"
    assert "generar_codigo" in eleccion.json()["opciones"]  # BR-019 del rol administrador
    assert respuesta.status_code == 201
    assert _contar(sesion, RegistroAuditoria) == efectos_antes + 1
    # Las asociaciones y la vinculación se conservan (BR-009).
    assert _contar(sesion, AsociacionCliente, AsociacionCliente.usuario_id == ana.id) == 1


@pytest.mark.parametrize(
    ("quien", "eleccion", "codigo"),
    [
        pytest.param("pia", None, "sin_permiso", id="persona-sin-rol"),
        pytest.param("carlos", ("a", "cliente"), "sin_permiso", id="cliente-de-A"),
        pytest.param("beto", ("a", "operario"), "sin_permiso", id="operario-de-A"),
        pytest.param("bruno", ("b", "administrador"), "sin_permiso", id="administrador-de-otro-lavadero"),
        pytest.param("ana", ("a", "cliente"), "requiere_rol_administrador", id="admin-de-A-con-rol-cliente"),
    ],
)
def test_ac_021_b_la_guardia_rechaza_sin_efectos_a_quien_no_tiene_el_rol_elegido(
    cliente_con_guardia, sesion, escenario, quien, eleccion, codigo
):
    """AC-021 b, RNF-001, BR-018: la solicitud llega directo al backend, sin pasar por el bot."""
    usuario, a = escenario[quien], escenario["a"]
    if eleccion:
        _elegir(usuario, escenario[eleccion[0]].id, eleccion[1], sesion)
    efectos_antes = _contar(sesion, RegistroAuditoria)

    respuesta = cliente_con_guardia.post(OPERACION_ADMIN.format(a.id), headers=_tg(usuario.telegram_id))

    assert respuesta.status_code == 403
    assert respuesta.json()["codigo"] == codigo
    assert respuesta.json()["mensaje"].startswith(MENSAJE_BR_002)
    assert "El Sol" not in respuesta.text and "Ana" not in respuesta.text  # BR-002: sin datos ajenos
    assert _contar(sesion, RegistroAuditoria) == efectos_antes


def test_ac_021_b_administrador_de_a_con_otro_lavadero_elegido_es_rechazado(
    cliente_con_guardia, sesion, escenario
):
    """AC-021 b, BR-009, BR-018: el administrador de A con el lavadero C elegido no opera sobre A."""
    ana, a, c = escenario["ana"], escenario["a"], escenario["c"]
    crear_asociacion(sesion, ana.creado_en, ana.id, c.id)
    _elegir(ana, c.id, "cliente", sesion)
    efectos_antes = _contar(sesion, RegistroAuditoria)

    respuesta = cliente_con_guardia.post(OPERACION_ADMIN.format(a.id), headers=_tg(ana.telegram_id))

    assert respuesta.status_code == 403
    assert respuesta.json()["codigo"] == "requiere_rol_administrador"
    assert _contar(sesion, RegistroAuditoria) == efectos_antes


def test_ac_021_b_lavadero_inexistente_responde_igual_que_uno_ajeno(
    cliente_con_guardia, sesion, escenario
):
    """AC-021 b, BR-002, BR-003: mismo 403 exista o no el lavadero, para no revelar datos."""
    ana = escenario["ana"]
    _elegir(ana, escenario["a"].id, "administrador", sesion)

    respuesta = cliente_con_guardia.post(OPERACION_ADMIN.format(999999999), headers=_tg(ana.telegram_id))

    assert respuesta.status_code == 403
    assert respuesta.json()["codigo"] == "sin_permiso"


@pytest.mark.skip(
    reason="Se activa en HU-004 (generar código, RF-007): POST /v1/lavaderos/{id}/codigos aún no existe"
)
def test_ac_021_b_generar_codigo_con_rol_cliente_elegido_no_crea_codigo(cliente, sesion, escenario):
    """AC-021 b extremo a extremo: Ana con el rol cliente de A elegido pide generar un código para A."""
    ana, a = escenario["ana"], escenario["a"]
    respuesta = cliente.post(f"/v1/lavaderos/{a.id}/codigos", headers=_tg(ana.telegram_id))

    assert respuesta.status_code == 403
    assert respuesta.json()["codigo"] == "requiere_rol_administrador"
    assert _contar(sesion, CodigoInvitacion, CodigoInvitacion.lavadero_id == a.id) == 0


@pytest.mark.skip(
    reason="Se activa en HU-004 (generar código, RF-007): POST /v1/lavaderos/{id}/codigos aún no existe"
)
def test_ac_021_c_con_rol_administrador_elegido_genera_codigo_pendiente(cliente, sesion, escenario):
    """AC-021 c extremo a extremo: Ana elige el rol administrador en A y genera el código Pendiente."""
    ana, a = escenario["ana"], escenario["a"]
    cliente.put(
        "/v1/yo/eleccion", headers=_tg(ana.telegram_id), json={"lavadero_id": a.id, "rol": "administrador"}
    )
    respuesta = cliente.post(f"/v1/lavaderos/{a.id}/codigos", headers=_tg(ana.telegram_id))

    assert respuesta.status_code == 201
    codigo = sesion.scalars(select(CodigoInvitacion).where(CodigoInvitacion.lavadero_id == a.id)).one()
    assert codigo.estado == "Pendiente"


# ---------------------------------------------------------------- DEC-505 (RF-011)


def test_dec_505_con_una_sola_opcion_esa_queda_elegida_y_se_guarda(cliente, sesion, reloj):
    """RF-011: "si tiene una sola opción, esa queda elegida". Nunca un menú vacío (hallazgo media 2)."""
    ahora = reloj.ahora()
    lavadero = crear_lavadero(sesion, ahora, nombre="Lavadero Arcoíris", direccion="Calle 9 # 9-09")
    dora = crear_usuario(sesion, ahora, telegram_id=700000810, nombre="Dora Gil")
    crear_vinculacion(sesion, ahora, dora.id, lavadero.id, "administrador")

    datos = cliente.get("/v1/yo", headers=_tg(dora.telegram_id)).json()

    assert datos["eleccion"] == {
        "lavadero_id": lavadero.id,
        "lavadero_nombre": "Lavadero Arcoíris",
        "rol": "administrador",
    }
    assert datos["requiere_eleccion"] is False
    assert datos["opciones"] and "cambiar_contexto" not in datos["opciones"]
    sesion.refresh(dora)
    assert (dora.lavadero_elegido_id, dora.rol_elegido) == (lavadero.id, "administrador")


def test_dec_505_la_guardia_acepta_la_unica_opcion_sin_eleccion_previa(
    cliente_con_guardia, sesion, reloj
):
    """RF-011, DEC-505: el administrador cuyo único rol es ese opera sin tener que elegir antes."""
    ahora = reloj.ahora()
    lavadero = crear_lavadero(sesion, ahora, nombre="Lavadero Brisa", direccion="Calle 8 # 8-08")
    dora = crear_usuario(sesion, ahora, telegram_id=700000811, nombre="Dora Gil")
    crear_vinculacion(sesion, ahora, dora.id, lavadero.id, "administrador")

    respuesta = cliente_con_guardia.post(OPERACION_ADMIN.format(lavadero.id), headers=_tg(dora.telegram_id))

    assert respuesta.status_code == 201


def test_dec_505_con_varias_opciones_y_sin_eleccion_pide_elegir_con_la_opcion_de_cambiar(
    cliente, sesion, escenario
):
    """RF-011: con más de una opción y sin elección, se pide elegir; la única opción es cambiar."""
    carlos = escenario["carlos"]
    _elegir(carlos, None, None, sesion)

    datos = cliente.get("/v1/yo", headers=_tg(carlos.telegram_id)).json()

    assert datos["eleccion"] is None
    assert datos["requiere_eleccion"] is True
    assert datos["opciones"] == ["cambiar_contexto"]
    assert [r["lavadero_id"] for r in datos["roles"]] == sorted(
        [escenario["a"].id, escenario["c"].id]
    )


def test_dec_505_eleccion_que_deja_de_ser_propia_no_vale(cliente, sesion, escenario, reloj):
    """RF-011, BR-009: si el operario es desvinculado, su elección guardada ya no vale.
    Con otras dos opciones, se le pide elegir de nuevo."""
    beto, a, c = escenario["beto"], escenario["a"], escenario["c"]
    crear_asociacion(sesion, reloj.ahora(), beto.id, a.id)
    crear_asociacion(sesion, reloj.ahora(), beto.id, c.id)
    # Se desvincula directamente en la base (la desvinculación es HU-006, aún no existe).
    vinculacion = sesion.scalars(select(Vinculacion).where(Vinculacion.usuario_id == beto.id)).one()
    vinculacion.estado = "Desvinculada"
    sesion.flush()

    datos = cliente.get("/v1/yo", headers=_tg(beto.telegram_id)).json()

    assert datos["eleccion"] is None
    assert datos["requiere_eleccion"] is True
    assert {r["rol"] for r in datos["roles"]} == {"cliente"}


# ---------------------------------------------------------------- Pruebas agregadas por QA


def test_ac_021_a_no_se_elige_un_rol_de_operario_desvinculado(cliente, sesion, escenario):
    """QA. AC-021 a, RF-011, BR-018: solo se elige entre vinculaciones Activas. Beto fue desvinculado
    de A (directo en la base: HU-006 aún no existe) y ya no puede elegir el rol operario en A."""
    beto, a = escenario["beto"], escenario["a"]
    crear_asociacion(sesion, beto.creado_en, beto.id, a.id)
    vinculacion = sesion.scalars(select(Vinculacion).where(Vinculacion.usuario_id == beto.id)).one()
    vinculacion.estado = "Desvinculada"
    sesion.flush()

    respuesta = cliente.put(
        "/v1/yo/eleccion", headers=_tg(beto.telegram_id), json={"lavadero_id": a.id, "rol": "operario"}
    )

    assert respuesta.status_code == 403
    assert respuesta.json()["codigo"] == "sin_permiso"
    sesion.refresh(beto)
    assert (beto.lavadero_elegido_id, beto.rol_elegido) == (a.id, "operario")  # el rechazo no cambia nada
    datos = cliente.get("/v1/yo", headers=_tg(beto.telegram_id)).json()
    # Le queda una sola opción (cliente de A): DEC-505 la toma como elegida.
    assert datos["eleccion"]["rol"] == "cliente"


@pytest.mark.parametrize(
    "cuerpo",
    [
        pytest.param({"lavadero_id": "uno", "rol": "cliente"}, id="lavadero-no-entero"),
        pytest.param({"rol": "cliente"}, id="sin-lavadero"),
    ],
)
def test_ac_021_a_lavadero_invalido_es_dato_invalido_sin_cambios(cliente, sesion, escenario, cuerpo):
    """QA. AC-021 a, DEC-516: datos mal formados se rechazan con 422 "dato_invalido" y no cambian nada."""
    carlos = escenario["carlos"]
    antes = (carlos.lavadero_elegido_id, carlos.rol_elegido)

    respuesta = cliente.put("/v1/yo/eleccion", headers=_tg(carlos.telegram_id), json=cuerpo)

    assert respuesta.status_code == 422
    assert respuesta.json()["codigo"] == "dato_invalido"
    assert respuesta.json()["datos"]["campo"] == "lavadero_id"
    sesion.refresh(carlos)
    assert (carlos.lavadero_elegido_id, carlos.rol_elegido) == antes


def test_ac_021_b_administrador_de_a_no_opera_sobre_otro_lavadero(cliente_con_guardia, sesion, escenario):
    """QA. AC-021 b, RNF-001, BR-002, BR-018: Ana, con el rol administrador de A elegido, envía la
    operación de administrador sobre B directo al backend. Se rechaza con "sin_permiso" (no es
    administradora de B), sin efectos y sin datos de B."""
    ana, a, b = escenario["ana"], escenario["a"], escenario["b"]
    _elegir(ana, a.id, "administrador", sesion)
    efectos_antes = _contar(sesion, RegistroAuditoria)

    respuesta = cliente_con_guardia.post(OPERACION_ADMIN.format(b.id), headers=_tg(ana.telegram_id))

    assert respuesta.status_code == 403
    assert respuesta.json() == {"codigo": "sin_permiso", "mensaje": MENSAJE_BR_002, "datos": {}}
    assert "La Luna" not in respuesta.text and "Bruno" not in respuesta.text
    assert _contar(sesion, RegistroAuditoria) == efectos_antes


def test_ac_021_c_cada_administrador_opera_solo_sobre_su_lavadero(cliente_con_guardia, sesion, escenario):
    """QA. AC-021 c, RNF-001: control positivo de la separación por lavadero. Bruno, administrador de B
    con B elegido, opera sobre B y el efecto queda solo en B."""
    bruno, b = escenario["bruno"], escenario["b"]
    efectos_antes = _contar(sesion, RegistroAuditoria, RegistroAuditoria.lavadero_id == b.id)

    respuesta = cliente_con_guardia.post(OPERACION_ADMIN.format(b.id), headers=_tg(bruno.telegram_id))

    assert respuesta.status_code == 201
    assert _contar(sesion, RegistroAuditoria, RegistroAuditoria.lavadero_id == b.id) == efectos_antes + 1


def test_ac_021_c_volver_al_rol_cliente_vuelve_a_bloquear_la_operacion(cliente_con_guardia, sesion, escenario):
    """QA. AC-021 b y c, CL-013: la autorización depende de la elección vigente, no de la anterior.
    Ana elige administrador, opera, vuelve a cliente y la operación se rechaza otra vez."""
    ana, a = escenario["ana"], escenario["a"]
    elegir = lambda rol: cliente_con_guardia.put(  # noqa: E731
        "/v1/yo/eleccion", headers=_tg(ana.telegram_id), json={"lavadero_id": a.id, "rol": rol}
    )
    operar = lambda: cliente_con_guardia.post(  # noqa: E731
        OPERACION_ADMIN.format(a.id), headers=_tg(ana.telegram_id)
    )

    assert elegir("administrador").status_code == 200
    assert operar().status_code == 201
    assert elegir("cliente").status_code == 200
    rechazo = operar()

    assert rechazo.status_code == 403
    assert rechazo.json()["codigo"] == "requiere_rol_administrador"


def test_dec_505_cliente_de_un_solo_lavadero_queda_elegido(cliente, sesion, reloj):
    """QA. DEC-505, RF-011: también con una sola asociación de cliente la única opción queda elegida."""
    ahora = reloj.ahora()
    lavadero = crear_lavadero(sesion, ahora, nombre="Lavadero Nube", direccion="Calle 7 # 7-07")
    eva = crear_usuario(sesion, ahora, telegram_id=700000812, nombre="Eva Ruiz")
    crear_asociacion(sesion, ahora, eva.id, lavadero.id)

    datos = cliente.get("/v1/yo", headers=_tg(eva.telegram_id)).json()

    assert datos["eleccion"] == {"lavadero_id": lavadero.id, "lavadero_nombre": "Lavadero Nube", "rol": "cliente"}
    assert datos["requiere_eleccion"] is False
    assert datos["opciones"]  # nunca un menú vacío


def test_dec_505_persona_sin_rol_no_debe_elegir_y_tiene_opciones(cliente, escenario):
    """QA. DEC-505, BR-019: sin ningún rol no hay nada que elegir y el menú no queda vacío."""
    datos = cliente.get("/v1/yo", headers=_tg(escenario["pia"].telegram_id)).json()

    assert datos["eleccion"] is None
    assert datos["requiere_eleccion"] is False
    assert datos["opciones"] == ["asociarse_lavadero", "registrar_lavadero", "ingresar_codigo"]


def test_dec_514_la_eleccion_automatica_se_conserva_al_obtener_otro_rol(cliente, sesion, reloj):
    """QA. DEC-505, DEC-514: la elección automática se guarda; si luego el usuario obtiene otro rol,
    sigue trabajando con ella y no se le pide elegir."""
    ahora = reloj.ahora()
    lavadero = crear_lavadero(sesion, ahora, nombre="Lavadero Nube", direccion="Calle 7 # 7-07")
    otro = crear_lavadero(sesion, ahora, nombre="Lavadero Rocío", direccion="Calle 6 # 6-06")
    eva = crear_usuario(sesion, ahora, telegram_id=700000813, nombre="Eva Ruiz")
    crear_asociacion(sesion, ahora, eva.id, lavadero.id)
    cliente.get("/v1/yo", headers=_tg(eva.telegram_id))
    crear_vinculacion(sesion, ahora, eva.id, otro.id, "administrador")

    datos = cliente.get("/v1/yo", headers=_tg(eva.telegram_id)).json()

    assert datos["eleccion"] == {"lavadero_id": lavadero.id, "lavadero_nombre": "Lavadero Nube", "rol": "cliente"}
    assert datos["requiere_eleccion"] is False
    assert "cambiar_contexto" in datos["opciones"]
