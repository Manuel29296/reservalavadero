"""COMP-008. Reglas puras de los reportes (SPEC-005 BR-407 a BR-411, BR-414). Sin base de datos.

Cada reserva llega como FilaReporte con la fecha de su hora de inicio vigente en Bogotá (DEC-408).
"""

import re
from calendar import monthrange
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal

MAXIMO_DIAS = 31  # DEC-419
TOPE_CLIENTES = 20  # BR-414
_FECHA = re.compile(r"^(\d{2})/(\d{2})/(\d{4})$")


class RangoInvalido(Exception):
    def __init__(self, motivo: str):
        super().__init__(motivo)
        self.motivo = motivo


@dataclass(frozen=True)
class FilaReporte:
    reserva_id: int
    fecha_local: date
    fin: datetime
    estado: str
    cancelado_por: str | None
    servicio: str
    duracion_min: int
    precio: int
    cliente_id: int


def _fecha(texto: str) -> date:
    coincide = _FECHA.match(texto)
    if not coincide:
        raise RangoInvalido("fecha mal escrita; use DD/MM/AAAA")
    dia, mes, anio = (int(x) for x in coincide.groups())
    try:
        return date(anio, mes, dia)
    except ValueError:
        raise RangoInvalido("fecha mal escrita; use DD/MM/AAAA") from None


# BR-407, DEC-408, DEC-419, AC-413, AC-414, AC-424: rango del reporte.
def interpretar_rango(texto: str | None, hoy: date) -> tuple[date, date]:
    partes = (texto or "").split()
    if not partes:
        return hoy.replace(day=1), hoy.replace(day=monthrange(hoy.year, hoy.month)[1])  # mes actual
    if len(partes) != 2:
        raise RangoInvalido("se requieren dos fechas, inicial y final")
    desde, hasta = _fecha(partes[0]), _fecha(partes[1])
    if desde > hasta:
        raise RangoInvalido("la fecha inicial es posterior a la final")
    if (hasta - desde).days + 1 > MAXIMO_DIAS:
        raise RangoInvalido("el rango máximo es de 31 días")
    return desde, hasta


def _cancelada(f: FilaReporte) -> bool:
    return f.estado == "Cancelada"


# BR-408, DEC-409: una cantidad por estado (incluidos los que tienen 0).
def estados(filas: list[FilaReporte], ahora: datetime) -> dict[str, int]:
    def contar(condicion) -> int:
        return sum(1 for f in filas if condicion(f))

    return {
        "Confirmada": contar(lambda f: f.estado == "Confirmada" and f.fin > ahora),
        "Confirmada sin atención registrada": contar(lambda f: f.estado == "Confirmada" and f.fin <= ahora),
        "En atención": contar(lambda f: f.estado == "En atención"),
        "Finalizada": contar(lambda f: f.estado == "Finalizada"),
        "No asistió": contar(lambda f: f.estado == "No asistió"),
        "Cancelada por el cliente": contar(lambda f: _cancelada(f) and f.cancelado_por == "cliente"),
        "Cancelada por el lavadero": contar(lambda f: _cancelada(f) and f.cancelado_por == "lavadero"),
        "Total Canceladas": contar(_cancelada),
    }


# BR-409, DEC-412: suma del precio guardado de las Finalizadas.
def valor_finalizados(filas: list[FilaReporte]) -> int:
    return sum(f.precio for f in filas if f.estado == "Finalizada")


# BR-410, DEC-410: reservas no Canceladas por servicio, de mayor a menor y, en empate, alfabético.
def servicios_mas_pedidos(filas: list[FilaReporte]) -> list[tuple[str, int]]:
    cuenta: dict[str, int] = {}
    for f in filas:
        if not _cancelada(f):
            cuenta[f.servicio] = cuenta.get(f.servicio, 0) + 1
    return sorted(cuenta.items(), key=lambda par: (-par[1], par[0].casefold()))


def porcentaje(parte: float, total: float) -> int:
    """DEC-414: al entero más cercano, 0,5 hacia arriba."""
    return int((Decimal(str(parte)) * 100 / Decimal(str(total))).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


# BR-411, DEC-411, AC-417, AC-418: por día del rango, % o "cerrado" con la configuración vigente.
def ocupacion(
    filas: list[FilaReporte], desde: date, hasta: date, minutos_abierto: dict[int, int], puestos_activos: int
) -> list[tuple[date, int | None]]:
    resultado = []
    dia = desde
    while dia <= hasta:
        abierto = minutos_abierto.get(dia.weekday())
        if abierto is None:
            resultado.append((dia, None))  # cerrado
        else:
            reservados = sum(f.duracion_min for f in filas if f.fecha_local == dia and not _cancelada(f))
            resultado.append((dia, porcentaje(reservados, abierto * puestos_activos)))
        dia += timedelta(days=1)
    return resultado


@dataclass
class FilaCliente:
    cliente_id: int
    nombre: str
    telefono: str | None
    finalizadas: int = 0
    no_asistio: int = 0
    canceladas_cliente: int = 0
    valor: int = 0


# BR-414, DEC-423, DEC-430: clientes con al menos una reserva no Cancelada en el rango.
def clientes(filas: list[FilaReporte], datos: dict[int, tuple[str, str | None]]) -> tuple[list[FilaCliente], bool]:
    con_activa = {f.cliente_id for f in filas if not _cancelada(f)}
    por_cliente = {cid: FilaCliente(cid, *datos[cid]) for cid in con_activa}
    for f in filas:
        c = por_cliente.get(f.cliente_id)
        if c is None:
            continue
        if f.estado == "Finalizada":
            c.finalizadas += 1
            c.valor += f.precio
        elif f.estado == "No asistió":
            c.no_asistio += 1
        elif _cancelada(f) and f.cancelado_por == "cliente":
            c.canceladas_cliente += 1
    ordenados = sorted(por_cliente.values(), key=lambda c: (-c.finalizadas, -c.valor, c.nombre.casefold()))
    return ordenados[:TOPE_CLIENTES], len(ordenados) > TOPE_CLIENTES
