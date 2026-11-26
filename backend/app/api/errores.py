"""COMP-002. Traducción de errores de dominio a JSON (ARQ-001 12B).

Formato de respuesta: {"codigo": str, "mensaje": str, "datos": dict}.
"""

from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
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


async def _manejar_validacion(_: Request, error: RequestValidationError) -> JSONResponse:
    """422 con el mismo formato que los errores de dominio, indicando el campo (ARQ-001 12B)."""
    errores = error.errors()
    ubicacion = errores[0].get("loc", ()) if errores else ()
    campo = ".".join(str(parte) for parte in ubicacion[1:]) or None
    return JSONResponse(
        status_code=422,
        content={
            "codigo": "dato_invalido",
            "mensaje": f"El dato {campo} no es válido." if campo else "La solicitud no es válida.",
            "datos": {"campo": campo},
        },
    )


def registrar_manejadores(app: FastAPI) -> None:
    app.add_exception_handler(ErrorDominio, _manejar_error_dominio)  # type: ignore[arg-type]
    app.add_exception_handler(RequestValidationError, _manejar_validacion)  # type: ignore[arg-type]
