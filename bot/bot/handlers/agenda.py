"""COMP-001. Agenda y atención en el bot (SPEC-004): cancelación por el administrador (HU-302),
agenda del operario (HU-303), registro de la atención (HU-304) y agenda del administrador (HU-305).

El bot no decide nada: pinta la agenda que entrega la API (que ya quita el teléfono y los responsables
al operario, BR-309 y BR-310) y solo ofrece las acciones que la API marca como posibles; al confirmar,
la API valida permisos, transición y versión (RF-306, BR-307, ADR-011).
"""

from datetime import date, timedelta

from telegram import Update
from telegram.ext import Application, CallbackQueryHandler, ContextTypes

from bot import teclados, textos
from bot.api_cliente import ApiNoDisponible
from bot.handlers.configuracion import _datos_error, _yo_con_opcion
from bot.handlers.inicio import _api, _codigo_error, _es_aviso_requerido, _mostrar_aviso, enviar_menu_aparte

ESTADOS = {"A": "En atención", "F": "Finalizada", "N": "No asistió"}


def _fecha(compacta: str) -> str:
    return f"{compacta[:4]}-{compacta[4:6]}-{compacta[6:8]}"


async def _agenda(update: Update, contexto: ContextTypes.DEFAULT_TYPE, lavadero_id: int, fecha: str | None) -> dict | None:
    """GET agenda (sin fecha: hoy, lo decide la API). None si ya respondió (aviso, error o rechazo)."""
    consulta = update.callback_query
    usuario = update.effective_user
    api = _api(contexto)
    try:
        respuesta = await api.solicitar(
            "GET", f"/v1/lavaderos/{int(lavadero_id)}/agenda", usuario.id, params={"fecha": fecha} if fecha else None
        )
        if _es_aviso_requerido(respuesta):
            await _mostrar_aviso(api, usuario.id, consulta.edit_message_text)
            return None
    except ApiNoDisponible:
        await consulta.edit_message_text(textos.SERVICIO_NO_DISPONIBLE, reply_markup=teclados.teclado_reintentar(consulta.data))
        return None
    if respuesta.status_code != 200:
        # BR-300, BR-002: rechazo sin datos ajenos.
        await consulta.edit_message_text(textos.error_api(_codigo_error(respuesta)), reply_markup=teclados.teclado_menu_solo())
        return None
    return respuesta.json()


async def _mostrar(update: Update, contexto: ContextTypes.DEFAULT_TYPE, lavadero_id: int, fecha: str | None) -> None:
    datos = await _agenda(update, contexto, lavadero_id, fecha)
    if datos is None:
        return
    dia = date.fromisoformat(datos["fecha"])
    await update.callback_query.edit_message_text(
        textos.agenda(datos),
        reply_markup=teclados.teclado_agenda(
            lavadero_id, datos["fecha"], datos["reservas"], (dia - timedelta(days=1)).isoformat(),
            (dia + timedelta(days=1)).isoformat(),
        ),
    )


