"""COMP-002. Endpoints de configuración del lavadero (SPEC-002; ARQ-001 12B).

HU-100: consulta de la configuración, edición de datos y horario de atención.
HU-101: puestos (crear, desactivar y reactivar).
Cada ruta nueva se clasifica en app/api/operaciones.py (DEC-548).
"""

from datetime import time
from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict, StrictInt, StrictStr

from app.api.dependencias import RelojActual, SesionBD, UsuarioRegistrado
from app.servicios import configuracion

router = APIRouter(tags=["configuracion"])


class SolicitudDatosLavadero(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nombre: StrictStr | None = None
    direccion: StrictStr | None = None
    ciudad: StrictStr | None = None
    telefono: StrictStr | None = None


class DiaHorario(BaseModel):
    model_config = ConfigDict(extra="forbid")

    dia_semana: StrictInt
    apertura: time
    cierre: time


# RF-109, BR-100, BR-101, AC-101. Rol: administrador (todo), operario y cliente (su parte).
@router.get("/lavaderos/{lavadero_id}/configuracion")
def consultar_configuracion(
    lavadero_id: int, usuario: UsuarioRegistrado, sesion: SesionBD
) -> dict[str, Any]:
    return configuracion.consultar_configuracion(sesion, usuario, lavadero_id=lavadero_id)


# RF-100, BR-109. Rol: administrador. Errores: 422 por campo; 409 "lavadero_duplicado".
@router.patch("/lavaderos/{lavadero_id}")
def editar_datos(
    lavadero_id: int,
    datos: SolicitudDatosLavadero,
    usuario: UsuarioRegistrado,
    sesion: SesionBD,
    reloj: RelojActual,
) -> dict[str, Any]:
    lavadero = configuracion.editar_datos(
        sesion, reloj, usuario, lavadero_id=lavadero_id, cambios=datos.model_dump(exclude_none=True)
    )
    return {
        "id": lavadero.id,
        "nombre": lavadero.nombre,
        "direccion": lavadero.direccion,
        "ciudad": lavadero.ciudad,
        "telefono": lavadero.telefono,
        "estado": lavadero.estado,
    }


# RF-101, RF-111, BR-103, BR-107. Rol: administrador. Entrada: lista de {dia_semana, apertura,
# cierre}; los días ausentes quedan cerrados. Errores: 422; 409 "cambio_rechazado" con cantidad
# y lista; 409 "ultimo_dia".
@router.put("/lavaderos/{lavadero_id}/horario")
def cambiar_horario(
    lavadero_id: int,
    dias: list[DiaHorario],
    usuario: UsuarioRegistrado,
    sesion: SesionBD,
    reloj: RelojActual,
) -> dict[str, Any]:
    horario = configuracion.cambiar_horario(
        sesion,
        reloj,
        usuario,
        lavadero_id=lavadero_id,
        dias=[(d.dia_semana, d.apertura, d.cierre) for d in dias],
    )
    return {"horario": horario}


class SolicitudNombre(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nombre: StrictStr


# RF-102, BR-108. Rol: administrador. Errores: 422 nombre; 409 "nombre_duplicado".
@router.post("/lavaderos/{lavadero_id}/puestos", status_code=201)
def crear_puesto(
    lavadero_id: int, datos: SolicitudNombre, usuario: UsuarioRegistrado, sesion: SesionBD, reloj: RelojActual
) -> dict[str, Any]:
    return configuracion.crear_puesto(sesion, reloj, usuario, lavadero_id=lavadero_id, nombre=datos.nombre)


# RF-102, RF-111, BR-105, BR-107. Rol: administrador. Errores: 404; 409 "ultimo_puesto";
# 409 "cambio_rechazado" con cantidad y lista. ("reserva_en_curso" y la reasignación llegan con
# RF-209 en el Inc 3.)
@router.post("/lavaderos/{lavadero_id}/puestos/{puesto_id}/desactivacion")
def desactivar_puesto(
    lavadero_id: int, puesto_id: int, usuario: UsuarioRegistrado, sesion: SesionBD, reloj: RelojActual
) -> dict[str, Any]:
    return configuracion.desactivar_puesto(sesion, reloj, usuario, lavadero_id=lavadero_id, puesto_id=puesto_id)


# RF-102, AC-118. Rol: administrador. Sin confirmación.
@router.post("/lavaderos/{lavadero_id}/puestos/{puesto_id}/reactivacion")
def reactivar_puesto(
    lavadero_id: int, puesto_id: int, usuario: UsuarioRegistrado, sesion: SesionBD, reloj: RelojActual
) -> dict[str, Any]:
    return configuracion.reactivar_puesto(sesion, reloj, usuario, lavadero_id=lavadero_id, puesto_id=puesto_id)
