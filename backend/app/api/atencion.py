"""COMP-002. Endpoints de gestión y atención (SPEC-004; ARQ-001 12B) y del historial de un cliente
para el administrador (SPEC-005 RF-410, AC-428, que se adelanta al Inc 4).

Cada ruta nueva se clasifica en app/api/operaciones.py (DEC-548).
"""

import logging
from datetime import date, datetime
from typing import Annotated, Any, Literal

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, ConfigDict, StrictInt

from app.api.dependencias import RelojActual, SesionBD, UsuarioRegistrado, obtener_notificador
from app.integraciones.telegram import Notificador
from app.servicios import atencion

router = APIRouter(tags=["atencion"])
_log = logging.getLogger(__name__)
NotificadorActual = Annotated[Notificador, Depends(obtener_notificador)]


class VersionEsperada(BaseModel):
    model_config = ConfigDict(extra="forbid")
    version_esperada: StrictInt  # ADR-011


class SolicitudModificacion(VersionEsperada):
    nuevo_inicio: datetime  # con zona, o sin zona = hora de Bogotá (DEC-567)


class SolicitudEstado(VersionEsperada):
    nuevo_estado: Literal["En atención", "Finalizada", "No asistió"]


# RF-300, RF-302, RF-310. Rol: cliente dueño. Salida: resumen. Errores: 409 "reserva_cambio",
# "fuera_de_plazo", "reserva_iniciada", "estado_no_permite".
@router.post("/lavaderos/{lavadero_id}/reservas/{reserva_id}/cancelacion")
def cancelar(
    lavadero_id: int, reserva_id: int, datos: VersionEsperada, usuario: UsuarioRegistrado, sesion: SesionBD,
    reloj: RelojActual,
) -> dict[str, Any]:
    return atencion.cancelar_cliente(
        sesion, reloj, usuario, lavadero_id=lavadero_id, reserva_id=reserva_id, version_esperada=datos.version_esperada
    )


# RF-301, RF-302, RF-310. Rol: cliente dueño. Salida: hora anterior, resumen y versión nueva.
# Errores: los de cancelación, los de la creación según BR-303 y 409 "solo_cancelar".
@router.post("/lavaderos/{lavadero_id}/reservas/{reserva_id}/modificacion")
def modificar(
    lavadero_id: int, reserva_id: int, datos: SolicitudModificacion, usuario: UsuarioRegistrado, sesion: SesionBD,
    reloj: RelojActual,
) -> dict[str, Any]:
    return atencion.modificar(
        sesion, reloj, usuario, lavadero_id=lavadero_id, reserva_id=reserva_id, nuevo_inicio=datos.nuevo_inicio,
        version_esperada=datos.version_esperada,
    )


# RF-303. Rol: administrador. Errores: 409 "reserva_cambio", "reserva_iniciada", "estado_no_permite".
# Efecto: aviso único al cliente después del commit, máximo 10 segundos, sin reintento (BR-305).
@router.post("/lavaderos/{lavadero_id}/reservas/{reserva_id}/cancelacion-lavadero")
def cancelar_como_lavadero(
    lavadero_id: int, reserva_id: int, datos: VersionEsperada, usuario: UsuarioRegistrado, sesion: SesionBD,
    reloj: RelojActual, notificador: NotificadorActual,
) -> dict[str, Any]:
    resumen, aviso = atencion.cancelar_lavadero(
        sesion, reloj, usuario, lavadero_id=lavadero_id, reserva_id=reserva_id, version_esperada=datos.version_esperada
    )
    entregado = notificador.enviar(aviso.telegram_id, aviso.texto)  # ADR-008: fuera de la transacción
    if not entregado:
        _log.warning("Aviso de cancelación no entregado (reserva %s); no se reintenta", reserva_id)  # CL-310
    return {**resumen, "aviso_entregado": entregado}


# RF-304, RF-305. Rol: operario o administrador (teléfono y responsables solo para administrador).
@router.get("/lavaderos/{lavadero_id}/agenda")
def consultar_agenda(
    lavadero_id: int, usuario: UsuarioRegistrado, sesion: SesionBD, reloj: RelojActual, fecha: date | None = None
) -> dict[str, Any]:
    return atencion.agenda(sesion, reloj, usuario, lavadero_id=lavadero_id, fecha=fecha)


# RF-306. Rol: operario o administrador. Errores: 409 "reserva_cambio", "transicion_no_permitida".
@router.post("/lavaderos/{lavadero_id}/reservas/{reserva_id}/estado")
def cambiar_estado(
    lavadero_id: int, reserva_id: int, datos: SolicitudEstado, usuario: UsuarioRegistrado, sesion: SesionBD,
    reloj: RelojActual,
) -> dict[str, Any]:
    return atencion.cambiar_estado(
        sesion, reloj, usuario, lavadero_id=lavadero_id, reserva_id=reserva_id, nuevo_estado=datos.nuevo_estado,
        version_esperada=datos.version_esperada,
    )


# RF-307. Rol: cliente elegido. Salida: página de 10, agrupada por lavadero.
@router.get("/yo/historial")
def historial(
    usuario: UsuarioRegistrado, sesion: SesionBD, reloj: RelojActual, pagina: Annotated[int, Query()] = 1
) -> dict[str, Any]:
    return atencion.historial_cliente(sesion, reloj, usuario, pagina=pagina)


# SPEC-005 RF-410. Rol: administrador con lavadero Activo. Errores: 403 "sin_permiso" idéntico si el
# usuario no tiene reservas en el lavadero o no existe (DEC-428); 409 "lavadero_no_activo".
@router.get("/lavaderos/{lavadero_id}/clientes/{usuario_id}/historial")
def historial_de_cliente(
    lavadero_id: int, usuario_id: int, usuario: UsuarioRegistrado, sesion: SesionBD, reloj: RelojActual,
    pagina: Annotated[int, Query()] = 1,
) -> dict[str, Any]:
    return atencion.historial_de_cliente_para_admin(
        sesion, reloj, usuario, lavadero_id=lavadero_id, cliente_id=usuario_id, pagina=pagina
    )
