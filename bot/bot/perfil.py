"""Seguimiento de nombre y alias enviados al backend (TQ-012 respondida, ADR-006).

El bot llama a PUT /v1/yo/perfil cuando nombre o alias cambian en Telegram
respecto a lo último que envió y la primera vez que ve al usuario después de
arrancar. Este registro vive en memoria: al reiniciar el bot se vacía, y así
la primera vez tras arrancar siempre se envía.
"""

_ultimos_enviados: dict[int, tuple[str, str | None]] = {}


def necesita_actualizar(telegram_id: int, nombre: str, alias: str | None) -> bool:
    return _ultimos_enviados.get(telegram_id) != (nombre, alias)


def marcar_enviado(telegram_id: int, nombre: str, alias: str | None) -> None:
    _ultimos_enviados[telegram_id] = (nombre, alias)


def olvidar_todo() -> None:
    """Para pruebas: simula un reinicio del bot."""
    _ultimos_enviados.clear()
