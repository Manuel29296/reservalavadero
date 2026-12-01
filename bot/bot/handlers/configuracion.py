"""COMP-001. Configuración del lavadero en el bot (SPEC-002): horario de atención (HU-100).

El bot no decide nada: muestra lo que entrega la API (GET /v1/lavaderos/{id}/configuracion),
arma el borrador en su memoria (ADR-009) y, solo al confirmar, pide a la API el cambio. La API
vuelve a verificar usuario, rol y lavadero y aplica las reglas (RF-110, BR-100).
Si el administrador cancela, no se guarda nada (BR-111, E3).
"""

from typing import Any

from telegram import Update
from telegram.ext import Application, CallbackQueryHandler, ContextTypes

from bot import teclados, textos
from bot.api_cliente import ApiNoDisponible, ClienteApi
from bot.handlers.inicio import (
    _api,
    _codigo_error,
    _es_aviso_requerido,
    _mostrar_aviso,
    _vista_menu,
    vista_resultado,
)

CLAVE_HORARIO = "horario_borrador"  # borrador del horario en la memoria del bot (ADR-009)


# ---------------------------------------------------------------- ayudas comunes


def _datos_error(respuesta) -> dict:
    try:
        return respuesta.json().get("datos") or {}
    except ValueError:
        return {}


async def _yo_con_opcion(update: Update, contexto: ContextTypes.DEFAULT_TYPE, opcion: str) -> dict | None:
    """Trae el menú vigente (GET /v1/yo). Devuelve None si ya respondió: aviso, error o botón viejo.

    BR-019, DEC-538: si la opción ya no está en el menú del rol elegido, se muestra el menú vigente.
    """
    consulta = update.callback_query
    usuario = update.effective_user
    api = _api(contexto)
    editar = consulta.edit_message_text
    try:
        respuesta = await api.solicitar("GET", "/v1/yo", usuario.id)
        if _es_aviso_requerido(respuesta):
            await _mostrar_aviso(api, usuario.id, editar)  # BR-001
            return None
    except ApiNoDisponible:
        await editar(textos.SERVICIO_NO_DISPONIBLE, reply_markup=teclados.teclado_reintentar(consulta.data))
        return None
    if respuesta.status_code != 200:
        await editar(textos.ERROR_INESPERADO, reply_markup=teclados.teclado_reintentar(consulta.data))
        return None
    yo = respuesta.json()
    if yo.get("eleccion") is None or opcion not in yo.get("opciones", []):
        texto, teclado = _vista_menu(yo)
        await editar(texto, reply_markup=teclado)
        return None
    return yo


async def _configuracion(
    api: ClienteApi, telegram_id: int, lavadero_id: int, editar, reintentar: str
) -> dict | None:
    """RF-109: configuración del lavadero elegido, según el rol (lo decide la API)."""
    try:
        respuesta = await api.solicitar("GET", f"/v1/lavaderos/{int(lavadero_id)}/configuracion", telegram_id)
    except ApiNoDisponible:
        await editar(textos.SERVICIO_NO_DISPONIBLE, reply_markup=teclados.teclado_reintentar(reintentar))
        return None
    if respuesta.status_code != 200:
        # BR-002: rechazo traducido, sin datos ajenos.
        await editar(textos.error_api(_codigo_error(respuesta)), reply_markup=teclados.teclado_menu_solo())
        return None
    return respuesta.json()


async def _resultado_con_menu(api: ClienteApi, telegram_id: int, responder, resultado: str) -> None:
    """Resultado de una operación seguido del menú vigente; si el menú no llega, solo 🏠 Menú."""
    try:
        respuesta = await api.solicitar("GET", "/v1/yo", telegram_id)
    except ApiNoDisponible:
        respuesta = None
    if respuesta is not None and respuesta.status_code == 200:
        texto, teclado = vista_resultado(resultado, respuesta.json())
        await responder(texto, reply_markup=teclado or teclados.teclado_menu_solo())
    else:
        await responder(resultado, reply_markup=teclados.teclado_menu_solo())


