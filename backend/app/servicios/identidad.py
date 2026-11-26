"""COMP-003. Identidad: aviso de datos, registro y reconocimiento del usuario (HU-001, SPEC-001),
elección de lavadero y rol (HU-008), registro de lavadero (HU-003) y asociación de clientes (HU-002).

Cada caso de uso abre y confirma su propia transacción; la auditoría va en la
misma transacción que la acción (COMP-012).
"""

import secrets
from dataclasses import dataclass
from typing import Any

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.errores import ErrorDominio
from app.dominio import lavadero as datos_lavadero
from app.dominio.normalizacion import normalizar
from app.dominio.opciones_menu import opciones_menu
from app.persistencia.modelos import ALFABETO_CODIGOS, Lavadero, Usuario
from app.persistencia.repositorios import identidad as repositorio
from app.reloj import Reloj
from app.servicios import auditoria, permisos

# DEC-020: texto literal del aviso de tratamiento de datos, versión 1. No se edita:
# cambiarlo exige una versión nueva del aviso (guía de estilo, sección 9).
AVISO_VERSION = 1
AVISO_TEXTO = (
    "Para usar ReservaLavadero guardamos tu identificador, nombre y usuario de Telegram, "
    "y tu teléfono si decides darlo, solo para gestionar tus reservas y la operación de "
    "los lavaderos que uses. No compartimos tus datos con terceros. Al continuar aceptas "
    "este tratamiento conforme a la Ley 1581 de 2012."
)


@dataclass(frozen=True)
class ResultadoRegistro:
    usuario: Usuario
    creado: bool


def _usuario_existente(usuario: Usuario | None) -> Usuario:
    """El usuario debe existir: la base acaba de insertarlo o de rechazar el duplicado.
    Si no aparece, se responde un error explícito en vez de un assert (DEC-513)."""
    if usuario is None:
        raise ErrorDominio(
            500, "error_interno", "No se pudo completar el registro. Intente de nuevo."
        )
    return usuario


def _validar_nombre(nombre: str) -> None:
    if not nombre.strip():
        raise ErrorDominio(
            422, "dato_invalido", "Falta el nombre de Telegram.", {"campo": "nombre"}
        )


# RF-001, RF-002, RF-003, RF-013, BR-001, BR-006, AC-003
def registrar_usuario(
    sesion: Session,
    reloj: Reloj,
    *,
    telegram_id: int,
    acepta: bool,
    version: int,
    nombre: str,
    alias: str | None,
) -> ResultadoRegistro:
    # BR-001: sin aceptar el aviso vigente no se crea el usuario ni se guarda nada.
    if acepta is not True:
        raise ErrorDominio(
            422,
            "dato_invalido",
            "Debe aceptar el aviso de tratamiento de datos para registrarse.",
            {"campo": "acepta"},
        )
    if version != AVISO_VERSION:
        raise ErrorDominio(
            422,
            "dato_invalido",
            f"La versión vigente del aviso es {AVISO_VERSION}.",
            {"campo": "version"},
        )
    _validar_nombre(nombre)

    ahora = reloj.ahora()
    # AC-003: si llegan dos aceptaciones al mismo tiempo, la base deja pasar solo una inserción.
    nuevo_id = repositorio.insertar_usuario_si_no_existe(
        sesion,
        telegram_id=telegram_id,
        nombre=nombre,
        alias=alias,
        aviso_version=AVISO_VERSION,
        ahora=ahora,
    )
    if nuevo_id is None:
        # RF-002: la cuenta ya está registrada; no se crea otro usuario.
        usuario = _usuario_existente(repositorio.buscar_usuario_por_telegram(sesion, telegram_id))
        # RF-003: se actualizan nombre y alias con lo que entrega Telegram.
        usuario.nombre = nombre
        usuario.alias = alias
        sesion.commit()
        return ResultadoRegistro(usuario, creado=False)

    # BR-006, RF-013: registro de usuario y aceptación del aviso con su versión.
    auditoria.registrar(
        sesion,
        accion="usuario_registrado",
        ahora=ahora,
        responsable_id=nuevo_id,
        entidad="usuario",
        entidad_id=nuevo_id,
    )
    auditoria.registrar(
        sesion,
        accion="aviso_aceptado",
        ahora=ahora,
        responsable_id=nuevo_id,
        entidad="usuario",
        entidad_id=nuevo_id,
        datos={"version": AVISO_VERSION},
    )
    sesion.commit()
    usuario = _usuario_existente(sesion.get(Usuario, nuevo_id))
    return ResultadoRegistro(usuario, creado=True)


# RF-003: el nombre y el alias se actualizan cuando cambian en Telegram (TQ-012).
def actualizar_perfil(sesion: Session, usuario: Usuario, *, nombre: str, alias: str | None) -> None:
    _validar_nombre(nombre)
    usuario.nombre = nombre
    usuario.alias = alias
    sesion.commit()


