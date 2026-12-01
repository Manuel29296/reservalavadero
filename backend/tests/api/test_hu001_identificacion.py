"""HU-001 (SPEC-001 v1.4): identificación con /start y aviso de tratamiento de datos.

AC P1 verificados en la API: AC-001, AC-002 y AC-031. AC-003 está en tests/concurrencia.
Los mensajes que ve la persona (bienvenida, rechazo, menú) se prueban en bot/tests/test_inicio.py.
Datos ficticios; ids de Telegram de la serie 7000000xx.
"""

from datetime import datetime

import pytest
from sqlalchemy import func, select

from app.persistencia.modelos import (
    AsociacionCliente,
    Lavadero,
    RegistroAuditoria,
    Usuario,
    Vinculacion,
)
from app.reloj import ZONA_BOGOTA
from tests.fabricas import (
    crear_codigo_pendiente,
    crear_codigo_usado,
    crear_lavadero,
    crear_usuario,
    crear_vinculacion,
)

pytestmark = pytest.mark.p1

TEXTO_DEC_020 = (
    "Para usar ReservaLavadero guardamos tu identificador, nombre y usuario de Telegram, "
    "y tu teléfono si decides darlo, solo para gestionar tus reservas y la operación de "
    "los lavaderos que uses. No compartimos tus datos con terceros. Al continuar aceptas "
    "este tratamiento conforme a la Ley 1581 de 2012."
)
# SPEC-002 (HU-107, RF-109): el operario también consulta servicios y horario.
OPCIONES_OPERARIO = ["agenda", "ver_servicios_horario", "asociarse_lavadero", "registrar_lavadero", "ingresar_codigo"]
OPCIONES_SOLO_ADMINISTRADOR = {
    "generar_codigo",
    "consultar_codigos",
    "anular_codigo",
    "ver_operarios",
    "desvincular_operario",
    "ver_enlace",
}


def _tg(telegram_id: int) -> dict[str, str]:
    return {"X-Telegram-Id": str(telegram_id)}


def _aceptar(cliente, telegram_id: int, nombre: str = "Laura Gómez", alias: str | None = "laura_g"):
    return cliente.post(
        "/v1/usuarios",
        headers=_tg(telegram_id),
        json={"acepta": True, "version": 1, "nombre": nombre, "alias": alias},
    )


def _contar(sesion, modelo, *condiciones) -> int:
    return sesion.scalar(select(func.count()).select_from(modelo).where(*condiciones))


def _usuarios_de(sesion, telegram_id: int) -> int:
    return _contar(sesion, Usuario, Usuario.telegram_id == telegram_id)


# ---------------------------------------------------------------- AC-001


def test_ac_001_a_aceptar_el_aviso_crea_un_usuario_y_registra_la_fecha(cliente, sesion, reloj):
    telegram_id = 700000001
    assert cliente.get("/v1/yo", headers=_tg(telegram_id)).json()["codigo"] == "aviso_requerido"

    respuesta = _aceptar(cliente, telegram_id)

    assert respuesta.status_code == 201
    assert _usuarios_de(sesion, telegram_id) == 1
    usuario = sesion.scalars(select(Usuario).where(Usuario.telegram_id == telegram_id)).one()
    # RF-013, BR-006: registro de usuario y aceptación del aviso con fecha, hora y responsable.
    acciones = sesion.execute(
        select(RegistroAuditoria.accion, RegistroAuditoria.creado_en).where(
            RegistroAuditoria.responsable_id == usuario.id
        )
    ).all()
    assert sorted(a for a, _ in acciones) == ["aviso_aceptado", "usuario_registrado"]
    assert all(creado_en == reloj.ahora() for _, creado_en in acciones)
    # El usuario ya queda reconocido (el bot muestra la bienvenida con esta respuesta).
    assert cliente.get("/v1/yo", headers=_tg(telegram_id)).status_code == 200