async def _formulario_terminado(update: Update) -> None:
    """DEC-532: botón de un formulario que ya terminó (o de antes de reiniciar el bot)."""
    consulta = update.callback_query
    await consulta.edit_message_text(textos.FORMULARIO_TERMINADO, reply_markup=teclados.teclado_menu_solo())


# ---------------------------------------------------------------- HU-100: horario de atención


def _borrador(contexto: ContextTypes.DEFAULT_TYPE) -> dict[str, Any] | None:
    return contexto.user_data.get(CLAVE_HORARIO)


async def _mostrar_semana(consulta, borrador: dict[str, Any]) -> None:
    await consulta.edit_message_text(
        textos.semana_horario(borrador["dias"]), reply_markup=teclados.teclado_semana_horario()
    )


# RF-101, RF-109, BR-100: abre el horario actual del lavadero elegido como borrador.
async def abrir_horario(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    yo = await _yo_con_opcion(update, contexto, "horario_atencion")
    if yo is None:
        return
    lavadero_id = int(yo["eleccion"]["lavadero_id"])
    config = await _configuracion(
        _api(contexto), update.effective_user.id, lavadero_id, consulta.edit_message_text, consulta.data
    )
    if config is None:
        return
    borrador = {
        "lavadero_id": lavadero_id,
        "dias": {d["dia_semana"]: [d["apertura"], d["cierre"]] for d in config["horario"] if d["atiende"]},
        "apertura": None,
    }
    contexto.user_data[CLAVE_HORARIO] = borrador
    await _mostrar_semana(consulta, borrador)


# Todos los botones "hor:*" del borrador (cada uno edita el mismo mensaje, guía sección 2).
async def boton_horario(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    borrador = _borrador(contexto)
    if borrador is None:
        await _formulario_terminado(update)
        return
    partes = consulta.data.split(":")
    accion, valores = partes[1], [int(p) for p in partes[2:]]
    if accion == "sem":  # ⬅️ Volver a la semana
        await _mostrar_semana(consulta, borrador)
    elif accion == "d":  # elegir un día
        await consulta.edit_message_text(
            textos.pregunta_dia(valores[0]), reply_markup=teclados.teclado_dia_horario(valores[0])
        )
    elif accion == "c":  # BR-103: día sin tramo = día cerrado
        borrador["dias"].pop(valores[0], None)
        await _mostrar_semana(consulta, borrador)
    elif accion == "a":  # el día atiende: hora de apertura
        await consulta.edit_message_text(
            textos.pregunta_hora(valores[0]), reply_markup=teclados.teclado_horas(valores[0], "ah")
        )
    elif accion in ("ah", "ch"):  # hora en punto elegida: minutos
        dia, horas = valores
        que = "apertura" if accion == "ah" else "cierre"
        await consulta.edit_message_text(
            textos.pregunta_minutos(dia, que),
            reply_markup=teclados.teclado_minutos(dia, horas, "am" if accion == "ah" else "cm"),
        )
    elif accion == "am":  # apertura completa: hora de cierre
        dia, horas, minutos = valores
        borrador["apertura"] = f"{horas:02d}:{minutos:02d}"
        await consulta.edit_message_text(
            textos.pregunta_hora(dia, borrador["apertura"]), reply_markup=teclados.teclado_horas(dia, "ch")
        )
    elif accion == "cm":  # cierre completo: el tramo queda en el borrador (lo valida la API al guardar)
        dia, horas, minutos = valores
        if borrador.get("apertura") is None:
            await _mostrar_semana(consulta, borrador)
            return
        borrador["dias"][dia] = [borrador["apertura"], f"{horas:02d}:{minutos:02d}"]
        borrador["apertura"] = None
        await _mostrar_semana(consulta, borrador)


# BR-111, guía sección 6: el cambio de horario pide confirmación con el resumen.
async def resumen_horario(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    borrador = _borrador(contexto)
    if borrador is None:
        await _formulario_terminado(update)
        return
    await consulta.edit_message_text(
        textos.resumen_horario(borrador["dias"]), reply_markup=teclados.teclado_confirmacion("hor")
    )


# RF-101, RF-111, AC-116, AC-117, AC-128: solo al confirmar se pide a la API guardar el horario.
async def confirmar_horario(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    borrador = _borrador(contexto)
    if borrador is None:
        await _formulario_terminado(update)
        return
    usuario = update.effective_user
    # Guía, sección 2: después de confirmar se quitan los botones (evita el doble clic).
    await consulta.edit_message_reply_markup(reply_markup=None)
    responder = consulta.message.reply_text
    api = _api(contexto)
    cuerpo = [
        {"dia_semana": dia, "apertura": tramo[0], "cierre": tramo[1]}
        for dia, tramo in sorted(borrador["dias"].items())
    ]
    try:
        respuesta = await api.solicitar(
            "PUT", f"/v1/lavaderos/{borrador['lavadero_id']}/horario", usuario.id, json=cuerpo
        )
        if _es_aviso_requerido(respuesta):
            contexto.user_data.pop(CLAVE_HORARIO, None)
            await _mostrar_aviso(api, usuario.id, responder)  # BR-001
            return
    except ApiNoDisponible:
        # ADR-009: no se guardó nada; se puede reintentar la confirmación.
        await responder(textos.SERVICIO_NO_DISPONIBLE, reply_markup=teclados.teclado_reintentar("hor:si"))
        return
    codigo = _codigo_error(respuesta)
    if respuesta.status_code == 200:
        contexto.user_data.pop(CLAVE_HORARIO, None)
        dias = {d["dia_semana"]: [d["apertura"], d["cierre"]] for d in respuesta.json()["horario"] if d["atiende"]}
        resultado = "\n".join([textos.HORARIO_GUARDADO, *textos.lineas_horario(dias)])
        await _resultado_con_menu(api, usuario.id, responder, resultado)
        return
    if respuesta.status_code == 409 and codigo == "cambio_rechazado":
        # RF-111, BR-107: cantidad y lista; el borrador sigue para corregirlo o cancelar.
        texto = textos.cambio_rechazado(_datos_error(respuesta))
    elif respuesta.status_code == 422:
        datos = _datos_error(respuesta)
        texto = textos.error_horario(datos.get("regla"), datos.get("dia_semana"))
    elif respuesta.status_code == 409:
        texto = textos.error_api(codigo)  # ultimo_dia (BR-105)
    else:
        # BR-002: sin permiso; el borrador se descarta.
        contexto.user_data.pop(CLAVE_HORARIO, None)
        await responder(textos.error_api(codigo), reply_markup=teclados.teclado_menu_solo())
        return
    await responder(texto, reply_markup=teclados.teclado_corregir_o_cancelar("hor"))


# ✏️ Corregir (desde el resumen o después de un rechazo): vuelve a la semana con el borrador.
async def resumen_horario_corregir(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    borrador = _borrador(contexto)
    if borrador is None:
        await _formulario_terminado(update)
        return
    await _mostrar_semana(consulta, borrador)


# BR-111, E3: cancelar o no confirmar no cambia el horario.
async def cancelar_horario(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    contexto.user_data.pop(CLAVE_HORARIO, None)
    await consulta.edit_message_text(textos.HORARIO_CANCELADO, reply_markup=teclados.teclado_menu_solo())


# ---------------------------------------------------------------- registro de handlers


def registrar(aplicacion: Application) -> None:
    # HU-100
    aplicacion.add_handler(CallbackQueryHandler(abrir_horario, pattern=r"^op:horario_atencion$"))
    aplicacion.add_handler(
        CallbackQueryHandler(boton_horario, pattern=r"^hor:(sem|[dca]:\d|(ah|ch):\d:\d+|(am|cm):\d:\d+:\d+)$")
    )
    aplicacion.add_handler(CallbackQueryHandler(resumen_horario, pattern=r"^hor:guardar$"))
    aplicacion.add_handler(CallbackQueryHandler(confirmar_horario, pattern=r"^hor:si$"))
    aplicacion.add_handler(CallbackQueryHandler(resumen_horario_corregir, pattern=r"^hor:corregir$"))
    aplicacion.add_handler(CallbackQueryHandler(cancelar_horario, pattern=r"^hor:cancelar$"))
