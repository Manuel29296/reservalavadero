"""COMP-001. Reservar en el bot (SPEC-003): horas disponibles (HU-200), resumen y confirmación (HU-201)
y aviso de cupo agotado con las horas libres (HU-202).

El bot no decide nada: muestra lo que entrega la API (ofertas del lavadero elegido y horas
disponibles) y la API vuelve a verificar usuario, rol y lavadero en cada paso (RF-210, BR-200).
Cada botón lleva lo elegido hasta ese paso, así el formulario no guarda datos en el bot.
La consulta no retiene cupo (BR-210): la validación definitiva la hace la API al confirmar.
"""

from datetime import date, datetime, timedelta, timezone

from telegram import Update
from telegram.ext import Application, CallbackQueryHandler, ContextTypes

from bot import teclados, textos
from bot.api_cliente import ApiNoDisponible
from bot.handlers.configuracion import _configuracion, _datos_error, _yo_con_opcion
from bot.handlers.inicio import _api, _codigo_error, _es_aviso_requerido, _mostrar_aviso, enviar_menu_aparte

OPCION_RESERVAR = "reservar"
FECHAS_POR_PAGINA = 6
DIAS_A_MOSTRAR = 90  # máximo horizonte permitido (BR-106 de SPEC-002); la API aplica el del lavadero.
# DEC-565: Colombia no cambia de hora en el año; el bot solo usa la fecha de hoy para listar botones.
ZONA_BOGOTA_FIJA = timezone(timedelta(hours=-5))


def hoy() -> date:
    """Fecha de hoy en Bogotá (se reemplaza en las pruebas)."""
    return datetime.now(ZONA_BOGOTA_FIJA).date()


def _ids(data: str) -> list[int]:
    return [int(parte) for parte in data.split(":")[2:]]


def _tipos(ofertas: list[dict]) -> list[dict]:
    """Tipos de vehículo con alguna combinación ofrecida, sin repetir, en el orden de la API."""
    vistos: dict[int, dict] = {}
    for o in ofertas:
        vistos.setdefault(o["tipo_vehiculo_id"], {"id": o["tipo_vehiculo_id"], "nombre": o["tipo_vehiculo"]})
    return list(vistos.values())


async def _ofertas(update: Update, contexto: ContextTypes.DEFAULT_TYPE, lavadero_id: int) -> dict | None:
    consulta = update.callback_query
    return await _configuracion(
        _api(contexto), update.effective_user.id, lavadero_id, consulta.edit_message_text, consulta.data
    )


