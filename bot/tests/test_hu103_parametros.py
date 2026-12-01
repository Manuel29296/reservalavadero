"""HU-103 (SPEC-002 v1.1) en el bot: parámetros de reserva.

AC verificados del lado del bot: AC-121 a (muestra los valores que entrega la API), b (intervalo
15, 30 o 60 con botones), c a g (el valor se envía tal cual y el rechazo de la API se indica y se
vuelve a pedir), h (solo los cinco parámetros, sin confirmación manual) e i (sin confirmación).
API falsa; datos ficticios.
"""

import asyncio
from types import SimpleNamespace

import httpx
import pytest
from telegram.ext import ApplicationBuilder, CallbackQueryHandler, ConversationHandler

from bot import teclados, textos
from bot.handlers import configuracion
from bot.main import registrar_handlers
from test_codigos import _callbacks, _emojis_del_cuerpo
from test_hu100_horario import YO_ADMIN, contexto_de, horario_api, pulsar
from test_inicio import ApiFalsa, MensajeFalso, _es_trato_de_tu, _usuario

INICIALES = {"intervalo_min": 30, "anticipacion_h": 1, "horizonte_d": 30, "plazo_h": 2, "max_reservas_activas": 3}
CONFIG = {
    "rol": "administrador",
    "lavadero": {"id": 10, "nombre": "Lavadero El Sol", "estado": "En configuración"},
    "horario": horario_api({}),
    "parametros": INICIALES,
}
RUTA_CONFIG = ("GET", "/v1/lavaderos/10/configuracion")
RUTA_PARAMETROS = ("PATCH", "/v1/lavaderos/10/parametros")


def _escribir(contexto, texto):
    mensaje = MensajeFalso()
    mensaje.text = texto
    update = SimpleNamespace(effective_user=_usuario(), effective_message=mensaje, callback_query=None)
    estado = asyncio.run(configuracion.recibir_texto(update, contexto))
    return estado, mensaje


def test_ac_121_a_y_h_muestra_los_cinco_parametros_y_ninguna_confirmacion_manual():
    api = ApiFalsa({("GET", "/v1/yo"): httpx.Response(200, json=YO_ADMIN), RUTA_CONFIG: httpx.Response(200, json=CONFIG)})

    consulta, _ = pulsar(configuracion.abrir_parametros, contexto_de(api), "op:parametros_reserva")

    texto, teclado = consulta.editados[-1]
    assert texto.splitlines() == [
        "📅 Parámetros de reserva:",
        "Intervalo entre franjas: 30 min",
        "Anticipación mínima: 1 h",
        "Horizonte máximo: 30 días",
        "Plazo para modificar o cancelar: 2 h antes",
        "Máximo de reservas activas por cliente: 3",
    ]
    botones = [b.text for fila in teclado.inline_keyboard for b in fila]
    assert botones == ["Intervalo", "Anticipación", "Horizonte", "Plazo", "Máximo por cliente", textos.BOTON_MENU]
    assert not any("confirm" in c for c in _callbacks(teclado))


def test_ac_121_b_e_i_el_intervalo_se_elige_entre_15_30_y_60_y_se_guarda_sin_confirmar():
    api = ApiFalsa(
        {
            RUTA_PARAMETROS: httpx.Response(200, json={"parametros": {**INICIALES, "intervalo_min": 15}}),
            RUTA_CONFIG: httpx.Response(200, json={**CONFIG, "parametros": {**INICIALES, "intervalo_min": 15}}),
        }
    )
    contexto = contexto_de(api)
    consulta, _ = pulsar(configuracion.elegir_intervalo, contexto, "par:i:10")
    assert _callbacks(consulta.editados[-1][1])[:3] == ["par:iv:10:15", "par:iv:10:30", "par:iv:10:60"]

    consulta, _ = pulsar(configuracion.guardar_intervalo, contexto, "par:iv:10:15")

    assert api.llamadas[0] == ("PATCH", "/v1/lavaderos/10/parametros", {"intervalo_min": 15})
    assert consulta.editados[-1][0].splitlines()[:3] == [
        textos.PARAMETRO_GUARDADO,
        "📅 Parámetros de reserva:",
        "Intervalo entre franjas: 15 min",
    ]


