"""HU-008 (SPEC-001 v1.4) en el bot: elegir con qué lavadero y rol se trabaja (RF-011).

El bot solo pinta los lavaderos y roles que entrega la API y muestra lo que ella responde;
quien valida y guarda la elección es el backend (BR-018, contexto 3.2).
AC verificados del lado del bot: AC-021 a, el texto de rechazo de AC-021 b y DEC-505.
Datos ficticios.
"""

import httpx
import pytest
from telegram.ext import ApplicationBuilder, CallbackQueryHandler

from bot import textos
from bot.api_cliente import ApiNoDisponible
from bot.handlers import inicio
from bot.main import registrar_handlers
from test_inicio import (
    AVISO,
    AVISO_REQUERIDO,
    TEXTO_DEC_020,
    ApiFalsa,
    _botones,
    _es_trato_de_tu,
    _pulsar,
    _start,
    _usuario,
)

COMUNES = ["asociarse_lavadero", "registrar_lavadero", "ingresar_codigo"]
ROLES_CARLOS = [
    {"lavadero_id": 10, "lavadero_nombre": "Lavadero El Sol", "rol": "cliente"},
    {"lavadero_id": 30, "lavadero_nombre": "Lavadero Estrella", "rol": "cliente"},
]
YO_CARLOS_EN_A = {
    "id": 5,
    "nombre": "Carlos Mejía",
    "alias": None,
    "eleccion": ROLES_CARLOS[0],
    "requiere_eleccion": False,
    "roles": ROLES_CARLOS,
    "opciones": [*COMUNES, "cambiar_contexto"],
}
YO_CARLOS_EN_C = {**YO_CARLOS_EN_A, "eleccion": ROLES_CARLOS[1]}
YO_CARLOS_SIN_ELEGIR = {
    **YO_CARLOS_EN_A,
    "eleccion": None,
    "requiere_eleccion": True,
    "opciones": ["cambiar_contexto"],
}
CARLOS = dict(nombre="Carlos Mejía", alias=None, telegram_id=700000802)


def _rechazo(codigo: str) -> httpx.Response:
    return httpx.Response(403, json={"codigo": codigo, "mensaje": "", "datos": {}})


def _callbacks(teclado) -> list[str]:
    return [b.callback_data for fila in teclado.inline_keyboard for b in fila]


# ---------------------------------------------------------------- AC-021 a


def test_ac_021_a_cambiar_contexto_muestra_los_lavaderos_y_roles_que_entrega_la_api():
    api = ApiFalsa({("GET", "/v1/yo"): httpx.Response(200, json=YO_CARLOS_EN_A)})

    consulta, _ = _pulsar(inicio.cambiar_contexto, api, _usuario(**CARLOS), "op:cambiar_contexto")

    texto, teclado = consulta.editados[0]  # se edita el mismo mensaje
    assert texto.splitlines() == ["📍 Lavadero El Sol · 👤 Cliente", textos.ELIJA_CONTEXTO]
    assert _botones(teclado) == [
        "Cliente · Lavadero El Sol",
        "Cliente · Lavadero Estrella",
        textos.BOTON_MENU,
    ]
    assert _callbacks(teclado) == ["ctx:10:cliente", "ctx:30:cliente", "menu"]


def test_ac_021_a_cliente_de_a_y_c_elige_c_y_el_bot_indica_que_trabaja_como_cliente_en_c():
    api = ApiFalsa({("PUT", "/v1/yo/eleccion"): httpx.Response(200, json=YO_CARLOS_EN_C)})

    consulta, _ = _pulsar(inicio.elegir_contexto, api, _usuario(**CARLOS), "ctx:30:cliente")

    # El bot solo envía la elección; la API valida que sea propia y la guarda.
    assert api.llamadas == [("PUT", "/v1/yo/eleccion", {"lavadero_id": 30, "rol": "cliente"})]
    texto, teclado = consulta.editados[0]
    lineas = texto.splitlines()
    assert lineas[0] == "👋 ¡Bienvenido a Lavadero Estrella! Ingresó como cliente."
    assert lineas[1] == "📍 Lavadero Estrella · 👤 Cliente"
    assert len(lineas) <= 4
    # Sigue teniendo las dos asociaciones: puede volver a cambiar.
    assert textos.BOTON_CAMBIAR_CONTEXTO in _botones(teclado)


def test_ac_021_a_eleccion_rechazada_por_la_api_muestra_el_motivo_sin_datos_ajenos():
    """BR-002, BR-018: si el botón ya no corresponde (por ejemplo, fue desvinculado), la API rechaza."""
    api = ApiFalsa({("PUT", "/v1/yo/eleccion"): _rechazo("sin_permiso")})

    consulta, _ = _pulsar(inicio.elegir_contexto, api, _usuario(**CARLOS), "ctx:99:operario")

    texto, teclado = consulta.editados[0]
    assert texto == textos.SIN_PERMISO
    assert _botones(teclado) == [textos.BOTON_MENU]


