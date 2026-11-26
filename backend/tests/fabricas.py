"""Fábricas de datos ficticios para las pruebas (sin datos reales).

Crean filas válidas directamente en la base para preparar el "Dado" de cada AC.
La normalización de *_norm aquí es simple; HU-003 la cambiará por la función
de dominio de BR-012 cuando exista.
"""

import secrets
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.persistencia.modelos import (
    ALFABETO_CODIGOS,
    AsociacionCliente,
    CodigoInvitacion,
    Lavadero,
    Usuario,
    Vinculacion,
)


def _codigo(longitud: int) -> str:
    return "".join(secrets.choice(ALFABETO_CODIGOS) for _ in range(longitud))


def crear_usuario(
    sesion: Session,
    ahora: datetime,
    telegram_id: int,
    nombre: str = "Usuario de prueba",
    alias: str | None = None,
) -> Usuario:
    usuario = Usuario(
        telegram_id=telegram_id,
        nombre=nombre,
        alias=alias,
        aviso_version=1,
        aviso_aceptado_en=ahora,
        creado_en=ahora,
    )
    sesion.add(usuario)
    sesion.flush()
    return usuario


def crear_lavadero(
    sesion: Session,
    ahora: datetime,
    nombre: str = "Lavadero A",
    direccion: str = "Calle 1 # 1-01",
    ciudad: str = "Manizales",
    telefono: str = "3000000000",
    estado: str = "Activo",
) -> Lavadero:
    lavadero = Lavadero(
        nombre=nombre,
        direccion=direccion,
        ciudad=ciudad,
        telefono=telefono,
        nombre_norm=nombre.strip().casefold(),
        direccion_norm=direccion.strip().casefold(),
        ciudad_norm=ciudad.strip().casefold(),
        estado=estado,
        codigo_publico=f"LAV-{_codigo(6)}",
        creado_en=ahora,
    )
    sesion.add(lavadero)
    sesion.flush()
    return lavadero


def crear_vinculacion(
    sesion: Session,
    ahora: datetime,
    usuario_id: int,
    lavadero_id: int,
    rol: str,
    codigo_id: int | None = None,
    estado: str = "Activa",
) -> Vinculacion:
    vinculacion = Vinculacion(
        usuario_id=usuario_id,
        lavadero_id=lavadero_id,
        rol=rol,
        estado=estado,
        codigo_id=codigo_id,
        creado_en=ahora,
    )
    sesion.add(vinculacion)
    sesion.flush()
    return vinculacion


def crear_codigo_usado(
    sesion: Session, ahora: datetime, lavadero_id: int, generado_por: int, usado_por: int
) -> CodigoInvitacion:
    codigo = CodigoInvitacion(
        lavadero_id=lavadero_id,
        codigo=_codigo(8),
        estado="Usado",
        generado_por=generado_por,
        generado_en=ahora,
        vence_en=ahora + timedelta(hours=24),
        usado_por=usado_por,
        usado_en=ahora,
    )
    sesion.add(codigo)
    sesion.flush()
    return codigo


def crear_asociacion(
    sesion: Session, ahora: datetime, usuario_id: int, lavadero_id: int
) -> AsociacionCliente:
    asociacion = AsociacionCliente(usuario_id=usuario_id, lavadero_id=lavadero_id, creado_en=ahora)
    sesion.add(asociacion)
    sesion.flush()
    return asociacion
