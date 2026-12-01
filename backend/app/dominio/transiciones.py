"""COMP-005. Estados de la reserva y transiciones de la atención (SPEC-004 BR-306, BR-307). Regla pura.

- Confirmada a En atención solo si inicio <= ahora < fin (DEC-301).
- Confirmada a Finalizada y Confirmada a No asistió si ahora >= inicio, sin límite después del fin.
- En atención a Finalizada en cualquier momento.
- Finalizada, No asistió y Cancelada son finales (DEC-300). Confirmada a Cancelada no es una
  transición de la atención: la hacen el cliente o el administrador (BR-301, BR-305).
- "En curso" y "Confirmada, sin atención registrada" son condiciones de tiempo, no estados.
"""

from datetime import datetime

from app.reloj import truncar_minuto

CONFIRMADA = "Confirmada"
EN_ATENCION = "En atención"
FINALIZADA = "Finalizada"
NO_ASISTIO = "No asistió"
CANCELADA = "Cancelada"
ESTADOS_DE_ATENCION = (EN_ATENCION, FINALIZADA, NO_ASISTIO)
# BR-313: pasar a Finalizada o a No asistió pide confirmación; pasar a En atención no.
CON_CONFIRMACION = (FINALIZADA, NO_ASISTIO)

NO_PERMITIDA = "no_permitida"
AUN_NO_EMPIEZA = "aun_no_empieza"
YA_TERMINO = "ya_termino"


# BR-307, AC-318, AC-319, AC-320: motivo del rechazo o None si la transición se permite.
def motivo_transicion(actual: str, nuevo: str, inicio: datetime, fin: datetime, ahora: datetime) -> str | None:
    ahora = truncar_minuto(ahora)
    if actual == CONFIRMADA and nuevo == EN_ATENCION:
        if ahora < inicio:
            return AUN_NO_EMPIEZA
        return YA_TERMINO if ahora >= fin else None
    if actual == CONFIRMADA and nuevo in (FINALIZADA, NO_ASISTIO):
        return AUN_NO_EMPIEZA if ahora < inicio else None
    if actual == EN_ATENCION and nuevo == FINALIZADA:
        return None
    return NO_PERMITIDA


# BR-306, DEC-300, AC-321: estado que se muestra en la agenda y el historial.
def estado_visible(estado: str, fin: datetime, ahora: datetime) -> str:
    if estado == CONFIRMADA and fin <= ahora:
        return "Confirmada, sin atención registrada"
    return estado