def test_ac_021_a_si_la_api_no_responde_al_elegir_ofrece_reintentar_la_misma_eleccion():
    api = ApiFalsa({("PUT", "/v1/yo/eleccion"): ApiNoDisponible("ReadTimeout")})

    consulta, _ = _pulsar(inicio.elegir_contexto, api, _usuario(**CARLOS), "ctx:30:cliente")

    texto, teclado = consulta.editados[0]
    assert texto == textos.SERVICIO_NO_DISPONIBLE
    assert _callbacks(teclado) == ["ctx:30:cliente", "menu"]


def test_ac_021_a_persona_sin_registrar_que_pulsa_un_boton_viejo_ve_el_aviso():
    api = ApiFalsa({("PUT", "/v1/yo/eleccion"): AVISO_REQUERIDO, ("GET", "/v1/aviso"): AVISO})

    consulta, _ = _pulsar(inicio.elegir_contexto, api, _usuario(**CARLOS), "ctx:30:cliente")

    assert consulta.editados[0][0] == TEXTO_DEC_020


# ---------------------------------------------------------------- AC-021 b (texto del rechazo)


def test_ac_021_b_el_rechazo_indica_que_requiere_elegir_el_rol_administrador():
    """AC-021 b, BR-002, BR-009: el bot traduce el 403 "requiere_rol_administrador" de la API.
    La operación "generar código" llega con HU-004; aquí se prueba la traducción."""
    texto = textos.error_api("requiere_rol_administrador")
    lineas = texto.splitlines()

    assert "no tiene permiso para esa operación" in texto.lower()
    assert "requiere elegir el rol administrador" in texto.lower()
    assert lineas[0].startswith("❌") and lineas[1].startswith("👉")
    assert textos.error_api("codigo_desconocido") == textos.ERROR_INESPERADO


# ---------------------------------------------------------------- DEC-505 (RF-011)


def test_dec_505_con_varias_opciones_y_sin_eleccion_el_menu_trae_botones_para_elegir():
    """Hallazgo media 2: nunca sale "Elija..." sin botones."""
    carlos = _usuario(**CARLOS)
    api = ApiFalsa(
        {
            ("GET", "/v1/yo"): httpx.Response(200, json=YO_CARLOS_SIN_ELEGIR),
            ("PUT", "/v1/yo/perfil"): httpx.Response(200, json=YO_CARLOS_SIN_ELEGIR),
        }
    )

    mensaje = _start(api, carlos)

    texto, teclado = mensaje.enviados[0]
    assert texto.splitlines() == ["📍 Sin elegir · 👤 Sin elegir", textos.MENU_ELIJA_CONTEXTO]
    assert _callbacks(teclado) == ["ctx:10:cliente", "ctx:30:cliente"]


def test_dec_505_con_eleccion_y_varias_opciones_el_menu_ofrece_cambiar_lavadero_o_rol():
    texto, teclado = inicio._vista_menu(YO_CARLOS_EN_A)

    assert texto.splitlines() == ["📍 Lavadero El Sol · 👤 Cliente", textos.MENU_ELIJA_OPCION]
    # DEC-506: solo las implementadas; desde HU-003 y HU-002 también registrar y asociarse,
    # y desde HU-005 ingresar código.
    # DEC-572: las opciones comunes van dentro de «➕ Más opciones»; cambiar de lavadero o rol queda a la vista.
    assert _callbacks(teclado) == ["op:cambiar_contexto", "op:mas_opciones"]


# ---------------------------------------------------------------- Enrutamiento y estilo


@pytest.mark.parametrize(
    ("data", "esperado"),
    [
        pytest.param("op:cambiar_contexto", inicio.cambiar_contexto, id="cambiar"),
        pytest.param("ctx:30:cliente", inicio.elegir_contexto, id="elegir-cliente"),
        pytest.param("ctx:10:administrador", inicio.elegir_contexto, id="elegir-administrador"),
        pytest.param("ctx:10:jefe", None, id="rol-desconocido-sin-handler"),
    ],
)
def test_ac_021_a_los_botones_de_eleccion_llegan_a_su_handler(data, esperado):
    aplicacion = ApplicationBuilder().token("123:ABC").build()
    registrar_handlers(aplicacion)
    atendidos = [
        h.callback
        for grupo in aplicacion.handlers.values()
        for h in grupo
        if isinstance(h, CallbackQueryHandler) and h.pattern is not None and h.pattern.match(data)
    ]
    assert atendidos == ([esperado] if esperado else [])


def test_dec_511_boton_de_lavadero_largo_se_recorta_y_el_callback_cabe():
    nombre = "Lavadero y Servicentro Automotriz Los Andes de Manizales"
    texto = textos.boton_contexto(nombre, "administrador")

    assert len(texto) == textos.LARGO_MAXIMO_BOTON_CONTEXTO
    assert texto.startswith("Administrador · Lavadero") and texto.endswith("…")
    teclado = inicio.teclados.teclado_contextos(
        [{"lavadero_id": 9_223_372_036_854_775_807, "lavadero_nombre": nombre, "rol": "administrador"}]
    )
    assert all(len(c.encode()) <= 64 for c in _callbacks(teclado))


