"""COMP-001. Reportes del administrador en el bot (SPEC-005 HU-402 a HU-406).

- "📊 Reportes" lista los cinco reportes (DEC-413, DEC-422); cada botón usa el mes actual.
- Comandos /estados, /ingresos, /servicios, /ocupacion y /clientes, con "DD/MM/AAAA DD/MM/AAAA"
  opcional, que se envía a la API sin interpretar (12B): la API valida el rango (BR-407).
- El reporte de clientes trae un botón por cliente para abrir su historial en el lavadero (HU-406).
Solo texto, sin archivos ni gráficas (BR-412). La API verifica permisos en cada consulta (BR-406).
"""

from telegram import Update
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, ContextTypes

from bot import teclados, textos
from bot.api_cliente import ApiNoDisponible
from bot.handlers.configuracion import _datos_error, _yo_con_opcion
from bot.handlers.inicio import _api, _codigo_error, _es_aviso_requerido, _mostrar_aviso

TIPOS = tuple(textos.TIPOS_REPORTE)


def _texto_error(respuesta) -> str:
    codigo = _codigo_error(respuesta)
    if codigo == "rango_invalido":
        return textos.rango_invalido(_datos_error(respuesta).get("motivo", ""))
    return textos.error_api(codigo)


async def _consultar(api, telegram_id: int, tipo: str, rango: str | None, responder) -> None:
    """GET /v1/yo (lavadero elegido) y GET del reporte; responde con el texto que arma la API."""
    try:
        yo = await api.solicitar("GET", "/v1/yo", telegram_id)
        if _es_aviso_requerido(yo):
            await _mostrar_aviso(api, telegram_id, responder)
            return
        eleccion = yo.json().get("eleccion") if yo.status_code == 200 else None
        if eleccion is None:
            await responder(textos.error_api("sin_permiso"), reply_markup=teclados.teclado_menu_solo())
            return
        lavadero_id = int(eleccion["lavadero_id"])
        respuesta = await api.solicitar(
            "GET", f"/v1/lavaderos/{lavadero_id}/reportes/{tipo}", telegram_id, params={"rango": rango} if rango else None
        )
    except ApiNoDisponible:
        await responder(textos.SERVICIO_NO_DISPONIBLE, reply_markup=teclados.teclado_menu_solo())
        return
    if respuesta.status_code != 200:
        await responder(_texto_error(respuesta), reply_markup=teclados.teclado_menu_solo())
        return
    datos = respuesta.json()
    if tipo == "clientes" and datos.get("clientes"):
        await responder(datos["texto"], reply_markup=teclados.teclado_clientes(lavadero_id, datos["clientes"]))
    else:
        await responder(datos["texto"], reply_markup=teclados.teclado_menu_solo())


# RF-408, DEC-413: la opción "Reportes" del administrador.
async def abrir(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    if await _yo_con_opcion(update, contexto, "reportes") is None:
        return
    await consulta.edit_message_text(textos.MENU_REPORTES, reply_markup=teclados.teclado_reportes())


async def boton_reporte(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    await _consultar(_api(contexto), update.effective_user.id, consulta.data.split(":")[1], None, consulta.message.reply_text)


# BR-407: el rango va tal cual a la API.
async def comando(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    tipo = update.effective_message.text.split()[0].lstrip("/").split("@")[0]
    rango = " ".join(contexto.args or []) or None
    await _consultar(_api(contexto), update.effective_user.id, tipo, rango, update.effective_message.reply_text)


# HU-406, RF-410, BR-414: historial del cliente en el lavadero, páginas de 10.
async def historial_cliente(update: Update, contexto: ContextTypes.DEFAULT_TYPE) -> None:
    consulta = update.callback_query
    await consulta.answer()
    _, lavadero_id, usuario_id, pagina = consulta.data.split(":")
    api = _api(contexto)
    responder = consulta.message.reply_text
    try:
        respuesta = await api.solicitar(
            "GET", f"/v1/lavaderos/{int(lavadero_id)}/clientes/{int(usuario_id)}/historial", update.effective_user.id,
            params={"pagina": int(pagina)},
        )
    except ApiNoDisponible:
        await responder(textos.SERVICIO_NO_DISPONIBLE, reply_markup=teclados.teclado_menu_solo())
        return
    if respuesta.status_code != 200:
        await responder(_texto_error(respuesta), reply_markup=teclados.teclado_menu_solo())
        return
    datos = respuesta.json()
    if not datos["lavaderos"]:
        await responder(textos.sin_historial_cliente(datos["cliente"]), reply_markup=teclados.teclado_menu_solo())
        return
    await responder(
        textos.historial(datos, titulo=f"🧾 Historial de {datos['cliente']}"),
        reply_markup=teclados.teclado_paginas(f"hc:{int(lavadero_id)}:{int(usuario_id)}", int(pagina), datos["hay_mas"]),
    )


def registrar(aplicacion: Application) -> None:
    aplicacion.add_handler(CallbackQueryHandler(abrir, pattern=r"^op:reportes$"))
    aplicacion.add_handler(CallbackQueryHandler(boton_reporte, pattern=rf"^rp:({'|'.join(TIPOS)})$"))
    aplicacion.add_handler(CommandHandler(list(TIPOS), comando))
    aplicacion.add_handler(CallbackQueryHandler(historial_cliente, pattern=r"^hc:\d+:\d+:\d+$"))
