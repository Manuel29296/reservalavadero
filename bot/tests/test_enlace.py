"""HU-007 (SPEC-001 v1.4) en el bot: enlace del lavadero para clientes.

AC verificados del lado del bot: AC-032 (el bot muestra el enlace y el código), AC-016 f (rechazo
traducido sin datos), DEC-546 (el resultado va en un mensaje propio sin botones y el menú aparte)
y DEC-549 (si la API no trae el enlace, el bot lo arma con su usuario). Se usa una API falsa: el
bot solo pinta lo que la API decide (contexto 3.2). Datos ficticios.
"""

import asyncio
from types import SimpleNamespace

import httpx
from telegram.ext import CallbackQueryHandler

from bot import teclados, textos
from bot.api_cliente import ApiNoDisponible
from bot.handlers import lavadero
from test_codigos import YO_ADMIN, YO_OPERARIO_SOL, _aplicacion, _callbacks, _emojis_del_cuerpo
from test_inicio import ApiFalsa, ConsultaFalsa, MensajeFalso, _es_trato_de_tu, _usuario

ENLACE = {
    "lavadero_id": 10,
    "lavadero_nombre": "Lavadero El Sol",
    "codigo_publico": "LAV-AB23CD",
    "enlace": "https://t.me/ReservaLavaderoBot?start=LAV-AB23CD",
}


def _contexto(api, usuario_bot=None):
    return SimpleNamespace(
        bot_data={"api": api}, user_data={}, args=[], bot=SimpleNamespace(username=usuario_bot)
    )


def _pulsar(contexto):
    mensaje = MensajeFalso()
    consulta = ConsultaFalsa("op:ver_enlace", mensaje)
    update = SimpleNamespace(effective_user=_usuario(), effective_message=mensaje, callback_query=consulta)
    asyncio.run(lavadero.ver_enlace(update, contexto))
    return consulta, mensaje


def test_ac_032_el_bot_muestra_el_enlace_y_el_codigo_en_un_mensaje_propio():
    """AC-032, RF-017, DEC-546: resultado sin botones y menú en otro mensaje."""
    api = ApiFalsa(
        {
            ("GET", "/v1/yo"): httpx.Response(200, json=YO_ADMIN),
            ("GET", "/v1/lavaderos/10/enlace"): httpx.Response(200, json=ENLACE),
        }
    )

    consulta, mensaje = _pulsar(_contexto(api))

    assert api.rutas() == [("GET", "/v1/yo"), ("GET", "/v1/lavaderos/10/enlace")]
    assert consulta.botones_quitados and consulta.editados == []
    texto, teclado = mensaje.enviados[0]
    assert texto.splitlines() == [
        "📍 Enlace de Lavadero El Sol para sus clientes:",
        "https://t.me/ReservaLavaderoBot?start=LAV-AB23CD",
        "Código: LAV-AB23CD",
        "👉 Compártalo para que sus clientes se asocien.",
    ]
    assert teclado is None
    texto_menu, teclado_menu = mensaje.enviados[1]
    assert "LAV-AB23CD" not in texto_menu
    assert "op:ver_enlace" in _callbacks(teclado_menu)


def test_dec_549_sin_enlace_de_la_api_el_bot_lo_arma_con_su_usuario():
    api = ApiFalsa(
        {
            ("GET", "/v1/yo"): httpx.Response(200, json=YO_ADMIN),
            ("GET", "/v1/lavaderos/10/enlace"): httpx.Response(200, json={**ENLACE, "enlace": None}),
        }
    )

    _, mensaje = _pulsar(_contexto(api, usuario_bot="OtroBot"))

    assert mensaje.enviados[0][0].splitlines()[1] == "https://t.me/OtroBot?start=LAV-AB23CD"


def test_dec_549_sin_enlace_ni_usuario_del_bot_muestra_solo_el_codigo():
    api = ApiFalsa(
        {
            ("GET", "/v1/yo"): httpx.Response(200, json=YO_ADMIN),
            ("GET", "/v1/lavaderos/10/enlace"): httpx.Response(200, json={**ENLACE, "enlace": None}),
        }
    )

    _, mensaje = _pulsar(_contexto(api))

    assert "t.me" not in mensaje.enviados[0][0]
    assert "Código: LAV-AB23CD" in mensaje.enviados[0][0]


def test_ac_016_f_rechazo_de_la_api_se_traduce_sin_datos():
    """AC-016 f, BR-002: la API rechaza; el bot muestra el texto de BR-002 y 🏠 Menú."""
    api = ApiFalsa(
        {
            ("GET", "/v1/yo"): httpx.Response(200, json=YO_ADMIN),
            ("GET", "/v1/lavaderos/10/enlace"): httpx.Response(
                403, json={"codigo": "sin_permiso", "mensaje": "", "datos": {}}
            ),
        }
    )

    _, mensaje = _pulsar(_contexto(api))

    texto, teclado = mensaje.enviados[0]
    assert texto == textos.SIN_PERMISO
    assert _callbacks(teclado) == ["menu"]


def test_dec_538_boton_viejo_sin_la_opcion_muestra_el_menu_vigente():
    api = ApiFalsa({("GET", "/v1/yo"): httpx.Response(200, json=YO_OPERARIO_SOL)})

    consulta, mensaje = _pulsar(_contexto(api))

    assert api.rutas() == [("GET", "/v1/yo")]  # no se pide el enlace
    assert consulta.editados[0][0].splitlines()[0] == "📍 Lavadero El Sol · 👤 Operario"
    assert mensaje.enviados == []


def test_api_no_disponible_al_pedir_el_enlace_ofrece_reintentar():
    api = ApiFalsa(
        {
            ("GET", "/v1/yo"): httpx.Response(200, json=YO_ADMIN),
            ("GET", "/v1/lavaderos/10/enlace"): ApiNoDisponible("ReadTimeout"),
        }
    )

    _, mensaje = _pulsar(_contexto(api))

    texto, teclado = mensaje.enviados[0]
    assert texto == textos.SERVICIO_NO_DISPONIBLE
    assert _callbacks(teclado) == ["op:ver_enlace", "menu"]


def test_hu_007_opcion_implementada_y_boton_con_su_handler():
    assert "ver_enlace" in teclados.OPCIONES_IMPLEMENTADAS
    atendidos = [
        h.callback
        for h in _aplicacion().handlers[0]
        if isinstance(h, CallbackQueryHandler) and h.pattern is not None and h.pattern.match("op:ver_enlace")
    ]
    assert atendidos == [lavadero.ver_enlace]


def test_guia_de_estilo_texto_del_enlace():
    """Guía: máximo 4 líneas, usted, 1 o 2 emojis en el cuerpo (DEC-518)."""
    texto = textos.enlace_lavadero("Lavadero El Sol", "LAV-AB23CD", ENLACE["enlace"])
    assert len(texto.splitlines()) <= 4
    assert not _es_trato_de_tu(texto)
    assert 1 <= _emojis_del_cuerpo(texto) <= 2
    assert 1 <= _emojis_del_cuerpo(textos.VOLVER_AL_MENU) <= 2

