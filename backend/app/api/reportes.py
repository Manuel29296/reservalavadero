"""COMP-002. Endpoint único de reportes (SPEC-005; ARQ-001 12B, decisión H-14).

Cada ruta nueva se clasifica en app/api/operaciones.py (DEC-548).
"""

from typing import Any

from fastapi import APIRouter

from app.api.dependencias import RelojActual, SesionBD, UsuarioRegistrado
from app.servicios import reportes

router = APIRouter(tags=["reportes"])


# RF-403 a RF-409. Rol: administrador con lavadero Activo. Entrada: rango opcional
# "DD/MM/AAAA DD/MM/AAAA" sin interpretar. Salida: texto del reporte con el rango usado; para
# clientes, hasta 20 clientes con su id (para abrir su historial) e indicación de más.
# Errores: 404 "tipo_reporte_invalido" (después de la guardia); 409 "lavadero_no_activo";
# 422 "rango_invalido" con el motivo de BR-407.
@router.get("/lavaderos/{lavadero_id}/reportes/{tipo}")
def consultar_reporte(
    lavadero_id: int, tipo: str, usuario: UsuarioRegistrado, sesion: SesionBD, reloj: RelojActual,
    rango: str | None = None,
) -> dict[str, Any]:
    return reportes.reporte(sesion, reloj, usuario, lavadero_id=lavadero_id, tipo=tipo, rango=rango)
