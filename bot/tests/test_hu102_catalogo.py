"""HU-102 (SPEC-002 v1.1) en el bot: tipos de vehículo, servicios, duración y tarifa.

AC verificados del lado del bot: AC-119 a (definir 45 minutos y 30000 pesos sin confirmación),
AC-119 b (rechazo de la API: se indica el dato y se vuelve a pedir) y AC-119 c (el bot muestra
"sin tarifas" para lo que no tiene combinación). API falsa; datos ficticios.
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

CONFIG = {
    "rol": "administrador",
    "lavadero": {"id": 10, "nombre": "Lavadero El Sol", "estado": "En configuración"},
    "horario": horario_api({}),
    "puestos": [],
    "capacidad": 0,
    "servicios": [{"id": 5, "nombre": "Lavado básico", "estado": "Activo"}],
    "tipos_vehiculo": [
        {"id": 7, "nombre": "Automóvil", "estado": "Activo"},
        {"id": 8, "nombre": "Moto", "estado": "Activo"},
    ],
    "tarifas": [],
    "ofertas": [],
}
CONFIG_CON_TARIFA = {
    **CONFIG,
    "tarifas": [{"servicio_id": 5, "tipo_vehiculo_id": 7, "duracion_min": 45, "precio": 30000, "ofrecida": True}],
}
RUTA_CONFIG = ("GET", "/v1/lavaderos/10/configuracion")
RUTA_TARIFA = ("PUT", "/v1/lavaderos/10/tarifas/5/7")
TARIFA_OK = {
    "servicio_id": 5,
    "servicio": "Lavado básico",
    "tipo_vehiculo_id": 7,
    "tipo_vehiculo": "Automóvil",
    "duracion_min": 45,
    "precio": 30000,
    "ofrecida": True,
}


def _escribir(contexto, texto):
    mensaje = MensajeFalso()
    mensaje.text = texto
    update = SimpleNamespace(effective_user=_usuario(), effective_message=mensaje, callback_query=None)
    estado = asyncio.run(configuracion.recibir_texto(update, contexto))
    return estado, mensaje


def _hasta_pedir_tarifa(api):
    """Servicios y tarifas → Definir tarifa → Lavado básico → Automóvil → duración."""
    contexto = contexto_de(api)
    consulta, _ = pulsar(configuracion.elegir_para_tarifa, contexto, "tar:s:10")
    assert _callbacks(consulta.editados[-1][1])[0] == "tar:t:10:5"
    consulta, _ = pulsar(configuracion.elegir_para_tarifa, contexto, "tar:t:10:5")
    texto, teclado = consulta.editados[-1]
    assert texto == "💲 Lavado básico: elija el tipo de vehículo."
    assert _callbacks(teclado)[:2] == ["cfg:t:dur:10:5:7", "cfg:t:dur:10:5:8"]
    consulta, _ = pulsar(configuracion.pedir_texto, contexto, "cfg:t:dur:10:5:7")
    assert consulta.editados[-1][0] == "🕒 Lavado básico para Automóvil: escriba la duración en minutos. Ej.: 45"
    return contexto


def test_ac_119_a_define_45_minutos_y_30000_pesos_sin_confirmacion():
    api = ApiFalsa(
        {RUTA_CONFIG: httpx.Response(200, json=CONFIG), RUTA_TARIFA: httpx.Response(200, json=TARIFA_OK)}
    )
    contexto = _hasta_pedir_tarifa(api)

    estado, mensaje = _escribir(contexto, "45")
    assert estado == configuracion.ESPERAR_TEXTO
    assert mensaje.enviados[0][0] == "💲 Lavado básico para Automóvil: escriba la tarifa en pesos, sin puntos. Ej.: 30000"
    assert RUTA_TARIFA not in api.rutas()

    api.respuestas[RUTA_CONFIG] = httpx.Response(200, json=CONFIG_CON_TARIFA)
    estado, mensaje = _escribir(contexto, "30000")

    assert estado == ConversationHandler.END
    assert ("PUT", "/v1/lavaderos/10/tarifas/5/7", {"duracion_min": "45", "precio": "30000"}) in api.llamadas
    lineas = mensaje.enviados[0][0].splitlines()
    assert lineas[0] == "✅ Tarifa guardada: Lavado básico para Automóvil, 45 min, $ 30.000."
    assert "  Automóvil: 45 min, $ 30.000" in lineas


@pytest.mark.parametrize(
    ("campo", "primera_linea", "pregunta"),
    [
        ("duracion_min", "❌ La duración debe ser un número entero de minutos mayor que cero.", "escriba la duración"),
        ("precio", "❌ La tarifa debe ser un valor entero en pesos mayor que cero, sin puntos.", "escriba la tarifa"),
    ],
)
def test_ac_119_b_dato_rechazado_por_la_api_se_vuelve_a_pedir(campo, primera_linea, pregunta):
    rechazo = httpx.Response(
        422, json={"codigo": "dato_invalido", "mensaje": "", "datos": {"campo": campo, "regla": "entero_mayor_que_cero"}}
    )
    api = ApiFalsa({RUTA_CONFIG: httpx.Response(200, json=CONFIG), RUTA_TARIFA: rechazo})
    contexto = _hasta_pedir_tarifa(api)
    _escribir(contexto, "1,5")

    estado, mensaje = _escribir(contexto, "0")

    assert estado == configuracion.ESPERAR_TEXTO
    texto, teclado = mensaje.enviados[0]
    assert texto.splitlines()[0] == primera_linea
    assert pregunta in texto.splitlines()[-1]
    assert _callbacks(teclado) == ["cfg:cancelar"]


def test_ac_119_c_el_bot_muestra_sin_tarifas_lo_que_no_tiene_combinacion():
    config = {**CONFIG_CON_TARIFA, "servicios": [*CONFIG["servicios"], {"id": 6, "nombre": "Polichado", "estado": "Activo"}]}
    assert textos.lista_servicios(config).splitlines() == [
        "💲 Servicios y tarifas:",
        "Lavado básico (activo):",
        "  Automóvil: 45 min, $ 30.000",
        "Polichado (activo):",
        "  sin tarifas",
    ]


def test_rf_103_agregar_tipo_de_vehiculo():
    api = ApiFalsa(
        {
            ("POST", "/v1/lavaderos/10/tipos-vehiculo"): httpx.Response(
                201, json={"id": 9, "nombre": "Camioneta", "estado": "Activo"}
            ),
            RUTA_CONFIG: httpx.Response(200, json=CONFIG),
        }
    )
    contexto = contexto_de(api)
    consulta, _ = pulsar(configuracion.pedir_texto, contexto, "cfg:t:tipo:10")
    assert consulta.editados[-1][0] == textos.PEDIR_NOMBRE_TIPO

    estado, mensaje = _escribir(contexto, "Camioneta")

    assert estado == ConversationHandler.END
    assert mensaje.enviados[0][0].splitlines()[:2] == ["✅ Tipo de vehículo «Camioneta» agregado.", "🚗 Tipos de vehículo:"]


def test_rf_104_agregar_servicio():
    api = ApiFalsa(
        {
            ("POST", "/v1/lavaderos/10/servicios"): httpx.Response(
                201, json={"id": 6, "nombre": "Polichado", "estado": "Activo"}
            ),
            RUTA_CONFIG: httpx.Response(200, json=CONFIG),
        }
    )
    contexto = contexto_de(api)
    pulsar(configuracion.pedir_texto, contexto, "cfg:t:servicio:10")
    _, mensaje = _escribir(contexto, "Polichado")
    assert mensaje.enviados[0][0].startswith("✅ Servicio «Polichado» agregado.\n💲 Servicios y tarifas:")


def test_sin_servicios_o_tipos_no_se_puede_definir_tarifa():
    api = ApiFalsa({RUTA_CONFIG: httpx.Response(200, json={**CONFIG, "tipos_vehiculo": []})})
    consulta, _ = pulsar(configuracion.elegir_para_tarifa, contexto_de(api), "tar:s:10")
    assert consulta.editados[-1][0] == textos.FALTA_CATALOGO_PARA_TARIFA


def test_guia_de_estilo_textos_del_catalogo():
    assert textos.precio(30000) == "$ 30.000" and textos.precio(1500000) == "$ 1.500.000"
    botones = [textos.BOTON_AGREGAR_TIPO, textos.BOTON_AGREGAR_SERVICIO, textos.BOTON_DEFINIR_TARIFA]
    botones += [textos.BOTONES_OPCION["tipos_vehiculo"], textos.BOTONES_OPCION["servicios_tarifas"]]
    assert all(len(b) <= 24 for b in botones)
    for texto in (
        textos.PEDIR_NOMBRE_TIPO,
        textos.PEDIR_NOMBRE_SERVICIO,
        textos.pedir_duracion("Lavado", "Moto"),
        textos.pedir_precio("Lavado", "Moto"),
        textos.error_numero("precio"),
        textos.FALTA_CATALOGO_PARA_TARIFA,
    ):
        assert not _es_trato_de_tu(texto)
        assert 1 <= _emojis_del_cuerpo(texto) <= 2


def _aplicacion():
    aplicacion = ApplicationBuilder().token("123:ABC").build()
    registrar_handlers(aplicacion)
    return aplicacion


@pytest.mark.parametrize(
    ("data", "esperado"),
    [
        ("op:tipos_vehiculo", configuracion.abrir_tipos),
        ("op:servicios_tarifas", configuracion.abrir_servicios),
        ("tar:s:10", configuracion.elegir_para_tarifa),
        ("tar:t:10:5", configuracion.elegir_para_tarifa),
    ],
)
def test_hu_102_los_botones_llegan_a_su_handler(data, esperado):
    atendidos = [
        h.callback
        for h in _aplicacion().handlers[0]
        if isinstance(h, CallbackQueryHandler) and h.pattern is not None and h.pattern.match(data)
    ]
    assert atendidos == [esperado]
    assert {"tipos_vehiculo", "servicios_tarifas"} <= teclados.OPCIONES_IMPLEMENTADAS


@pytest.mark.parametrize("data", ["cfg:t:tipo:10", "cfg:t:servicio:10", "cfg:t:dur:10:5:7"])
def test_hu_102_los_formularios_de_texto_empiezan_en_su_grupo(data):
    formularios = _aplicacion().handlers[configuracion.GRUPO_CONFIGURACION]
    assert any(
        isinstance(f, ConversationHandler) and any(e.pattern.match(data) for e in f.entry_points) for f in formularios
    )
