"""COMP-001. Registrar un lavadero (HU-003) y asociarse como cliente (HU-002), SPEC-001.

El bot no decide nada: cada dato lo valida la API (POST /v1/lavaderos/validacion), el
registro lo hace la API al confirmar (POST /v1/lavaderos) y la asociación también
(POST /v1/asociaciones). El formulario vive en la memoria del bot (ADR-009): si se
cancela, no se guarda nada (BR-005).

Los formularios (ConversationHandler) van en grupos propios: así los botones "🏠 Menú",
"/start" y las demás opciones siguen funcionando en el grupo 0 y, además, cierran el
formulario abierto (sus fallbacks terminan la conversación sin responder).
"""

import warnings
from typing import Any

from telegram import Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)
from telegram.warnings import PTBUserWarning

from bot import teclados, textos
from bot.api_cliente import ApiNoDisponible
from bot.handlers.inicio import (
    _api,
    _codigo_error,
    _es_aviso_requerido,
    _mostrar_aviso,
    asociar_y_mostrar,
    vista_resultado,
)

CAMPOS = ("nombre", "direccion", "ciudad", "telefono")
PEDIR_DATO, CONFIRMAR = range(2)
ESPERAR_CODIGO = 0
CLAVE_FORMULARIO = "registro_lavadero"
CLAVE_CODIGO = "codigo_lavadero_abierto"  # DEC-532: marca del formulario del código
GRUPO_REGISTRO = 1
GRUPO_CODIGO = 2


def _formulario(contexto: ContextTypes.DEFAULT_TYPE) -> dict[str, Any]:
    return contexto.user_data.setdefault(
        CLAVE_FORMULARIO, {"datos": {}, "paso": 0, "corrigiendo": False}
    )


def _pregunta(formulario: dict[str, Any]) -> tuple[str, Any]:
    paso = formulario["paso"]
    texto = textos.pregunta_lavadero(CAMPOS[paso], paso + 1, len(CAMPOS))
    # Guía, sección 2: los formularios tienen ⬅️ Volver y ❌ Cancelar (el primer paso, solo Cancelar).
    con_volver = paso > 0 or formulario["corrigiendo"]
    return texto, teclados.teclado_formulario("lav", con_volver=con_volver)


def _resumen(formulario: dict[str, Any]) -> tuple[str, Any]:
    # BR-005, AC-007 b: resumen con los cuatro datos y Confirmar, Corregir, Cancelar.
    return textos.resumen_lavadero(formulario["datos"]), teclados.teclado_confirmacion("lav")


def _terminar(contexto: ContextTypes.DEFAULT_TYPE) -> int:
    contexto.user_data.pop(CLAVE_FORMULARIO, None)
    return ConversationHandler.END


# ---------------------------------------------------------------- HU-003: registrar lavadero


