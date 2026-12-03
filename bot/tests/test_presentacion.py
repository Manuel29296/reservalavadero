"""Arreglos de presentación del bot (DEC-572 a DEC-578). No cambian reglas de negocio ni la API.

Menús por rol con «👤 Mi cuenta», mensaje de bienvenida al elegir el rol, y aviso de «no entendí»
para un texto fuera de un flujo. API falsa; datos ficticios.
"""

import asyncio
from types import SimpleNamespace

import httpx
import pytest
from telegram.ext import ApplicationBuilder, MessageHandler

from bot import teclados, textos
from bot.api_cliente import ApiNoDisponible
from bot.handlers import configuracion, inicio, lavadero
from bot.main import registrar_handlers
from test_codigos import SOL, _callbacks, _emojis_del_cuerpo
from test_hu100_horario import contexto_de, pulsar
from test_inicio import (
    AVISO,
    AVISO_REQUERIDO,
    YO_SIN_ROL,
    ApiFalsa,
    MensajeFalso,
    _es_trato_de_tu,
    _usuario,
)

COMUNES = ["asociarse_lavadero", "registrar_lavadero", "ingresar_codigo"]


@pytest.fixture(autouse=True)
def _perfil_ya_enviado(monkeypatch):
    """El perfil (nombre y alias) ya se envió: estas pruebas no verifican HU-001."""
    monkeypatch.setattr(inicio.perfil, "necesita_actualizar", lambda *_: False)


def _yo(rol: str, opciones: list[str], con_otro_rol: bool = False) -> dict:
    eleccion = {**SOL, "rol": rol}
    roles = [eleccion] + ([{**SOL, "rol": "cliente"}] if con_otro_rol else [])
    return {
        "id": 3, "nombre": "Carlos Mejía", "alias": None, "eleccion": eleccion,
        "requiere_eleccion": False, "roles": roles, "opciones": opciones,
    }


CLIENTE = _yo("cliente", ["reservar", "mis_reservas_activas", "modificar_cancelar", "historial",
                          "ver_servicios_horario", *COMUNES, "cambiar_contexto"], con_otro_rol=True)
OPERARIO = _yo("operario", ["agenda", "ver_servicios_horario", *COMUNES])
ADMINISTRADOR = _yo("administrador", ["agenda", "cancelar_reserva", "reportes", "generar_codigo", "ver_enlace",
                                      "horario_atencion", "puestos", "tipos_vehiculo", "servicios_tarifas",
                                      "parametros_reserva", *COMUNES, "cambiar_contexto"], con_otro_rol=True)


# ---------------------------------------------------------------- 1. menús por rol y «Mi cuenta»


@pytest.mark.parametrize("yo", [CLIENTE, OPERARIO, ADMINISTRADOR], ids=["cliente", "operario", "administrador"])
def test_dec_572_el_menu_del_rol_no_muestra_las_opciones_comunes_y_ofrece_mas_opciones(yo):
    _, teclado = inicio._vista_menu(yo)
    callbacks = _callbacks(teclado)

    assert not {f"op:{c}" for c in COMUNES} & set(callbacks)
    assert callbacks[-1] == "op:mas_opciones"
    assert ("op:cambiar_contexto" in callbacks) == ("cambiar_contexto" in yo["opciones"])
    assert all(len(fila) <= 2 for fila in teclado.inline_keyboard)  # guía: máximo 2 por fila
    assert teclado.inline_keyboard[-1][-1].text == textos.BOTON_MAS_OPCIONES == "👤 Mi cuenta"


def test_dec_572_cada_menu_muestra_solo_las_opciones_de_su_rol():
    _, cliente = inicio._vista_menu(CLIENTE)
    _, operario = inicio._vista_menu(OPERARIO)
    _, admin = inicio._vista_menu(ADMINISTRADOR)

    assert "op:reservar" in _callbacks(cliente) and "op:agenda" not in _callbacks(cliente)
    assert "op:agenda" in _callbacks(operario) and "op:reservar" not in _callbacks(operario)
    assert "op:generar_codigo" in _callbacks(admin) and "op:reservar" not in _callbacks(admin)
    assert "op:generar_codigo" not in _callbacks(operario) and "op:generar_codigo" not in _callbacks(cliente)


def test_dec_572_los_botones_quedan_con_los_nombres_nuevos():
    assert textos.BOTONES_OPCION["asociarse_lavadero"] == "📍 Unirme como cliente a un lavadero"
    assert textos.BOTONES_OPCION["registrar_lavadero"] == "📍 Registrar mi lavadero"
    assert textos.BOTONES_OPCION["ingresar_codigo"] == "🔑 Tengo un código de operario"
    assert textos.BOTONES_OPCION["generar_codigo"] == "👷 Invitar operario"
    assert textos.BOTON_CAMBIAR_CONTEXTO == "🔄 Cambiar lavadero o rol"


def test_dec_572_la_persona_sin_rol_ve_las_tres_opciones_directas():
    """Sin ningún rol no hay otro menú: «Mi cuenta» dejaría la pantalla vacía."""
    _, teclado = inicio._vista_menu(YO_SIN_ROL)

    assert _callbacks(teclado) == [f"op:{c}" for c in COMUNES]


