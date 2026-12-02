"""HU-004 y HU-005 (SPEC-001 v1.4) en el bot: generar e ingresar códigos de invitación.

Se usa una API falsa: el bot solo pinta lo que la API decide (contexto 3.2).
AC verificados del lado del bot: AC-012 a (resumen, confirmación y código con su vencimiento),
AC-013 (resultado de la vinculación), AC-021 b (rechazo traducido) y AC-031 b (aviso).
Datos ficticios.
"""

import asyncio
from types import SimpleNamespace

import httpx
import pytest
from telegram.ext import ApplicationBuilder, CallbackQueryHandler, ConversationHandler

from bot import teclados, textos
from bot.api_cliente import ApiNoDisponible
from bot.handlers import lavadero
from bot.main import registrar_handlers
from test_inicio import (
    AVISO,
    AVISO_REQUERIDO,
    TEXTO_DEC_020,
    ApiFalsa,
    ConsultaFalsa,
    MensajeFalso,
    _es_trato_de_tu,
    _usuario,
)

SOL = {"lavadero_id": 10, "lavadero_nombre": "Lavadero El Sol"}
OPCIONES_ADMIN = [
    "generar_codigo",
    "consultar_codigos",
    "anular_codigo",
    "ver_operarios",
    "desvincular_operario",
    "ver_enlace",
    "asociarse_lavadero",
    "registrar_lavadero",
    "ingresar_codigo",
]
COMUNES = ["asociarse_lavadero", "registrar_lavadero", "ingresar_codigo"]
YO_ADMIN = {
    "id": 1,
    "nombre": "Ana Ríos",
    "alias": "ana",
    "eleccion": {**SOL, "rol": "administrador"},
    "requiere_eleccion": False,
    "roles": [{**SOL, "rol": "administrador"}],
    "opciones": OPCIONES_ADMIN,
}
YO_OPERARIO_SOL = {
    "id": 2,
    "nombre": "Pía Salas",
    "alias": None,
    "eleccion": {**SOL, "rol": "operario"},
    "requiere_eleccion": False,
    "roles": [{**SOL, "rol": "operario"}],
    "opciones": COMUNES,
}
CODIGO_GENERADO = {
    "id": 7,
    "codigo": "ABCD2345",
    "estado": "Pendiente",
    "lavadero_id": 10,
    "generado_en": "2026-11-20T10:00:00-05:00",
    "vence_en": "2026-11-21T10:00:00-05:00",
}
EMOJIS = ("✅", "❌", "⚠️", "📅", "🕒", "🚗", "💲", "🔑", "📍", "👤", "👉", "🔄", "🏠")


def _contexto(api, user_data=None):
    return SimpleNamespace(bot_data={"api": api}, user_data={} if user_data is None else user_data, args=[])


def _pulsar(funcion, contexto, data):
    mensaje = MensajeFalso()
    consulta = ConsultaFalsa(data, mensaje)
    update = SimpleNamespace(effective_user=_usuario(), effective_message=mensaje, callback_query=consulta)
    estado = asyncio.run(funcion(update, contexto))
    return estado, consulta, mensaje


def _escribir_codigo(contexto, texto):
    mensaje = MensajeFalso()
    mensaje.text = texto
    update = SimpleNamespace(effective_user=_usuario(), effective_message=mensaje, callback_query=None)
    estado = asyncio.run(lavadero.recibir_codigo_invitacion(update, contexto))
    return estado, mensaje


def _callbacks(teclado) -> list[str]:
    return [b.callback_data for fila in teclado.inline_keyboard for b in fila] if teclado else []


def _emojis_del_cuerpo(texto: str) -> int:
    """DEC-518: el encabezado 📍 · 👤 no cuenta para el límite de emojis."""
    cuerpo = [linea for linea in texto.splitlines() if not (linea.startswith("📍") and " · 👤 " in linea)]
    return sum("\n".join(cuerpo).count(e) for e in EMOJIS)


# ---------------------------------------------------------------- AC-012 (HU-004)


def test_ac_012_a_el_resumen_muestra_el_lavadero_y_todavia_no_genera():
    """BR-005, RNF-003: resumen con el nombre del lavadero y botones Confirmar y Cancelar."""
    api = ApiFalsa({("GET", "/v1/yo"): httpx.Response(200, json=YO_ADMIN)})

    _, consulta, _ = _pulsar(lavadero.resumen_generar_codigo, _contexto(api), "op:generar_codigo")

    texto, teclado = consulta.editados[0]
    assert texto.splitlines() == [
        "📍 Lavadero El Sol · 👤 Administrador",
        "🔑 Confirme que quiere generar un código de operario:",
        "Lavadero: Lavadero El Sol",
        "Vence 24 horas después de generado y sirve una sola vez.",
    ]
    assert _callbacks(teclado) == ["cod:si:10", "cod:no"]
    assert api.rutas() == [("GET", "/v1/yo")]  # aún no se pidió generar


