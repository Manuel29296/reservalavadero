"""COMP-007. Recordatorios (SPEC-005). Se implementa en el Inc 5.

ARQ-001 12E, nota de dependencia: el recordatorio se programa al crear y modificar reservas y se
anula al cancelar; en el Inc 3 y el Inc 4 la llamada queda como función vacía, para que el Inc 5
la complete sin reabrir esos servicios.
"""

from datetime import datetime

from sqlalchemy.orm import Session

from app.persistencia.modelos import Reserva


# RF-400 (SPEC-005): programar el recordatorio de la reserva en la misma transacción. Vacía en el Inc 3.
def programar_recordatorio(sesion: Session, reserva: Reserva, ahora: datetime) -> None:
    return None


# RF-402 (SPEC-005): anular el recordatorio Programado de una reserva cancelada o modificada.
# Vacía en el Inc 4 (ARQ-001 12E, nota de dependencia).
def anular_recordatorio(sesion: Session, reserva: Reserva, ahora: datetime) -> None:
    return None