# RF-002, RF-011, BR-019: datos del usuario, su elección y las opciones de menú.
def consultar_yo(sesion: Session, usuario: Usuario) -> dict[str, Any]:
    roles = repositorio.roles_del_usuario(sesion, usuario.id)
    # RF-011, DEC-505: con una sola opción, esa queda elegida y se guarda; nunca sale un menú vacío.
    eleccion = permisos.eleccion_vigente(sesion, usuario, roles)
    sesion.commit()
    return {
        "id": usuario.id,
        "nombre": usuario.nombre,
        "alias": usuario.alias,
        "eleccion": (
            {
                "lavadero_id": eleccion.lavadero_id,
                "lavadero_nombre": eleccion.lavadero_nombre,
                "rol": eleccion.rol,
            }
            if eleccion
            else None
        ),
        # RF-011: con más de una opción y sin elección válida, el usuario debe elegir.
        "requiere_eleccion": eleccion is None and len(roles) > 0,
        "roles": [
            {"lavadero_id": r.lavadero_id, "lavadero_nombre": r.lavadero_nombre, "rol": r.rol}
            for r in roles
        ],
        "opciones": opciones_menu(eleccion.rol if eleccion else None, len(roles)),
    }


# RF-011, BR-009, BR-018 (elegir lavadero y rol: solo entre los propios), AC-021 a
def elegir_contexto(sesion: Session, usuario: Usuario, *, lavadero_id: int, rol: str) -> None:
    """Guarda la nueva elección. No toca vinculaciones ni asociaciones: se conservan todas."""
    roles = repositorio.roles_del_usuario(sesion, usuario.id)
    if not any(r.lavadero_id == lavadero_id and r.rol == rol for r in roles):
        # BR-002: mismo rechazo exista o no el lavadero, sin revelar datos ajenos.
        raise permisos.sin_permiso()
    usuario.lavadero_elegido_id = lavadero_id
    usuario.rol_elegido = rol
    sesion.commit()


# ---------------------------------------------------------------- HU-003: registrar lavadero

ESTADO_ACTIVO = "Activo"
INTENTOS_CODIGO_PUBLICO = 5


def _error_campo(error: datos_lavadero.ErrorCampo) -> ErrorDominio:
    """RF-006: 422 con el dato que tiene el problema y la regla que no cumple."""
    return ErrorDominio(
        422, "dato_invalido", error.mensaje, {"campo": error.campo, "regla": error.regla}
    )


# RF-006, BR-012: validación paso a paso de los datos que ya escribió la persona (DEC-520).
# No guarda nada (BR-005: sin datos parciales).
def validar_datos_lavadero(datos: dict[str, str | None]) -> list[dict[str, str]]:
    return [
        {"campo": e.campo, "regla": e.regla, "mensaje": e.mensaje}
        for e in datos_lavadero.validar_datos(datos)
    ]


def _codigo_publico() -> str:
    """ARQ-001 sección 11 (TQ-006): "LAV-" más 6 caracteres aleatorios del alfabeto."""
    return "LAV-" + "".join(secrets.choice(ALFABETO_CODIGOS) for _ in range(6))


def _lavadero_existente(lavadero: Lavadero | None) -> Lavadero:
    if lavadero is None:  # DEC-513: error explícito en vez de assert
        raise ErrorDominio(500, "error_interno", "No se pudo completar la operación.")
    return lavadero


