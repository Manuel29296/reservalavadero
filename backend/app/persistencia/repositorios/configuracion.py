"""COMP-009. Acceso a datos de la configuración del lavadero (SPEC-002, ARQ-001 12A).

Todas las consultas filtran por lavadero_id (BR-101: la configuración de cada lavadero
está separada de la de los demás).
"""

from datetime import datetime

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.dominio.configuracion import Tramo
from app.dominio.disponibilidad import IntervaloReserva
from app.persistencia.modelos import HorarioDia


# ---------------------------------------------------------------- horario (HU-100)


def horario_del_lavadero(sesion: Session, lavadero_id: int) -> dict[int, Tramo]:
    filas = sesion.scalars(
        select(HorarioDia).where(HorarioDia.lavadero_id == lavadero_id).order_by(HorarioDia.dia_semana)
    ).all()
    return {f.dia_semana: Tramo(f.apertura, f.cierre) for f in filas}


# RF-101, BR-103: el horario nuevo reemplaza completo al anterior (los días ausentes quedan cerrados).
def reemplazar_horario(sesion: Session, lavadero_id: int, horario: dict[int, Tramo]) -> None:
    sesion.execute(delete(HorarioDia).where(HorarioDia.lavadero_id == lavadero_id))
    sesion.add_all(
        HorarioDia(lavadero_id=lavadero_id, dia_semana=dia, apertura=t.apertura, cierre=t.cierre)
        for dia, t in sorted(horario.items())
    )
    sesion.flush()


# ---------------------------------------------------------------- reservas futuras (RF-111)


# RF-111, BR-107. DEC-552: la tabla reserva llega en el Inc 3 (SPEC-003). Hasta entonces no hay
# reservas futuras activas y la lista es vacía; en el Inc 3 esta función consulta la tabla
# reserva (estado activo e inicio posterior a ahora) sin cambiar a quienes la llaman.
def reservas_futuras_activas(
    sesion: Session, lavadero_id: int, ahora: datetime
) -> list[IntervaloReserva]:
    return []
