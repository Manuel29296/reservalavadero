"""COMP-001. Registrar un lavadero (HU-003), asociarse como cliente (HU-002), generar un
código de invitación (HU-004), ingresar un código de invitación (HU-005) y ver el enlace del
lavadero (HU-007), SPEC-001.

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
    _vista_menu,
    asociar_y_mostrar,
    enviar_menu_aparte,
    vista_resultado,
)

CAMPOS = ("nombre", "direccion", "ciudad", "telefono")
PEDIR_DATO, CONFIRMAR = range(2)
ESPERAR_CODIGO = 0
CLAVE_FORMULARIO = "registro_lavadero"
CLAVE_CODIGO = "codigo_lavadero_abierto"  # DEC-532: marca del formulario del código
ESPERAR_INVITACION = 0
CLAVE_INVITACION = "codigo_invitacion_abierto"  # DEC-532: marca del formulario de HU-005
GRUPO_REGISTRO = 1
GRUPO_CODIGO = 2
GRUPO_INVITACION = 3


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
    # DEC-574: la persona recién registró el lavadero; se le pasa al contexto de administrador de ese
    # lavadero con la misma operación de elegir (PUT /v1/yo/eleccion), que la API valida (BR-018).
    try:
        respuesta_eleccion = await api.solicitar(
            "PUT",
            "/v1/yo/eleccion",
            usuario.id,
            json={"lavadero_id": int(lavadero["id"]), "rol": "administrador"},
        )
    except ApiNoDisponible:
        respuesta_eleccion = None
    if respuesta_eleccion is not None and respuesta_eleccion.status_code == 200:
        # El resultado con los pasos se guarda como mensaje propio y el menú va aparte (DEC-546).
        await responder(textos.lavadero_registrado_con_pasos(lavadero["nombre"]))
        await enviar_menu_aparte(api, usuario.id, responder, respuesta_eleccion.json())
        return _terminar(contexto)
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
        respuesta_yo = await api.solicitar("GET", "/v1/yo", usuario.id)
    except ApiNoDisponible:
        await editar(textos.SERVICIO_NO_DISPONIBLE, reply_markup=teclados.teclado_reintentar(consulta.data))
        return
    if respuesta.status_code != 200:
        await editar(textos.ERROR_INESPERADO, reply_markup=teclados.teclado_reintentar(consulta.data))
        return
    lavaderos = respuesta.json()
    if respuesta_yo.status_code == 200:
        # DEC-573: solo presentación. No se ofrecen los lavaderos donde la persona ya tiene un rol
        # (administrador, operario o cliente); la API sigue permitiendo asociarse por enlace o código.
        propios = {int(r["lavadero_id"]) for r in respuesta_yo.json().get("roles", [])}
        lavaderos = [lav for lav in lavaderos if int(lav["id"]) not in propios]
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


# ---------------------------------------------------------------- HU-004: generar código


# RF-007, BR-005, BR-018, RNF-003: resumen con el nombre del lavadero elegido antes de generar.
# El bot no decide permisos: muestra la opción solo si la API la incluye en el menú del rol
# elegido (BR-019) y, al confirmar, la API vuelve a verificar todo con su guardia.
async def resumen_generar_codigo(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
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
    eleccion = yo.get("eleccion")
    if eleccion is None or "generar_codigo" not in yo.get("opciones", []):
        # DEC-538: botón viejo (por ejemplo, ya cambió de rol): se muestra el menú vigente.
        texto, teclado = _vista_menu(yo)
        await editar(texto, reply_markup=teclado)
        return
    await editar(
        f"{textos.cabecera(yo)}\n{textos.resumen_generar_codigo(eleccion['lavadero_nombre'])}",
        reply_markup=teclados.teclado_confirmar_generacion(eleccion["lavadero_id"]),
    )


# RF-007, AC-012: solo al confirmar se pide a la API generar el código.
async def confirmar_generacion(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    usuario = update.effective_user
    lavadero_id = int(consulta.data.split(":")[2])
    # Guía, sección 2: después de confirmar se quitan los botones (evita el doble clic).
    await consulta.edit_message_reply_markup(reply_markup=None)
    responder = consulta.message.reply_text
    api = _api(contexto)
    try:
        respuesta = await api.solicitar("POST", f"/v1/lavaderos/{lavadero_id}/codigos", usuario.id)
        if _es_aviso_requerido(respuesta):
            await _mostrar_aviso(api, usuario.id, responder)  # BR-001
            return
    except ApiNoDisponible:
        await responder(
            textos.SERVICIO_NO_DISPONIBLE, reply_markup=teclados.teclado_reintentar(consulta.data)
        )
        return
    if respuesta.status_code != 201:
        # BR-002, AC-021 b: rechazo traducido, sin datos ajenos.
        await responder(
            textos.error_api(_codigo_error(respuesta)), reply_markup=teclados.teclado_menu_solo()
        )
        return
    datos = respuesta.json()
    # DEC-546: el código va en un mensaje nuevo, sin botones, que nunca se edita; el menú va aparte.
    await responder(textos.codigo_generado(datos["codigo"], datos["vence_en"]))
    await enviar_menu_aparte(api, usuario.id, responder)


# BR-005: si no confirma, no se genera ningún código.
async def cancelar_generacion(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    await consulta.edit_message_text(
        textos.GENERACION_CANCELADA, reply_markup=teclados.teclado_menu_solo()
    )


# ---------------------------------------------------------------- HU-007: enlace del lavadero


def _usuario_del_bot(contexto: ContextTypes.DEFAULT_TYPE) -> str | None:
    """DEC-549: usuario del bot que Telegram entregó al arrancar (get_me), para armar el enlace
    cuando la API no lo trae porque falta TELEGRAM_BOT_USUARIO."""
    return getattr(getattr(contexto, "bot", None), "username", None)


# RF-017, AC-032, BR-018: la API decide si puede verlo (guardia autorizar()); el bot solo lo muestra.
async def ver_enlace(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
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
    eleccion = yo.get("eleccion")
    if eleccion is None or "ver_enlace" not in yo.get("opciones", []):
        # DEC-538: botón viejo (por ejemplo, ya cambió de rol): se muestra el menú vigente.
        texto, teclado = _vista_menu(yo)
        await editar(texto, reply_markup=teclado)
        return
    # DEC-546: el enlace va en un mensaje nuevo; al menú pulsado se le quitan los botones.
    await consulta.edit_message_reply_markup(reply_markup=None)
    responder = consulta.message.reply_text
    try:
        respuesta = await api.solicitar(
            "GET", f"/v1/lavaderos/{int(eleccion['lavadero_id'])}/enlace", usuario.id
        )
    except ApiNoDisponible:
        await responder(
            textos.SERVICIO_NO_DISPONIBLE, reply_markup=teclados.teclado_reintentar(consulta.data)
        )
        return
    if respuesta.status_code != 200:
        # BR-002, AC-016 f: rechazo traducido, sin datos ajenos.
        await responder(
            textos.error_api(_codigo_error(respuesta)), reply_markup=teclados.teclado_menu_solo()
        )
        return
    datos = respuesta.json()
    enlace = datos.get("enlace")
    if not enlace and _usuario_del_bot(contexto):
        # DEC-549: formato de TQ-006 con el usuario del bot.
        enlace = f"https://t.me/{_usuario_del_bot(contexto)}?start={datos['codigo_publico']}"
    # AC-032: mensaje propio, sin botones, que nunca se edita (DEC-546); el menú va aparte.
    await responder(textos.enlace_lavadero(datos["lavadero_nombre"], datos["codigo_publico"], enlace))
    await enviar_menu_aparte(api, usuario.id, responder, yo)


# ---------------------------------------------------------------- HU-005: ingresar código


# RF-008, BR-018: cualquier usuario registrado puede ingresar un código; la API decide.
async def pedir_codigo_invitacion(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> int:
    consulta = update.callback_query
    await consulta.answer()
    await consulta.edit_message_text(
        textos.PEDIR_CODIGO_INVITACION,
        reply_markup=teclados.teclado_formulario("inv", con_volver=False),
    )
    contexto.user_data[CLAVE_INVITACION] = True
    return ESPERAR_INVITACION


# RF-008, AC-013: el código se envía tal cual; la API lo valida (BR-010) y vincula.
async def recibir_codigo_invitacion(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> int:
    mensaje = update.effective_message
    usuario = update.effective_user
    api = _api(contexto)
    try:
        respuesta = await api.solicitar(
            "POST", "/v1/codigos/canje", usuario.id, json={"codigo": mensaje.text}
        )
        if _es_aviso_requerido(respuesta):
            contexto.user_data.pop(CLAVE_INVITACION, None)
            await _mostrar_aviso(api, usuario.id, mensaje.reply_text)  # BR-001, AC-031 b
            return ConversationHandler.END
    except ApiNoDisponible:
        # ADR-009: no se guardó nada; la persona puede escribir el código otra vez.
        await mensaje.reply_text(
            f"{textos.SERVICIO_NO_DISPONIBLE}\n{textos.PEDIR_CODIGO_INVITACION}",
            reply_markup=teclados.teclado_formulario("inv", con_volver=False),
        )
        return ESPERAR_INVITACION
    contexto.user_data.pop(CLAVE_INVITACION, None)
    if respuesta.status_code == 201:
        datos = respuesta.json()
        lavadero = datos["lavadero"]
        # DEC-524: la elección no cambia sola; si no es la elegida, se indica cómo trabajar con él.
        texto, teclado = vista_resultado(
            textos.vinculado_como_operario(lavadero["nombre"]),
            datos["yo"],
            lavadero["id"],
            "operario",
        )
    else:
        codigo = _codigo_error(respuesta)
        texto = textos.error_api(codigo)
        # E5: con un código no válido puede escribir otro; en los demás casos, al menú.
        teclado = (
            teclados.teclado_reintentar_codigo()
            if codigo == "codigo_no_valido"
            else teclados.teclado_menu_solo()
        )
    await mensaje.reply_text(texto, reply_markup=teclado)
    return ConversationHandler.END


# RF-014, E1: cancelar antes de enviar el código; no se llama a la API.
async def cancelar_invitacion(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> int:
    consulta = update.callback_query
    await consulta.answer()
    contexto.user_data.pop(CLAVE_INVITACION, None)
    await consulta.edit_message_text(
        textos.OPERACION_CANCELADA, reply_markup=teclados.teclado_menu_solo()
    )
    return ConversationHandler.END


async def cerrar_invitacion(_update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> int:
    contexto.user_data.pop(CLAVE_INVITACION, None)
    return ConversationHandler.END


# DEC-532: botón viejo de un formulario que ya terminó ("lav:*", "asoc:cancelar" o "inv:cancelar").
# Va en el grupo 0, que se atiende antes que los formularios: si el formulario sigue
# abierto no hace nada y lo atiende su ConversationHandler; si no, responde el botón
# (para que no quede "cargando") y ofrece 🏠 Menú.
_MARCA_POR_PREFIJO = {"lav": CLAVE_FORMULARIO, "asoc": CLAVE_CODIGO, "inv": CLAVE_INVITACION}


async def boton_de_formulario_terminado(
    update: Update, contexto: ContextTypes.DEFAULT_TYPE
) -> None:
    consulta = update.callback_query
    abierto = _MARCA_POR_PREFIJO[consulta.data.split(":")[0]]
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


def formulario_invitacion() -> ConversationHandler:
    return _conversacion(
        entry_points=[
            CallbackQueryHandler(pedir_codigo_invitacion, pattern=r"^op:ingresar_codigo$")
        ],
        states={
            ESPERAR_INVITACION: [
                MessageHandler(TEXTO, recibir_codigo_invitacion),
                CallbackQueryHandler(cancelar_invitacion, pattern=r"^inv:cancelar$"),
            ],
        },
        fallbacks=[
            CommandHandler("start", cerrar_invitacion),
            CallbackQueryHandler(cerrar_invitacion, pattern=r"^(?!inv:cancelar$)"),
        ],
        allow_reentry=True,
        name="codigo_invitacion",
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
        CallbackQueryHandler(
            boton_de_formulario_terminado, pattern=r"^(lav:|asoc:cancelar$|inv:cancelar$)"
        )
    )
    aplicacion.add_handler(formulario_codigo(), group=GRUPO_CODIGO)
    # HU-003
    aplicacion.add_handler(formulario_registro(), group=GRUPO_REGISTRO)
    # HU-004
    aplicacion.add_handler(
        CallbackQueryHandler(resumen_generar_codigo, pattern=r"^op:generar_codigo$")
    )
    aplicacion.add_handler(CallbackQueryHandler(confirmar_generacion, pattern=r"^cod:si:\d+$"))
    aplicacion.add_handler(CallbackQueryHandler(cancelar_generacion, pattern=r"^cod:no$"))
    # HU-005
    aplicacion.add_handler(formulario_invitacion(), group=GRUPO_INVITACION)
    # HU-007
    aplicacion.add_handler(CallbackQueryHandler(ver_enlace, pattern=r"^op:ver_enlace$"))