def test_ac_012_a_al_confirmar_genera_quita_botones_y_muestra_el_codigo_con_su_vencimiento():
    api = ApiFalsa(
        {
            ("POST", "/v1/lavaderos/10/codigos"): httpx.Response(201, json=CODIGO_GENERADO),
            ("GET", "/v1/yo"): httpx.Response(200, json=YO_ADMIN),
        }
    )

    _, consulta, mensaje = _pulsar(lavadero.confirmar_generacion, _contexto(api), "cod:si:10")

    assert consulta.botones_quitados  # guía: evita el doble clic
    assert api.llamadas[0] == ("POST", "/v1/lavaderos/10/codigos", None)
    texto, teclado = mensaje.enviados[0]
    # DEC-578: el código se explica: para qué sirve, cómo lo usa el operario, vencimiento y un solo uso.
    assert texto.splitlines() == [
        "✅ Código de operario: ABCD2345",
        "Este código sirve para agregar a un empleado (operario) a su lavadero. Envíeselo; él debe abrir "
        "este bot, tocar ➕ Más opciones → Tengo un código de operario y escribirlo.",
        "Vence en 24 horas (el sáb 21 nov 2026, 10:00 a. m.) y sirve una sola vez.",
    ]
    # DEC-546: el código va solo, sin botones, y el menú en otro mensaje.
    assert teclado is None
    texto_menu, teclado_menu = mensaje.enviados[1]
    assert texto_menu.splitlines()[0] == "📍 Lavadero El Sol · 👤 Administrador"
    assert "op:generar_codigo" in _callbacks(teclado_menu)
    assert textos.BOTONES_OPCION["generar_codigo"] == "👷 Invitar operario"
    assert "ABCD2345" not in texto_menu
    assert consulta.editados == []  # nada edita el mensaje del código


def test_dec_546_si_el_menu_no_llega_el_codigo_igual_queda_solo_y_se_ofrece_volver():
    api = ApiFalsa(
        {
            ("POST", "/v1/lavaderos/10/codigos"): httpx.Response(201, json=CODIGO_GENERADO),
            ("GET", "/v1/yo"): ApiNoDisponible("ReadTimeout"),
        }
    )

    _, _, mensaje = _pulsar(lavadero.confirmar_generacion, _contexto(api), "cod:si:10")

    assert mensaje.enviados[0][1] is None
    assert mensaje.enviados[1] == (textos.VOLVER_AL_MENU, mensaje.enviados[1][1])
    assert _callbacks(mensaje.enviados[1][1]) == ["menu"]


def test_ac_021_b_rechazo_de_la_api_se_muestra_sin_generar_nada():
    """AC-021 b, BR-002, BR-009: la API rechaza; el bot traduce el código a un texto."""
    api = ApiFalsa(
        {
            ("POST", "/v1/lavaderos/10/codigos"): httpx.Response(
                403, json={"codigo": "requiere_rol_administrador", "mensaje": "", "datos": {}}
            )
        }
    )

    _, _, mensaje = _pulsar(lavadero.confirmar_generacion, _contexto(api), "cod:si:10")

    texto, teclado = mensaje.enviados[0]
    assert texto == textos.REQUIERE_ROL_ADMINISTRADOR
    assert _callbacks(teclado) == ["menu"]


def test_br_005_cancelar_la_generacion_no_llama_a_la_api():
    api = ApiFalsa({})

    _, consulta, _ = _pulsar(lavadero.cancelar_generacion, _contexto(api), "cod:no")

    assert api.llamadas == []
    assert consulta.editados == [(textos.GENERACION_CANCELADA, consulta.editados[0][1])]
    assert _callbacks(consulta.editados[0][1]) == ["menu"]


def test_dec_538_boton_viejo_sin_la_opcion_generar_muestra_el_menu_vigente():
    """Si la API ya no ofrece "generar_codigo" (cambió de rol), no se muestra el resumen."""
    yo = {**YO_OPERARIO_SOL}
    api = ApiFalsa({("GET", "/v1/yo"): httpx.Response(200, json=yo)})

    _, consulta, _ = _pulsar(lavadero.resumen_generar_codigo, _contexto(api), "op:generar_codigo")

    texto, teclado = consulta.editados[0]
    assert texto.splitlines()[0] == "📍 Lavadero El Sol · 👤 Operario"
    assert "cod:si:10" not in _callbacks(teclado)


