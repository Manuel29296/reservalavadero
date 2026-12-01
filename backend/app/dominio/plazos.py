"""COMP-005. Plazo del cliente para modificar o cancelar (SPEC-004 BR-301). Regla pura.

- Solo una reserva Confirmada se modifica o cancela; en otro estado se indica el estado actual.
- Una reserva que ya empezó (ahora >= inicio) nunca se modifica ni se cancela (DEC-303).
- Dentro de plazo si ahora <= inicio - plazo (borde incluido, DEC-303), con el plazo vigente al
  confirmar (DEC-311), comparando al minuto (ADR-007).
"""

from datetime import datetime, timedelta

from app.reloj import truncar_minuto

ESTADO_CONFIRMADA = "Confirmada"
OTRO_ESTADO = "estado_no_permite"
INICIADA = "reserva_iniciada"
FUERA_DE_PLAZO = "fuera_de_plazo"


def hora_limite(inicio: datetime, plazo_h: int) -> datetime:
    """BR-301: inicio - plazo."""
    return inicio - timedelta(hours=plazo_h)


# BR-301, CL-300, AC-303: motivo del rechazo o None si el cliente puede modificar o cancelar.
def motivo_cliente(estado: str, inicio: datetime, ahora: datetime, plazo_h: int) -> str | None:
    if estado != ESTADO_CONFIRMADA:
        return OTRO_ESTADO
    ahora = truncar_minuto(ahora)
    if ahora >= inicio:
        return INICIADA
    if ahora > hora_limite(inicio, plazo_h):
        return FUERA_DE_PLAZO
    return None


# BR-305, AC-313, AC-314: el administrador cancela sin plazo, solo Confirmadas no iniciadas.
def motivo_lavadero(estado: str, inicio: datetime, ahora: datetime) -> str | None:
    if estado != ESTADO_CONFIRMADA:
        return OTRO_ESTADO
    if truncar_minuto(ahora) >= inicio:
        return INICIADA
    return None
