"""COMP-012. Registro de auditoría (RF-013, BR-006).

Se escribe dentro de la misma transacción que la acción registrada,
para que no quede una acción sin registro ni un registro sin acción.
"""

from datetime import datetime
from typing import Any

from sqlalchemy.orm import Session

from app.persistencia.modelos import RegistroAuditoria


# BR-006
def registrar(
    sesion: Session,
    *,
    accion: str,
    ahora: datetime,
    responsable_id: int | None,
    lavadero_id: int | None = None,
    entidad: str | None = None,
    entidad_id: int | None = None,
    datos: dict[str, Any] | None = None,
) -> RegistroAuditoria:
    if datos and "telefono" in datos:
        raise ValueError("La auditoría no guarda teléfonos (ARQ-001 12A)")
    registro = RegistroAuditoria(
        accion=accion,
        creado_en=ahora,
        responsable_id=responsable_id,
        lavadero_id=lavadero_id,
        entidad=entidad,
        entidad_id=entidad_id,
        datos=datos,
    )
    sesion.add(registro)
    return registro
