"""Punto de entrada de la API (ARQ-001 12D).

Todas las rutas de negocio cuelgan del router /v1, que exige la clave de
servicio (ADR-006). Los routers de cada módulo se agregan con sus HU.
El programador de recordatorios se agrega en el Inc 5.
"""

from fastapi import APIRouter, Depends, FastAPI

from app.api import atencion, configuracion, identidad, reservas
from app.api.dependencias import verificar_clave_servicio
from app.api.errores import registrar_manejadores


def crear_app() -> FastAPI:
    app = FastAPI(title="ReservaLavadero API", version="0.1.0")
    registrar_manejadores(app)

    v1 = APIRouter(prefix="/v1", dependencies=[Depends(verificar_clave_servicio)])
    # Los routers de configuración, reservas, atención y reportes se incluyen aquí en sus incrementos.
    v1.include_router(identidad.router)
    v1.include_router(configuracion.router)  # Inc 2 (SPEC-002)
    v1.include_router(reservas.router)  # Inc 3 (SPEC-003)
    v1.include_router(atencion.router)  # Inc 4 (SPEC-004 y SPEC-005 RF-410)
    app.include_router(v1)
    return app


app = crear_app()
