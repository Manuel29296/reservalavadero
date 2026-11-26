"""COMP-002. Dependencias comunes de los endpoints (ADR-006, ARQ-001 12B).

- X-Clave-Servicio: se compara en tiempo constante; si no coincide, 401.
- X-Telegram-Id: debe ser un entero; si no lo es, 422.
- Sesión, reloj y notificador se inyectan para poder reemplazarlos en las pruebas.

El contexto del usuario (registro, elección y vínculos) se agrega con HU-001 y HU-008.
"""

import hmac
from typing import Annotated

from fastapi import Depends, Header

from app.api.errores import ErrorDominio
from app.config import obtener_configuracion
from app.integraciones.telegram import Notificador, NotificadorTelegram
from app.reloj import Reloj, RelojSistema


def verificar_clave_servicio(
    x_clave_servicio: Annotated[str | None, Header(alias="X-Clave-Servicio")] = None,
) -> None:
    esperada = obtener_configuracion().api_clave_servicio.encode()
    recibida = (x_clave_servicio or "").encode()
    if not hmac.compare_digest(recibida, esperada):
        raise ErrorDominio(401, "clave_servicio_invalida")


def obtener_telegram_id(
    x_telegram_id: Annotated[str | None, Header(alias="X-Telegram-Id")] = None,
) -> int:
    valor = (x_telegram_id or "").strip()
    if not (valor.isascii() and valor.isdigit()):
        raise ErrorDominio(
            422,
            "dato_invalido",
            "X-Telegram-Id debe ser numérico",
            {"campo": "X-Telegram-Id"},
        )
    return int(valor)


_reloj_sistema = RelojSistema()


def obtener_reloj() -> Reloj:
    return _reloj_sistema


def obtener_notificador() -> Notificador:
    return NotificadorTelegram(obtener_configuracion().telegram_token)


TelegramId = Annotated[int, Depends(obtener_telegram_id)]