# RF-005, BR-018: cualquier usuario registrado puede empezar el registro. Si no está
# registrado, la API lo dice al validar el primer dato y se muestra el aviso (AC-031 b).
async def iniciar_registro(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> int:
    consulta = update.callback_query
    await consulta.answer()
    contexto.user_data.pop(CLAVE_FORMULARIO, None)
    texto, teclado = _pregunta(_formulario(contexto))
    await consulta.edit_message_text(texto, reply_markup=teclado)
    return PEDIR_DATO


# RF-006, BR-012: cada dato lo valida la API; si tiene un problema se indica y se vuelve a pedir.
async def recibir_dato(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> int:
    mensaje = update.effective_message
    usuario = update.effective_user
    formulario = _formulario(contexto)
    campo = CAMPOS[formulario["paso"]]
    valor = mensaje.text
    api = _api(contexto)
    try:
        respuesta = await api.solicitar(
            "POST", "/v1/lavaderos/validacion", usuario.id, json={campo: valor}
        )
        if _es_aviso_requerido(respuesta):
            await _mostrar_aviso(api, usuario.id, mensaje.reply_text)  # BR-001
            return _terminar(contexto)
    except ApiNoDisponible:
        texto, teclado = _pregunta(formulario)
        await mensaje.reply_text(f"{textos.SERVICIO_NO_DISPONIBLE}\n{texto}", reply_markup=teclado)
        return PEDIR_DATO
    if respuesta.status_code != 200:
        await mensaje.reply_text(textos.ERROR_INESPERADO, reply_markup=teclados.teclado_menu_solo())
        return _terminar(contexto)
    errores = respuesta.json().get("errores", [])
    if errores:
        # E2: indica el dato con problema y la regla; lo vuelve a pedir.
        texto, teclado = _pregunta(formulario)
        error = textos.error_dato_lavadero(campo, errores[0].get("regla"))
        await mensaje.reply_text(f"{error}\n{texto}", reply_markup=teclado)
        return PEDIR_DATO

    formulario["datos"][campo] = valor
    siguiente = formulario["paso"] + 1
    if formulario["corrigiendo"] or siguiente == len(CAMPOS):
        formulario["corrigiendo"] = False
        texto, teclado = _resumen(formulario)
        await mensaje.reply_text(texto, reply_markup=teclado)
        return CONFIRMAR
    formulario["paso"] = siguiente
    texto, teclado = _pregunta(formulario)
    await mensaje.reply_text(texto, reply_markup=teclado)
    return PEDIR_DATO


# Guía, sección 2: ⬅️ Volver al dato anterior (o al resumen, si estaba corrigiendo un dato).
async def volver(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> int:
    consulta = update.callback_query
    await consulta.answer()
    formulario = _formulario(contexto)
    if formulario["corrigiendo"]:
        formulario["corrigiendo"] = False
        texto, teclado = _resumen(formulario)
        await consulta.edit_message_text(texto, reply_markup=teclado)
        return CONFIRMAR
    formulario["paso"] = max(formulario["paso"] - 1, 0)
    texto, teclado = _pregunta(formulario)
    await consulta.edit_message_text(texto, reply_markup=teclado)
    return PEDIR_DATO


# BR-005: ✏️ Corregir desde el resumen: se elige el dato y se vuelve a pedir solo ese.
async def corregir(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> int:
    consulta = update.callback_query
    await consulta.answer()
    await consulta.edit_message_text(
        textos.ELIJA_DATO_A_CORREGIR, reply_markup=teclados.teclado_corregir_lavadero(CAMPOS)
    )
    return CONFIRMAR


async def elegir_dato_a_corregir(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> int:
    consulta = update.callback_query
    await consulta.answer()
    formulario = _formulario(contexto)
    formulario["paso"] = int(consulta.data.split(":")[2])
    formulario["corrigiendo"] = True
    texto, teclado = _pregunta(formulario)
    await consulta.edit_message_text(texto, reply_markup=teclado)
    return PEDIR_DATO


# BR-005, RF-014: cancelar en cualquier paso; no se guarda nada.
async def cancelar_registro(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> int:
    consulta = update.callback_query
    await consulta.answer()
    await consulta.edit_message_text(
        textos.REGISTRO_CANCELADO, reply_markup=teclados.teclado_menu_solo()
    )
    return _terminar(contexto)


# RF-005, RF-016, BR-005, AC-007: solo al confirmar se pide a la API registrar el lavadero.
async def confirmar_registro(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> int:
    consulta = update.callback_query
    await consulta.answer()
    usuario = update.effective_user
    formulario = _formulario(contexto)
    # Guía, sección 2: después de confirmar se quitan los botones (evita el doble clic).
    await consulta.edit_message_reply_markup(reply_markup=None)
    responder = consulta.message.reply_text
    api = _api(contexto)
    try:
        respuesta = await api.solicitar(
            "POST", "/v1/lavaderos", usuario.id, json=dict(formulario["datos"])
        )
        if _es_aviso_requerido(respuesta):
            await _mostrar_aviso(api, usuario.id, responder)  # BR-001
            return _terminar(contexto)
    except ApiNoDisponible:
        # ADR-009: no se guardó nada; se puede reintentar la confirmación.
        await responder(
            textos.SERVICIO_NO_DISPONIBLE, reply_markup=teclados.teclado_reintentar("lav:si")
        )
        return CONFIRMAR
    codigo = _codigo_error(respuesta)
    if respuesta.status_code == 409 and codigo == "lavadero_duplicado":
        # RF-006, E3: rechazo por duplicado sin datos del otro lavadero; puede corregir.
        await responder(
            textos.error_api(codigo), reply_markup=teclados.teclado_corregir_o_cancelar("lav")
        )
        return CONFIRMAR
    if respuesta.status_code != 201:
        await responder(textos.error_api(codigo), reply_markup=teclados.teclado_menu_solo())
        return _terminar(contexto)

    lavadero = respuesta.json()
    try:
        respuesta_yo = await api.solicitar("GET", "/v1/yo", usuario.id)
    except ApiNoDisponible:
        respuesta_yo = None
    resultado = textos.lavadero_registrado(lavadero["nombre"])
    if respuesta_yo is not None and respuesta_yo.status_code == 200:
        texto, teclado = vista_resultado(
            resultado, respuesta_yo.json(), lavadero["id"], "administrador"
        )
    else:
        texto, teclado = resultado, teclados.teclado_menu_solo()
    await responder(texto, reply_markup=teclado)
    return _terminar(contexto)


# Un botón de otra parte del bot, "🏠 Menú" o /start cierran el formulario sin guardar nada.
# No responden a Telegram: de eso se encarga el handler del grupo 0.
async def cerrar_formulario(_update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> int:
    return _terminar(contexto)


# ---------------------------------------------------------------- HU-002: asociarse a un lavadero


# RF-004, BR-016, AC-026 a: lista de lavaderos Activos que entrega la API.
async def mostrar_lavaderos(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    usuario = update.effective_user
    api = _api(contexto)
    editar = consulta.edit_message_text
    try:
        respuesta = await api.solicitar("GET", "/v1/lavaderos/activos", usuario.id)
        if _es_aviso_requerido(respuesta):
            await _mostrar_aviso(api, usuario.id, editar)  # BR-001
            return
    except ApiNoDisponible:
        await editar(textos.SERVICIO_NO_DISPONIBLE, reply_markup=teclados.teclado_reintentar(consulta.data))
        return
    if respuesta.status_code != 200:
        await editar(textos.ERROR_INESPERADO, reply_markup=teclados.teclado_reintentar(consulta.data))
        return
    lavaderos = respuesta.json()
    texto = textos.ELIJA_LAVADERO if lavaderos else textos.SIN_LAVADEROS_ACTIVOS
    await editar(texto, reply_markup=teclados.teclado_lavaderos_activos(lavaderos))


# RF-004, AC-006: la persona elige un lavadero de la lista; la API valida y asocia.
async def asociar_desde_lista(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    lavadero_id = int(consulta.data.split(":")[1])
    await asociar_y_mostrar(
        _api(contexto),
        update.effective_user.id,
        {"lavadero_id": lavadero_id},
        consulta.edit_message_text,
    )


# RF-004: el código del lavadero también se puede escribir (sin enlace).
async def pedir_codigo(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> int:
    consulta = update.callback_query
    await consulta.answer()
    await consulta.edit_message_text(
        textos.PEDIR_CODIGO_LAVADERO,
        reply_markup=teclados.teclado_formulario("asoc", con_volver=False),
    )
    contexto.user_data[CLAVE_CODIGO] = True
    return ESPERAR_CODIGO


async def _yo_previo(api, telegram_id: int) -> dict | None:
    """Menú actual de la persona, para mostrarlo junto a un rechazo (AC-026 b y c)."""
    try:
        respuesta_yo = await api.solicitar("GET", "/v1/yo", telegram_id)
    except ApiNoDisponible:
        return None
    return respuesta_yo.json() if respuesta_yo.status_code == 200 else None


async def recibir_codigo(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> int:
    mensaje = update.effective_message
    usuario = update.effective_user
    api = _api(contexto)
    contexto.user_data.pop(CLAVE_CODIGO, None)
    yo_previo = await _yo_previo(api, usuario.id)
    await asociar_y_mostrar(
        api, usuario.id, {"codigo_publico": mensaje.text}, mensaje.reply_text, yo_previo
    )
    return ConversationHandler.END


# DEC-533: 🔁 Reintentar después de que la API no respondió: repite la asociación por código.
async def reintentar_asociacion(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    usuario = update.effective_user
    api = _api(contexto)
    codigo = consulta.data.split(":", 1)[1]
    yo_previo = await _yo_previo(api, usuario.id)
    await asociar_y_mostrar(
        api, usuario.id, {"codigo_publico": codigo}, consulta.edit_message_text, yo_previo
    )


async def cancelar_codigo(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> int:
    consulta = update.callback_query
    await consulta.answer()
    contexto.user_data.pop(CLAVE_CODIGO, None)
    await consulta.edit_message_text(
        textos.OPERACION_CANCELADA, reply_markup=teclados.teclado_menu_solo()
    )
    return ConversationHandler.END


async def cerrar_codigo(_update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> int:
    contexto.user_data.pop(CLAVE_CODIGO, None)
    return ConversationHandler.END


# DEC-532: botón viejo de un formulario que ya terminó ("lav:*" o "asoc:cancelar").
# Va en el grupo 0, que se atiende antes que los formularios: si el formulario sigue
# abierto no hace nada y lo atiende su ConversationHandler; si no, responde el botón
# (para que no quede "cargando") y ofrece 🏠 Menú.
async def boton_de_formulario_terminado(
    update: Update, contexto: ContextTypes.DEFAULT_TYPE
) -> None:
    consulta = update.callback_query
    abierto = CLAVE_FORMULARIO if consulta.data.startswith("lav:") else CLAVE_CODIGO
    if abierto in contexto.user_data:
        return
    await consulta.answer()
    await consulta.edit_message_text(
        textos.FORMULARIO_TERMINADO, reply_markup=teclados.teclado_menu_solo()
    )


# ---------------------------------------------------------------- registro de handlers

TEXTO = filters.TEXT & ~filters.COMMAND


def _conversacion(**kwargs: Any) -> ConversationHandler:
    """ConversationHandler por usuario y chat (per_message=False), como pide ADR-009.

    PTB advierte que así los botones no se siguen por mensaje; es lo buscado: el formulario es
    uno solo por persona y los botones viejos caen en los fallbacks.
    """
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message=".*per_message=False", category=PTBUserWarning)
        return ConversationHandler(per_message=False, **kwargs)


def formulario_registro() -> ConversationHandler:
    return _conversacion(
        entry_points=[
            CallbackQueryHandler(iniciar_registro, pattern=r"^op:registrar_lavadero$")
        ],
        states={
            PEDIR_DATO: [
                MessageHandler(TEXTO, recibir_dato),
                CallbackQueryHandler(volver, pattern=r"^lav:volver$"),
                CallbackQueryHandler(cancelar_registro, pattern=r"^lav:cancelar$"),
            ],
            CONFIRMAR: [
                CallbackQueryHandler(confirmar_registro, pattern=r"^lav:si$"),
                CallbackQueryHandler(corregir, pattern=r"^lav:corregir$"),
                CallbackQueryHandler(elegir_dato_a_corregir, pattern=r"^lav:campo:[0-3]$"),
                CallbackQueryHandler(cancelar_registro, pattern=r"^lav:cancelar$"),
            ],
        },
        fallbacks=[
            CommandHandler("start", cerrar_formulario),
            CallbackQueryHandler(cerrar_formulario, pattern=r"^(?!lav:)"),
        ],
        allow_reentry=True,
        name="registro_lavadero",
    )


def formulario_codigo() -> ConversationHandler:
    return _conversacion(
        entry_points=[CallbackQueryHandler(pedir_codigo, pattern=r"^asoc:codigo$")],
        states={
            ESPERAR_CODIGO: [
                MessageHandler(TEXTO, recibir_codigo),
                CallbackQueryHandler(cancelar_codigo, pattern=r"^asoc:cancelar$"),
            ],
        },
        fallbacks=[
            CommandHandler("start", cerrar_codigo),
            CallbackQueryHandler(cerrar_codigo, pattern=r"^(?!asoc:cancelar$)"),
        ],
        allow_reentry=True,
        name="codigo_lavadero",
    )


def registrar(aplicacion: Application) -> None:
    # HU-002
    aplicacion.add_handler(
        CallbackQueryHandler(mostrar_lavaderos, pattern=r"^op:asociarse_lavadero$")
    )
    aplicacion.add_handler(CallbackQueryHandler(asociar_desde_lista, pattern=r"^asoc:\d+$"))
    aplicacion.add_handler(CallbackQueryHandler(reintentar_asociacion, pattern=r"^asocr:"))
    # DEC-532: botones viejos de formularios terminados.
    aplicacion.add_handler(
        CallbackQueryHandler(boton_de_formulario_terminado, pattern=r"^(lav:|asoc:cancelar$)")
    )
    aplicacion.add_handler(formulario_codigo(), group=GRUPO_CODIGO)
    # HU-003
    aplicacion.add_handler(formulario_registro(), group=GRUPO_REGISTRO)
