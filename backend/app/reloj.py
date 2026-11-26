"""COMP-011. Reloj inyectable y zona horaria (ADR-007).

Los instantes se manejan en UTC (timestamptz) y se convierten a America/Bogota
solo en los bordes. Las comparaciones "al minuto" usan truncar_minuto(ahora).
"""

from datetime import datetime, timezone
from typing import Protocol
from zoneinfo import ZoneInfo

ZONA_BOGOTA = ZoneInfo("America/Bogota")


class Reloj(Protocol):
    def ahora(self) -> datetime:
        """Instante actual, con zona UTC."""
        ...


class RelojSistema:
    def ahora(self) -> datetime:
        return datetime.now(timezone.utc)


class RelojFijo:
    """Reloj para pruebas: devuelve siempre el instante fijado (convertido a UTC)."""

    def __init__(self, instante: datetime):
        self.fijar(instante)

    def fijar(self, instante: datetime) -> None:
        if instante.tzinfo is None:
            raise ValueError("El instante del reloj fijo debe tener zona horaria")
        self._instante = instante.astimezone(timezone.utc)

    def ahora(self) -> datetime:
        return self._instante


def truncar_minuto(instante: datetime) -> datetime:
    return instante.replace(second=0, microsecond=0)


def a_bogota(instante: datetime) -> datetime:
    return instante.astimezone(ZONA_BOGOTA)
