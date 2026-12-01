"""COMP-005 (parte del Inc 2). Reglas puras de horario y ocupación, sin base de datos.

ARQ-001 12E: RF-111 y BR-107 se implementan en el Inc 2 con estas funciones puras y se prueban
con reservas reales en el Inc 3. Las reservas llegan como intervalos [inicio, fin) con zona
horaria; el horario es de hora local de Bogotá (ADR-007).
"""

from dataclasses import dataclass
from datetime import datetime, timedelta

from app.dominio.configuracion import Tramo
from app.reloj import a_bogota


@dataclass(frozen=True)
class IntervaloReserva:
    """Reserva futura activa vista como intervalo [inicio, fin), con zona horaria."""

    reserva_id: int
    inicio: datetime
    fin: datetime


# BR-103, DEC-101, DEC-116: el servicio se reserva dentro del horario y termina a más tardar
# a la hora de cierre; los días sin tramo son cerrados.
def dentro_del_horario(inicio: datetime, fin: datetime, horario: dict[int, Tramo]) -> bool:
    inicio_local, fin_local = a_bogota(inicio), a_bogota(fin)
    tramo = horario.get(inicio_local.weekday())
    if tramo is None:
        return False  # día cerrado
    if fin_local.date() != inicio_local.date():
        return False  # termina otro día: pasa del cierre
    return tramo.apertura <= inicio_local.time() and fin_local.time() <= tramo.cierre


# BR-103, AC-116 c: con un servicio de 60 minutos y cierre a las 17:00, solo puede iniciar
# a las 16:00 o antes. Las franjas las calcula SPEC-003; aquí solo se verifica la regla.
def puede_iniciar(inicio: datetime, duracion_min: int, horario: dict[int, Tramo]) -> bool:
    return dentro_del_horario(inicio, inicio + timedelta(minutes=duracion_min), horario)


# RF-111, BR-107 b, DEC-114, DEC-116: reservas futuras activas que quedarían total o
# parcialmente fuera del nuevo horario. La cantidad es el número de reservas de la lista.
def reservas_fuera_de_horario(
    reservas: list[IntervaloReserva], horario: dict[int, Tramo]
) -> list[IntervaloReserva]:
    fuera = [r for r in reservas if not dentro_del_horario(r.inicio, r.fin, horario)]
    return sorted(fuera, key=lambda r: (r.inicio, r.reserva_id))
