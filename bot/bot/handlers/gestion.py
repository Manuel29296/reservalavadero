"""COMP-001. Gestión de reservas del cliente en el bot (SPEC-004): cancelar (HU-300) y cambiar la
fecha y la hora (HU-301).

El bot no decide nada: lista las reservas activas que entrega la API, muestra el resumen y pide
confirmación (BR-313); la API valida permisos, plazo y reglas al confirmar (RF-308, DEC-311) con la
versión de la reserva (ADR-011). Cada botón lleva solo identificadores; en cada paso se vuelve a
pedir la reserva a la API, así el formulario no guarda datos en el bot.
"""

from telegram import Update
from telegram.ext import Application, CallbackQueryHandler, ContextTypes

from bot import teclados, textos
from bot.api_cliente import ApiNoDisponible
from bot.handlers.configuracion import _datos_error, _yo_con_opcion
from bot.handlers.inicio import _api, _codigo_error, _es_aviso_requerido, _mostrar_aviso, enviar_menu_aparte

OPCION = "modificar_cancelar"


async def _activas(update: Update, contexto: ContextTypes.DEFAULT_TYPE, editar) -> list[dict] | None:
    """GET /v1/yo/reservas-activas: grupos por lavadero, o None si ya respondió."""
    consulta = update.callback_query
    usuario = update.effective_user
    api = _api(contexto)
    try:
        respuesta = await api.solicitar("GET", "/v1/yo/reservas-activas", usuario.id)
        if _es_aviso_requerido(respuesta):
            await _mostrar_aviso(api, usuario.id, editar)  # BR-001
            return None
    except ApiNoDisponible:
        await editar(textos.SERVICIO_NO_DISPONIBLE, reply_markup=teclados.teclado_reintentar(consulta.data))
        return None
    if respuesta.status_code != 200:
        await editar(textos.error_api(_codigo_error(respuesta)), reply_markup=teclados.teclado_menu_solo())
        return None
    return respuesta.json()["lavaderos"]


async def _buscar(update: Update, contexto: ContextTypes.DEFAULT_TYPE, reserva_id: int) -> tuple[dict, dict] | None:
    """(grupo, reserva) de una reserva activa propia; si ya no está activa lo dice (o None si ya respondió)."""
    editar = update.callback_query.edit_message_text
    grupos = await _activas(update, contexto, editar)
    if grupos is None:
        return None
    for grupo in grupos:
        for reserva in grupo["reservas"]:
            if reserva["id"] == reserva_id:
                return grupo, reserva
    await editar(textos.RESERVA_YA_NO_ACTIVA, reply_markup=teclados.teclado_menu_solo())
    return None


# RF-309, BR-300: reservas activas del lavadero elegido (las de otros lavaderos se gestionan eligiéndolo).
async def abrir(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    yo = await _yo_con_opcion(update, contexto, OPCION)
    if yo is None:
        return
    grupos = await _activas(update, contexto, consulta.edit_message_text)
    if grupos is None:
        return
    lavadero_id = int(yo["eleccion"]["lavadero_id"])
    reservas = next((g["reservas"] for g in grupos if g["lavadero_id"] == lavadero_id), [])
    if not reservas:
        await consulta.edit_message_text(textos.SIN_RESERVAS_EN_LAVADERO, reply_markup=teclados.teclado_menu_solo())
        return
    await consulta.edit_message_text(textos.ELIJA_RESERVA, reply_markup=teclados.teclado_reservas_gestion(reservas))


async def ver(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    encontrada = await _buscar(update, contexto, int(consulta.data.split(":")[2]))
    if encontrada is None:
        return
    grupo, reserva = encontrada
    await consulta.edit_message_text(
        textos.detalle_reserva(reserva, grupo["lavadero"]), reply_markup=teclados.teclado_acciones_reserva(reserva["id"])
    )


# ---------------------------------------------------------------- HU-300: cancelar


# BR-313: resumen y confirmación antes de cancelar.
async def resumen_cancelar(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    encontrada = await _buscar(update, contexto, int(consulta.data.split(":")[2]))
    if encontrada is None:
        return
    grupo, reserva = encontrada
    await consulta.edit_message_text(
        textos.resumen_cancelar(reserva, grupo["lavadero"]),
        reply_markup=teclados.teclado_si_no(f"ge:cs:{grupo['lavadero_id']}:{reserva['id']}:{reserva['version']}", "ge:no"),
    )


async def _operar(update: Update, contexto: ContextTypes.DEFAULT_TYPE, ruta: str, cuerpo: dict, resultado) -> None:
    """Confirmación: quita los botones, llama a la API y responde en un mensaje nuevo con el menú aparte."""
    consulta = update.callback_query
    usuario = update.effective_user
    api = _api(contexto)
    await consulta.edit_message_reply_markup(reply_markup=None)  # guía, sección 2: evita el doble clic
    responder = consulta.message.reply_text
    try:
        respuesta = await api.solicitar("POST", ruta, usuario.id, json=cuerpo)
        if _es_aviso_requerido(respuesta):
            await _mostrar_aviso(api, usuario.id, responder)
            return
    except ApiNoDisponible:
        await responder(textos.SERVICIO_NO_DISPONIBLE, reply_markup=teclados.teclado_reintentar(consulta.data))
        return
    if respuesta.status_code == 200:
        await responder(resultado(respuesta.json()))  # RF-310: en la misma respuesta
        await enviar_menu_aparte(api, usuario.id, responder)
        return
    await responder(
        textos.error_gestion(_codigo_error(respuesta), _datos_error(respuesta)), reply_markup=teclados.teclado_menu_solo()
    )


# RF-300, DEC-311: la API valida el plazo vigente al confirmar.
async def confirmar_cancelar(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    await update.callback_query.answer()
    _, _, lavadero_id, reserva_id, version = update.callback_query.data.split(":")
    await _operar(
        update, contexto, f"/v1/lavaderos/{int(lavadero_id)}/reservas/{int(reserva_id)}/cancelacion",
        {"version_esperada": int(version)}, textos.reserva_cancelada,
    )


# BR-313, E6: no confirmar no cambia nada.
async def no_confirmar(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    await consulta.edit_message_text(textos.GESTION_SIN_CAMBIOS, reply_markup=teclados.teclado_menu_solo())


def registrar(aplicacion: Application) -> None:
    aplicacion.add_handler(CallbackQueryHandler(abrir, pattern=rf"^op:{OPCION}$"))
    aplicacion.add_handler(CallbackQueryHandler(ver, pattern=r"^ge:r:\d+$"))
    aplicacion.add_handler(CallbackQueryHandler(no_confirmar, pattern=r"^ge:no$"))
    # HU-300
    aplicacion.add_handler(CallbackQueryHandler(resumen_cancelar, pattern=r"^ge:c:\d+$"))
    aplicacion.add_handler(CallbackQueryHandler(confirmar_cancelar, pattern=r"^ge:cs:\d+:\d+:\d+$"))
