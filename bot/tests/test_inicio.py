"""HU-001 (SPEC-001 v1.4) en el bot: /start, aviso, bienvenida y menú.

Se usa una API falsa: el bot solo debe mostrar lo que la API decide (contexto 3.2).
AC verificados del lado del bot: AC-001 a y c, AC-002 a y b, AC-031 a y b.
DEC-506: el bot muestra solo las opciones de BR-019 que ya tienen handler.
Datos ficticios.
"""

import asyncio
from types import SimpleNamespace

import httpx
import pytest

from telegram.ext import ApplicationBuilder, CallbackQueryHandler, ConversationHandler

from bot import perfil, teclados, textos
from bot.api_cliente import ApiNoDisponible
from bot.handlers import inicio
from bot.main import registrar_handlers

TEXTO_DEC_020 = (
    "Para usar ReservaLavadero guardamos tu identificador, nombre y usuario de Telegram, "
    "y tu teléfono si decides darlo, solo para gestionar tus reservas y la operación de "
    "los lavaderos que uses. No compartimos tus datos con terceros. Al continuar aceptas "
    "este tratamiento conforme a la Ley 1581 de 2012."
)
AVISO_REQUERIDO = httpx.Response(403, json={"codigo": "aviso_requerido", "mensaje": "", "datos": {}})
AVISO = httpx.Response(200, json={"version": 1, "texto": TEXTO_DEC_020})
YO_SIN_ROL = {
    "id": 1,
    "nombre": "Laura Gómez",
    "alias": "laura_g",
    "eleccion": None,
    "requiere_eleccion": False,
    "roles": [],
    "opciones": ["asociarse_lavadero", "registrar_lavadero", "ingresar_codigo"],
}
YO_OPERARIO = {
    "id": 2,
    "nombre": "Beto Pérez",
    "alias": "beto",
    "eleccion": {"lavadero_id": 10, "lavadero_nombre": "Lavadero El Sol", "rol": "operario"},
    "requiere_eleccion": False,
    "roles": [{"lavadero_id": 10, "lavadero_nombre": "Lavadero El Sol", "rol": "operario"}],
    "opciones": ["asociarse_lavadero", "registrar_lavadero", "ingresar_codigo"],
}
OPCIONES_ADMINISTRADOR = (
    "generar_codigo",
    "consultar_codigos",
    "anular_codigo",
    "ver_operarios",
    "desvincular_operario",
    "ver_enlace",
)


def _implementadas(opciones: list[str]) -> list[str]:
    """Botones que el bot debe mostrar: las opciones de la API que ya tienen handler (DEC-506)."""
    return [textos.BOTONES_OPCION[o] for o in opciones if o in teclados.OPCIONES_IMPLEMENTADAS]


class ApiFalsa:
    def __init__(self, respuestas: dict[tuple[str, str], httpx.Response | Exception]):
        self.respuestas = respuestas
        self.llamadas: list[tuple[str, str, dict | None]] = []

    async def solicitar(self, metodo, ruta, telegram_id, json=None, params=None):
        self.llamadas.append((metodo, ruta, json))
        respuesta = self.respuestas[(metodo, ruta)]
        if isinstance(respuesta, Exception):
            raise respuesta
        return respuesta

    def rutas(self) -> list[tuple[str, str]]:
        return [(m, r) for m, r, _ in self.llamadas]


class MensajeFalso:
    def __init__(self):
        self.enviados: list[tuple[str, object]] = []

    async def reply_text(self, texto, reply_markup=None):
        self.enviados.append((texto, reply_markup))


class ConsultaFalsa:
    def __init__(self, data: str, mensaje: MensajeFalso):
        self.data = data
        self.message = mensaje
        self.editados: list[tuple[str, object]] = []
        self.botones_quitados = False

    async def answer(self, *args, **kwargs):
        pass

    async def edit_message_reply_markup(self, reply_markup=None):
        self.botones_quitados = reply_markup is None

    async def edit_message_text(self, texto, reply_markup=None):
        self.editados.append((texto, reply_markup))


def _usuario(nombre="Laura Gómez", alias="laura_g", telegram_id=700000001):
    return SimpleNamespace(id=telegram_id, full_name=nombre, username=alias)


def _contexto(api, args=None):
    return SimpleNamespace(bot_data={"api": api}, args=args or [])


def _start(api, usuario, args=None) -> MensajeFalso:
    mensaje = MensajeFalso()
    update = SimpleNamespace(effective_user=usuario, effective_message=mensaje, callback_query=None)
    asyncio.run(inicio.cmd_start(update, _contexto(api, args)))
    return mensaje


