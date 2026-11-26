"""COMP-009. Consultas del módulo de identidad (SPEC-001)."""

from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.persistencia.modelos import AsociacionCliente, Lavadero, Usuario, Vinculacion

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
