"""COMP-002. Endpoints de configuración del lavadero (SPEC-002; ARQ-001 12B).

HU-100: consulta de la configuración, edición de datos y horario de atención.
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
