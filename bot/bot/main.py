"""Aplicación del bot en polling (ARQ-001 12D, ADR-003).

Espera larga de 5 segundos; llamadas a Telegram de máximo 10 segundos.
Los handlers de cada HU se registran en registrar_handlers().
"""

import logging
import os
import sys

from telegram.ext import Application, ApplicationBuilder, ContextTypes
from telegram.request import HTTPXRequest

from bot.api_cliente import ClienteApi
from bot.contexto_bot import BotConContexto
from bot.handlers import agenda, configuracion, gestion, inicio, lavadero, reportes, reservas

ESPERA_LARGA_S = 5
TIEMPO_TELEGRAM_S = 10

logging.basicConfig(format="%(asctime)s %(levelname)s [%(name)s] %(message)s", level=logging.INFO)
# httpx registra la URL de cada solicitud, que incluye el token del bot: solo advertencias.
logging.getLogger("httpx").setLevel(logging.WARNING)
_log = logging.getLogger("bot")


def _variable(nombre: str) -> str:
    valor = os.environ.get(nombre, "").strip()
    if not valor:
        _log.error("Falta la variable de entorno %s (ver .env.example)", nombre)
        sys.exit(1)
    return valor


def registrar_handlers(aplicacion: Application) -> None:
    """Handlers por HU. Cada HU que atiende una opción del menú la agrega a
    teclados.OPCIONES_IMPLEMENTADAS al registrar su handler "op:<codigo>" (DEC-506)."""
    inicio.registrar(aplicacion)  # HU-001 y HU-008
    lavadero.registrar(aplicacion)  # HU-003, HU-002, HU-004, HU-005 y HU-007
    configuracion.registrar(aplicacion)  # SPEC-002: HU-100 a HU-107
    reservas.registrar(aplicacion)  # SPEC-003: HU-200 a HU-205
    gestion.registrar(aplicacion)  # SPEC-004: HU-300 y HU-301
    agenda.registrar(aplicacion)  # SPEC-004: HU-302 a HU-305
    reportes.registrar(aplicacion)  # SPEC-005: HU-402 a HU-406


async def _al_iniciar(aplicacion: Application) -> None:
    yo = await aplicacion.bot.get_me()
    _log.info("Bot conectado a Telegram como @%s", yo.username)


async def _al_detener(aplicacion: Application) -> None:
    await aplicacion.bot_data["api"].cerrar()


async def _manejar_error(_: object, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    # Solo el tipo: el detalle podría incluir datos del usuario o la URL con el token.
    _log.error("Error no controlado: %s", type(contexto.error).__name__)


def construir_aplicacion() -> Application:
    token = _variable("TELEGRAM_TOKEN")
    api = ClienteApi(_variable("API_URL"), _variable("API_CLAVE_SERVICIO"))
    # DEC-579 y DEC-580: BotConContexto agrega el encabezado de contexto a cada mensaje y quita los
    # botones de los menús de otro lavadero o rol. Los tiempos son los mismos de antes (10 s).
    tiempos = {
        "connect_timeout": TIEMPO_TELEGRAM_S,
        "read_timeout": TIEMPO_TELEGRAM_S,
        "write_timeout": TIEMPO_TELEGRAM_S,
    }
    bot = BotConContexto(
        token,
        request=HTTPXRequest(connection_pool_size=256, **tiempos),
        get_updates_request=HTTPXRequest(connection_pool_size=1, **tiempos),
    )
    bot.usar_api(api)
    aplicacion = (
        ApplicationBuilder().bot(bot).post_init(_al_iniciar).post_shutdown(_al_detener).build()
    )
    aplicacion.bot_data["api"] = api
    aplicacion.add_error_handler(_manejar_error)
    registrar_handlers(aplicacion)
    return aplicacion


def main() -> None:
    construir_aplicacion().run_polling(timeout=ESPERA_LARGA_S)


if __name__ == "__main__":
    main()