# RF-200, RF-211, BR-201: abre reservar con el lavadero elegido y muestra los tipos de vehículo.
async def abrir_reservar(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    yo = await _yo_con_opcion(update, contexto, OPCION_RESERVAR)
    if yo is None:
        return
    lavadero_id = int(yo["eleccion"]["lavadero_id"])
    config = await _ofertas(update, contexto, lavadero_id)
    if config is None:
        return
    tipos = _tipos(config["ofertas"])
    if not tipos:
        await consulta.edit_message_text(textos.SIN_OFERTAS, reply_markup=teclados.teclado_menu_solo())
        return
    await consulta.edit_message_text(
        textos.ELIJA_TIPO_VEHICULO, reply_markup=teclados.teclado_tipos_reserva(lavadero_id, tipos)
    )


# BR-201, DEC-208: servicios ofrecidos para el tipo elegido, con duración y precio vigentes.
async def elegir_tipo(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    lavadero_id, tipo_id = _ids(consulta.data)
    config = await _ofertas(update, contexto, lavadero_id)
    if config is None:
        return
    ofertas = [o for o in config["ofertas"] if o["tipo_vehiculo_id"] == tipo_id]
    if not ofertas:
        await consulta.edit_message_text(textos.error_api("no_ofrecido"), reply_markup=teclados.teclado_menu_solo())
        return
    await consulta.edit_message_text(
        textos.elija_servicio(ofertas[0]["tipo_vehiculo"], ofertas),
        reply_markup=teclados.teclado_servicios_reserva(lavadero_id, tipo_id, ofertas),
    )


async def fechas_con_horas(candidatas: list[str], horas_de, necesarias: int) -> list[str] | None:
    """DEC-577: de las fechas en que el lavadero atiende, solo las que tienen alguna hora disponible.

    Pregunta a la API fecha por fecha (en orden) y se detiene al reunir las que hacen falta para
    la página pedida más una, para saber si hay "Más fechas". `horas_de` devuelve las horas de la
    fecha, o None si ya respondió un error o rechazo (entonces no se sigue).
    """
    encontradas: list[str] = []
    for fecha in candidatas:
        horas = await horas_de(fecha)
        if horas is None:
            return None
        if horas:
            encontradas.append(fecha)
            if len(encontradas) >= necesarias:
                break
    return encontradas


# RF-200: fechas en las que el lavadero atiende y tienen horas disponibles, desde hoy, 6 por página.
async def elegir_fecha(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    partes = _ids(consulta.data)
    lavadero_id, tipo_id, servicio_id = partes[:3]
    pagina = partes[3] if consulta.data.startswith("res:p:") else 0
    config = await _ofertas(update, contexto, lavadero_id)
    if config is None:
        return
    atiende = {d["dia_semana"] for d in config["horario"] if d["atiende"]}
    dias = [hoy() + timedelta(days=n) for n in range(DIAS_A_MOSTRAR + 1)]
    candidatas = [d.isoformat() for d in dias if d.weekday() in atiende]

    async def horas_de(fecha: str) -> list[str] | None:
        datos = await _disponibilidad(update, contexto, lavadero_id, tipo_id, servicio_id, fecha)
        if datos is None:
            return None
        if datos.get("maximo_alcanzado"):
            # RF-201, BR-208: en el máximo de reservas activas no hay horas en ninguna fecha.
            await consulta.edit_message_text(
                textos.maximo_alcanzado(datos.get("maximo")), reply_markup=teclados.teclado_menu_solo()
            )
            return None
        return datos["horas"]

    desde = pagina * FECHAS_POR_PAGINA
    fechas = await fechas_con_horas(candidatas, horas_de, desde + FECHAS_POR_PAGINA + 1)
    if fechas is None:
        return
    if not fechas:
        await consulta.edit_message_text(
            textos.SIN_FECHAS, reply_markup=teclados.teclado_fechas_reserva(lavadero_id, tipo_id, servicio_id, [], 0, False)
        )
        return
    await consulta.edit_message_text(
        textos.ELIJA_FECHA,
        reply_markup=teclados.teclado_fechas_reserva(
            lavadero_id, tipo_id, servicio_id, fechas[desde : desde + FECHAS_POR_PAGINA], pagina,
            len(fechas) > desde + FECHAS_POR_PAGINA,
        ),
    )


async def _disponibilidad(update: Update, contexto: ContextTypes.DEFAULT_TYPE, lavadero_id, tipo_id, servicio_id, fecha):
    """GET disponibilidad. Devuelve el cuerpo, o None si ya respondió (aviso, error o rechazo)."""
    consulta = update.callback_query
    usuario = update.effective_user
    api = _api(contexto)
    editar = consulta.edit_message_text
    try:
        respuesta = await api.solicitar(
            "GET",
            f"/v1/lavaderos/{lavadero_id}/disponibilidad",
            usuario.id,
            params={"servicio_id": servicio_id, "tipo_vehiculo_id": tipo_id, "fecha": fecha},
        )
        if _es_aviso_requerido(respuesta):
            await _mostrar_aviso(api, usuario.id, editar)  # BR-001
            return None
    except ApiNoDisponible:
        await editar(textos.SERVICIO_NO_DISPONIBLE, reply_markup=teclados.teclado_reintentar(consulta.data))
        return None
    if respuesta.status_code != 200:
        # BR-002, BR-201: rechazo traducido, sin datos ajenos.
        await editar(textos.error_api(_codigo_error(respuesta)), reply_markup=teclados.teclado_menu_solo())
        return None
    return respuesta.json()


# RF-200, RF-201, BR-210: horas disponibles de la fecha elegida (sin retener cupo).
async def ver_horas(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    lavadero_id, tipo_id, servicio_id, compacta = _ids(consulta.data)
    texto_fecha = str(compacta)
    fecha = f"{texto_fecha[:4]}-{texto_fecha[4:6]}-{texto_fecha[6:8]}"
    datos = await _disponibilidad(update, contexto, lavadero_id, tipo_id, servicio_id, fecha)
    if datos is None:
        return
    if datos.get("maximo_alcanzado"):
        # RF-201, BR-208, AC-214: en el máximo de reservas activas no hay horas para elegir.
        await consulta.edit_message_text(
            textos.maximo_alcanzado(datos.get("maximo")), reply_markup=teclados.teclado_menu_solo()
        )
        return
    texto = textos.horas_disponibles(datos) if datos["horas"] else textos.SIN_HORAS
    await consulta.edit_message_text(
        texto, reply_markup=teclados.teclado_horas_reserva(lavadero_id, tipo_id, servicio_id, datos["horas"])
    )


def _inicio_local(compacta: str) -> str:
    """"202612070900" -> "2026-12-07T09:00": hora de Bogotá sin zona; la API la interpreta (DEC-567)."""
    return f"{compacta[:4]}-{compacta[4:6]}-{compacta[6:8]}T{compacta[8:10]}:{compacta[10:12]}"


def _solicitud_reserva(data: str) -> tuple[int, int, int, str, dict]:
    partes = data.split(":")
    lavadero_id, tipo_id, servicio_id = (int(p) for p in partes[2:5])
    compacta = partes[5]
    cuerpo = {"servicio_id": servicio_id, "tipo_vehiculo_id": tipo_id, "inicio": _inicio_local(compacta)}
    return lavadero_id, tipo_id, servicio_id, compacta, cuerpo


# RF-202, DEC-208, AC-211: resumen (lavadero, servicio, tipo, fecha, inicio y fin, duración y precio)
# con Confirmar, Corregir y Cancelar. No se pide placa ni otro dato.
async def ver_resumen(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    usuario = update.effective_user
    api = _api(contexto)
    editar = consulta.edit_message_text
    lavadero_id, tipo_id, servicio_id, compacta, cuerpo = _solicitud_reserva(consulta.data)
    try:
        respuesta = await api.solicitar("POST", f"/v1/lavaderos/{lavadero_id}/reservas/resumen", usuario.id, json=cuerpo)
        if _es_aviso_requerido(respuesta):
            await _mostrar_aviso(api, usuario.id, editar)  # BR-001
            return
    except ApiNoDisponible:
        await editar(textos.SERVICIO_NO_DISPONIBLE, reply_markup=teclados.teclado_reintentar(consulta.data))
        return
    if respuesta.status_code != 200:
        await editar(
            textos.error_reserva(_codigo_error(respuesta), _datos_error(respuesta)),
            reply_markup=teclados.teclado_otra_fecha(lavadero_id, tipo_id, servicio_id),
        )
        return
    await editar(
        textos.resumen_reserva(respuesta.json()),
        reply_markup=teclados.teclado_confirmar_reserva(lavadero_id, tipo_id, servicio_id, compacta),
    )


# RF-203, RF-207, BR-211, BR-212, AC-211, AC-213: solo al confirmar se pide a la API crear la
# reserva; la API valida todo otra vez. La confirmación va como mensaje nuevo y el menú aparte (DEC-546).
async def confirmar_reserva(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    usuario = update.effective_user
    api = _api(contexto)
    lavadero_id, tipo_id, servicio_id, _, cuerpo = _solicitud_reserva(consulta.data)
    # Guía, sección 2: después de confirmar se quitan los botones (evita el doble clic).
    await consulta.edit_message_reply_markup(reply_markup=None)
    responder = consulta.message.reply_text
    try:
        respuesta = await api.solicitar("POST", f"/v1/lavaderos/{lavadero_id}/reservas", usuario.id, json=cuerpo)
        if _es_aviso_requerido(respuesta):
            await _mostrar_aviso(api, usuario.id, responder)  # BR-001
            return
    except ApiNoDisponible:
        await responder(textos.SERVICIO_NO_DISPONIBLE, reply_markup=teclados.teclado_reintentar(consulta.data))
        return
    if respuesta.status_code == 201:
        await responder(textos.reserva_confirmada(respuesta.json()))
        await enviar_menu_aparte(api, usuario.id, responder)
        return
    codigo = _codigo_error(respuesta)
    if codigo == "cupo_agotado":
        # RF-205, AC-218: horas libres actualizadas de esa fecha y servicio, o invitación a otra fecha.
        libres = _datos_error(respuesta).get("horas_libres", [])
        await responder(
            textos.CUPO_AGOTADO_HORAS if libres else textos.CUPO_AGOTADO_OTRA_FECHA,
            reply_markup=teclados.teclado_horas_libres(lavadero_id, tipo_id, servicio_id, libres),
        )
        return
    await responder(
        textos.error_reserva(_codigo_error(respuesta), _datos_error(respuesta)),
        reply_markup=teclados.teclado_otra_fecha(lavadero_id, tipo_id, servicio_id),
    )


# BR-211, E6: cancelar no crea nada.
async def cancelar_reserva(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    await consulta.edit_message_text(textos.RESERVA_CANCELADA, reply_markup=teclados.teclado_menu_solo())


# ---------------------------------------------------------------- HU-205: Mis reservas activas


# RF-208, BR-213, AC-225: reservas activas propias agrupadas por lavadero (la API decide cuáles).
async def ver_mis_reservas(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    usuario = update.effective_user
    api = _api(contexto)
    editar = consulta.edit_message_text
    try:
        respuesta = await api.solicitar("GET", "/v1/yo/reservas-activas", usuario.id)
        if _es_aviso_requerido(respuesta):
            await _mostrar_aviso(api, usuario.id, editar)  # BR-001
            return
    except ApiNoDisponible:
        await editar(textos.SERVICIO_NO_DISPONIBLE, reply_markup=teclados.teclado_reintentar(consulta.data))
        return
    if respuesta.status_code != 200:
        # RF-211, BR-002: sin el rol cliente elegido se rechaza sin datos ajenos.
        await editar(textos.error_api(_codigo_error(respuesta)), reply_markup=teclados.teclado_menu_solo())
        return
    await editar(textos.mis_reservas_activas(respuesta.json()["lavaderos"]), reply_markup=teclados.teclado_menu_solo())


def registrar(aplicacion: Application) -> None:
    # HU-205
    aplicacion.add_handler(CallbackQueryHandler(ver_mis_reservas, pattern=r"^op:mis_reservas_activas$"))
    # HU-200
    aplicacion.add_handler(CallbackQueryHandler(abrir_reservar, pattern=r"^op:reservar$"))
    aplicacion.add_handler(CallbackQueryHandler(elegir_tipo, pattern=r"^res:t:\d+:\d+$"))
    aplicacion.add_handler(CallbackQueryHandler(elegir_fecha, pattern=r"^res:(s:\d+:\d+:\d+|p:\d+:\d+:\d+:\d+)$"))
    aplicacion.add_handler(CallbackQueryHandler(ver_horas, pattern=r"^res:f:\d+:\d+:\d+:\d{8}$"))
    aplicacion.add_handler(CallbackQueryHandler(cancelar_reserva, pattern=r"^res:no$"))
    # HU-201
    aplicacion.add_handler(CallbackQueryHandler(ver_resumen, pattern=r"^res:h:\d+:\d+:\d+:\d{12}$"))
    aplicacion.add_handler(CallbackQueryHandler(confirmar_reserva, pattern=r"^res:si:\d+:\d+:\d+:\d{12}$"))
