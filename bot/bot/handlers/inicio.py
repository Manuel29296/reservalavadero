"""COMP-001. Inicio: /start, aviso de tratamiento de datos y menú (HU-001, SPEC-001),
y elección de lavadero y rol (HU-008).

El bot no decide nada: pregunta a la API quién es la persona (GET /v1/yo). Si la API
responde "aviso_requerido", muestra el aviso que entrega la API (GET /v1/aviso) y solo
si la persona acepta llama a POST /v1/usuarios. Antes de aceptar no se guarda nada,
ni en la API ni en la memoria del bot (BR-001).
"""

from collections.abc import Awaitable, Callable
from typing import Any

import httpx
from telegram import InlineKeyboardMarkup, Update, User
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, ContextTypes

from bot import perfil, teclados, textos
from bot.api_cliente import ApiNoDisponible, ClienteApi

Enviar = Callable[..., Awaitable[Any]]


def _api(contexto: ContextTypes.DEFAULT_TYPE) -> ClienteApi:
    return contexto.bot_data["api"]


def _es_aviso_requerido(respuesta: httpx.Response) -> bool:
    if respuesta.status_code != 403:
        return False
    try:
        return respuesta.json().get("codigo") == "aviso_requerido"
    except ValueError:
        return False


async def _mostrar_aviso(api: ClienteApi, telegram_id: int, enviar: Enviar) -> None:
    """RF-001, AC-001 c: el aviso se muestra literal, tal como lo entrega la API (DEC-020, DEC-502)."""
    respuesta = await api.solicitar("GET", "/v1/aviso", telegram_id)
    if respuesta.status_code != 200:
        await enviar(textos.ERROR_INESPERADO, reply_markup=teclados.teclado_reintentar("inicio"))
        return
    aviso = respuesta.json()
    await enviar(aviso["texto"], reply_markup=teclados.teclado_aviso(aviso["version"]))


async def _asegurar_perfil(api: ClienteApi, usuario: User, yo: dict) -> dict:
    """RF-003, AC-002 b: envía nombre y alias si cambiaron o si es la primera vez tras arrancar."""
    if not perfil.necesita_actualizar(usuario.id, usuario.full_name, usuario.username):
        return yo
    respuesta = await api.solicitar(
        "PUT",
        "/v1/yo/perfil",
        usuario.id,
        json={"nombre": usuario.full_name, "alias": usuario.username},
    )
    if respuesta.status_code != 200:
        return yo
    perfil.marcar_enviado(usuario.id, usuario.full_name, usuario.username)
    return respuesta.json()


def _vista_menu(yo: dict) -> tuple[str, InlineKeyboardMarkup | None]:
    """BR-019: encabezado con lavadero y rol elegidos y las opciones que da la API."""
    if not yo.get("eleccion") and yo.get("requiere_eleccion"):
        # RF-011, HU-008: con varias opciones y sin elección se pide elegir, siempre con botones.
        return textos.menu(yo), teclados.teclado_contextos(yo.get("roles", []), con_menu=False)
    # DEC-506: solo se pintan las opciones que ya tienen handler en el bot.
    teclado = teclados.teclado_menu(yo.get("opciones", []))
    return textos.menu(yo, con_opciones=teclado is not None), teclado


def _codigo_error(respuesta: httpx.Response) -> str | None:
    try:
        return respuesta.json().get("codigo")
    except ValueError:
        return None