# RF-005, RF-006, RF-013, RF-016, BR-006, BR-008, BR-012, BR-018, AC-007
def registrar_lavadero(
    sesion: Session,
    reloj: Reloj,
    usuario: Usuario,
    *,
    nombre: str,
    direccion: str,
    ciudad: str,
    telefono: str,
) -> Lavadero:
    """Crea el lavadero que la persona confirmó. El backend valida todo de nuevo (ADR-009).

    BR-018: lo puede hacer todo usuario registrado, sin importar su lavadero y rol elegidos;
    por eso no se llama a la guardia autorizar(). La persona sin registrar ya fue rechazada
    con 403 "aviso_requerido" por la dependencia UsuarioRegistrado (AC-031 b).
    """
    datos = {"nombre": nombre, "direccion": direccion, "ciudad": ciudad, "telefono": telefono}
    # RF-006, BR-012: se rechaza indicando el primer dato con problema.
    errores = datos_lavadero.validar_datos(datos)
    if errores:
        raise _error_campo(errores[0])
    nombre, direccion, ciudad = (datos_lavadero.limpiar(v) for v in (nombre, direccion, ciudad))

    ahora = reloj.ahora()
    lavadero_id: int | None = None
    for intento in range(INTENTOS_CODIGO_PUBLICO):
        try:
            # BR-012, ADR-010: el duplicado lo detecta el índice único de las columnas normalizadas.
            lavadero_id = repositorio.insertar_lavadero_si_no_es_duplicado(
                sesion,
                nombre=nombre,
                direccion=direccion,
                ciudad=ciudad,
                telefono=telefono,
                nombre_norm=normalizar(nombre),
                direccion_norm=normalizar(direccion),
                ciudad_norm=normalizar(ciudad),
                codigo_publico=_codigo_publico(),
                ahora=ahora,
            )
        except IntegrityError:
            # El código público aleatorio ya existía (muy improbable): se intenta con otro.
            if intento == INTENTOS_CODIGO_PUBLICO - 1:
                raise ErrorDominio(
                    500, "error_interno", "No se pudo registrar el lavadero. Intente de nuevo."
                ) from None
            continue
        break
    if lavadero_id is None:
        # RF-006, BR-002 (E3): rechazo por duplicado, sin datos del otro lavadero. No se escribió nada.
        raise ErrorDominio(
            409,
            "lavadero_duplicado",
            "Ya existe un lavadero registrado con ese nombre, dirección y ciudad.",
        )

    # BR-008, RF-005: quien lo registra queda como su único administrador; no se tocan
    # sus roles en otros lavaderos (AC-007 c, CL-030).
    repositorio.insertar_vinculacion_administrador(
        sesion, usuario_id=usuario.id, lavadero_id=lavadero_id, ahora=ahora
    )
    # BR-006, RF-013: fecha, hora y responsable del registro del lavadero (sin teléfono).
    auditoria.registrar(
        sesion,
        accion="lavadero_registrado",
        ahora=ahora,
        responsable_id=usuario.id,
        lavadero_id=lavadero_id,
        entidad="lavadero",
        entidad_id=lavadero_id,
        datos={"nombre": nombre, "direccion": direccion, "ciudad": ciudad},
    )
    sesion.commit()
    return _lavadero_existente(sesion.get(Lavadero, lavadero_id))


# ---------------------------------------------------------------- HU-002: asociación de clientes


# RF-004, BR-016, AC-026 a: lista de lavaderos para clientes; solo los Activos.
def listar_lavaderos_activos(sesion: Session) -> list[dict[str, Any]]:
    return [{"id": lav.id, "nombre": lav.nombre} for lav in repositorio.lavaderos_activos(sesion)]


@dataclass(frozen=True)
class ResultadoAsociacion:
    lavadero: Lavadero
    ya_asociado: bool


def _codigo_lavadero_invalido() -> ErrorDominio:
    # RF-004, CL-021 (E9): no válido, sin mostrar otros lavaderos.
    return ErrorDominio(409, "codigo_lavadero_invalido", "El enlace o código no es válido.")


def _lavadero_no_disponible() -> ErrorDominio:
    # BR-016, CL-016 (E8): el lavadero no está disponible; no se entregan sus datos.
    return ErrorDominio(409, "lavadero_no_disponible", "El lavadero no está disponible.")


# RF-004, RF-016, BR-009, BR-016, BR-018, AC-006, AC-026 b y c
def asociar_cliente(
    sesion: Session,
    reloj: Reloj,
    usuario: Usuario,
    *,
    codigo_publico: str | None = None,
    lavadero_id: int | None = None,
) -> ResultadoAsociacion:
    """Asocia al usuario como cliente de un lavadero Activo, por su código o desde la lista.

    BR-018: permitido a todo usuario registrado, incluidos el operario y el administrador
    de ese lavadero, sin importar su elección. No da permisos de administrador ni de
    operario (RF-004), no toca sus vinculaciones (AC-006 c) ni cambia su elección (DEC-013).
    """
    if codigo_publico is not None:
        # DEC-521: el código se compara sin espacios en los extremos y en mayúsculas.
        lavadero = repositorio.buscar_lavadero_por_codigo_publico(
            sesion, codigo_publico.strip().upper()
        )
        if lavadero is None:
            raise _codigo_lavadero_invalido()
    else:
        lavadero = sesion.get(Lavadero, lavadero_id)
        if lavadero is None:
            raise _lavadero_no_disponible()  # DEC-522
    # BR-016: solo los lavaderos Activos admiten asociaciones, también con enlace o código.
    if lavadero.estado != ESTADO_ACTIVO:
        raise _lavadero_no_disponible()
    # BR-009, AC-082: una sola asociación por usuario y lavadero; se conservan las anteriores.
    creada = repositorio.insertar_asociacion_si_no_existe(
        sesion, usuario_id=usuario.id, lavadero_id=lavadero.id, ahora=reloj.ahora()
    )
    sesion.commit()
    return ResultadoAsociacion(lavadero, ya_asociado=not creada)