def test_ac_121_c_e_i_un_valor_escrito_se_envia_tal_cual_y_se_guarda_sin_confirmar():
    api = ApiFalsa(
        {
            RUTA_PARAMETROS: httpx.Response(200, json={"parametros": {**INICIALES, "anticipacion_h": 24}}),
            RUTA_CONFIG: httpx.Response(200, json={**CONFIG, "parametros": {**INICIALES, "anticipacion_h": 24}}),
        }
    )
    contexto = contexto_de(api)
    consulta, _ = pulsar(configuracion.pedir_texto, contexto, "cfg:t:par:10:anticipacion_h")
    assert consulta.editados[-1][0] == textos.PREGUNTAS_PARAMETRO["anticipacion_h"]

    estado, mensaje = _escribir(contexto, "24")

    assert estado == ConversationHandler.END
    assert api.llamadas[0] == ("PATCH", "/v1/lavaderos/10/parametros", {"anticipacion_h": "24"})
    assert "Anticipación mínima: 24 h" in mensaje.enviados[0][0]


@pytest.mark.parametrize(
    ("regla", "primera_linea"),
    [
        ("fuera_de_limite", "❌ Ese valor está fuera de los límites permitidos."),
        ("no_entero", "❌ El valor debe ser un número entero, sin decimales."),
    ],
)
def test_ac_121_c_a_g_rechazo_de_la_api_se_indica_y_se_vuelve_a_pedir(regla, primera_linea):
    api = ApiFalsa(
        {
            RUTA_PARAMETROS: httpx.Response(
                422, json={"codigo": "dato_invalido", "mensaje": "", "datos": {"campo": "anticipacion_h", "regla": regla}}
            )
        }
    )
    contexto = contexto_de(api)
    pulsar(configuracion.pedir_texto, contexto, "cfg:t:par:10:anticipacion_h")

    estado, mensaje = _escribir(contexto, "1,5")

    assert estado == configuracion.ESPERAR_TEXTO
    lineas = mensaje.enviados[0][0].splitlines()
    assert lineas[0] == primera_linea
    assert lineas[-1] == textos.PREGUNTAS_PARAMETRO["anticipacion_h"]


def test_guia_de_estilo_textos_de_parametros():
    assert all(len(b) <= 24 for b in [*textos.BOTONES_PARAMETRO.values(), textos.BOTONES_OPCION["parametros_reserva"]])
    for texto in (*textos.PREGUNTAS_PARAMETRO.values(), textos.error_parametro("no_entero"), textos.ELIJA_INTERVALO):
        assert not _es_trato_de_tu(texto)
        assert 1 <= _emojis_del_cuerpo(texto) <= 2


def _aplicacion():
    aplicacion = ApplicationBuilder().token("123:ABC").build()
    registrar_handlers(aplicacion)
    return aplicacion


@pytest.mark.parametrize(
    ("data", "esperado"),
    [
        ("op:parametros_reserva", configuracion.abrir_parametros),
        ("par:i:10", configuracion.elegir_intervalo),
        ("par:iv:10:60", configuracion.guardar_intervalo),
    ],
)
def test_hu_103_los_botones_llegan_a_su_handler(data, esperado):
    atendidos = [
        h.callback
        for h in _aplicacion().handlers[0]
        if isinstance(h, CallbackQueryHandler) and h.pattern is not None and h.pattern.match(data)
    ]
    assert atendidos == [esperado]
    assert "parametros_reserva" in teclados.OPCIONES_IMPLEMENTADAS


def test_hu_103_cada_parametro_escrito_abre_el_formulario_y_el_intervalo_20_no_existe():
    formularios = _aplicacion().handlers[configuracion.GRUPO_CONFIGURACION]
    entradas = [e for f in formularios if isinstance(f, ConversationHandler) for e in f.entry_points]
    for nombre in textos.PREGUNTAS_PARAMETRO:
        assert any(e.pattern.match(f"cfg:t:par:10:{nombre}") for e in entradas), nombre
    assert not any(e.pattern.match("cfg:t:par:10:confirmacion_manual") for e in entradas)
    atendidos = [
        h for h in _aplicacion().handlers[0] if isinstance(h, CallbackQueryHandler) and h.pattern.match("par:iv:10:20")
    ]
    assert atendidos == []