def _pulsar(funcion, api, usuario, data) -> tuple[ConsultaFalsa, MensajeFalso]:
    mensaje = MensajeFalso()
    consulta = ConsultaFalsa(data, mensaje)
    update = SimpleNamespace(effective_user=usuario, effective_message=mensaje, callback_query=consulta)
    asyncio.run(funcion(update, _contexto(api)))
    return consulta, mensaje


def _botones(teclado) -> list[str]:
    return [b.text for fila in teclado.inline_keyboard for b in fila] if teclado else []


@pytest.fixture(autouse=True)
def _bot_recien_arrancado():
    perfil.olvidar_todo()
    yield
    perfil.olvidar_todo()


# ---------------------------------------------------------------- AC-001


def test_ac_001_c_start_por_primera_vez_muestra_el_aviso_literal_de_la_api():
    api = ApiFalsa({("GET", "/v1/yo"): AVISO_REQUERIDO, ("GET", "/v1/aviso"): AVISO})

    mensaje = _start(api, _usuario())

    texto, teclado = mensaje.enviados[0]
    assert texto == TEXTO_DEC_020
    assert _botones(teclado) == [textos.BOTON_ACEPTAR_AVISO, textos.BOTON_RECHAZAR_AVISO]
    assert teclado.inline_keyboard[0][0].callback_data == "aviso:si:1"


def test_ac_001_d_mostrar_el_aviso_no_registra_ni_guarda_nada():
    api = ApiFalsa({("GET", "/v1/yo"): AVISO_REQUERIDO, ("GET", "/v1/aviso"): AVISO})

    _start(api, _usuario())

    assert ("POST", "/v1/usuarios") not in api.rutas()
    assert ("PUT", "/v1/yo/perfil") not in api.rutas()
    # Tampoco en la memoria del bot: el nombre no se marca como enviado.
    assert perfil.necesita_actualizar(700000001, "Laura Gómez", "laura_g")


def test_ac_001_a_al_aceptar_registra_y_da_la_bienvenida():
    api = ApiFalsa({("POST", "/v1/usuarios"): httpx.Response(201, json=YO_SIN_ROL)})

    consulta, mensaje = _pulsar(inicio.aceptar_aviso, api, _usuario(), "aviso:si:1")

    assert api.llamadas == [
        (
            "POST",
            "/v1/usuarios",
            {"acepta": True, "version": 1, "nombre": "Laura Gómez", "alias": "laura_g"},
        )
    ]
    assert consulta.botones_quitados
    assert mensaje.enviados[0][0] == textos.BIENVENIDA
    menu, teclado = mensaje.enviados[1]
    assert menu.splitlines()[0] == "📍 Sin lavadero · 👤 Sin rol"  # DEC-507
    # DEC-506: solo se ofrecen opciones con handler; hoy ninguna de la persona sin rol lo tiene.
    assert _botones(teclado) == _implementadas(YO_SIN_ROL["opciones"])


def test_ac_001_a_si_la_api_no_responde_al_aceptar_ofrece_reintentar():
    api = ApiFalsa({("POST", "/v1/usuarios"): ApiNoDisponible("ConnectError")})

    _, mensaje = _pulsar(inicio.aceptar_aviso, api, _usuario(), "aviso:si:1")

    texto, teclado = mensaje.enviados[0]
    assert texto == textos.SERVICIO_NO_DISPONIBLE
    assert textos.BOTON_REINTENTAR in _botones(teclado)


# ---------------------------------------------------------------- AC-002


def test_ac_002_a_operario_que_vuelve_a_iniciar_ve_solo_sus_opciones():
    beto = _usuario("Beto Pérez", "beto", telegram_id=700000011)
    perfil.marcar_enviado(beto.id, beto.full_name, beto.username)  # nombre sin cambios
    api = ApiFalsa({("GET", "/v1/yo"): httpx.Response(200, json=YO_OPERARIO)})

    mensaje = _start(api, beto)

    assert api.rutas() == [("GET", "/v1/yo")]  # no se registra de nuevo
    texto, teclado = mensaje.enviados[0]
    # Indica que trabaja como operario en A.
    assert texto.splitlines()[0] == "📍 Lavadero El Sol · 👤 Operario"
    # Las opciones exactas de operario (BR-019) las decide y prueba el backend
    # (test_ac_002_a_operario_registrado_que_vuelve_a_iniciar). El bot pinta solo las
    # implementadas (DEC-506): hoy ninguna de las tres, así que no hay botones.
    botones = _botones(teclado)
    assert botones == _implementadas(YO_OPERARIO["opciones"])
    assert all(textos.BOTONES_OPCION[o] not in botones for o in OPCIONES_ADMINISTRADOR)