def test_dec_502_los_textos_de_hu_008_usan_usted():
    for texto in (
        textos.ELIJA_CONTEXTO,
        textos.SIN_PERMISO,
        textos.REQUIERE_ROL_ADMINISTRADOR,
        textos.contexto_cambiado(YO_CARLOS_EN_C),
    ):
        assert not _es_trato_de_tu(texto), texto


# ---------------------------------------------------------------- Pruebas agregadas por QA


def test_ac_021_a_si_la_api_no_responde_al_cambiar_ofrece_reintentar():
    """QA. AC-021 a, ADR-009 y guía sección 7: sin respuesta de la API, mensaje y 🔁 Reintentar."""
    api = ApiFalsa({("GET", "/v1/yo"): ApiNoDisponible("ReadTimeout")})

    consulta, _ = _pulsar(inicio.cambiar_contexto, api, _usuario(**CARLOS), "op:cambiar_contexto")

    texto, teclado = consulta.editados[0]
    assert texto == textos.SERVICIO_NO_DISPONIBLE
    assert _callbacks(teclado)[0] == "op:cambiar_contexto"


def test_ac_021_c_elegir_el_rol_administrador_muestra_el_nuevo_contexto():
    """QA. AC-021 c (lado del bot): Ana elige el rol administrador en A y el bot muestra el contexto
    que devuelve la API, sin decidir nada por su cuenta."""
    roles = [
        {"lavadero_id": 10, "lavadero_nombre": "Lavadero El Sol", "rol": "administrador"},
        {"lavadero_id": 10, "lavadero_nombre": "Lavadero El Sol", "rol": "cliente"},
    ]
    yo_ana = {
        "id": 7,
        "nombre": "Ana Ríos",
        "alias": None,
        "eleccion": roles[0],
        "requiere_eleccion": False,
        "roles": roles,
        "opciones": ["generar_codigo", "cambiar_contexto"],
    }
    api = ApiFalsa({("PUT", "/v1/yo/eleccion"): httpx.Response(200, json=yo_ana)})

    consulta, _ = _pulsar(
        inicio.elegir_contexto, api, _usuario("Ana Ríos", None, 700000801), "ctx:10:administrador"
    )

    assert api.llamadas == [("PUT", "/v1/yo/eleccion", {"lavadero_id": 10, "rol": "administrador"})]
    lineas = consulta.editados[0][0].splitlines()
    assert lineas[0] == "👋 ¡Bienvenido a Lavadero El Sol! Ingresó como administrador."
    assert lineas[1] == "📍 Lavadero El Sol · 👤 Administrador"


def test_guia_estilo_botones_de_eleccion_uno_por_fila_y_terminan_en_menu():
    """QA. Guía secciones 2 y 3, DEC-511: un lavadero y rol por fila, y el flujo termina en 🏠 Menú."""
    teclado = inicio.teclados.teclado_contextos(ROLES_CARLOS)

    assert [len(fila) for fila in teclado.inline_keyboard] == [1, 1, 1]
    assert _botones(teclado)[-1] == textos.BOTON_MENU
    assert all(len(t) <= textos.LARGO_MAXIMO_BOTON_CONTEXTO for t in _botones(teclado))
    assert len(textos.BOTON_CAMBIAR_CONTEXTO) <= 24


@pytest.mark.parametrize(
    "texto",
    [
        pytest.param(textos.SIN_PERMISO, id="sin-permiso"),
        pytest.param(textos.REQUIERE_ROL_ADMINISTRADOR, id="requiere-administrador"),
    ],
)
def test_guia_estilo_rechazos_dicen_que_paso_y_que_hacer_sin_datos_ajenos(texto):
    """QA. Guía sección 7, BR-002: dos partes (❌ / 👉), máximo 4 líneas, sin nombres de lavaderos."""
    lineas = texto.splitlines()
    assert len(lineas) == 2
    assert lineas[0].startswith("❌") and lineas[1].startswith("👉")
    assert "Lavadero" not in texto


def test_dec_505_cambiar_contexto_sin_roles_muestra_el_menu_y_no_pide_elegir():
    """DEC-505, DEC-517: botón viejo de "Cambiar lavadero o rol" tras quedar sin roles."""
    yo_sin_rol = {
        "id": 5,
        "nombre": "Carlos Mejía",
        "alias": None,
        "eleccion": None,
        "requiere_eleccion": False,
        "roles": [],
        "opciones": COMUNES,
    }
    api = ApiFalsa({("GET", "/v1/yo"): httpx.Response(200, json=yo_sin_rol)})

    consulta, _ = _pulsar(inicio.cambiar_contexto, api, _usuario(**CARLOS), "op:cambiar_contexto")

    texto, _ = consulta.editados[0]
    assert textos.ELIJA_CONTEXTO not in texto
    assert texto.splitlines()[0] == "📍 Sin lavadero · 👤 Sin rol"