async def _inicio(usuario: User, enviar: Enviar, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    api = _api(contexto)
    try:
        respuesta = await api.solicitar("GET", "/v1/yo", usuario.id)
        if _es_aviso_requerido(respuesta):
            # BR-001, AC-031 b: persona sin registrar. Se muestra el aviso y no se ejecuta
            # ninguna otra operación, aunque haya llegado con un enlace o parámetro.
            await _mostrar_aviso(api, usuario.id, enviar)
            return
        if respuesta.status_code != 200:
            await enviar(textos.ERROR_INESPERADO, reply_markup=teclados.teclado_reintentar("inicio"))
            return
        # RF-002, AC-002: usuario registrado; se reconoce sin crear otro.
        yo = await _asegurar_perfil(api, usuario, respuesta.json())
    except ApiNoDisponible:
        await enviar(textos.SERVICIO_NO_DISPONIBLE, reply_markup=teclados.teclado_reintentar("inicio"))
        return
    texto, teclado = _vista_menu(yo)
    await enviar(texto, reply_markup=teclado)


# RF-001, RF-002: /start (con o sin parámetro de enlace).
async def cmd_start(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    await _inicio(update.effective_user, update.effective_message.reply_text, contexto)


# Botones "🏠 Menú" y "🔁 Reintentar": se edita el mismo mensaje (guía de estilo, sección 2).
async def ver_menu(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    await _inicio(update.effective_user, consulta.edit_message_text, contexto)


# RF-001, BR-001, BR-006: la persona acepta el aviso; solo entonces se registra.
async def aceptar_aviso(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    usuario = update.effective_user
    version = int(consulta.data.split(":")[2])
    # Guía de estilo: después de confirmar se quitan los botones (evita el doble clic).
    await consulta.edit_message_reply_markup(reply_markup=None)
    responder = consulta.message.reply_text
    try:
        respuesta = await _api(contexto).solicitar(
            "POST",
            "/v1/usuarios",
            usuario.id,
            json={
                "acepta": True,
                "version": version,
                "nombre": usuario.full_name,
                "alias": usuario.username,
            },
        )
    except ApiNoDisponible:
        await responder(textos.SERVICIO_NO_DISPONIBLE, reply_markup=teclados.teclado_reintentar("inicio"))
        return
    if respuesta.status_code not in (200, 201):
        await responder(textos.ERROR_INESPERADO, reply_markup=teclados.teclado_reintentar("inicio"))
        return
    perfil.marcar_enviado(usuario.id, usuario.full_name, usuario.username)
    await responder(textos.BIENVENIDA)
    texto, teclado = _vista_menu(respuesta.json())
    await responder(texto, reply_markup=teclado)


# BR-001, AC-031 a: no acepta; no se llama a la API ni se guarda nada.
async def rechazar_aviso(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    await consulta.edit_message_reply_markup(reply_markup=None)
    await consulta.message.reply_text(textos.AVISO_NO_ACEPTADO)


# HU-008, RF-011: opción "🔄 Cambiar lavadero o rol". Muestra los lavaderos y roles propios
# que entrega la API; se edita el mismo mensaje.
async def cambiar_contexto(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    usuario = update.effective_user
    api = _api(contexto)
    editar = consulta.edit_message_text
    try:
        respuesta = await api.solicitar("GET", "/v1/yo", usuario.id)
        if _es_aviso_requerido(respuesta):
            await _mostrar_aviso(api, usuario.id, editar)  # BR-001
            return
    except ApiNoDisponible:
        await editar(textos.SERVICIO_NO_DISPONIBLE, reply_markup=teclados.teclado_reintentar(consulta.data))
        return
    if respuesta.status_code != 200:
        await editar(textos.ERROR_INESPERADO, reply_markup=teclados.teclado_reintentar(consulta.data))
        return
    yo = respuesta.json()
    if not yo.get("roles"):
        # DEC-517 (DEC-505): sin lavaderos ni roles no hay nada que elegir; se muestra el menú.
        texto, teclado = _vista_menu(yo)
        await editar(texto, reply_markup=teclado)
        return
    await editar(
        f"{textos.cabecera(yo)}\n{textos.ELIJA_CONTEXTO}",
        reply_markup=teclados.teclado_contextos(yo.get("roles", [])),
    )


# HU-008, RF-011, AC-021 a: la persona pulsa un lavadero y rol; la API valida que sea propio
# (BR-018) y guarda la elección. El bot no decide nada: muestra lo que responde la API.
async def elegir_contexto(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    usuario = update.effective_user
    api = _api(contexto)
    editar = consulta.edit_message_text
    _, lavadero_id, rol = consulta.data.split(":")
    try:
        respuesta = await api.solicitar(
            "PUT",
            "/v1/yo/eleccion",
            usuario.id,
            json={"lavadero_id": int(lavadero_id), "rol": rol},
        )
        if _es_aviso_requerido(respuesta):
            await _mostrar_aviso(api, usuario.id, editar)  # BR-001
            return
    except ApiNoDisponible:
        await editar(textos.SERVICIO_NO_DISPONIBLE, reply_markup=teclados.teclado_reintentar(consulta.data))
        return
    if respuesta.status_code != 200:
        # BR-002: el rechazo se traduce a un texto sin datos ajenos.
        await editar(textos.error_api(_codigo_error(respuesta)), reply_markup=teclados.teclado_menu_solo())
        return
    yo = respuesta.json()
    texto, teclado = _vista_menu(yo)
    await editar(f"{textos.contexto_cambiado(yo)}\n{texto}", reply_markup=teclado)


def registrar(aplicacion: Application) -> None:
    aplicacion.add_handler(CommandHandler("start", cmd_start))
    aplicacion.add_handler(CallbackQueryHandler(aceptar_aviso, pattern=r"^aviso:si:\d+$"))
    aplicacion.add_handler(CallbackQueryHandler(rechazar_aviso, pattern=r"^aviso:no$"))
    aplicacion.add_handler(CallbackQueryHandler(ver_menu, pattern=r"^(menu|inicio)$"))
    # HU-008
    aplicacion.add_handler(CallbackQueryHandler(cambiar_contexto, pattern=r"^op:cambiar_contexto$"))
    aplicacion.add_handler(
        CallbackQueryHandler(
            elegir_contexto, pattern=r"^ctx:\d+:(administrador|operario|cliente)$"
        )
    )