def test_dec_572_mas_opciones_explica_cada_opcion_y_vuelve_al_menu():
    api = ApiFalsa({("GET", "/v1/yo"): httpx.Response(200, json=CLIENTE)})

    consulta, _ = pulsar(inicio.mas_opciones, contexto_de(api), "op:mas_opciones")

    texto, teclado = consulta.editados[-1]
    assert texto.splitlines() == [
        "📍 Lavadero El Sol · 👤 Cliente",
        textos.EXPLICACION_MI_CUENTA,
        "• Unirme como cliente: para reservar en un lavadero de la lista.",
        "• Registrar mi lavadero: para crear y administrar el suyo.",
        "• Tengo un código de operario: para trabajar en un lavadero que lo invitó.",
    ]
    assert _callbacks(teclado) == ["op:asociarse_lavadero", "op:registrar_lavadero", "op:ingresar_codigo", "menu"]
    assert [b.text for fila in teclado.inline_keyboard for b in fila][:3] == [
        "📍 Unirme como cliente a un lavadero", "📍 Registrar mi lavadero", "🔑 Tengo un código de operario",
    ]
    assert len(texto.splitlines()) <= 5 and _emojis_del_cuerpo(texto) == 0 and not _es_trato_de_tu(texto)  # DEC-584: 5 líneas con la explicación


def test_dec_572_mas_opciones_solo_ofrece_lo_que_entrega_la_api():
    yo = _yo("cliente", ["reservar", "registrar_lavadero"])
    api = ApiFalsa({("GET", "/v1/yo"): httpx.Response(200, json=yo)})

    consulta, _ = pulsar(inicio.mas_opciones, contexto_de(api), "op:mas_opciones")

    assert _callbacks(consulta.editados[-1][1]) == ["op:registrar_lavadero", "menu"]
    assert len(consulta.editados[-1][0].splitlines()) == 3


def test_dec_572_boton_viejo_de_mas_opciones_muestra_el_menu_vigente():
    api = ApiFalsa({("GET", "/v1/yo"): httpx.Response(200, json=_yo("cliente", ["reservar"]))})

    consulta, _ = pulsar(inicio.mas_opciones, contexto_de(api), "op:mas_opciones")

    assert _callbacks(consulta.editados[-1][1]) == ["op:reservar"]


@pytest.mark.parametrize(
    ("respuesta", "esperado"),
    [(ApiNoDisponible("ReadTimeout"), textos.SERVICIO_NO_DISPONIBLE), (httpx.Response(500, json={}), textos.ERROR_INESPERADO)],
)
def test_dec_572_mas_opciones_con_la_api_caida_ofrece_reintentar(respuesta, esperado):
    api = ApiFalsa({("GET", "/v1/yo"): respuesta})

    consulta, _ = pulsar(inicio.mas_opciones, contexto_de(api), "op:mas_opciones")

    texto, teclado = consulta.editados[-1]
    assert texto == esperado
    assert _callbacks(teclado)[0] == "op:mas_opciones"


def test_dec_572_mas_opciones_sin_registrar_muestra_el_aviso():
    api = ApiFalsa({("GET", "/v1/yo"): AVISO_REQUERIDO, ("GET", "/v1/aviso"): AVISO})

    consulta, _ = pulsar(inicio.mas_opciones, contexto_de(api), "op:mas_opciones")

    assert consulta.editados[-1][0].startswith("Para usar ReservaLavadero")


def test_dec_572_los_botones_de_mas_opciones_y_del_menu_llegan_a_su_handler():
    aplicacion = ApplicationBuilder().token("123:ABC").build()
    registrar_handlers(aplicacion)
    callbacks = {h.callback for h in aplicacion.handlers[0] if getattr(h, "pattern", None) is not None}

    for data, funcion in [("op:mas_opciones", inicio.mas_opciones), ("op:generar_codigo", lavadero.resumen_generar_codigo)]:
        atendidos = [h.callback for h in aplicacion.handlers[0] if getattr(h, "pattern", None) and h.pattern.match(data)]
        assert atendidos == [funcion]
    assert inicio.mas_opciones in callbacks


# ---------------------------------------------------------------- 2. bienvenida al elegir el rol


@pytest.mark.parametrize("rol", ["cliente", "operario", "administrador"])
def test_dec_575_el_mensaje_al_elegir_es_una_bienvenida_con_el_rol(rol):
    texto = textos.contexto_cambiado(_yo(rol, []))

    assert texto == f"👋 ¡Bienvenido a Lavadero El Sol! Ingresó como {rol}."
    assert "Ahora trabaja como" not in texto and not _es_trato_de_tu(texto)


# ---------------------------------------------------------------- 7. texto que el bot no espera


def _escribir(api, user_data=None, texto="hola"):
    contexto = contexto_de(api, user_data)
    mensaje = MensajeFalso()
    update = SimpleNamespace(effective_user=_usuario(), effective_message=mensaje, callback_query=None)
    asyncio.run(inicio.marcar_texto_en_flujo(update, contexto))
    asyncio.run(inicio.texto_inesperado(update, contexto))
    return contexto, mensaje