def test_api_no_disponible_al_confirmar_ofrece_reintentar_la_misma_generacion():
    api = ApiFalsa({("POST", "/v1/lavaderos/10/codigos"): ApiNoDisponible("ReadTimeout")})

    _, _, mensaje = _pulsar(lavadero.confirmar_generacion, _contexto(api), "cod:si:10")

    texto, teclado = mensaje.enviados[0]
    assert texto == textos.SERVICIO_NO_DISPONIBLE
    assert _callbacks(teclado) == ["cod:si:10", "menu"]


@pytest.mark.parametrize(
    ("instante", "esperado"),
    [
        ("2026-11-21T10:00:00-05:00", "sáb 21 nov 2026, 10:00 a. m."),
        ("2026-11-21T15:05:00-05:00", "sáb 21 nov 2026, 3:05 p. m."),
        ("2026-12-03T00:30:00-05:00", "jue 3 dic 2026, 12:30 a. m."),
        ("2026-12-03T12:00:00-05:00", "jue 3 dic 2026, 12:00 p. m."),
    ],
)
def test_dec_535_fecha_y_hora_con_el_formato_de_la_guia(instante, esperado):
    assert textos.fecha_hora(instante) == esperado


# ---------------------------------------------------------------- AC-013 (HU-005)


def test_ac_013_a_pide_el_codigo_y_al_escribirlo_queda_operario():
    canje = {
        "vinculacion": {"id": 3, "rol": "operario", "estado": "Activa"},
        "lavadero": {"id": 10, "nombre": "Lavadero El Sol"},
        "yo": YO_OPERARIO_SOL,
    }
    api = ApiFalsa({("POST", "/v1/codigos/canje"): httpx.Response(201, json=canje)})
    contexto = _contexto(api)

    estado, consulta, _ = _pulsar(lavadero.pedir_codigo_invitacion, contexto, "op:ingresar_codigo")
    assert estado == lavadero.ESPERAR_INVITACION
    texto, teclado = consulta.editados[0]
    assert texto == textos.PEDIR_CODIGO_INVITACION and "Ej.:" in texto
    assert _callbacks(teclado) == ["inv:cancelar"]

    estado, mensaje = _escribir_codigo(contexto, "ABCD2345")

    assert estado == ConversationHandler.END
    assert api.llamadas == [("POST", "/v1/codigos/canje", {"codigo": "ABCD2345"})]
    texto, teclado = mensaje.enviados[0]
    assert texto.splitlines()[:2] == [
        "✅ Ahora es operario de Lavadero El Sol.",
        "📍 Lavadero El Sol · 👤 Operario",
    ]
    assert lavadero.CLAVE_INVITACION not in contexto.user_data


def test_ac_013_a_si_trabaja_con_otro_lavadero_se_le_indica_como_cambiar():
    """DEC-524: la elección no cambia sola (sigue como administrador de otro lavadero)."""
    luna = {"lavadero_id": 11, "lavadero_nombre": "Lavadero La Luna"}
    yo = {
        **YO_ADMIN,
        "eleccion": {**luna, "rol": "administrador"},
        "roles": [{**SOL, "rol": "operario"}, {**luna, "rol": "administrador"}],
        "opciones": [*OPCIONES_ADMIN, "cambiar_contexto"],
    }
    canje = {"vinculacion": {"id": 3, "rol": "operario", "estado": "Activa"},
             "lavadero": {"id": 10, "nombre": "Lavadero El Sol"}, "yo": yo}
    api = ApiFalsa({("POST", "/v1/codigos/canje"): httpx.Response(201, json=canje)})

    _, mensaje = _escribir_codigo(_contexto(api, {lavadero.CLAVE_INVITACION: True}), "ABCD2345")

    texto, _ = mensaje.enviados[0]
    assert texto.splitlines()[:3] == [
        "✅ Ahora es operario de Lavadero El Sol.",
        textos.PISTA_CAMBIAR_CONTEXTO,
        "📍 Lavadero La Luna · 👤 Administrador",
    ]
    assert len(texto.splitlines()) <= 4


def test_codigo_no_valido_permite_escribir_otro_o_volver_al_menu():
    api = ApiFalsa(
        {("POST", "/v1/codigos/canje"): httpx.Response(409, json={"codigo": "codigo_no_valido"})}
    )

    estado, mensaje = _escribir_codigo(_contexto(api), "ABCD1234")

    assert estado == ConversationHandler.END
    texto, teclado = mensaje.enviados[0]
    assert texto == textos.ERRORES_API["codigo_no_valido"]
    assert _callbacks(teclado) == ["op:ingresar_codigo", "menu"]


