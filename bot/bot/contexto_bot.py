"""Presentación común a todas las respuestas del bot (DEC-579, DEC-580). No cambia la API.

BotConContexto envuelve el envío y la edición de mensajes de texto de Telegram:
1. DEC-579 (BR-019): cada mensaje empieza con «📍 <Lavadero> · 👤 <Rol>», con el lavadero y el rol que
   la API dice que la persona tiene elegidos en ese momento (GET /v1/yo). Así lo llevan también los
   avisos sueltos, el historial, la agenda y los reportes, sin tocar cada handler.
2. DEC-580: el bot recuerda los mensajes con botones que mostró a cada persona y el contexto de cada
   uno; cuando el contexto cambia (otro lavadero u otro rol), les quita los botones, para que no se
   pueda tocar el menú de otro rol.

Si la API no responde o la persona no está registrada (BR-001), el mensaje sale tal cual.
"""

import logging
import re
from typing import Any

from telegram import InlineKeyboardMarkup
from telegram.error import TelegramError
from telegram.ext import ExtBot

from bot import textos
from bot.api_cliente import ApiNoDisponible, ClienteApi

_log = logging.getLogger("bot")

# Línea de encabezado de contexto: «📍 Lavadero · 👤 Rol» (textos.encabezado).
_LINEA_ENCABEZADO = re.compile(r"^📍 .+ · 👤 .+$")
MAXIMO_MENUS_RECORDADOS = 40  # por persona; los más viejos dejan de seguirse


def con_encabezado(texto: str, encabezado: str) -> str:
    """Deja el encabezado como primera línea; si el texto ya traía uno (menús, resultados con menú),
    lo reemplaza para que no quede repetido ni en medio del mensaje."""
    lineas = [linea for linea in texto.split("\n") if not _LINEA_ENCABEZADO.match(linea)]
    while lineas and not lineas[0].strip():
        lineas.pop(0)
    return "\n".join([encabezado, *lineas])


class BotConContexto(ExtBot):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self._api: ClienteApi | None = None
        # chat_id -> [(message_id, contexto)] de los mensajes con botones que siguen activos.
        self._menus: dict[int, list[tuple[int, Any]]] = {}
        self._ultimo_contexto: dict[int, tuple[str, Any]] = {}

    def usar_api(self, api: ClienteApi) -> None:
        self._api = api

    async def _contexto_de(self, chat_id: Any) -> tuple[str | None, Any]:
        """(encabezado, clave de contexto). (None, None) si no se puede saber (BR-001, API caída):
        entonces no se agrega encabezado y tampoco se quitan botones."""
        if self._api is None or not isinstance(chat_id, int):
            return None, None
        try:
            respuesta = await self._api.solicitar("GET", "/v1/yo", chat_id)
        except ApiNoDisponible:
            return self._ultimo_contexto.get(chat_id, (None, None))
        if respuesta.status_code != 200:
            return None, None
        yo = respuesta.json()
        eleccion = yo.get("eleccion")
        clave = (eleccion["lavadero_id"], eleccion["rol"]) if eleccion else "sin_eleccion"
        resultado = (textos.cabecera(yo), clave)
        self._ultimo_contexto[chat_id] = resultado
        return resultado

    async def _quitar_menus_de_otro_contexto(self, chat_id: Any, clave: Any, conservar: int | None) -> None:
        """DEC-580: edita los mensajes de otro contexto para quitarles los botones."""
        if clave is None:
            return
        vigentes = []
        for message_id, clave_menu in self._menus.get(chat_id, []):
            if clave_menu == clave or message_id == conservar:
                vigentes.append((message_id, clave_menu))
                continue
            try:
                await super().edit_message_reply_markup(chat_id=chat_id, message_id=message_id, reply_markup=None)
            except TelegramError as error:  # ya sin botones, borrado o muy viejo: no importa
                _log.debug("No se quitaron los botones de un menú anterior: %s", type(error).__name__)
        if chat_id in self._menus:
            self._menus[chat_id] = vigentes

    def _recordar(self, chat_id: Any, message_id: int, clave: Any, reply_markup: Any) -> None:
        if clave is None or not isinstance(chat_id, int):
            return
        lista = [m for m in self._menus.get(chat_id, []) if m[0] != message_id]
        if isinstance(reply_markup, InlineKeyboardMarkup) and reply_markup.inline_keyboard:
            lista.append((message_id, clave))
        self._menus[chat_id] = lista[-MAXIMO_MENUS_RECORDADOS:]

    async def send_message(self, chat_id, text, *args, **kwargs):  # type: ignore[override]
        encabezado, clave = await self._contexto_de(chat_id)
        if encabezado is not None and isinstance(text, str):
            text = con_encabezado(text, encabezado)
        await self._quitar_menus_de_otro_contexto(chat_id, clave, conservar=None)
        mensaje = await super().send_message(chat_id, text, *args, **kwargs)
        self._recordar(chat_id, mensaje.message_id, clave, kwargs.get("reply_markup"))
        return mensaje

    async def edit_message_text(self, text, chat_id=None, message_id=None, *args, **kwargs):  # type: ignore[override]
        encabezado, clave = await self._contexto_de(chat_id)
        if encabezado is not None and isinstance(text, str):
            text = con_encabezado(text, encabezado)
        await self._quitar_menus_de_otro_contexto(chat_id, clave, conservar=message_id)
        resultado = await super().edit_message_text(text, chat_id, message_id, *args, **kwargs)
        if message_id is not None:
            self._recordar(chat_id, message_id, clave, kwargs.get("reply_markup"))
        return resultado
