"""COMP-009. Consultas del módulo de identidad (SPEC-001): usuarios, roles,
registro de lavaderos (HU-003), asociación de clientes (HU-002) y códigos de
invitación de operarios (HU-004 y HU-005)."""

from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.persistencia.modelos import (
    AsociacionCliente,
    CodigoInvitacion,
    Lavadero,
    Usuario,
    Vinculacion,
)

_ORDEN_ROL = {"administrador": 0, "operario": 1, "cliente": 2}


@dataclass(frozen=True)
class RolEnLavadero:
    lavadero_id: int
    lavadero_nombre: str
    rol: str


def buscar_usuario_por_telegram(sesion: Session, telegram_id: int) -> Usuario | None:
    return sesion.scalars(select(Usuario).where(Usuario.telegram_id == telegram_id)).first()


# ADR-010, AC-003: la unicidad por cuenta de Telegram la garantiza la base (uq_usuario_telegram_id).
def insertar_usuario_si_no_existe(
    sesion: Session,
    *,
    telegram_id: int,
    nombre: str,
    alias: str | None,
    aviso_version: int,
    ahora: datetime,
) -> int | None:
    """Inserta el usuario; si otra solicitud ya lo creó, no hace nada y devuelve None."""
    sentencia = (
        insert(Usuario)
        .values(
            telegram_id=telegram_id,
            nombre=nombre,
            alias=alias,
            aviso_version=aviso_version,
            aviso_aceptado_en=ahora,
            creado_en=ahora,
        )
        .on_conflict_do_nothing(index_elements=[Usuario.telegram_id])
        .returning(Usuario.id)
    )
    return sesion.execute(sentencia).scalar_one_or_none()


def roles_del_usuario(sesion: Session, usuario_id: int) -> list[RolEnLavadero]:
    """Vinculaciones Activas (administrador u operario) y asociaciones de cliente del usuario."""
    trabajo = sesion.execute(
        select(Lavadero.id, Lavadero.nombre, Vinculacion.rol)
        .join(Vinculacion, Vinculacion.lavadero_id == Lavadero.id)
        .where(Vinculacion.usuario_id == usuario_id, Vinculacion.estado == "Activa")
    ).all()
    clientes = sesion.execute(
        select(Lavadero.id, Lavadero.nombre)
        .join(AsociacionCliente, AsociacionCliente.lavadero_id == Lavadero.id)
        .where(AsociacionCliente.usuario_id == usuario_id)
    ).all()
    roles = [RolEnLavadero(lid, nombre, rol) for lid, nombre, rol in trabajo]
    roles += [RolEnLavadero(lid, nombre, "cliente") for lid, nombre in clientes]
    return sorted(roles, key=lambda r: (r.lavadero_id, _ORDEN_ROL[r.rol]))


# ---------------------------------------------------------------- HU-003: registro de lavadero


# ADR-010, BR-012, AC-081: el duplicado por nombre, dirección y ciudad normalizados lo rechaza
# la base (uq_lavadero_identidad), también si dos registros llegan al mismo tiempo.
def insertar_lavadero_si_no_es_duplicado(
    sesion: Session,
    *,
    nombre: str,
    direccion: str,
    ciudad: str,
    telefono: str,
    nombre_norm: str,
    direccion_norm: str,
    ciudad_norm: str,
    codigo_publico: str,
    ahora: datetime,
) -> int | None:
    """Inserta el lavadero En configuración (RF-016). Devuelve None si es duplicado.

    Si el código público choca con otro (muy improbable), lanza IntegrityError dentro
    de un savepoint, para que quien llama pueda reintentar con otro código.
    """
    sentencia = (
        insert(Lavadero)
        .values(
            nombre=nombre,
            direccion=direccion,
            ciudad=ciudad,
            telefono=telefono,
            nombre_norm=nombre_norm,
            direccion_norm=direccion_norm,
            ciudad_norm=ciudad_norm,
            estado="En configuración",
            codigo_publico=codigo_publico,
            creado_en=ahora,
        )
        .on_conflict_do_nothing(constraint="uq_lavadero_identidad")
        .returning(Lavadero.id)
    )
    with sesion.begin_nested():
        return sesion.execute(sentencia).scalar_one_or_none()


def insertar_vinculacion_administrador(
    sesion: Session, *, usuario_id: int, lavadero_id: int, ahora: datetime
) -> Vinculacion:
    """BR-008: el que registra el lavadero queda como su único administrador (uq_vinculacion_administrador)."""
    vinculacion = Vinculacion(
        usuario_id=usuario_id,
        lavadero_id=lavadero_id,
        rol="administrador",
        estado="Activa",
        codigo_id=None,
        creado_en=ahora,
    )
    sesion.add(vinculacion)
    sesion.flush()
    return vinculacion


# ---------------------------------------------------------------- HU-002: asociación de clientes


def buscar_lavadero_por_codigo_publico(sesion: Session, codigo_publico: str) -> Lavadero | None:
    return sesion.scalars(
        select(Lavadero).where(Lavadero.codigo_publico == codigo_publico)
    ).first()


# BR-016: solo los lavaderos Activos aparecen en la lista para clientes.
def lavaderos_activos(sesion: Session) -> list[Lavadero]:
    return list(
        sesion.scalars(
            select(Lavadero).where(Lavadero.estado == "Activo").order_by(Lavadero.nombre, Lavadero.id)
        )
    )


