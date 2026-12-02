"""COMP-001. Inicio: /start, aviso de tratamiento de datos y menú (HU-001, SPEC-001),
elección de lavadero y rol (HU-008) y /start con el enlace de un lavadero (HU-002).

El bot no decide nada: pregunta a la API quién es la persona (GET /v1/yo). Si la API
responde "aviso_requerido", muestra el aviso que entrega la API (GET /v1/aviso) y solo
si la persona acepta llama a POST /v1/usuarios. Antes de aceptar no se guarda nada,
ni en la API ni en la memoria del bot (BR-001).
"""

from collections.abc import Awaitable, Callable
from typing import Any

import httpx
from telegram import InlineKeyboardMarkup, Update, User
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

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


def vista_resultado(
    resultado: str, yo: dict, lavadero_id: int | None = None, rol: str | None = None
) -> tuple[str, InlineKeyboardMarkup | None]:
    """Resultado de una operación seguido del menú (HU-002, HU-003).

    DEC-013, RF-011: la elección no cambia sola; si la persona quedó con un lavadero o rol
    nuevo que no es el elegido, se le indica cómo trabajar con él.
    """
    lineas = [resultado]
    eleccion = yo.get("eleccion")
    if (
        lavadero_id is not None
        and eleccion
        and (eleccion["lavadero_id"], eleccion["rol"]) != (lavadero_id, rol)
    ):
        lineas.append(textos.PISTA_CAMBIAR_CONTEXTO)
    texto_menu, teclado = _vista_menu(yo)
    # DEC-528: sin ⚠️ cuando va después de un resultado (máximo dos emojis en el cuerpo).
    texto_menu = texto_menu.replace(
        textos.MENU_ELIJA_CONTEXTO, textos.MENU_ELIJA_CONTEXTO_TRAS_RESULTADO
    )
    return "\n".join([*lineas, texto_menu]), teclado


async def enviar_menu_aparte(
    api: ClienteApi, telegram_id: int, enviar: Enviar, yo: dict | None = None
) -> None:
    """DEC-546 (guía, sección 10): después de un resultado que se guarda o se comparte (código de
    operario, enlace del lavadero), el menú va en OTRO mensaje. Así, al tocar un botón del menú,
    se edita ese mensaje y el resultado queda intacto en el chat."""
    if yo is None:
        try:
            respuesta = await api.solicitar("GET", "/v1/yo", telegram_id)
            yo = respuesta.json() if respuesta.status_code == 200 else None
        except ApiNoDisponible:
            yo = None
    texto, teclado = _vista_menu(yo) if yo else (textos.VOLVER_AL_MENU, None)
    await enviar(texto, reply_markup=teclado or teclados.teclado_menu_solo())


# HU-002, RF-004, BR-016, BR-018: asocia como cliente por el código del enlace o por el
# lavadero elegido de la lista. La API decide; el bot muestra el resultado y el menú.
async def asociar_y_mostrar(
    api: ClienteApi, telegram_id: int, cuerpo: dict, enviar: Enviar, yo_previo: dict | None = None
) -> None:
    try:
        respuesta = await api.solicitar("POST", "/v1/asociaciones", telegram_id, json=cuerpo)
        if _es_aviso_requerido(respuesta):
            await _mostrar_aviso(api, telegram_id, enviar)  # BR-001
            return
    except ApiNoDisponible:
        # DEC-533: 🔁 Reintentar repite la misma asociación, no lleva al menú.
        await enviar(
            textos.SERVICIO_NO_DISPONIBLE,
            reply_markup=teclados.teclado_reintentar(teclados.accion_reintentar_asociacion(cuerpo)),
        )
        return
    if respuesta.status_code in (200, 201):
        datos = respuesta.json()
        lavadero = datos["lavadero"]
        # AC-006 a y b: asociado ahora o ya estaba asociado.
        texto, teclado = vista_resultado(
            textos.asociado(lavadero["nombre"], datos["ya_asociado"]),
            datos["yo"],
            lavadero["id"],
            "cliente",
        )
    elif yo_previo is not None:
        # AC-026 b y c: no disponible o no válido, sin datos de otros lavaderos (BR-002).
        texto, teclado = vista_resultado(textos.error_api(_codigo_error(respuesta)), yo_previo)
    else:
        texto, teclado = textos.error_api(_codigo_error(respuesta)), teclados.teclado_menu_solo()
    await enviar(texto, reply_markup=teclado)


