"""COMP-002. Endpoints de disponibilidad y reservas (SPEC-003; ARQ-001 12B).

HU-200: horas de inicio disponibles.
HU-201: resumen y creación de la reserva.
Cada ruta nueva se clasifica en app/api/operaciones.py (DEC-548).
"""

from datetime import date, datetime
from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict, StrictInt

from app.api.dependencias import RelojActual, SesionBD, UsuarioRegistrado
from app.servicios import reservas

router = APIRouter(tags=["reservas"])


class SolicitudReserva(BaseModel):
    """DEC-208, AC-211: solo se pide el tipo de vehículo (ni placa ni otros datos: extra="forbid")."""

    model_config = ConfigDict(extra="forbid")

    servicio_id: StrictInt
    tipo_vehiculo_id: StrictInt
    inicio: datetime  # con zona, o sin zona = hora de Bogotá (DEC-567)


# RF-200, RF-201. Rol: cliente. Salida: horas de inicio disponibles en hora de Bogotá.
# Errores: 403; 409 "lavadero_no_disponible"; 409 "no_ofrecido". Con el máximo de reservas activas
# alcanzado (BR-208) no hay horas y lo indica "maximo_alcanzado" (DEC-570).
@router.get("/lavaderos/{lavadero_id}/disponibilidad")
def consultar_disponibilidad(
    lavadero_id: int,
    servicio_id: int,
    tipo_vehiculo_id: int,
    fecha: date,
    usuario: UsuarioRegistrado,
    sesion: SesionBD,
    reloj: RelojActual,
    excluir_reserva_id: int | None = None,  # SPEC-004 RF-301: la propia reserva al modificar
) -> dict[str, Any]:
    return reservas.consultar_disponibilidad(
        sesion, reloj, usuario,
        lavadero_id=lavadero_id, servicio_id=servicio_id, tipo_vehiculo_id=tipo_vehiculo_id, fecha=fecha,
        excluir_reserva_id=excluir_reserva_id,
    )


# RF-202. Rol: cliente. Salida: lavadero, servicio, tipo, fecha, inicio, fin, duración y precio
# vigentes. Sin efectos. Errores: los de la oferta, la franja, el horario y la ventana (BR-209, paso 2).
@router.post("/lavaderos/{lavadero_id}/reservas/resumen")
def resumir_reserva(
    lavadero_id: int, solicitud: SolicitudReserva, usuario: UsuarioRegistrado, sesion: SesionBD, reloj: RelojActual
) -> dict[str, Any]:
    return reservas.resumir_reserva(sesion, reloj, usuario, lavadero_id=lavadero_id, **solicitud.model_dump())


# RF-203 a RF-207, RF-210. Rol: cliente. Salida: 201 con el resumen de la reserva Confirmada y su
# versión. Errores en el orden de BR-209: 403; 409 "no_ofrecido", "franja_invalida",
# "fuera_de_horario", "dia_cerrado", "anticipacion", "horizonte"; 409 "ya_tienes_esa_reserva";
# 409 "maximo_alcanzado"; 409 "cupo_agotado" con horas libres o invitación a otra fecha.
@router.post("/lavaderos/{lavadero_id}/reservas", status_code=201)
def crear_reserva(
    lavadero_id: int, solicitud: SolicitudReserva, usuario: UsuarioRegistrado, sesion: SesionBD, reloj: RelojActual
) -> dict[str, Any]:
    return reservas.crear_reserva(sesion, reloj, usuario, lavadero_id=lavadero_id, **solicitud.model_dump())


# RF-208, RF-211. Rol: cliente elegido en cualquiera de sus lavaderos. Salida: reservas activas
# propias agrupadas por lavadero, de la más próxima a la más lejana, con su versión (BR-213).
@router.get("/yo/reservas-activas")
def mis_reservas_activas(usuario: UsuarioRegistrado, sesion: SesionBD, reloj: RelojActual) -> dict[str, Any]:
    return reservas.mis_reservas_activas(sesion, reloj, usuario)