def test_ac_001_b_se_guardan_solo_los_datos_de_telegram_fecha_y_version(cliente, sesion, reloj):
    telegram_id = 700000002
    reloj.fijar(datetime(2026, 11, 20, 9, 0, tzinfo=ZONA_BOGOTA))

    _aceptar(cliente, telegram_id, nombre="Laura Gómez", alias="laura_g")

    usuario = sesion.scalars(select(Usuario).where(Usuario.telegram_id == telegram_id)).one()
    assert usuario.telegram_id == telegram_id
    assert usuario.nombre == "Laura Gómez"
    assert usuario.alias == "laura_g"
    assert usuario.aviso_aceptado_en == datetime(2026, 11, 20, 9, 0, tzinfo=ZONA_BOGOTA)
    assert usuario.aviso_version == 1
    # Nada más: sin teléfono (no lo dio) y sin elección de lavadero o rol.
    assert usuario.telefono is None
    assert usuario.lavadero_elegido_id is None and usuario.rol_elegido is None
    aceptacion = sesion.scalars(
        select(RegistroAuditoria).where(
            RegistroAuditoria.responsable_id == usuario.id,
            RegistroAuditoria.accion == "aviso_aceptado",
        )
    ).one()
    assert aceptacion.datos == {"version": 1}


def test_ac_001_b_un_telefono_enviado_al_aceptar_no_se_guarda(cliente, sesion):
    """AC-001 b (QA): al aceptar se guardan solo identificador, nombre, alias, fecha y versión.
    Si llega un dato adicional (teléfono), no se guarda; el teléfono opcional es de otra HU."""
    telegram_id = 700000005

    respuesta = cliente.post(
        "/v1/usuarios",
        headers=_tg(telegram_id),
        json={
            "acepta": True,
            "version": 1,
            "nombre": "Laura Gómez",
            "alias": "laura_g",
            "telefono": "3001234567",
        },
    )

    assert respuesta.status_code == 201
    usuario = sesion.scalars(select(Usuario).where(Usuario.telegram_id == telegram_id)).one()
    assert usuario.telefono is None
    # Solo dos registros de trazabilidad (alta y aceptación) y sin datos personales en ellos.
    registros = sesion.scalars(
        select(RegistroAuditoria).where(RegistroAuditoria.responsable_id == usuario.id)
    ).all()
    assert len(registros) == 2
    assert all("3001234567" not in str(r.datos) for r in registros)


def test_ac_001_c_el_aviso_es_el_texto_literal_de_dec_020_version_1(cliente):
    respuesta = cliente.get("/v1/aviso", headers=_tg(700000003))

    assert respuesta.status_code == 200
    assert respuesta.json() == {"version": 1, "texto": TEXTO_DEC_020}


def test_ac_001_d_antes_de_aceptar_no_existe_ningun_dato_de_la_persona(cliente, sesion):
    telegram_id = 700000004
    usuarios_antes = _contar(sesion, Usuario)
    auditoria_antes = _contar(sesion, RegistroAuditoria)

    # El bot consulta quién es (no registrado) y pide el aviso para mostrarlo.
    assert cliente.get("/v1/yo", headers=_tg(telegram_id)).status_code == 403
    assert cliente.get("/v1/aviso", headers=_tg(telegram_id)).status_code == 200

    assert _usuarios_de(sesion, telegram_id) == 0
    assert _contar(sesion, Usuario) == usuarios_antes
    assert _contar(sesion, RegistroAuditoria) == auditoria_antes


# ---------------------------------------------------------------- AC-002


@pytest.fixture
def operario_de_a(sesion, reloj):
    """Lavadero A con su administradora Ana y Beto, cuyo único rol es operario de A."""
    ahora = reloj.ahora()
    lavadero_a = crear_lavadero(sesion, ahora, nombre="Lavadero El Sol")
    ana = crear_usuario(sesion, ahora, telegram_id=700000010, nombre="Ana Ríos")
    crear_vinculacion(sesion, ahora, ana.id, lavadero_a.id, "administrador")
    beto = crear_usuario(sesion, ahora, telegram_id=700000011, nombre="Beto Pérez", alias="beto")
    codigo = crear_codigo_usado(sesion, ahora, lavadero_a.id, ana.id, beto.id)
    crear_vinculacion(sesion, ahora, beto.id, lavadero_a.id, "operario", codigo_id=codigo.id)
    beto.lavadero_elegido_id = lavadero_a.id
    beto.rol_elegido = "operario"
    sesion.flush()
    return beto, lavadero_a


