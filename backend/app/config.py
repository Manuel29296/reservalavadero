"""Lectura de variables de entorno (ARQ-001 12D).

Los secretos (clave de servicio y token de Telegram) nunca se imprimen:
los campos se excluyen de repr para que no aparezcan en registros ni errores.
"""

import os
from dataclasses import dataclass, field
from functools import lru_cache


class ConfiguracionIncompleta(RuntimeError):
    pass


def _obligatoria(nombre: str) -> str:
    valor = os.environ.get(nombre, "").strip()
    if not valor:
        raise ConfiguracionIncompleta(f"Falta la variable de entorno {nombre} (ver .env.example)")
    return valor


@dataclass(frozen=True)
class Configuracion:
    database_url: str = field(repr=False)
    api_clave_servicio: str = field(repr=False)
    telegram_token: str = field(repr=False, default="")
    # RF-017, TQ-006: usuario público del bot (sin @) para armar https://t.me/<usuario>?start=LAV-XXXXXX.
    # Opcional (DEC-549): si falta, la API no arma el enlace y el bot lo completa con su propio usuario.
    telegram_bot_usuario: str = ""


@lru_cache
def obtener_configuracion() -> Configuracion:
    return Configuracion(
        database_url=_obligatoria("DATABASE_URL"),
        api_clave_servicio=_obligatoria("API_CLAVE_SERVICIO"),
        telegram_token=os.environ.get("TELEGRAM_TOKEN", "").strip(),
        telegram_bot_usuario=os.environ.get("TELEGRAM_BOT_USUARIO", "").strip().lstrip("@"),
    )