# RF-304, RF-305, RF-309: la agenda de hoy del lavadero elegido. "Cancelar reserva" (administrador)
# abre la misma agenda: desde cada reserva no iniciada se ofrece cancelar (BR-305).
async def abrir(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    opcion = consulta.data.split(":")[1]
    yo = await _yo_con_opcion(update, contexto, opcion)
    if yo is None:
        return
    await _mostrar(update, contexto, int(yo["eleccion"]["lavadero_id"]), None)


# DEC-306: cualquier fecha, pasada o futura.
async def otro_dia(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    _, _, lavadero_id, compacta = consulta.data.split(":")
    await _mostrar(update, contexto, int(lavadero_id), _fecha(compacta))


async def ver(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    _, _, lavadero_id, reserva_id, compacta = consulta.data.split(":")
    datos = await _agenda(update, contexto, int(lavadero_id), _fecha(compacta))
    if datos is None:
        return
    reserva = next((r for r in datos["reservas"] if r["id"] == int(reserva_id)), None)
    if reserva is None:
        await consulta.edit_message_text(textos.RESERVA_NO_EN_AGENDA, reply_markup=teclados.teclado_menu_solo())
        return
    await consulta.edit_message_text(
        textos.detalle_agenda(reserva), reply_markup=teclados.teclado_acciones_agenda(int(lavadero_id), reserva, datos["fecha"])
    )


async def _operar(update: Update, contexto: ContextTypes.DEFAULT_TYPE, ruta: str, cuerpo: dict, resultado) -> None:
    consulta = update.callback_query
    usuario = update.effective_user
    api = _api(contexto)
    await consulta.edit_message_reply_markup(reply_markup=None)  # guía, sección 2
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
        await responder(resultado(respuesta.json()))
        await enviar_menu_aparte(api, usuario.id, responder)
        return
    codigo = _codigo_error(respuesta)
    texto = textos.error_api(codigo) if respuesta.status_code == 403 else textos.error_gestion(codigo, _datos_error(respuesta))
    await responder(texto, reply_markup=teclados.teclado_menu_solo())


# ---------------------------------------------------------------- HU-304: registro de la atención


# BR-313: Finalizada y No asistió piden confirmación.
async def pedir_confirmacion(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    _, _, lavadero_id, reserva_id, version, codigo = consulta.data.split(":")
    await consulta.edit_message_text(
        textos.confirmar_estado(ESTADOS[codigo]),
        reply_markup=teclados.teclado_si_no(f"ag:e:{lavadero_id}:{reserva_id}:{version}:{codigo}", "ag:no"),
    )


# RF-306, BR-307: En atención sin confirmación; Finalizada y No asistió después de confirmar.
async def registrar_estado(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    await update.callback_query.answer()
    _, _, lavadero_id, reserva_id, version, codigo = update.callback_query.data.split(":")
    await _operar(
        update, contexto, f"/v1/lavaderos/{int(lavadero_id)}/reservas/{int(reserva_id)}/estado",
        {"nuevo_estado": ESTADOS[codigo], "version_esperada": int(version)}, textos.estado_registrado,
    )


# ---------------------------------------------------------------- HU-302: cancelación por el lavadero


async def resumen_cancelar(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    _, _, lavadero_id, reserva_id, version = consulta.data.split(":")
    await consulta.edit_message_text(
        textos.RESUMEN_CANCELAR_LAVADERO,
        reply_markup=teclados.teclado_si_no(f"ag:cs:{lavadero_id}:{reserva_id}:{version}", "ag:no"),
    )


# RF-303, BR-305: la API cancela y avisa al cliente una sola vez.
async def confirmar_cancelar(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    await update.callback_query.answer()
    _, _, lavadero_id, reserva_id, version = update.callback_query.data.split(":")
    await _operar(
        update, contexto, f"/v1/lavaderos/{int(lavadero_id)}/reservas/{int(reserva_id)}/cancelacion-lavadero",
        {"version_esperada": int(version)}, textos.cancelada_por_lavadero,
    )


async def no_confirmar(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    await consulta.edit_message_text(textos.AGENDA_SIN_CAMBIOS, reply_markup=teclados.teclado_menu_solo())


def registrar(aplicacion: Application) -> None:
    aplicacion.add_handler(CallbackQueryHandler(abrir, pattern=r"^op:(agenda|cancelar_reserva)$"))
    aplicacion.add_handler(CallbackQueryHandler(otro_dia, pattern=r"^ag:d:\d+:\d{8}$"))
    aplicacion.add_handler(CallbackQueryHandler(ver, pattern=r"^ag:r:\d+:\d+:\d{8}$"))
    aplicacion.add_handler(CallbackQueryHandler(pedir_confirmacion, pattern=r"^ag:q:\d+:\d+:\d+:[FN]$"))
    aplicacion.add_handler(CallbackQueryHandler(registrar_estado, pattern=r"^ag:e:\d+:\d+:\d+:[AFN]$"))
    aplicacion.add_handler(CallbackQueryHandler(resumen_cancelar, pattern=r"^ag:c:\d+:\d+:\d+$"))
    aplicacion.add_handler(CallbackQueryHandler(confirmar_cancelar, pattern=r"^ag:cs:\d+:\d+:\d+$"))
    aplicacion.add_handler(CallbackQueryHandler(no_confirmar, pattern=r"^ag:no$"))
