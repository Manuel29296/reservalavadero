"""COMP-001. Gestión de reservas del cliente en el bot (SPEC-004): cancelar (HU-300) y cambiar la
fecha y la hora (HU-301).

El bot no decide nada: lista las reservas activas que entrega la API, muestra el resumen y pide
confirmación (BR-313); la API valida permisos, plazo y reglas al confirmar (RF-308, DEC-311) con la
versión de la reserva (ADR-011). Cada botón lleva solo identificadores; en cada paso se vuelve a
pedir la reserva a la API, así el formulario no guarda datos en el bot.
"""

from datetime import datetime, timedelta

from telegram import Update
from telegram.ext import Application, CallbackQueryHandler, ContextTypes

from bot import teclados, textos
from bot.api_cliente import ApiNoDisponible
from bot.handlers import reservas
from bot.handlers.configuracion import _configuracion, _datos_error, _yo_con_opcion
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


# ---------------------------------------------------------------- HU-301: cambiar fecha y hora


# RF-301, DEC-304: mismo lavadero, servicio y tipo; se elige otra fecha en que el lavadero atiende.
async def elegir_fecha(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    partes = consulta.data.split(":")
    reserva_id = int(partes[2])
    pagina = int(partes[3]) if partes[1] == "mp" else 0
    encontrada = await _buscar(update, contexto, reserva_id)
    if encontrada is None:
        return
    grupo, _ = encontrada
    config = await _configuracion(
        _api(contexto), update.effective_user.id, grupo["lavadero_id"], consulta.edit_message_text, consulta.data
    )
    if config is None:
        return
    atiende = {d["dia_semana"] for d in config["horario"] if d["atiende"]}
    dias = [reservas.hoy() + timedelta(days=n) for n in range(reservas.DIAS_A_MOSTRAR + 1)]
    candidatas = [d.isoformat() for d in dias if d.weekday() in atiende]

    async def horas_de(fecha: str) -> list[str] | None:
        return await _horas(update, contexto, grupo, encontrada[1], fecha)

    desde = pagina * reservas.FECHAS_POR_PAGINA
    # DEC-577: solo las fechas con alguna hora disponible (sin contar la propia reserva).
    fechas = await reservas.fechas_con_horas(candidatas, horas_de, desde + reservas.FECHAS_POR_PAGINA + 1)
    if fechas is None:
        return
    if not fechas:
        await consulta.edit_message_text(textos.SIN_FECHAS, reply_markup=teclados.teclado_fechas_modificar(reserva_id, [], 0, False))
        return
    await consulta.edit_message_text(
        textos.ELIJA_FECHA,
        reply_markup=teclados.teclado_fechas_modificar(
            reserva_id, fechas[desde : desde + reservas.FECHAS_POR_PAGINA], pagina,
            len(fechas) > desde + reservas.FECHAS_POR_PAGINA,
        ),
    )


async def _horas(update: Update, contexto: ContextTypes.DEFAULT_TYPE, grupo: dict, reserva: dict, fecha: str):
    """GET disponibilidad sin contar la propia reserva (excluir_reserva_id). None si ya respondió."""
    consulta = update.callback_query
    try:
        respuesta = await _api(contexto).solicitar(
            "GET", f"/v1/lavaderos/{grupo['lavadero_id']}/disponibilidad", update.effective_user.id,
            params={"servicio_id": reserva["servicio_id"], "tipo_vehiculo_id": reserva["tipo_vehiculo_id"],
                    "fecha": fecha, "excluir_reserva_id": reserva["id"]},
        )
    except ApiNoDisponible:
        await consulta.edit_message_text(textos.SERVICIO_NO_DISPONIBLE, reply_markup=teclados.teclado_reintentar(consulta.data))
        return None
    if respuesta.status_code != 200:
        await consulta.edit_message_text(
            textos.error_gestion(_codigo_error(respuesta), _datos_error(respuesta)), reply_markup=teclados.teclado_menu_solo()
        )
        return None
    return respuesta.json()["horas"]


async def ver_horas(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    _, _, reserva_id, compacta = consulta.data.split(":")
    encontrada = await _buscar(update, contexto, int(reserva_id))
    if encontrada is None:
        return
    fecha = f"{compacta[:4]}-{compacta[4:6]}-{compacta[6:8]}"
    horas = await _horas(update, contexto, *encontrada, fecha)
    if horas is None:
        return
    texto = textos.horas_para_cambiar(fecha) if horas else textos.SIN_HORAS
    await consulta.edit_message_text(texto, reply_markup=teclados.teclado_horas_modificar(int(reserva_id), horas))


def _iso_local(compacta: str) -> str:
    """"202612101400" -> "2026-12-10T14:00:00-05:00" (hora de Bogotá, DEC-565)."""
    return f"{compacta[:4]}-{compacta[4:6]}-{compacta[6:8]}T{compacta[8:10]}:{compacta[10:12]}:00-05:00"


# BR-313, AC-306: resumen con la hora anterior y la nueva, misma duración y precio.
async def resumen_modificar(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    _, _, reserva_id, compacta = consulta.data.split(":")
    encontrada = await _buscar(update, contexto, int(reserva_id))
    if encontrada is None:
        return
    grupo, reserva = encontrada
    inicio = _iso_local(compacta)
    fin = (datetime.fromisoformat(inicio) + timedelta(minutes=reserva["duracion_min"])).isoformat()
    await consulta.edit_message_text(
        textos.resumen_modificar(reserva, grupo["lavadero"], inicio, fin),
        reply_markup=teclados.teclado_si_no(
            f"ge:ms:{grupo['lavadero_id']}:{reserva['id']}:{reserva['version']}:{compacta}", "ge:no"
        ),
    )


# RF-301, BR-303: la API valida todo al confirmar; si no hay cupo, ofrece las horas libres (AC-308).
async def confirmar_modificar(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    _, _, lavadero_id, reserva_id, version, compacta = consulta.data.split(":")
    usuario = update.effective_user
    api = _api(contexto)
    await consulta.edit_message_reply_markup(reply_markup=None)
    responder = consulta.message.reply_text
    try:
        respuesta = await api.solicitar(
            "POST", f"/v1/lavaderos/{int(lavadero_id)}/reservas/{int(reserva_id)}/modificacion", usuario.id,
            json={"version_esperada": int(version), "nuevo_inicio": _iso_local(compacta)},
        )
    except ApiNoDisponible:
        await responder(textos.SERVICIO_NO_DISPONIBLE, reply_markup=teclados.teclado_reintentar(consulta.data))
        return
    if respuesta.status_code == 200:
        await responder(textos.reserva_cambiada(respuesta.json()))
        await enviar_menu_aparte(api, usuario.id, responder)
        return
    codigo, datos = _codigo_error(respuesta), _datos_error(respuesta)
    if codigo == "cupo_agotado":
        libres = datos.get("horas_libres", [])
        await responder(
            textos.CUPO_AGOTADO_HORAS if libres else textos.CUPO_AGOTADO_OTRA_FECHA,
            reply_markup=teclados.teclado_horas_modificar(int(reserva_id), libres),
        )
        return
    await responder(textos.error_gestion(codigo, datos), reply_markup=teclados.teclado_menu_solo())


# ---------------------------------------------------------------- HU-306: historial del cliente


# RF-307, BR-312: páginas de 10, agrupadas por lavadero (lo arma la API).
async def ver_historial(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    pagina = 1 if consulta.data == "op:historial" else int(consulta.data.split(":")[2])
    usuario = update.effective_user
    api = _api(contexto)
    try:
        respuesta = await api.solicitar("GET", "/v1/yo/historial", usuario.id, params={"pagina": pagina})
        if _es_aviso_requerido(respuesta):
            await _mostrar_aviso(api, usuario.id, consulta.edit_message_text)
            return
    except ApiNoDisponible:
        await consulta.edit_message_text(textos.SERVICIO_NO_DISPONIBLE, reply_markup=teclados.teclado_reintentar(consulta.data))
        return
    if respuesta.status_code != 200:
        await consulta.edit_message_text(textos.error_api(_codigo_error(respuesta)), reply_markup=teclados.teclado_menu_solo())
        return
    datos = respuesta.json()
    texto = textos.historial(datos) if datos["lavaderos"] else textos.SIN_HISTORIAL
    await consulta.edit_message_text(texto, reply_markup=teclados.teclado_paginas("hi:p", pagina, datos["hay_mas"]))


def registrar(aplicacion: Application) -> None:
    # HU-306
    aplicacion.add_handler(CallbackQueryHandler(ver_historial, pattern=r"^(op:historial|hi:p:\d+)$"))
    # HU-301
    aplicacion.add_handler(CallbackQueryHandler(elegir_fecha, pattern=r"^ge:(m:\d+|mp:\d+:\d+)$"))
    aplicacion.add_handler(CallbackQueryHandler(ver_horas, pattern=r"^ge:mf:\d+:\d{8}$"))
    aplicacion.add_handler(CallbackQueryHandler(resumen_modificar, pattern=r"^ge:mh:\d+:\d{12}$"))
    aplicacion.add_handler(CallbackQueryHandler(confirmar_modificar, pattern=r"^ge:ms:\d+:\d+:\d+:\d{12}$"))
    aplicacion.add_handler(CallbackQueryHandler(abrir, pattern=rf"^op:{OPCION}$"))
    aplicacion.add_handler(CallbackQueryHandler(ver, pattern=r"^ge:r:\d+$"))
    aplicacion.add_handler(CallbackQueryHandler(no_confirmar, pattern=r"^ge:no$"))
    # HU-300
    aplicacion.add_handler(CallbackQueryHandler(resumen_cancelar, pattern=r"^ge:c:\d+$"))
    aplicacion.add_handler(CallbackQueryHandler(confirmar_cancelar, pattern=r"^ge:cs:\d+:\d+:\d+$"))