def test_dec_576_texto_fuera_de_un_flujo_dice_no_entendi_y_muestra_el_menu_del_rol():
    api = ApiFalsa({("GET", "/v1/yo"): httpx.Response(200, json=CLIENTE)})

    _, mensaje = _escribir(api)

    assert mensaje.enviados[0][0] == "No entendí ese mensaje 🤔. Use los botones del menú."
    texto, teclado = mensaje.enviados[1]
    assert texto.splitlines() == ["📍 Lavadero El Sol · 👤 Cliente", textos.MENU_ELIJA_OPCION]
    assert "op:reservar" in _callbacks(teclado)
    assert len(mensaje.enviados) == 2


@pytest.mark.parametrize(
    "clave",
    [lavadero.CLAVE_FORMULARIO, lavadero.CLAVE_CODIGO, lavadero.CLAVE_INVITACION, configuracion.CLAVE_TEXTO],
)
def test_dec_576_con_un_formulario_abierto_no_responde_no_entendi(clave):
    api = ApiFalsa({})

    contexto, mensaje = _escribir(api, {clave: True})

    assert mensaje.enviados == [] and api.llamadas == []
    assert inicio.CLAVE_EN_FLUJO not in contexto.user_data  # no queda marca para el texto siguiente


def test_dec_576_si_el_formulario_termina_con_ese_texto_tampoco_responde():
    """El formulario borra su marca al terminar; la decisión se toma antes (grupo -1)."""
    api = ApiFalsa({})
    contexto = contexto_de(api, {lavadero.CLAVE_INVITACION: True})
    mensaje = MensajeFalso()
    update = SimpleNamespace(effective_user=_usuario(), effective_message=mensaje, callback_query=None)

    asyncio.run(inicio.marcar_texto_en_flujo(update, contexto))
    contexto.user_data.pop(lavadero.CLAVE_INVITACION)  # el formulario termina al recibir el código
    asyncio.run(inicio.texto_inesperado(update, contexto))

    assert mensaje.enviados == []


def test_dec_576_el_texto_siguiente_vuelve_a_responder_cuando_ya_no_hay_formulario():
    api = ApiFalsa({("GET", "/v1/yo"): httpx.Response(200, json=CLIENTE)})
    contexto, _ = _escribir(api, {lavadero.CLAVE_CODIGO: True})
    contexto.user_data.pop(lavadero.CLAVE_CODIGO, None)
    mensaje = MensajeFalso()
    update = SimpleNamespace(effective_user=_usuario(), effective_message=mensaje, callback_query=None)

    asyncio.run(inicio.marcar_texto_en_flujo(update, contexto))
    asyncio.run(inicio.texto_inesperado(update, contexto))

    assert mensaje.enviados[0][0] == textos.NO_ENTENDI


def test_dec_576_sin_registrar_muestra_el_aviso_y_no_el_menu():
    api = ApiFalsa({("GET", "/v1/yo"): AVISO_REQUERIDO, ("GET", "/v1/aviso"): AVISO})

    _, mensaje = _escribir(api)

    assert mensaje.enviados[0][0] == textos.NO_ENTENDI
    assert mensaje.enviados[1][0].startswith("Para usar ReservaLavadero")


def test_dec_576_con_la_api_caida_ofrece_reintentar():
    api = ApiFalsa({("GET", "/v1/yo"): ApiNoDisponible("ReadTimeout")})

    _, mensaje = _escribir(api)

    assert mensaje.enviados[1][0] == textos.SERVICIO_NO_DISPONIBLE


def test_dec_576_los_manejadores_del_texto_estan_antes_y_despues_de_los_formularios():
    aplicacion = ApplicationBuilder().token("123:ABC").build()
    registrar_handlers(aplicacion)

    antes = [h.callback for h in aplicacion.handlers[inicio.GRUPO_ANTES] if isinstance(h, MessageHandler)]
    despues = [h.callback for h in aplicacion.handlers[inicio.GRUPO_DESPUES] if isinstance(h, MessageHandler)]
    assert antes == [inicio.marcar_texto_en_flujo] and despues == [inicio.texto_inesperado]
    grupos_formularios = {lavadero.GRUPO_REGISTRO, lavadero.GRUPO_CODIGO, lavadero.GRUPO_INVITACION, configuracion.GRUPO_CONFIGURACION}
    assert all(inicio.GRUPO_ANTES < g < inicio.GRUPO_DESPUES for g in grupos_formularios)


@pytest.mark.parametrize(
    "texto",
    [textos.NO_ENTENDI, textos.SIN_FECHAS, textos.lavadero_registrado_con_pasos("Lavadero El Sol"),
     textos.codigo_generado("ABCD2345", "2026-11-21T10:00:00-05:00")],
)
def test_guia_de_estilo_textos_nuevos(texto):
    assert len(texto.splitlines()) <= 4
    assert _emojis_del_cuerpo(texto) <= 2
    assert not _es_trato_de_tu(texto)
