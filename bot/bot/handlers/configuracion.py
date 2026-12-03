"""COMP-001. Configuración del lavadero en el bot (SPEC-002): horario de atención (HU-100),
puestos (HU-101) y tipos de vehículo, servicios y tarifas (HU-102),
parámetros de reserva (HU-103), activación del lavadero (HU-104) y consulta de servicios y
horario (HU-105).

El bot no decide nada: muestra lo que entrega la API (GET /v1/lavaderos/{id}/configuracion),
arma el borrador en su memoria (ADR-009) y, solo al confirmar, pide a la API el cambio. La API
vuelve a verificar usuario, rol y lavadero y aplica las reglas (RF-110, BR-100).
Si el administrador cancela, no se guarda nada (BR-111, E3).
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


async def _mostrar_semana(consulta, borrador: dict[str, Any], copiar_desde: int | None = None) -> None:
    await consulta.edit_message_text(
        textos.semana_horario(borrador["dias"], copiar_desde),
        reply_markup=teclados.teclado_semana_horario(copiar_desde),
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
        await _mostrar_semana(consulta, borrador, copiar_desde=dia)  # DEC-579
    elif accion == "cp":  # DEC-579: copiar el tramo del día a lunes–viernes (5) o a toda la semana (7)
        dia, hasta = valores
        tramo = borrador["dias"].get(dia)
        if tramo is not None:
            for destino in range(hasta):
                borrador["dias"][destino] = list(tramo)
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



# ---------------------------------------------------------------- HU-101: puestos


def _vista_puestos(config: dict, resultado: str | None = None) -> tuple[str, Any]:
    texto = textos.lista_puestos(config["puestos"], config["capacidad"])
    if resultado:
        texto = f"{resultado}\n{texto}"
    return texto, teclados.teclado_puestos(config["lavadero"]["id"], config["puestos"])


async def _mostrar_puestos(
    api: ClienteApi, telegram_id: int, lavadero_id: int, enviar, reintentar: str, resultado: str | None = None
) -> None:
    config = await _configuracion(api, telegram_id, lavadero_id, enviar, reintentar)
    if config is None:
        return
    texto, teclado = _vista_puestos(config, resultado)
    await enviar(texto, reply_markup=teclado)


# RF-102, RF-109, BR-102, AC-118: puestos con su estado y la capacidad real que calcula la API.
async def abrir_puestos(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    yo = await _yo_con_opcion(update, contexto, "puestos")
    if yo is None:
        return
    await _mostrar_puestos(
        _api(contexto), update.effective_user.id, int(yo["eleccion"]["lavadero_id"]),
        consulta.edit_message_text, consulta.data,
    )


# BR-111: desactivar un puesto pide confirmación con el resumen (nombre y capacidad).
async def resumen_desactivar_puesto(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    _, _, lavadero_id, puesto_id = consulta.data.split(":")
    config = await _configuracion(
        _api(contexto), update.effective_user.id, int(lavadero_id), consulta.edit_message_text, consulta.data
    )
    if config is None:
        return
    puesto = next((p for p in config["puestos"] if p["id"] == int(puesto_id)), None)
    if puesto is None or puesto["estado"] != "Activo":
        # Botón viejo: se muestra la lista vigente.
        texto, teclado = _vista_puestos(config)
        await consulta.edit_message_text(texto, reply_markup=teclado)
        return
    await consulta.edit_message_text(
        textos.resumen_desactivar_puesto(puesto["nombre"], config["capacidad"]),
        reply_markup=teclados.teclado_confirmar_desactivacion("pue", int(lavadero_id), int(puesto_id)),
    )


async def _cambiar_estado_puesto(update: Update, contexto: ContextTypes.DEFAULT_TYPE, ruta: str, enviar) -> None:
    """Llama a la API y muestra el resultado con la lista actualizada (o el rechazo)."""
    consulta = update.callback_query
    usuario = update.effective_user
    api = _api(contexto)
    lavadero_id = int(consulta.data.split(":")[2])
    try:
        respuesta = await api.solicitar("POST", ruta, usuario.id)
        if _es_aviso_requerido(respuesta):
            await _mostrar_aviso(api, usuario.id, enviar)  # BR-001
            return
    except ApiNoDisponible:
        await enviar(textos.SERVICIO_NO_DISPONIBLE, reply_markup=teclados.teclado_reintentar(consulta.data))
        return
    codigo = _codigo_error(respuesta)
    if respuesta.status_code == 200:
        puesto = respuesta.json()
        if puesto["estado"] == "Inactivo":
            # HU-206, RF-209: informa cuántas reservas futuras pasaron a otros puestos.
            resultado = textos.puesto_desactivado(puesto["nombre"], puesto.get("reasignadas", 0))
        else:
            resultado = textos.puesto_reactivado(puesto["nombre"])
        await _mostrar_puestos(api, usuario.id, lavadero_id, enviar, "op:puestos", resultado)
        return
    if respuesta.status_code == 409 and codigo == "cambio_rechazado":
        texto = textos.cambio_rechazado(_datos_error(respuesta))  # RF-111, BR-107 a (AC-109)
    elif respuesta.status_code == 409 and codigo == "reserva_en_curso":
        texto = textos.reserva_en_curso(_datos_error(respuesta))  # HU-206, BR-206, AC-233
    else:
        texto = textos.error_api(codigo)  # ultimo_puesto, sin_permiso, puesto_no_encontrado
    await enviar(texto, reply_markup=teclados.teclado_menu_solo())


# RF-102, RF-111: solo al confirmar se pide a la API desactivar el puesto.
async def confirmar_desactivar_puesto(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    _, _, lavadero_id, puesto_id = consulta.data.split(":")
    # Guía, sección 2: después de confirmar se quitan los botones (evita el doble clic).
    await consulta.edit_message_reply_markup(reply_markup=None)
    await _cambiar_estado_puesto(
        update, contexto, f"/v1/lavaderos/{int(lavadero_id)}/puestos/{int(puesto_id)}/desactivacion",
        consulta.message.reply_text,
    )


# RF-102, AC-118: reactivar no pide confirmación; se edita el mismo mensaje con la lista nueva.
async def reactivar_puesto(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    _, _, lavadero_id, puesto_id = consulta.data.split(":")
    await _cambiar_estado_puesto(
        update, contexto, f"/v1/lavaderos/{int(lavadero_id)}/puestos/{int(puesto_id)}/reactivacion",
        consulta.edit_message_text,
    )


# BR-111, E3: no confirmar no cambia nada.
async def cancelar_desactivacion(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    await consulta.edit_message_text(textos.DESACTIVACION_CANCELADA, reply_markup=teclados.teclado_menu_solo())


# ---------------------------------------------------------------- HU-102: tipos, servicios y tarifas


async def _mostrar_catalogo(
    api: ClienteApi, telegram_id: int, lavadero_id: int, enviar, que: str, resultado: str | None = None
) -> None:
    """que: "tipos" o "servicios". Pinta la lista que entrega la API (RF-109)."""
    reintentar = "op:tipos_vehiculo" if que == "tipos" else "op:servicios_tarifas"
    config = await _configuracion(api, telegram_id, lavadero_id, enviar, reintentar)
    if config is None:
        return
    if que == "tipos":
        texto = textos.lista_tipos(config["tipos_vehiculo"])
        teclado = teclados.teclado_tipos(lavadero_id, config["tipos_vehiculo"])
    else:
        texto = textos.lista_servicios(config)
        teclado = teclados.teclado_servicios(lavadero_id, config["servicios"])
    await enviar(f"{resultado}\n{texto}" if resultado else texto, reply_markup=teclado)


# RF-103, RF-109: tipos de vehículo del lavadero elegido.
async def abrir_tipos(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    yo = await _yo_con_opcion(update, contexto, "tipos_vehiculo")
    if yo is None:
        return
    await _mostrar_catalogo(
        _api(contexto), update.effective_user.id, int(yo["eleccion"]["lavadero_id"]), consulta.edit_message_text, "tipos"
    )


# RF-104 a RF-106, RF-109: servicios con su duración y tarifa por tipo de vehículo.
async def abrir_servicios(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    yo = await _yo_con_opcion(update, contexto, "servicios_tarifas")
    if yo is None:
        return
    await _mostrar_catalogo(
        _api(contexto), update.effective_user.id, int(yo["eleccion"]["lavadero_id"]),
        consulta.edit_message_text, "servicios",
    )


# DEC-582: desactivar (con confirmación) y reactivar tipos de vehículo y servicios, con las mismas
# pantallas de los puestos. Prefijos de los botones: "tip" (tipos) y "ser" (servicios).
CATALOGO = {
    "tip": ("tipo", "tipos", "tipos-vehiculo", "tipos_vehiculo", "op:tipos_vehiculo"),
    "ser": ("servicio", "servicios", "servicios", "servicios", "op:servicios_tarifas"),
}


async def resumen_desactivar_catalogo(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    prefijo, _, lavadero_id, elemento_id = consulta.data.split(":")
    que, pantalla, _, clave, _ = CATALOGO[prefijo]
    config = await _configuracion(
        _api(contexto), update.effective_user.id, int(lavadero_id), consulta.edit_message_text, consulta.data
    )
    if config is None:
        return
    elemento = next((e for e in config[clave] if e["id"] == int(elemento_id)), None)
    if elemento is None or elemento["estado"] != "Activo":
        # Botón viejo: se muestra la lista vigente.
        await _mostrar_catalogo(_api(contexto), update.effective_user.id, int(lavadero_id), consulta.edit_message_text, pantalla)
        return
    await consulta.edit_message_text(
        textos.resumen_desactivar_catalogo(que, elemento["nombre"]),
        reply_markup=teclados.teclado_confirmar_desactivacion(prefijo, int(lavadero_id), int(elemento_id)),
    )


async def _cambiar_estado_catalogo(update: Update, contexto: ContextTypes.DEFAULT_TYPE, accion: str, enviar) -> None:
    """accion: "desactivacion" o "reactivacion". Muestra la lista nueva o el motivo del rechazo."""
    consulta = update.callback_query
    usuario = update.effective_user
    api = _api(contexto)
    prefijo, _, lavadero_id, elemento_id = consulta.data.split(":")
    que, pantalla, ruta, _, reintentar = CATALOGO[prefijo]
    try:
        respuesta = await api.solicitar(
            "POST", f"/v1/lavaderos/{int(lavadero_id)}/{ruta}/{int(elemento_id)}/{accion}", usuario.id
        )
        if _es_aviso_requerido(respuesta):
            await _mostrar_aviso(api, usuario.id, enviar)  # BR-001
            return
    except ApiNoDisponible:
        await enviar(textos.SERVICIO_NO_DISPONIBLE, reply_markup=teclados.teclado_reintentar(consulta.data))
        return
    if respuesta.status_code == 200:
        elemento = respuesta.json()
        resultado = (
            textos.catalogo_desactivado(que, elemento["nombre"])
            if elemento["estado"] == "Inactivo"
            else textos.catalogo_reactivado(que, elemento["nombre"])
        )
        await _mostrar_catalogo(api, usuario.id, int(lavadero_id), enviar, pantalla, resultado)
        return
    try:
        mensaje = respuesta.json().get("mensaje")
    except ValueError:
        mensaje = None
    # RF-103, RF-104, BR-105: se muestra el motivo (último tipo o servicio, no encontrado, sin permiso).
    await enviar(textos.rechazo_de_la_api(_codigo_error(respuesta), mensaje), reply_markup=teclados.teclado_menu_solo())


async def confirmar_desactivar_catalogo(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    await consulta.edit_message_reply_markup(reply_markup=None)  # evita el doble clic
    await _cambiar_estado_catalogo(update, contexto, "desactivacion", consulta.message.reply_text)


async def reactivar_catalogo(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    await _cambiar_estado_catalogo(update, contexto, "reactivacion", consulta.edit_message_text)


# ---------------------------------------------------------------- DEC-583: datos del lavadero (RF-100)
CLAVE_DATO = "dato_lavadero_pendiente"
CAMPOS_LAVADERO = tuple(textos.NOMBRES_CAMPO_LAVADERO)


async def _mostrar_datos_lavadero(
    api: ClienteApi, telegram_id: int, lavadero_id: int, enviar, resultado: str | None = None
) -> None:
    config = await _configuracion(api, telegram_id, lavadero_id, enviar, "op:editar_datos_lavadero")
    if config is None:
        return
    await enviar(
        textos.datos_del_lavadero(config["lavadero"], resultado),
        reply_markup=teclados.teclado_datos_lavadero(lavadero_id),
    )


# RF-100, RF-109: muestra los cuatro datos y un botón por cada uno.
async def abrir_datos_lavadero(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    yo = await _yo_con_opcion(update, contexto, "editar_datos_lavadero")
    if yo is None:
        return
    await _mostrar_datos_lavadero(
        _api(contexto), update.effective_user.id, int(yo["eleccion"]["lavadero_id"]), consulta.edit_message_text
    )


# RF-100, BR-109: el dato escrito no se guarda todavía; se muestra el resumen y se pide confirmar.
async def _recibir_dato(update: Update, contexto: ContextTypes.DEFAULT_TYPE, formulario: dict) -> int:
    campo = formulario["campo"]
    contexto.user_data[CLAVE_DATO] = {
        "lavadero_id": formulario["lavadero_id"],
        "campo": campo,
        "valor": update.effective_message.text,
        "antes": formulario["actual"],
    }
    _terminar_texto(contexto)
    await update.effective_message.reply_text(
        textos.resumen_dato_lavadero(campo, formulario["actual"], update.effective_message.text),
        reply_markup=teclados.teclado_confirmar_dato(formulario["lavadero_id"], campo),
    )
    return ConversationHandler.END


# RF-100, BR-109: solo al confirmar se pide a la API guardar el dato (ella valida y rechaza duplicados).
async def confirmar_dato_lavadero(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    pendiente = contexto.user_data.get(CLAVE_DATO)
    if pendiente is None:
        await _formulario_terminado(update)
        return
    usuario, api = update.effective_user, _api(contexto)
    await consulta.edit_message_reply_markup(reply_markup=None)  # evita el doble clic
    responder = consulta.message.reply_text
    campo, lavadero_id = pendiente["campo"], pendiente["lavadero_id"]
    try:
        respuesta = await api.solicitar(
            "PATCH", f"/v1/lavaderos/{lavadero_id}", usuario.id, json={campo: pendiente["valor"]}
        )
        if _es_aviso_requerido(respuesta):
            contexto.user_data.pop(CLAVE_DATO, None)
            await _mostrar_aviso(api, usuario.id, responder)  # BR-001
            return
    except ApiNoDisponible:
        await responder(textos.SERVICIO_NO_DISPONIBLE, reply_markup=teclados.teclado_reintentar("dat:si"))
        return
    if respuesta.status_code == 200:
        contexto.user_data.pop(CLAVE_DATO, None)
        await responder(
            textos.datos_del_lavadero(respuesta.json(), textos.dato_lavadero_guardado(campo)),
            reply_markup=teclados.teclado_datos_lavadero(lavadero_id),
        )
        return
    codigo = _codigo_error(respuesta)
    if respuesta.status_code == 422:
        datos = _datos_error(respuesta)
        texto = textos.error_dato_lavadero(campo, datos.get("regla"))
    elif respuesta.status_code == 409 and codigo == "lavadero_duplicado":
        texto = textos.error_api(codigo)
    else:
        contexto.user_data.pop(CLAVE_DATO, None)
        await responder(textos.error_api(codigo), reply_markup=teclados.teclado_menu_solo())
        return
    await responder(texto, reply_markup=teclados.teclado_corregir_dato(lavadero_id, campo))


async def cancelar_dato_lavadero(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    contexto.user_data.pop(CLAVE_DATO, None)
    await consulta.edit_message_text(textos.DATO_CANCELADO, reply_markup=teclados.teclado_menu_solo())


CLAVE_NOMBRES = "nombres_catalogo"  # nombres para las preguntas de duración y tarifa


# RF-105: definir tarifa, paso 1 (elegir el servicio) y paso 2 (elegir el tipo de vehículo).
async def elegir_para_tarifa(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    partes = consulta.data.split(":")
    lavadero_id = int(partes[2])
    config = await _configuracion(
        _api(contexto), update.effective_user.id, lavadero_id, consulta.edit_message_text, consulta.data
    )
    if config is None:
        return
    servicios, tipos = config["servicios"], config["tipos_vehiculo"]
    if not servicios or not tipos:
        await consulta.edit_message_text(
            textos.FALTA_CATALOGO_PARA_TARIFA, reply_markup=teclados.teclado_servicios(lavadero_id)
        )
        return
    contexto.user_data[CLAVE_NOMBRES] = {
        "servicios": {s["id"]: s["nombre"] for s in servicios},
        "tipos": {t["id"]: t["nombre"] for t in tipos},
    }
    if partes[1] == "s":
        await consulta.edit_message_text(
            textos.ELIJA_SERVICIO_TARIFA, reply_markup=teclados.teclado_elegir_servicio(lavadero_id, servicios)
        )
        return
    servicio_id = int(partes[3])
    nombre = contexto.user_data[CLAVE_NOMBRES]["servicios"].get(servicio_id, "")
    await consulta.edit_message_text(
        textos.elija_tipo_tarifa(nombre), reply_markup=teclados.teclado_elegir_tipo(lavadero_id, servicio_id, tipos)
    )


# ---------------------------------------------------------------- HU-103: parámetros de reserva


async def _mostrar_parametros(
    api: ClienteApi, telegram_id: int, lavadero_id: int, enviar, resultado: str | None = None
) -> None:
    config = await _configuracion(api, telegram_id, lavadero_id, enviar, "op:parametros_reserva")
    if config is None:
        return
    texto = textos.lista_parametros(config["parametros"])
    await enviar(f"{resultado}\n{texto}" if resultado else texto, reply_markup=teclados.teclado_parametros(lavadero_id))


# RF-107, RF-109: los cinco parámetros con su valor actual (AC-121 a y h).
async def abrir_parametros(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    yo = await _yo_con_opcion(update, contexto, "parametros_reserva")
    if yo is None:
        return
    await _mostrar_parametros(
        _api(contexto), update.effective_user.id, int(yo["eleccion"]["lavadero_id"]), consulta.edit_message_text
    )


# BR-106: el intervalo se elige con botones (15, 30 o 60).
async def elegir_intervalo(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    lavadero_id = int(consulta.data.split(":")[2])
    await consulta.edit_message_text(textos.ELIJA_INTERVALO, reply_markup=teclados.teclado_intervalo(lavadero_id))


# RF-107, AC-121 b e i: se guarda sin pedir confirmación.
async def guardar_intervalo(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    usuario = update.effective_user
    api = _api(contexto)
    _, _, lavadero_id, minutos = consulta.data.split(":")
    editar = consulta.edit_message_text
    try:
        respuesta = await api.solicitar(
            "PATCH", f"/v1/lavaderos/{int(lavadero_id)}/parametros", usuario.id, json={"intervalo_min": int(minutos)}
        )
        if _es_aviso_requerido(respuesta):
            await _mostrar_aviso(api, usuario.id, editar)  # BR-001
            return
    except ApiNoDisponible:
        await editar(textos.SERVICIO_NO_DISPONIBLE, reply_markup=teclados.teclado_reintentar(consulta.data))
        return
    if respuesta.status_code != 200:
        await editar(textos.error_api(_codigo_error(respuesta)), reply_markup=teclados.teclado_menu_solo())
        return
    await _mostrar_parametros(api, usuario.id, int(lavadero_id), editar, textos.PARAMETRO_GUARDADO)


# ---------------------------------------------------------------- HU-104: activar el lavadero


# RF-108, BR-105, AC-113: si falta algo, se indica sin pedir confirmación; si no, resumen (BR-111).
async def resumen_activar(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    yo = await _yo_con_opcion(update, contexto, "activar_lavadero")
    if yo is None:
        return
    lavadero_id = int(yo["eleccion"]["lavadero_id"])
    config = await _configuracion(
        _api(contexto), update.effective_user.id, lavadero_id, consulta.edit_message_text, consulta.data
    )
    if config is None:
        return
    if config["faltantes_activacion"]:
        await consulta.edit_message_text(
            textos.faltan_condiciones(config["faltantes_activacion"]), reply_markup=teclados.teclado_menu_solo()
        )
        return
    await consulta.edit_message_text(
        textos.resumen_activacion(config), reply_markup=teclados.teclado_confirmar_activacion(lavadero_id)
    )


# RF-108, AC-114: solo al confirmar se pide a la API activar; la API vuelve a verificar todo.
async def confirmar_activar(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    usuario = update.effective_user
    lavadero_id = int(consulta.data.split(":")[2])
    # Guía, sección 2: después de confirmar se quitan los botones (evita el doble clic).
    await consulta.edit_message_reply_markup(reply_markup=None)
    responder = consulta.message.reply_text
    api = _api(contexto)
    try:
        respuesta = await api.solicitar("POST", f"/v1/lavaderos/{lavadero_id}/activacion", usuario.id)
        if _es_aviso_requerido(respuesta):
            await _mostrar_aviso(api, usuario.id, responder)  # BR-001
            return
    except ApiNoDisponible:
        await responder(textos.SERVICIO_NO_DISPONIBLE, reply_markup=teclados.teclado_reintentar(consulta.data))
        return
    codigo = _codigo_error(respuesta)
    if respuesta.status_code == 200:
        await _resultado_con_menu(api, usuario.id, responder, textos.lavadero_activado(respuesta.json()["nombre"]))
    elif respuesta.status_code == 409 and codigo == "faltan_condiciones":
        # E4: algo cambió entre el resumen y la confirmación; se indica qué falta.
        faltantes = _datos_error(respuesta).get("faltantes", [])
        await responder(textos.faltan_condiciones(faltantes), reply_markup=teclados.teclado_menu_solo())
    else:
        await responder(textos.error_api(codigo), reply_markup=teclados.teclado_menu_solo())


# BR-111, AC-105 a: cancelar no cambia el estado.
async def cancelar_activar(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    await consulta.edit_message_text(textos.ACTIVACION_CANCELADA, reply_markup=teclados.teclado_menu_solo())


# ---------------------------------------------------------------- HU-105: servicios y horario (consulta)


# RF-109, AC-106: la API entrega solo la parte que corresponde al rol elegido; el bot la pinta.
async def ver_servicios_horario(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    yo = await _yo_con_opcion(update, contexto, "ver_servicios_horario")
    if yo is None:
        return
    config = await _configuracion(
        _api(contexto), update.effective_user.id, int(yo["eleccion"]["lavadero_id"]),
        consulta.edit_message_text, consulta.data,
    )
    if config is None:
        return
    await consulta.edit_message_text(textos.servicios_y_horario(config), reply_markup=teclados.teclado_menu_solo())


# ---------------------------------------------------------------- formulario de texto (nombres y valores)
# Un solo formulario para los datos que se escriben (nombre de un puesto, tipo o servicio, duración,
# tarifa, parámetros). Va en su propio grupo, como los formularios del Inc 1: un botón de otra
# parte del bot, "🏠 Menú" o /start lo cierran sin guardar nada. La API valida cada dato (E2).

ESPERAR_TEXTO = 0
CLAVE_TEXTO = "texto_configuracion"
GRUPO_CONFIGURACION = 4
PATRON_PEDIR_TEXTO = (
    r"^cfg:t:(puesto|tipo|servicio):\d+$|^cfg:t:dur:\d+:\d+:\d+$"
    r"|^cfg:t:par:\d+:(anticipacion_h|horizonte_d|plazo_h|max_reservas_activas)$"
    r"|^cfg:t:dato:\d+:(nombre|direccion|ciudad|telefono)$"
)

# Formularios de un nombre: ruta de la API, pregunta, texto del resultado y pantalla que se muestra.
NOMBRES = {
    "puesto": ("puestos", textos.PEDIR_NOMBRE_PUESTO, textos.puesto_agregado),
    "tipo": ("tipos-vehiculo", textos.PEDIR_NOMBRE_TIPO, textos.tipo_agregado),
    "servicio": ("servicios", textos.PEDIR_NOMBRE_SERVICIO, textos.servicio_agregado),
}


def _teclado_pregunta() -> Any:
    return teclados.teclado_formulario("cfg", con_volver=False)


def _pregunta_actual(formulario: dict) -> str:
    tipo = formulario["tipo"]
    if tipo in NOMBRES:
        return NOMBRES[tipo][1]
    if tipo == "par":
        return textos.PREGUNTAS_PARAMETRO[formulario["parametro"]]
    if tipo == "dato":
        return textos.pedir_dato_lavadero(formulario["campo"], formulario["actual"])
    if tipo == "dur":
        return textos.pedir_duracion(formulario["servicio"], formulario["tipo_vehiculo"])
    return textos.pedir_precio(formulario["servicio"], formulario["tipo_vehiculo"])


async def pedir_texto(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> int:
    consulta = update.callback_query
    await consulta.answer()
    _, _, tipo, lavadero_id, *extra = consulta.data.split(":")
    formulario: dict[str, Any] = {"tipo": tipo, "lavadero_id": int(lavadero_id)}
    if tipo == "dur":
        # RF-105: la combinación elegida (servicio y tipo) y sus nombres para las preguntas.
        nombres = contexto.user_data.get(CLAVE_NOMBRES, {"servicios": {}, "tipos": {}})
        formulario["servicio_id"], formulario["tipo_vehiculo_id"] = int(extra[0]), int(extra[1])
        formulario["servicio"] = nombres["servicios"].get(int(extra[0]), "El servicio")
        formulario["tipo_vehiculo"] = nombres["tipos"].get(int(extra[1]), "ese tipo")
    if tipo == "par":
        formulario["parametro"] = extra[0]  # RF-107: uno de los cuatro parámetros que se escriben
    if tipo == "dato":
        # DEC-583, RF-100: el dato elegido y su valor de hoy, para el resumen del cambio.
        config = await _configuracion(
            _api(contexto), update.effective_user.id, int(lavadero_id), consulta.edit_message_text, consulta.data
        )
        if config is None:
            return ConversationHandler.END
        formulario["campo"] = extra[0]
        formulario["actual"] = config["lavadero"][extra[0]]
    contexto.user_data[CLAVE_TEXTO] = formulario
    await consulta.edit_message_text(_pregunta_actual(formulario), reply_markup=_teclado_pregunta())
    return ESPERAR_TEXTO


async def _solicitar(update: Update, contexto: ContextTypes.DEFAULT_TYPE, metodo: str, ruta: str, cuerpo: dict):
    """Llama a la API. Devuelve la respuesta, o None si ya se respondió (aviso o API caída)."""
    mensaje = update.effective_message
    usuario = update.effective_user
    api = _api(contexto)
    try:
        respuesta = await api.solicitar(metodo, ruta, usuario.id, json=cuerpo)
    except ApiNoDisponible:
        # ADR-009: no se guardó nada; se vuelve a pedir el mismo dato.
        formulario = contexto.user_data[CLAVE_TEXTO]
        await mensaje.reply_text(
            f"{textos.SERVICIO_NO_DISPONIBLE}\n{_pregunta_actual(formulario)}", reply_markup=_teclado_pregunta()
        )
        return None
    if _es_aviso_requerido(respuesta):
        _terminar_texto(contexto)
        await _mostrar_aviso(api, usuario.id, mensaje.reply_text)  # BR-001
        return None
    return respuesta


# RF-102 a RF-104, BR-108: crea un puesto, tipo o servicio con el nombre escrito.
async def _recibir_nombre(update: Update, contexto: ContextTypes.DEFAULT_TYPE, formulario: dict) -> int:
    mensaje = update.effective_message
    lavadero_id, tipo = formulario["lavadero_id"], formulario["tipo"]
    ruta, _, resultado = NOMBRES[tipo]
    respuesta = await _solicitar(
        update, contexto, "POST", f"/v1/lavaderos/{lavadero_id}/{ruta}", {"nombre": mensaje.text}
    )
    if respuesta is None:
        return ESPERAR_TEXTO if CLAVE_TEXTO in contexto.user_data else ConversationHandler.END
    if respuesta.status_code != 201:
        return await _rechazo_de_texto(update, contexto, respuesta)
    _terminar_texto(contexto)
    api, telegram_id = _api(contexto), update.effective_user.id
    texto_resultado = resultado(respuesta.json()["nombre"])
    if tipo == "puesto":
        await _mostrar_puestos(api, telegram_id, lavadero_id, mensaje.reply_text, "op:puestos", texto_resultado)
    else:
        que = "tipos" if tipo == "tipo" else "servicios"
        await _mostrar_catalogo(api, telegram_id, lavadero_id, mensaje.reply_text, que, texto_resultado)
    return ConversationHandler.END


# RF-105, AC-119: la duración se guarda en el borrador y se pide la tarifa; la API valida ambas.
async def _recibir_duracion(update: Update, contexto: ContextTypes.DEFAULT_TYPE, formulario: dict) -> int:
    formulario["duracion_min"] = update.effective_message.text
    formulario["tipo"] = "precio"
    await update.effective_message.reply_text(_pregunta_actual(formulario), reply_markup=_teclado_pregunta())
    return ESPERAR_TEXTO


# RF-105, RF-106, AC-119 a y b: guarda la combinación sin pedir confirmación (DEC-106).
async def _recibir_precio(update: Update, contexto: ContextTypes.DEFAULT_TYPE, formulario: dict) -> int:
    mensaje = update.effective_message
    ruta = (
        f"/v1/lavaderos/{formulario['lavadero_id']}/tarifas/"
        f"{formulario['servicio_id']}/{formulario['tipo_vehiculo_id']}"
    )
    respuesta = await _solicitar(
        update, contexto, "PUT", ruta, {"duracion_min": formulario["duracion_min"], "precio": mensaje.text}
    )
    if respuesta is None:
        return ESPERAR_TEXTO if CLAVE_TEXTO in contexto.user_data else ConversationHandler.END
    if respuesta.status_code == 422 and _datos_error(respuesta).get("campo") == "duracion_min":
        formulario["tipo"] = "dur"  # se vuelve a pedir la duración, y después la tarifa
    if respuesta.status_code != 200:
        return await _rechazo_de_texto(update, contexto, respuesta)
    _terminar_texto(contexto)
    await _mostrar_catalogo(
        _api(contexto), update.effective_user.id, formulario["lavadero_id"], mensaje.reply_text, "servicios",
        textos.tarifa_guardada(respuesta.json()),
    )
    return ConversationHandler.END


# RF-107, AC-121 c a g e i: el valor se envía tal cual; la API valida límites y enteros.
async def _recibir_parametro(update: Update, contexto: ContextTypes.DEFAULT_TYPE, formulario: dict) -> int:
    mensaje = update.effective_message
    respuesta = await _solicitar(
        update, contexto, "PATCH", f"/v1/lavaderos/{formulario['lavadero_id']}/parametros",
        {formulario["parametro"]: mensaje.text},
    )
    if respuesta is None:
        return ESPERAR_TEXTO if CLAVE_TEXTO in contexto.user_data else ConversationHandler.END
    if respuesta.status_code != 200:
        return await _rechazo_de_texto(update, contexto, respuesta)
    _terminar_texto(contexto)
    await _mostrar_parametros(
        _api(contexto), update.effective_user.id, formulario["lavadero_id"], mensaje.reply_text, textos.PARAMETRO_GUARDADO
    )
    return ConversationHandler.END


async def _rechazo_de_texto(update: Update, contexto: ContextTypes.DEFAULT_TYPE, respuesta) -> int:
    """422 o nombre duplicado: se indica el problema y se vuelve a pedir el dato (E2).
    Cualquier otro rechazo (por ejemplo, sin permiso) cierra el formulario."""
    mensaje = update.effective_message
    formulario = contexto.user_data.get(CLAVE_TEXTO, {})
    codigo = _codigo_error(respuesta)
    if respuesta.status_code == 422:
        datos = _datos_error(respuesta)
        campo = datos.get("campo")
        if campo in ("duracion_min", "precio"):
            texto = textos.error_numero(campo)
        elif formulario.get("tipo") == "par":
            texto = textos.error_parametro(datos.get("regla"))
        else:
            texto = textos.error_nombre(datos.get("regla"))
    elif codigo == "nombre_duplicado":
        texto = textos.error_api(codigo)
    else:
        _terminar_texto(contexto)
        await mensaje.reply_text(textos.error_api(codigo), reply_markup=teclados.teclado_menu_solo())
        return ConversationHandler.END
    await mensaje.reply_text(f"{texto}\n{_pregunta_actual(formulario)}", reply_markup=_teclado_pregunta())
    return ESPERAR_TEXTO


RECEPTORES = {
    "puesto": _recibir_nombre,
    "tipo": _recibir_nombre,
    "servicio": _recibir_nombre,
    "dur": _recibir_duracion,
    "precio": _recibir_precio,
    "par": _recibir_parametro,
    "dato": _recibir_dato,
}


async def recibir_texto(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> int:
    formulario = contexto.user_data.get(CLAVE_TEXTO)
    if formulario is None:
        return ConversationHandler.END
    return await RECEPTORES[formulario["tipo"]](update, contexto, formulario)


def _terminar_texto(contexto: ContextTypes.DEFAULT_TYPE) -> int:
    contexto.user_data.pop(CLAVE_TEXTO, None)
    return ConversationHandler.END


# BR-111, E3: cancelar antes de enviar el dato; no se llama a la API.
async def cancelar_texto(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> int:
    consulta = update.callback_query
    await consulta.answer()
    await consulta.edit_message_text(textos.OPERACION_CANCELADA, reply_markup=teclados.teclado_menu_solo())
    return _terminar_texto(contexto)


async def cerrar_texto(_update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> int:
    return _terminar_texto(contexto)


# DEC-532: "❌ Cancelar" de un formulario de texto que ya terminó (grupo 0).
async def cancelar_texto_terminado(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    if CLAVE_TEXTO in contexto.user_data:
        return  # el formulario sigue abierto: lo atiende su ConversationHandler
    consulta = update.callback_query
    await consulta.answer()
    await _formulario_terminado(update)


def formulario_texto() -> ConversationHandler:
    """ConversationHandler por usuario y chat (per_message=False), como en el Inc 1 (ADR-009)."""
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message=".*per_message=False", category=PTBUserWarning)
        return ConversationHandler(
            per_message=False,
            entry_points=[CallbackQueryHandler(pedir_texto, pattern=PATRON_PEDIR_TEXTO)],
            states={
                ESPERAR_TEXTO: [
                    MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_texto),
                    CallbackQueryHandler(cancelar_texto, pattern=r"^cfg:cancelar$"),
                ],
            },
            fallbacks=[
                CommandHandler("start", cerrar_texto),
                CallbackQueryHandler(cerrar_texto, pattern=r"^(?!cfg:cancelar$)"),
            ],
            allow_reentry=True,
            name="texto_configuracion",
        )



# ---------------------------------------------------------------- registro de handlers


def registrar(aplicacion: Application) -> None:
    # HU-100
    aplicacion.add_handler(CallbackQueryHandler(abrir_horario, pattern=r"^op:horario_atencion$"))
    aplicacion.add_handler(
        CallbackQueryHandler(boton_horario, pattern=r"^hor:(sem|[dca]:\d|(ah|ch):\d:\d+|(am|cm):\d:\d+:\d+|cp:\d:[57])$")
    )
    aplicacion.add_handler(CallbackQueryHandler(resumen_horario, pattern=r"^hor:guardar$"))
    aplicacion.add_handler(CallbackQueryHandler(confirmar_horario, pattern=r"^hor:si$"))
    aplicacion.add_handler(CallbackQueryHandler(resumen_horario_corregir, pattern=r"^hor:corregir$"))
    aplicacion.add_handler(CallbackQueryHandler(cancelar_horario, pattern=r"^hor:cancelar$"))
    # HU-101
    aplicacion.add_handler(CallbackQueryHandler(abrir_puestos, pattern=r"^op:puestos$"))
    aplicacion.add_handler(CallbackQueryHandler(resumen_desactivar_puesto, pattern=r"^pue:des:\d+:\d+$"))
    aplicacion.add_handler(CallbackQueryHandler(confirmar_desactivar_puesto, pattern=r"^pue:si:\d+:\d+$"))
    aplicacion.add_handler(CallbackQueryHandler(cancelar_desactivacion, pattern=r"^pue:no$"))
    aplicacion.add_handler(CallbackQueryHandler(reactivar_puesto, pattern=r"^pue:rea:\d+:\d+$"))
    # DEC-582: desactivar y reactivar tipos y servicios
    aplicacion.add_handler(CallbackQueryHandler(resumen_desactivar_catalogo, pattern=r"^(tip|ser):des:\d+:\d+$"))
    aplicacion.add_handler(CallbackQueryHandler(confirmar_desactivar_catalogo, pattern=r"^(tip|ser):si:\d+:\d+$"))
    aplicacion.add_handler(CallbackQueryHandler(cancelar_desactivacion, pattern=r"^(tip|ser):no$"))
    aplicacion.add_handler(CallbackQueryHandler(reactivar_catalogo, pattern=r"^(tip|ser):rea:\d+:\d+$"))
    # DEC-583: datos del lavadero (RF-100)
    aplicacion.add_handler(CallbackQueryHandler(abrir_datos_lavadero, pattern=r"^op:editar_datos_lavadero$"))
    aplicacion.add_handler(CallbackQueryHandler(confirmar_dato_lavadero, pattern=r"^dat:si$"))
    aplicacion.add_handler(CallbackQueryHandler(cancelar_dato_lavadero, pattern=r"^dat:no$"))
    # HU-102
    aplicacion.add_handler(CallbackQueryHandler(abrir_tipos, pattern=r"^op:tipos_vehiculo$"))
    aplicacion.add_handler(CallbackQueryHandler(abrir_servicios, pattern=r"^op:servicios_tarifas$"))
    aplicacion.add_handler(CallbackQueryHandler(elegir_para_tarifa, pattern=r"^tar:(s:\d+|t:\d+:\d+)$"))
    # HU-103
    aplicacion.add_handler(CallbackQueryHandler(abrir_parametros, pattern=r"^op:parametros_reserva$"))
    aplicacion.add_handler(CallbackQueryHandler(elegir_intervalo, pattern=r"^par:i:\d+$"))
    aplicacion.add_handler(CallbackQueryHandler(guardar_intervalo, pattern=r"^par:iv:\d+:(15|30|60)$"))
    # HU-104
    aplicacion.add_handler(CallbackQueryHandler(resumen_activar, pattern=r"^op:activar_lavadero$"))
    aplicacion.add_handler(CallbackQueryHandler(confirmar_activar, pattern=r"^act:si:\d+$"))
    aplicacion.add_handler(CallbackQueryHandler(cancelar_activar, pattern=r"^act:no$"))
    # HU-105
    aplicacion.add_handler(CallbackQueryHandler(ver_servicios_horario, pattern=r"^op:ver_servicios_horario$"))
    # Formulario de texto (HU-101 a HU-103) y su "Cancelar" viejo (DEC-532).
    aplicacion.add_handler(CallbackQueryHandler(cancelar_texto_terminado, pattern=r"^cfg:cancelar$"))
    aplicacion.add_handler(formulario_texto(), group=GRUPO_CONFIGURACION)