def test_ac_002_a_cuando_esten_implementadas_el_bot_pinta_exactamente_las_de_la_api():
    """Con todas implementadas, el menú del operario muestra justo sus tres opciones de BR-019."""
    teclado = teclados.teclado_menu(
        YO_OPERARIO["opciones"], implementadas=frozenset(textos.BOTONES_OPCION)
    )
    assert _botones(teclado) == [
        textos.BOTONES_OPCION["asociarse_lavadero"],
        textos.BOTONES_OPCION["registrar_lavadero"],
        textos.BOTONES_OPCION["ingresar_codigo"],
    ]
    assert all(b.callback_data.startswith("op:") for fila in teclado.inline_keyboard for b in fila)


# ---------------------------------------------------------------- DEC-506


def test_dec_506_sin_opciones_implementadas_el_menu_no_tiene_botones_ni_pide_elegir():
    texto, teclado = inicio._vista_menu(YO_OPERARIO)
    if not teclados.OPCIONES_IMPLEMENTADAS & set(YO_OPERARIO["opciones"]):
        assert teclado is None
        assert texto == "📍 Lavadero El Sol · 👤 Operario"


def test_dec_506_toda_opcion_implementada_tiene_su_handler_registrado():
    """Evita ofrecer un botón que nadie atiende: cada código implementado debe tener handler."""
    aplicacion = ApplicationBuilder().token("123:ABC").build()
    registrar_handlers(aplicacion)
    # Los formularios (ConversationHandler, HU-003 y HU-002) empiezan con un CallbackQueryHandler.
    manejadores = [
        m
        for grupo in aplicacion.handlers.values()
        for h in grupo
        for m in (h.entry_points if isinstance(h, ConversationHandler) else [h])
    ]
    patrones = [
        h.pattern
        for h in manejadores
        if isinstance(h, CallbackQueryHandler) and h.pattern is not None
    ]
    for codigo in teclados.OPCIONES_IMPLEMENTADAS:
        assert any(p.match(f"op:{codigo}") for p in patrones), codigo
    # Y no queda ningún handler genérico de "opción no disponible".
    assert not any(p.pattern == "^op:" for p in patrones)


def test_ac_002_b_nombre_nuevo_en_telegram_se_envia_a_la_api():
    beto = _usuario("Alberto Pérez", "alberto_p", telegram_id=700000011)
    perfil.marcar_enviado(beto.id, "Beto Pérez", "beto")  # lo último enviado era el nombre viejo
    actualizado = {**YO_OPERARIO, "nombre": "Alberto Pérez", "alias": "alberto_p"}
    api = ApiFalsa(
        {
            ("GET", "/v1/yo"): httpx.Response(200, json=YO_OPERARIO),
            ("PUT", "/v1/yo/perfil"): httpx.Response(200, json=actualizado),
        }
    )

    mensaje = _start(api, beto)

    assert api.llamadas[1] == (
        "PUT",
        "/v1/yo/perfil",
        {"nombre": "Alberto Pérez", "alias": "alberto_p"},
    )
    assert not perfil.necesita_actualizar(beto.id, "Alberto Pérez", "alberto_p")
    assert mensaje.enviados[0][0].startswith("📍 Lavadero El Sol · 👤 Operario")


def test_ac_002_b_primera_vez_tras_arrancar_tambien_envia_el_perfil():
    beto = _usuario("Beto Pérez", "beto", telegram_id=700000011)
    api = ApiFalsa(
        {
            ("GET", "/v1/yo"): httpx.Response(200, json=YO_OPERARIO),
            ("PUT", "/v1/yo/perfil"): httpx.Response(200, json=YO_OPERARIO),
        }
    )

    _start(api, beto)

    assert ("PUT", "/v1/yo/perfil") in api.rutas()


# ---------------------------------------------------------------- AC-031


def test_ac_031_a_no_aceptar_informa_y_no_llama_a_la_api():
    api = ApiFalsa({})

    consulta, mensaje = _pulsar(inicio.rechazar_aviso, api, _usuario(), "aviso:no")

    assert api.llamadas == []
    assert consulta.botones_quitados
    assert mensaje.enviados == [(textos.AVISO_NO_ACEPTADO, None)]
    assert perfil.necesita_actualizar(700000001, "Laura Gómez", "laura_g")


def test_ac_031_b_persona_sin_registrar_con_enlace_de_lavadero_solo_ve_el_aviso():
    api = ApiFalsa({("GET", "/v1/yo"): AVISO_REQUERIDO, ("GET", "/v1/aviso"): AVISO})

    mensaje = _start(api, _usuario(), args=["LAV-ABC234"])

    assert api.rutas() == [("GET", "/v1/yo"), ("GET", "/v1/aviso")]  # no intenta asociarla
    assert mensaje.enviados[0][0] == TEXTO_DEC_020


