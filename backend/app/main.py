"""Punto de entrada de la API (ARQ-001 12D).

Todas las rutas de negocio cuelgan del router /v1, que exige la clave de
servicio (ADR-006). Los routers de cada módulo se agregan con sus HU.
El programador de recordatorios (Inc 5) arranca y se detiene con la aplicación real; las
pruebas usan crear_app() sin programador y llaman a recordatorios.procesar() con reloj fijo.
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import APIRouter, Depends, FastAPI

from app.api import atencion, configuracion, identidad, reportes, reservas
from app.api.dependencias import verificar_clave_servicio
from app.api.errores import registrar_manejadores


@asynccontextmanager
async def _con_programador(_: FastAPI) -> AsyncIterator[None]:
    from app.programador import crear_programador

    programador = crear_programador()
    programador.start()
    try:
        yield
    finally:
        programador.shutdown(wait=False)


def crear_app(con_programador: bool = False) -> FastAPI:
    app = FastAPI(
        title="ReservaLavadero API", version="0.1.0", lifespan=_con_programador if con_programador else None
    )
    registrar_manejadores(app)

    v1 = APIRouter(prefix="/v1", dependencies=[Depends(verificar_clave_servicio)])
    v1.include_router(identidad.router)
    v1.include_router(configuracion.router)  # Inc 2 (SPEC-002)
    v1.include_router(reservas.router)  # Inc 3 (SPEC-003)
    v1.include_router(atencion.router)  # Inc 4 (SPEC-004 y SPEC-005 RF-410)
    v1.include_router(reportes.router)  # Inc 5 (SPEC-005)
    app.include_router(v1)
    return app


app = crear_app(con_programador=True)