async def _inicio(
    usuario: User,
    enviar: Enviar,
    contexto: ContextTypes.DEFAULT_TYPE,
    codigo_lavadero: str | None = None,
) -> None:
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
    if codigo_lavadero:
        # HU-002, AC-006: llegó con el enlace https://t.me/<bot>?start=LAV-XXXXXX.
        await asociar_y_mostrar(
            api, usuario.id, {"codigo_publico": codigo_lavadero}, enviar, yo_previo=yo
        )
        return
    texto, teclado = _vista_menu(yo)
    await enviar(texto, reply_markup=teclado)


# RF-001, RF-002: /start. RF-004: con parámetro, es el enlace o código de un lavadero (HU-002).
async def cmd_start(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    argumentos = getattr(contexto, "args", None) or []
    await _inicio(
        update.effective_user,
        update.effective_message.reply_text,
        contexto,
        codigo_lavadero=argumentos[0] if argumentos else None,
    )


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


# DEC-572: «➕ Más opciones». Las opciones salen de lo que entrega la API (BR-019); el bot solo
# las agrupa en una pantalla aparte con una línea que explica para qué sirve cada una.
async def mas_opciones(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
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
    opciones = teclados.opciones_mas(yo.get("opciones", []))
    if not opciones:
        # Botón viejo: la API ya no ofrece esas opciones; se muestra el menú vigente.
        texto, teclado = _vista_menu(yo)
        await editar(texto, reply_markup=teclado)
        return
    await editar(textos.mas_opciones(yo, opciones), reply_markup=teclados.teclado_mas_opciones(opciones))


# DEC-576: marca por llamada de si la persona estaba dentro de un flujo (formulario abierto) cuando
# llegó su texto. Se calcula ANTES de que los formularios lo atiendan (grupo -1), porque al terminar
# borran su marca y, si no, el aviso de «no entendí» saldría también después de un texto válido.
GRUPO_ANTES = -1
GRUPO_DESPUES = 9
CLAVE_EN_FLUJO = "_texto_en_flujo"


def _claves_de_flujo() -> tuple[str, ...]:
    # Importación tardía: lavadero.py y configuracion.py importan este módulo.
    from bot.handlers import configuracion, lavadero

    return (
        lavadero.CLAVE_FORMULARIO,
        lavadero.CLAVE_CODIGO,
        lavadero.CLAVE_INVITACION,
        configuracion.CLAVE_TEXTO,
    )


async def marcar_texto_en_flujo(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    contexto.user_data[CLAVE_EN_FLUJO] = any(c in contexto.user_data for c in _claves_de_flujo())


# DEC-576: texto que el bot no espera (fuera de un flujo): se dice y se muestra el menú del rol.
async def texto_inesperado(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    if contexto.user_data.pop(CLAVE_EN_FLUJO, False):
        return  # lo atiende el formulario abierto
    await update.effective_message.reply_text(textos.NO_ENTENDI)
    await _inicio(update.effective_user, update.effective_message.reply_text, contexto)


def registrar(aplicacion: Application) -> None:
    aplicacion.add_handler(CommandHandler("start", cmd_start))
    # DEC-576
    texto = filters.TEXT & ~filters.COMMAND
    aplicacion.add_handler(MessageHandler(texto, marcar_texto_en_flujo), group=GRUPO_ANTES)
    aplicacion.add_handler(MessageHandler(texto, texto_inesperado), group=GRUPO_DESPUES)
    aplicacion.add_handler(CallbackQueryHandler(mas_opciones, pattern=r"^op:mas_opciones$"))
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