def test_ac_031_b_boton_viejo_de_persona_sin_registrar_muestra_el_aviso():
    api = ApiFalsa({("GET", "/v1/yo"): AVISO_REQUERIDO, ("GET", "/v1/aviso"): AVISO})

    consulta, _ = _pulsar(inicio.ver_menu, api, _usuario(), "menu")

    assert consulta.editados[0][0] == TEXTO_DEC_020


# ---------------------------------------------------------------- QA: contenido y enrutamiento


def _es_trato_de_tu(texto: str) -> bool:
    """Formas de "tú" que no deben aparecer fuera del aviso literal (DEC-502)."""
    palabras = {p.strip(".,:;!?¡¿").lower() for p in texto.split()}
    return bool(palabras & {"tu", "tú", "tus", "aceptas", "puedes", "envía", "intenta", "quieres"})


def test_ac_031_a_el_mensaje_dice_que_sin_aceptar_no_puede_usar_el_servicio():
    """AC-031 a (QA): el bot informa que sin aceptar el aviso no puede usar el servicio.
    Guía de estilo: error en dos partes (❌ qué pasó, 👉 qué hacer), usted, máximo 4 líneas."""
    texto = textos.AVISO_NO_ACEPTADO
    lineas = texto.splitlines()

    assert "sin aceptar" in texto.lower()
    assert "no puede usar" in texto.lower()
    assert lineas[0].startswith("❌") and lineas[1].startswith("👉")
    assert len(lineas) <= 4
    assert not _es_trato_de_tu(texto)


def test_ac_001_a_el_mensaje_de_bienvenida_cumple_la_guia():
    """AC-001 a (QA): hay un mensaje de bienvenida, con ✅ de éxito y trato de usted."""
    texto = textos.BIENVENIDA

    assert texto.startswith("✅")
    assert "bienvenida" in texto.lower()
    assert len(texto.splitlines()) <= 4
    assert not _es_trato_de_tu(texto)


def test_dec_502_el_aviso_literal_es_la_unica_excepcion_al_trato_de_usted():
    """DEC-502 (QA): el aviso DEC-020 conserva el "tú"; los demás textos de HU-001 usan usted."""
    assert _es_trato_de_tu(TEXTO_DEC_020)
    for texto in (
        textos.BIENVENIDA,
        textos.AVISO_NO_ACEPTADO,
        textos.SERVICIO_NO_DISPONIBLE,
        textos.ERROR_INESPERADO,
        textos.MENU_ELIJA_OPCION,
        textos.MENU_ELIJA_CONTEXTO,
    ):
        assert not _es_trato_de_tu(texto), texto


def test_dec_507_encabezado_con_eleccion_pendiente():
    """DEC-507 (QA): con varios roles y sin elección, el encabezado es "Sin elegir"."""
    yo = {**YO_OPERARIO, "eleccion": None, "requiere_eleccion": True}

    texto, _ = inicio._vista_menu(yo)

    assert texto.splitlines()[0] == "📍 Sin elegir · 👤 Sin elegir"


@pytest.mark.parametrize(
    ("data", "esperado"),
    [
        pytest.param("aviso:si:1", inicio.aceptar_aviso, id="acepto-version-1"),
        pytest.param("aviso:no", inicio.rechazar_aviso, id="no-acepto"),
    ],
)
def test_ac_001_a_y_ac_031_a_los_botones_del_aviso_llegan_a_su_handler(data, esperado):
    """AC-001 a y AC-031 a (QA): los botones del aviso están conectados al handler correcto."""
    aplicacion = ApplicationBuilder().token("123:ABC").build()
    registrar_handlers(aplicacion)
    atendidos = [
        h.callback
        for grupo in aplicacion.handlers.values()
        for h in grupo
        if isinstance(h, CallbackQueryHandler) and h.pattern is not None and h.pattern.match(data)
    ]
    assert atendidos == [esperado]


# ---------------------------------------------------------------- Errores de la API


def test_api_no_disponible_en_start_muestra_mensaje_y_reintentar():
    api = ApiFalsa({("GET", "/v1/yo"): ApiNoDisponible("ReadTimeout")})

    mensaje = _start(api, _usuario())

    texto, teclado = mensaje.enviados[0]
    assert texto == textos.SERVICIO_NO_DISPONIBLE
    assert teclado.inline_keyboard[0][0].callback_data == "inicio"
