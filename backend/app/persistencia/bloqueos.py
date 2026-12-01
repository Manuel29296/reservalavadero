"""COMP-009. Bloqueos de la base (ADR-005).

Inc 1: bloqueo de la fila del lavadero (lo usa la desvinculación, H-11).
Inc 3: lo usan también crear reserva y desactivar puesto (ARQ-001 12C, pasos 1 y 9).
El bloqueo consultivo por reserva y la conexión dedicada de la tarea llegan en Inc 4 e Inc 5.
"""

from sqlalchemy import text
from sqlalchemy.orm import Session


def bloquear_lavadero(sesion: Session, lavadero_id: int) -> bool:
    """Toma FOR NO KEY UPDATE sobre la fila del lavadero hasta el fin de la transacción.

    Devuelve False si el lavadero no existe.
    """
    fila = sesion.execute(
        text("SELECT id FROM lavadero WHERE id = :id FOR NO KEY UPDATE"),
        {"id": lavadero_id},
    ).first()
    return fila is not None
