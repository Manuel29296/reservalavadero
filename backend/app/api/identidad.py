"""COMP-002. Endpoints de identidad del Inc 1 (ARQ-001 12B): aviso, registro y perfil (HU-001),
elección de lavadero y rol (HU-008)."""

from typing import Any, Literal

from fastapi import APIRouter, Response
from pydantic import BaseModel, StrictBool, StrictInt

from app.api.dependencias import RelojActual, SesionBD, TelegramId, UsuarioRegistrado
from app.servicios import identidad

router = APIRouter(tags=["identidad"])


class SolicitudRegistro(BaseModel):
    acepta: StrictBool
    version: StrictInt
    nombre: str
    alias: str | None = None


class SolicitudPerfil(BaseModel):
    nombre: str
    alias: str | None = None


class SolicitudEleccion(BaseModel):
    lavadero_id: StrictInt
    rol: Literal["administrador", "operario", "cliente"]


# RF-001, AC-001 c: texto literal del aviso de DEC-020 con su versión. No guarda nada (AC-001 d).
@router.get("/aviso")
def obtener_aviso(_telegram_id: TelegramId) -> dict[str, Any]:
    return {"version": identidad.AVISO_VERSION, "texto": identidad.AVISO_TEXTO}


# RF-001, RF-002, RF-003, RF-013. Idempotente: si la cuenta ya existe responde 200 (AC-003).
@router.post("/usuarios", status_code=201)
def registrar_usuario(
    datos: SolicitudRegistro,
    telegram_id: TelegramId,
    sesion: SesionBD,
    reloj: RelojActual,
    respuesta: Response,
) -> dict[str, Any]:
    resultado = identidad.registrar_usuario(
        sesion,
        reloj,
        telegram_id=telegram_id,
        acepta=datos.acepta,
        version=datos.version,
        nombre=datos.nombre,
        alias=datos.alias,
    )
    if not resultado.creado:
        respuesta.status_code = 200
    return identidad.consultar_yo(sesion, resultado.usuario)


# RF-003, AC-002 b: el bot envía nombre y alias cuando cambian en Telegram (TQ-012).
@router.put("/yo/perfil")
def actualizar_perfil(
    datos: SolicitudPerfil, usuario: UsuarioRegistrado, sesion: SesionBD
) -> dict[str, Any]:
    identidad.actualizar_perfil(sesion, usuario, nombre=datos.nombre, alias=datos.alias)
    return identidad.consultar_yo(sesion, usuario)


# RF-002, BR-019, AC-002 a: elección, roles propios y opciones de menú.
@router.get("/yo")
def consultar_yo(usuario: UsuarioRegistrado, sesion: SesionBD) -> dict[str, Any]:
    return identidad.consultar_yo(sesion, usuario)


# RF-011, BR-009, BR-018, AC-021 a: elegir lavadero y rol entre los propios. 403 si no es propia.
@router.put("/yo/eleccion")
def elegir_contexto(
    datos: SolicitudEleccion, usuario: UsuarioRegistrado, sesion: SesionBD
) -> dict[str, Any]:
    identidad.elegir_contexto(sesion, usuario, lavadero_id=datos.lavadero_id, rol=datos.rol)
    return identidad.consultar_yo(sesion, usuario)