def test_ya_tiene_rol_informa_y_vuelve_al_menu():
    api = ApiFalsa({("POST", "/v1/codigos/canje"): httpx.Response(409, json={"codigo": "ya_tiene_rol"})})

    _, mensaje = _escribir_codigo(_contexto(api), "ABCD2345")

    texto, teclado = mensaje.enviados[0]
    assert texto == textos.ERRORES_API["ya_tiene_rol"]
    assert _callbacks(teclado) == ["menu"]


def test_ac_031_b_persona_sin_registrar_que_escribe_un_codigo_ve_el_aviso():
    api = ApiFalsa({("POST", "/v1/codigos/canje"): AVISO_REQUERIDO, ("GET", "/v1/aviso"): AVISO})

    estado, mensaje = _escribir_codigo(_contexto(api), "ABCD2345")

    assert estado == ConversationHandler.END
    assert mensaje.enviados[0][0] == TEXTO_DEC_020


def test_api_no_disponible_al_ingresar_el_codigo_lo_vuelve_a_pedir():
    api = ApiFalsa({("POST", "/v1/codigos/canje"): ApiNoDisponible("ReadTimeout")})

    estado, mensaje = _escribir_codigo(_contexto(api), "ABCD2345")

    assert estado == lavadero.ESPERAR_INVITACION
    texto, teclado = mensaje.enviados[0]
    assert texto == f"{textos.SERVICIO_NO_DISPONIBLE}\n{textos.PEDIR_CODIGO_INVITACION}"
    assert _callbacks(teclado) == ["inv:cancelar"]


def test_rf_014_cancelar_antes_de_enviar_el_codigo_no_llama_a_la_api():
    api = ApiFalsa({})
    contexto = _contexto(api, {lavadero.CLAVE_INVITACION: True})

    estado, consulta, _ = _pulsar(lavadero.cancelar_invitacion, contexto, "inv:cancelar")

    assert estado == ConversationHandler.END
    assert api.llamadas == []
    assert consulta.editados[0][0] == textos.OPERACION_CANCELADA
    assert lavadero.CLAVE_INVITACION not in contexto.user_data


# ---------------------------------------------------------------- Enrutamiento y estilo


def _aplicacion():
    aplicacion = ApplicationBuilder().token("123:ABC").build()
    registrar_handlers(aplicacion)
    return aplicacion


@pytest.mark.parametrize(
    ("data", "esperado"),
    [
        ("op:generar_codigo", lavadero.resumen_generar_codigo),
        ("cod:si:10", lavadero.confirmar_generacion),
        ("cod:no", lavadero.cancelar_generacion),
        ("inv:cancelar", lavadero.boton_de_formulario_terminado),
    ],
)
def test_los_botones_de_hu_004_y_hu_005_llegan_a_su_handler(data, esperado):
    atendidos = [
        h.callback
        for h in _aplicacion().handlers[0]
        if isinstance(h, CallbackQueryHandler) and h.pattern is not None and h.pattern.match(data)
    ]
    assert atendidos == [esperado]


def test_ingresar_codigo_es_un_formulario_en_su_propio_grupo():
    formularios = _aplicacion().handlers[lavadero.GRUPO_INVITACION]
    assert len(formularios) == 1 and isinstance(formularios[0], ConversationHandler)
    assert formularios[0].entry_points[0].pattern.match("op:ingresar_codigo")


def test_dec_532_boton_cancelar_viejo_del_codigo_de_invitacion_avisa_que_termino():
    api = ApiFalsa({})

    _, consulta, _ = _pulsar(lavadero.boton_de_formulario_terminado, _contexto(api), "inv:cancelar")

    assert consulta.editados[0][0] == textos.FORMULARIO_TERMINADO


def test_hu_004_y_hu_005_opciones_implementadas_en_el_menu():
    assert {"generar_codigo", "ingresar_codigo"} <= teclados.OPCIONES_IMPLEMENTADAS


