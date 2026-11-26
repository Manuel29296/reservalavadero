"""COMP-010. Envío de mensajes iniciados por el sistema (ADR-008).

Se llama siempre después del commit y fuera de la transacción, con tiempo
máximo de 10 segundos y un solo intento. El token nunca se registra: la URL
que lo contiene no se imprime y el registro de httpx se limita a advertencias.
"""

import logging
from typing import Protocol

import httpx

TIEMPO_MAXIMO_S = 10.0

logging.getLogger("httpx").setLevel(logging.WARNING)
_log = logging.getLogger(__name__)


class Notificador(Protocol):
    def enviar(self, telegram_id: int, texto: str) -> bool:
        """Envía un mensaje; devuelve True si Telegram lo aceptó."""
        ...


class NotificadorTelegram:
    def __init__(self, token: str):
        self._token = token

    def __repr__(self) -> str:
        return "NotificadorTelegram(token=***)"

    def enviar(self, telegram_id: int, texto: str) -> bool:
        if not self._token:
            _log.warning("TELEGRAM_TOKEN no configurado; no se envía el mensaje")
            return False
        try:
            respuesta = httpx.post(
                f"https://api.telegram.org/bot{self._token}/sendMessage",
                json={"chat_id": telegram_id, "text": texto},
                timeout=TIEMPO_MAXIMO_S,
            )
        except httpx.HTTPError as error:
            # Solo el tipo de error: el mensaje de httpx puede incluir la URL con el token.
            _log.warning("Envío a Telegram fallido: %s", type(error).__name__)
            return False
        if respuesta.status_code != 200:
            _log.warning("Telegram rechazó el envío: HTTP %s", respuesta.status_code)
            return False
        return True


class NotificadorFalso:
    """Para pruebas: guarda los mensajes en memoria y puede simular fallos."""

    def __init__(self, falla: bool = False):
        self.enviados: list[tuple[int, str]] = []
        self.falla = falla

    def enviar(self, telegram_id: int, texto: str) -> bool:
        if self.falla:
            return False
        self.enviados.append((telegram_id, texto))
        return True
