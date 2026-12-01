"""COMP-005. Asignación de puesto y reacomodo de reservas (SPEC-003). Reglas puras, sin base de datos.

- BR-204: la reserva nueva va al primer puesto Activo libre durante todo el servicio, por orden
  de creación del puesto (orden de id).
- BR-205, DEC-207, TQ-009: si ninguno está libre, se pueden reacomodar las reservas del mismo
  lavadero y del mismo día que no han empezado, todo o nada. Orden: por hora de inicio; en empate,
  primero las que conservan un puesto Activo y luego por orden de creación; cada una toma su puesto
  actual si está libre y, si no, el primer puesto Activo libre. Las reservas en curso (inicio <=
  ahora) quedan fijas en su puesto (DEC-213).
- BR-206, DEC-214: al desactivar un puesto se usa el mismo reacomodo con los puestos que quedan.

Como se recorren por hora de inicio, el reacomodo encuentra lugar para todas si y solo si en ningún
instante hay más reservas simultáneas que puestos Activos (BR-203).
"""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Ocupacion:
    """Reserva vista como intervalo [inicio, fin) en un puesto. reserva_id None es la reserva nueva."""

    reserva_id: int | None
    inicio: datetime
    fin: datetime
    puesto_id: int | None
    fija: bool = False  # en curso: no se mueve (BR-205, DEC-213)


def _libre(ocupadas: list[Ocupacion], inicio: datetime, fin: datetime) -> bool:
    # BR-203, DEC-204: fin excluido; 9:00-10:00 y 10:00-11:00 no se cruzan.
    return all(o.fin <= inicio or fin <= o.inicio for o in ocupadas)


# BR-204, AC-207: primer puesto Activo libre durante todo el servicio, sin mover a nadie.
def asignar_directo(
    inicio: datetime, fin: datetime, puestos_activos: list[int], reservas: list[Ocupacion]
) -> int | None:
    for puesto in puestos_activos:
        if _libre([r for r in reservas if r.puesto_id == puesto], inicio, fin):
            return puesto
    return None


# BR-205, TQ-009, AC-208, AC-209, AC-210, AC-231: reparte las reservas del día (y la nueva, si la
# hay) en los puestos Activos. Devuelve {reserva_id: puesto} (la nueva con clave None) o None si
# no caben todas (todo o nada: no se mueve ninguna).
def reacomodar(
    reservas: list[Ocupacion], puestos_activos: list[int], nueva: Ocupacion | None = None
) -> dict[int | None, int] | None:
    activos = set(puestos_activos)
    por_puesto: dict[int, list[Ocupacion]] = {p: [] for p in puestos_activos}
    plan: dict[int | None, int] = {}
    for fija in (r for r in reservas if r.fija):
        por_puesto.setdefault(fija.puesto_id, []).append(fija)
        plan[fija.reserva_id] = fija.puesto_id

    movibles = [r for r in reservas if not r.fija] + ([nueva] if nueva is not None else [])

    def orden(r: Ocupacion) -> tuple:
        creacion = r.reserva_id if r.reserva_id is not None else float("inf")  # la nueva, al final
        return (r.inicio, 0 if r.puesto_id in activos else 1, creacion)

    for reserva in sorted(movibles, key=orden):
        if reserva.puesto_id in activos and _libre(por_puesto[reserva.puesto_id], reserva.inicio, reserva.fin):
            elegido = reserva.puesto_id  # conserva su puesto
        else:
            elegido = next(
                (p for p in puestos_activos if _libre(por_puesto[p], reserva.inicio, reserva.fin)), None
            )
        if elegido is None:
            return None
        por_puesto[elegido].append(reserva)
        plan[reserva.reserva_id] = elegido
    return plan


def movimientos(plan: dict[int | None, int], reservas: list[Ocupacion]) -> dict[int, int]:
    """Reservas existentes que cambian de puesto según el plan: {reserva_id: puesto_nuevo}."""
    return {
        r.reserva_id: plan[r.reserva_id]
        for r in reservas
        if r.reserva_id is not None and plan.get(r.reserva_id, r.puesto_id) != r.puesto_id
    }


# BR-204 y BR-205: puesto de la reserva nueva y reservas que hay que mover, o None si no cabe
# (cupo agotado, BR-210).
def ubicar_nueva(
    inicio: datetime, fin: datetime, puestos_activos: list[int], reservas: list[Ocupacion]
) -> tuple[int, dict[int, int]] | None:
    directo = asignar_directo(inicio, fin, puestos_activos, reservas)
    if directo is not None:
        return directo, {}
    plan = reacomodar(reservas, puestos_activos, Ocupacion(None, inicio, fin, None))
    if plan is None:
        return None
    return plan[None], movimientos(plan, reservas)
