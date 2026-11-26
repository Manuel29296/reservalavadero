"""COMP-002. Traducción de errores de dominio a JSON (ARQ-001 12B).

Formato de respuesta: {"codigo": str, "mensaje": str, "datos": dict}.
"""

from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class ErrorDominio(Exception):
    """Error de negocio o de permisos que la API devuelve con un código estable."""

    def __init__(
        self,
        estado_http: int,
        codigo: str,
        mensaje: str = "",
        datos: dict[str, Any] | None = None,
    ):
        super().__init__(codigo)
        self.estado_http = estado_http
        self.codigo = codigo
        self.mensaje = mensaje
        self.datos = datos or {}


async def _manejar_error_dominio(_: Request, error: ErrorDominio) -> JSONResponse:
    return JSONResponse(
        status_code=error.estado_http,
        content={"codigo": error.codigo, "mensaje": error.mensaje, "datos": error.datos},
    )


def registrar_manejadores(app: FastAPI) -> None:
    app.add_exception_handler(ErrorDominio, _manejar_error_dominio)  # type: ignore[arg-type]