# ADR-010, BR-009, AC-082: una sola asociación por usuario y lavadero (uq_asociacion_cliente).
def insertar_asociacion_si_no_existe(
    sesion: Session, *, usuario_id: int, lavadero_id: int, ahora: datetime
) -> bool:
    """Devuelve True si creó la asociación y False si ya existía."""
    sentencia = (
        insert(AsociacionCliente)
        .values(usuario_id=usuario_id, lavadero_id=lavadero_id, creado_en=ahora)
        .on_conflict_do_nothing(constraint="uq_asociacion_cliente")
        .returning(AsociacionCliente.id)
    )
    return sesion.execute(sentencia).scalar_one_or_none() is not None



# ---------------------------------------------------------------- HU-004 y HU-005: códigos de invitación


# BR-010, ADR-010: el código es único en la base (uq_codigo_invitacion_codigo).
def insertar_codigo_si_no_existe(
    sesion: Session,
    *,
    lavadero_id: int,
    codigo: str,
    generado_por: int,
    generado_en: datetime,
    vence_en: datetime,
) -> int | None:
    """Inserta el código Pendiente. Devuelve None si ese texto ya existía (muy improbable)."""
    sentencia = (
        insert(CodigoInvitacion)
        .values(
            lavadero_id=lavadero_id,
            codigo=codigo,
            estado="Pendiente",
            generado_por=generado_por,
            generado_en=generado_en,
            vence_en=vence_en,
        )
        .on_conflict_do_nothing(index_elements=[CodigoInvitacion.codigo])
        .returning(CodigoInvitacion.id)
    )
    return sesion.execute(sentencia).scalar_one_or_none()


def buscar_codigo(sesion: Session, codigo: str) -> CodigoInvitacion | None:
    return sesion.scalars(select(CodigoInvitacion).where(CodigoInvitacion.codigo == codigo)).first()


# BR-008, BR-009: rol de trabajo (administrador u operario) Activo en ese lavadero.
def tiene_rol_de_trabajo(sesion: Session, usuario_id: int, lavadero_id: int) -> bool:
    return (
        sesion.scalars(
            select(Vinculacion.id).where(
                Vinculacion.usuario_id == usuario_id,
                Vinculacion.lavadero_id == lavadero_id,
                Vinculacion.estado == "Activa",
            )
        ).first()
        is not None
    )


# BR-010, RNF-004, AC-080 (ARQ-001 sección 11): un solo UPDATE condicionado; si dos
# personas usan el mismo código al mismo tiempo, solo una lo gana.
def marcar_codigo_usado(
    sesion: Session, *, codigo_id: int, usuario_id: int, ahora: datetime
) -> bool:
    """Pasa el código de Pendiente a Usado si no ha vencido. Devuelve False si no se pudo."""
    sentencia = (
        update(CodigoInvitacion)
        .where(
            CodigoInvitacion.id == codigo_id,
            CodigoInvitacion.estado == "Pendiente",
            # BR-010, CL-015: vence exactamente a las 24 horas; desde ese instante se rechaza.
            CodigoInvitacion.vence_en > ahora,
        )
        .values(estado="Usado", usado_por=usuario_id, usado_en=ahora)
        .returning(CodigoInvitacion.id)
    )
    return sesion.execute(sentencia).scalar_one_or_none() is not None


def insertar_vinculacion_operario(
    sesion: Session, *, usuario_id: int, lavadero_id: int, codigo_id: int, ahora: datetime
) -> Vinculacion:
    """RF-008: vinculación nueva Activa de operario, con el código que la originó."""
    vinculacion = Vinculacion(
        usuario_id=usuario_id,
        lavadero_id=lavadero_id,
        rol="operario",
        estado="Activa",
        codigo_id=codigo_id,
        creado_en=ahora,
    )
    sesion.add(vinculacion)
    sesion.flush()
    return vinculacion


# ---------------------------------------------------------------- HU-006: operarios del lavadero


# RF-012, BR-003: solo las vinculaciones de operario de ESE lavadero (Activas y Desvinculadas).
def operarios_del_lavadero(sesion: Session, lavadero_id: int) -> list[tuple[Vinculacion, str]]:
    """Vinculaciones de operario del lavadero con el nombre vigente del usuario.
    Orden: Activas primero y luego por nombre, para que la lista sea estable."""
    filas = sesion.execute(
        select(Vinculacion, Usuario.nombre)
        .join(Usuario, Usuario.id == Vinculacion.usuario_id)
        .where(Vinculacion.lavadero_id == lavadero_id, Vinculacion.rol == "operario")
        .order_by(Vinculacion.estado, Usuario.nombre, Vinculacion.id)
    ).all()
    return [(vinculacion, nombre) for vinculacion, nombre in filas]


# RF-009, BR-003: la vinculación debe pertenecer al lavadero sobre el que actúa el administrador.
def buscar_vinculacion_del_lavadero(
    sesion: Session, vinculacion_id: int, lavadero_id: int
) -> Vinculacion | None:
    return sesion.scalars(
        select(Vinculacion).where(
            Vinculacion.id == vinculacion_id, Vinculacion.lavadero_id == lavadero_id
        )
    ).first()