def test_ac_002_a_operario_registrado_que_vuelve_a_iniciar(cliente, sesion, operario_de_a):
    """BR-019 se verifica aquí: la API devuelve exactamente las opciones de operario.
    El bot pinta solo las que ya tienen handler (DEC-506); eso se prueba en bot/tests."""
    beto, lavadero_a = operario_de_a
    usuarios_antes = _contar(sesion, Usuario)

    # /start de un usuario registrado: el bot consulta /v1/yo y, si acaso reenvía la aceptación,
    # la API no crea otro usuario (CL-001).
    yo = cliente.get("/v1/yo", headers=_tg(beto.telegram_id))
    repetido = _aceptar(cliente, beto.telegram_id, nombre="Beto Pérez", alias="beto")

    assert yo.status_code == 200
    assert repetido.status_code == 200
    assert _contar(sesion, Usuario) == usuarios_antes
    datos = yo.json()
    assert datos["eleccion"] == {
        "lavadero_id": lavadero_a.id,
        "lavadero_nombre": "Lavadero El Sol",
        "rol": "operario",
    }
    assert datos["roles"] == [
        {"lavadero_id": lavadero_a.id, "lavadero_nombre": "Lavadero El Sol", "rol": "operario"}
    ]
    assert datos["opciones"] == OPCIONES_OPERARIO
    assert not set(datos["opciones"]) & OPCIONES_SOLO_ADMINISTRADOR
    vinculacion = sesion.scalars(select(Vinculacion).where(Vinculacion.usuario_id == beto.id)).one()
    assert vinculacion.estado == "Activa" and vinculacion.rol == "operario"


def test_ac_002_b_cambio_de_nombre_o_alias_en_telegram(cliente, sesion, operario_de_a):
    beto, lavadero_a = operario_de_a
    usuarios_antes = _contar(sesion, Usuario)

    respuesta = cliente.put(
        "/v1/yo/perfil",
        headers=_tg(beto.telegram_id),
        json={"nombre": "Alberto Pérez", "alias": "alberto_p"},
    )

    assert respuesta.status_code == 200
    assert _contar(sesion, Usuario) == usuarios_antes
    sesion.refresh(beto)
    assert (beto.nombre, beto.alias) == ("Alberto Pérez", "alberto_p")
    assert respuesta.json()["id"] == beto.id
    assert respuesta.json()["eleccion"]["rol"] == "operario"
    assert respuesta.json()["roles"][0]["lavadero_id"] == lavadero_a.id


# ---------------------------------------------------------------- AC-031


def test_ac_031_a_sin_aceptar_el_aviso_no_se_crea_el_usuario(cliente, sesion):
    """El bot no llama a la API cuando la persona no acepta; la API también lo rechaza."""
    telegram_id = 700000020
    auditoria_antes = _contar(sesion, RegistroAuditoria)

    respuesta = cliente.post(
        "/v1/usuarios",
        headers=_tg(telegram_id),
        json={"acepta": False, "version": 1, "nombre": "Carla Díaz", "alias": None},
    )

    assert respuesta.status_code == 422
    assert respuesta.json()["datos"]["campo"] == "acepta"
    assert _usuarios_de(sesion, telegram_id) == 0
    assert _contar(sesion, RegistroAuditoria) == auditoria_antes


@pytest.mark.parametrize(
    "acepta",
    [
        pytest.param("si", id="texto-en-vez-de-booleano"),
        pytest.param(None, id="sin-respuesta"),
    ],
)
def test_ac_031_a_respuesta_que_no_es_una_aceptacion_no_crea_el_usuario(cliente, sesion, acepta):
    """AC-031 a (QA): solo un true explícito cuenta como aceptación; lo demás no guarda nada."""
    telegram_id = 700000023
    usuarios_antes = _contar(sesion, Usuario)
    auditoria_antes = _contar(sesion, RegistroAuditoria)

    respuesta = cliente.post(
        "/v1/usuarios",
        headers=_tg(telegram_id),
        json={"acepta": acepta, "version": 1, "nombre": "Carla Díaz", "alias": None},
    )

    assert respuesta.status_code == 422
    assert _usuarios_de(sesion, telegram_id) == 0
    assert _contar(sesion, Usuario) == usuarios_antes
    assert _contar(sesion, RegistroAuditoria) == auditoria_antes


