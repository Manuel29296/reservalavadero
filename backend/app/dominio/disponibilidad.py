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


# RF-111, BR-107 a, DEC-105, DEC-110, DEC-115, AC-109: con los puestos Activos que quedarían,
# ¿cuántas reservas futuras activas habría que cancelar o mover como mínimo para que en ningún
# instante haya más reservas simultáneas que puestos? Devuelve esa cantidad y la lista de
# reservas en conflicto (las que se cruzan en algún instante con exceso), entre las cuales basta
# cancelar o mover la cantidad indicada. Intervalos [inicio, fin): 9:00-10:00 y 10:00-11:00 no se cruzan.
def exceso_de_capacidad(
    reservas: list[IntervaloReserva], puestos_activos: int
) -> tuple[int, list[IntervaloReserva]]:
    ordenadas = sorted(reservas, key=lambda r: (r.inicio, r.fin, r.reserva_id))

    # Cantidad mínima (algoritmo voraz): se recorren por hora de inicio; cuando hay más reservas
    # simultáneas que puestos, se quita la que termina más tarde, que es la que más estorba.
    cantidad = 0
    en_curso: list[IntervaloReserva] = []
    for reserva in ordenadas:
        en_curso = [r for r in en_curso if r.fin > reserva.inicio]
        en_curso.append(reserva)
        if len(en_curso) > puestos_activos:
            en_curso.remove(max(en_curso, key=lambda r: (r.fin, r.inicio, r.reserva_id)))
            cantidad += 1

    # Lista: reservas que contienen algún instante con más reservas simultáneas que puestos.
    # Basta mirar los instantes en que empieza alguna reserva, porque ahí sube la ocupación.
    def ocupacion(instante: datetime) -> int:
        return sum(1 for r in ordenadas if r.inicio <= instante < r.fin)

    conflicto = [
        r
        for r in ordenadas
        if any(r.inicio <= otra.inicio < r.fin and ocupacion(otra.inicio) > puestos_activos for otra in ordenadas)
    ]
    return cantidad, conflicto
