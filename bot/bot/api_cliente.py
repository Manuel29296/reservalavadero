"""Cliente HTTP del backend (ADR-006, ARQ-001 12B).

Envía siempre X-Clave-Servicio y X-Telegram-Id (numérico). Nombre y alias
viajan solo en el cuerpo JSON. Espera cada respuesta como máximo 20 segundos.
"""

from typing import Any

import httpx

TIEMPO_MAXIMO_S = 20.0


class ApiNoDisponible(Exception):
    """El backend no respondió a tiempo o no se pudo conectar (ADR-009)."""


class ClienteApi:
    def __init__(self, url_base: str, clave_servicio: str):
        self._http = httpx.AsyncClient(base_url=url_base, timeout=TIEMPO_MAXIMO_S)
        self._clave = clave_servicio

    def __repr__(self) -> str:
        return "ClienteApi(clave=***)"

    async def solicitar(
        self,
        metodo: str,
        ruta: str,
        telegram_id: int,
        json: dict[str, Any] | None = None,
        params: dict[str, Any] | None = None,
    ) -> httpx.Response:
        try:
            return await self._http.request(
                metodo,
                ruta,
                json=json,
                params=params,
                headers={"X-Clave-Servicio": self._clave, "X-Telegram-Id": str(int(telegram_id))},
            )
        except httpx.HTTPError as error:
            raise ApiNoDisponible(type(error).__name__) from None

    async def cerrar(self) -> None:
        await self._http.aclose()