@pytest.mark.parametrize(
    ("metodo", "ruta", "cuerpo"),
    [
        pytest.param("GET", "/v1/yo", None, id="consultar-menu"),
        pytest.param("PUT", "/v1/yo/perfil", {"nombre": "Carla", "alias": None}, id="perfil"),
    ],
)
def test_ac_031_b_persona_sin_registrar_recibe_aviso_requerido_sin_guardar_nada(
    cliente, sesion, metodo, ruta, cuerpo
):
    telegram_id = 700000021
    auditoria_antes = _contar(sesion, RegistroAuditoria)
    respuesta = cliente.request(metodo, ruta, headers=_tg(telegram_id), json=cuerpo)

    assert respuesta.status_code == 403
    assert respuesta.json()["codigo"] == "aviso_requerido"
    assert _usuarios_de(sesion, telegram_id) == 0
    assert _contar(sesion, RegistroAuditoria) == auditoria_antes  # QA: no guarda ningún dato


# DEC-504: cada caso de AC-031 b se activa con la HU que crea su endpoint.
def test_ac_031_b_persona_sin_registrar_no_registra_lavadero_y_no_se_guarda_nada(cliente, sesion):
    """Activado en HU-003: POST /v1/lavaderos responde aviso_requerido y no crea nada."""
    telegram_id = 700000023
    lavaderos_antes = _contar(sesion, Lavadero)
    vinculaciones_antes = _contar(sesion, Vinculacion)
    auditoria_antes = _contar(sesion, RegistroAuditoria)

    respuesta = cliente.post(
        "/v1/lavaderos",
        headers=_tg(telegram_id),
        json={
            "nombre": "Lavadero El Sol",
            "direccion": "Calle 10 # 5-20",
            "ciudad": "Manizales",
            "telefono": "3001234567",
        },
    )

    assert respuesta.status_code == 403
    assert respuesta.json()["codigo"] == "aviso_requerido"
    assert _usuarios_de(sesion, telegram_id) == 0
    assert _contar(sesion, Lavadero) == lavaderos_antes
    assert _contar(sesion, Vinculacion) == vinculaciones_antes
    assert _contar(sesion, RegistroAuditoria) == auditoria_antes


def test_ac_031_b_persona_sin_registrar_con_enlace_de_lavadero_activo_no_queda_asociada(
    cliente, sesion, reloj
):
    """Activado en HU-002: POST /v1/asociaciones con el código del lavadero A Activo."""
    telegram_id = 700000024
    lavadero_a = crear_lavadero(sesion, reloj.ahora(), nombre="Lavadero El Sol", estado="Activo")
    asociaciones_antes = _contar(sesion, AsociacionCliente)

    respuesta = cliente.post(
        "/v1/asociaciones",
        headers=_tg(telegram_id),
        json={"codigo_publico": lavadero_a.codigo_publico},
    )

    assert respuesta.status_code == 403
    assert respuesta.json()["codigo"] == "aviso_requerido"
    assert _usuarios_de(sesion, telegram_id) == 0
    assert _contar(sesion, AsociacionCliente) == asociaciones_antes


def test_ac_031_b_persona_sin_registrar_no_ingresa_codigo_y_el_codigo_sigue_pendiente(
    cliente, sesion, reloj
):
    """Activado en HU-005: POST /v1/codigos/canje con un código Pendiente del lavadero A."""
    telegram_id = 700000022
    ahora = reloj.ahora()
    lavadero_a = crear_lavadero(sesion, ahora, nombre="Lavadero El Sol", estado="Activo")
    ana = crear_usuario(sesion, ahora, telegram_id=700000025, nombre="Ana Ríos")
    crear_vinculacion(sesion, ahora, ana.id, lavadero_a.id, "administrador")
    codigo = crear_codigo_pendiente(sesion, ahora, lavadero_a.id, ana.id)
    vinculaciones_antes = _contar(sesion, Vinculacion)
    auditoria_antes = _contar(sesion, RegistroAuditoria)

    respuesta = cliente.post(
        "/v1/codigos/canje", headers=_tg(telegram_id), json={"codigo": codigo.codigo}
    )

    assert respuesta.status_code == 403
    assert respuesta.json()["codigo"] == "aviso_requerido"
    assert _usuarios_de(sesion, telegram_id) == 0
    assert _contar(sesion, Vinculacion) == vinculaciones_antes
    assert _contar(sesion, RegistroAuditoria) == auditoria_antes
    sesion.refresh(codigo)
    assert codigo.estado == "Pendiente"
