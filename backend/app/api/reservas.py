"""COMP-002. Endpoints de disponibilidad y reservas (SPEC-003; ARQ-001 12B).

HU-200: horas de inicio disponibles.
Cada ruta nueva se clasifica en app/api/operaciones.py (DEC-548).
"""

from datetime import date
from typing import Any

from fastapi import APIRouter

from app.api.dependencias import RelojActual, SesionBD, UsuarioRegistrado
from app.servicios import reservas

router = APIRouter(tags=["reservas"])


# RF-200, RF-201. Rol: cliente. Salida: horas de inicio disponibles en hora de Bogotá.
# Errores: 403; 409 "lavadero_no_disponible"; 409 "no_ofrecido".
@router.get("/lavaderos/{lavadero_id}/disponibilidad")
def consultar_disponibilidad(
    lavadero_id: int,
    servicio_id: int,
    tipo_vehiculo_id: int,
    fecha: date,
    usuario: UsuarioRegistrado,
    sesion: SesionBD,
    reloj: RelojActual,
) -> dict[str, Any]:
    return reservas.consultar_disponibilidad(
        sesion, reloj, usuario,
        lavadero_id=lavadero_id, servicio_id=servicio_id, tipo_vehiculo_id=tipo_vehiculo_id, fecha=fecha,
    )