@pytest.mark.parametrize(
    "texto",
    [
        f"📍 Lavadero El Sol · 👤 Administrador\n{textos.resumen_generar_codigo('Lavadero El Sol')}",
        textos.codigo_generado("ABCD2345", "2026-11-21T10:00:00-05:00"),
        textos.GENERACION_CANCELADA,
        textos.PEDIR_CODIGO_INVITACION,
        textos.vinculado_como_operario("Lavadero El Sol"),
        textos.ERRORES_API["codigo_no_valido"],
        textos.ERRORES_API["ya_tiene_rol"],
    ],
)
def test_guia_de_estilo_textos_de_hu_004_y_hu_005(texto):
    """Guía: máximo 4 líneas, usted, 1 o 2 emojis en el cuerpo (DEC-518)."""
    assert len(texto.splitlines()) <= 4
    assert not _es_trato_de_tu(texto)
    assert 1 <= _emojis_del_cuerpo(texto) <= 2


# ---------------------------------------------------------------- QA: AC-013 b, c, d y estilo del resultado


@pytest.mark.parametrize(
    ("caso", "yo"),
    [
        # AC-013 b y c: queda operario de A y es su única opción (DEC-505).
        pytest.param("b-c-unica-opcion", YO_OPERARIO_SOL, id="ac-013-b-c"),
        # AC-013 d: cliente de A con el rol cliente elegido; conserva la asociación y la elección.
        pytest.param(
            "d-cliente",
            {
                **YO_OPERARIO_SOL,
                "eleccion": {**SOL, "rol": "cliente"},
                "roles": [{**SOL, "rol": "operario"}, {**SOL, "rol": "cliente"}],
                "opciones": ["asociarse_lavadero", "registrar_lavadero", "ingresar_codigo", "cambiar_contexto"],
            },
            id="ac-013-d",
        ),
        # Varias opciones y ninguna elegida: el menú pide elegir (DEC-528, sin ⚠️ extra).
        pytest.param(
            "sin-eleccion",
            {
                **YO_OPERARIO_SOL,
                "eleccion": None,
                "requiere_eleccion": True,
                "roles": [{**SOL, "rol": "operario"}, {**SOL, "rol": "cliente"}],
                "opciones": ["cambiar_contexto"],
            },
            id="sin-eleccion",
        ),
    ],
)
def test_ac_013_resultado_del_canje_cumple_la_guia_y_termina_en_el_menu(caso, yo):
    """AC-013 b, c, d (QA): el bot muestra lo que decide la API, en máximo 4 líneas, con 1 o 2
    emojis en el cuerpo (DEC-518) y con botones del menú."""
    canje = {
        "vinculacion": {"id": 3, "rol": "operario", "estado": "Activa"},
        "lavadero": {"id": 10, "nombre": "Lavadero El Sol"},
        "yo": yo,
    }
    api = ApiFalsa({("POST", "/v1/codigos/canje"): httpx.Response(201, json=canje)})

    estado, mensaje = _escribir_codigo(_contexto(api, {lavadero.CLAVE_INVITACION: True}), "abcd2345")

    assert estado == ConversationHandler.END
    texto, teclado = mensaje.enviados[0]
    assert texto.splitlines()[0] == "✅ Ahora es operario de Lavadero El Sol."
    assert len(texto.splitlines()) <= 4
    assert 1 <= _emojis_del_cuerpo(texto) <= 2
    assert not _es_trato_de_tu(texto)
    assert _callbacks(teclado)  # nunca un menú vacío (DEC-505)
    # DEC-524: la pista para cambiar solo aparece si lo elegido no es "operario en A".
    assert (textos.PISTA_CAMBIAR_CONTEXTO in texto) == (caso == "d-cliente")


def test_ac_013_el_codigo_se_envia_tal_cual_y_la_api_decide():
    """DEC-536 (QA): el bot no normaliza ni valida el código; lo envía como lo escribió la persona."""
    api = ApiFalsa(
        {("POST", "/v1/codigos/canje"): httpx.Response(409, json={"codigo": "codigo_no_valido"})}
    )

    _escribir_codigo(_contexto(api), "  abcd2345 ")

    assert api.llamadas == [("POST", "/v1/codigos/canje", {"codigo": "  abcd2345 "})]


def test_ac_012_y_ac_013_botones_de_hu_004_y_hu_005_con_maximo_24_caracteres():
    """Guía, sección 2 (QA): textos de botón verbo + objeto, máximo 24 caracteres."""
    botones = [
        b.text
        for teclado in (
            teclados.teclado_confirmar_generacion(10),
            teclados.teclado_reintentar_codigo(),
            teclados.teclado_formulario("inv", con_volver=False),
        )
        for fila in teclado.inline_keyboard
        for b in fila
    ]
    assert botones and all(len(b) <= 24 for b in botones)
    assert all(len(fila) <= 2 for fila in teclados.teclado_confirmar_generacion(10).inline_keyboard)
