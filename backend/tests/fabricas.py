"""Fábricas de datos ficticios para las pruebas (sin datos reales).

Crean filas válidas directamente en la base para preparar el "Dado" de cada AC.
La normalización de *_norm aquí es simple; HU-003 la cambiará por la función
de dominio de BR-012 cuando exista.
"""

import secrets
from datetime import datetime

from sqlalchemy.orm import Session

from app.persistencia.modelos import ALFABETO_CODIGOS, Lavadero, Usuario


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
