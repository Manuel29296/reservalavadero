"""HU-101 (SPEC-002 v1.1) en el bot: puestos y capacidad.

AC verificados del lado del bot: AC-118 (el bot muestra la capacidad que calcula la API y reactiva
sin confirmación), BR-111 (desactivar pide confirmación; cancelar no cambia nada), BR-108 (nombre
rechazado se vuelve a pedir) y AC-109 en el bot (rechazo por capacidad con cantidad y lista).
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


def config_con_puestos(puestos, capacidad):
    return {
        "rol": "administrador",
        "lavadero": {"id": 10, "nombre": "Lavadero El Sol", "estado": "En configuración"},
        "horario": horario_api({}),
        "puestos": puestos,
        "capacidad": capacidad,
    }


TRES_PUESTOS = [
    {"id": 1, "nombre": "Puesto 1", "estado": "Activo"},
    {"id": 2, "nombre": "Puesto 2", "estado": "Activo"},
    {"id": 3, "nombre": "Puesto 3", "estado": "Inactivo"},
]
CONFIG = config_con_puestos(TRES_PUESTOS, 2)
CONFIG_REACTIVADO = config_con_puestos([{**p, "estado": "Activo"} for p in TRES_PUESTOS], 3)
RUTA_CONFIG = ("GET", "/v1/lavaderos/10/configuracion")


def _escribir(contexto, texto):
    mensaje = MensajeFalso()
    mensaje.text = texto
    update = SimpleNamespace(effective_user=_usuario(), effective_message=mensaje, callback_query=None)
    estado = asyncio.run(configuracion.recibir_texto(update, contexto))
    return estado, mensaje


def test_ac_118_el_bot_muestra_los_puestos_y_la_capacidad_de_la_api():
    api = ApiFalsa({("GET", "/v1/yo"): httpx.Response(200, json=YO_ADMIN), RUTA_CONFIG: httpx.Response(200, json=CONFIG)})

    consulta, _ = pulsar(configuracion.abrir_puestos, contexto_de(api), "op:puestos")

    texto, teclado = consulta.editados[-1]
    assert texto.splitlines() == [
        "📍 Puestos (capacidad: 2):",
        "Puesto 1: activo",
        "Puesto 2: activo",
        "Puesto 3: inactivo",
    ]
    assert _callbacks(teclado) == ["pue:des:10:1", "pue:des:10:2", "pue:rea:10:3", "cfg:t:puesto:10", "menu"]


def test_ac_118_reactivar_no_pide_confirmacion_y_la_capacidad_sube_a_3():
    api = ApiFalsa(
        {
            ("POST", "/v1/lavaderos/10/puestos/3/reactivacion"): httpx.Response(
                200, json={"id": 3, "nombre": "Puesto 3", "estado": "Activo", "capacidad": 3}
            ),
            RUTA_CONFIG: httpx.Response(200, json=CONFIG_REACTIVADO),
        }
    )

    consulta, _ = pulsar(configuracion.reactivar_puesto, contexto_de(api), "pue:rea:10:3")

    assert api.rutas()[0] == ("POST", "/v1/lavaderos/10/puestos/3/reactivacion")
    texto, _ = consulta.editados[-1]
    assert texto.splitlines()[:2] == ["✅ Puesto «Puesto 3» reactivado.", "📍 Puestos (capacidad: 3):"]


def test_br_111_desactivar_pide_confirmacion_con_el_resumen_y_no_llama_antes():
    api = ApiFalsa({RUTA_CONFIG: httpx.Response(200, json=CONFIG)})

    consulta, _ = pulsar(configuracion.resumen_desactivar_puesto, contexto_de(api), "pue:des:10:1")

    texto, teclado = consulta.editados[-1]
    assert texto == "⚠️ Confirme que quiere desactivar el puesto «Puesto 1».\nLa capacidad baja de 2 a 1."
    assert _callbacks(teclado) == ["pue:si:10:1", "pue:no"]
    assert api.rutas() == [RUTA_CONFIG]


def test_ac_118_al_confirmar_desactiva_quita_botones_y_muestra_la_capacidad_nueva():
    despues = config_con_puestos([{**TRES_PUESTOS[0], "estado": "Inactivo"}, *TRES_PUESTOS[1:]], 1)
    api = ApiFalsa(
        {
            ("POST", "/v1/lavaderos/10/puestos/1/desactivacion"): httpx.Response(
                200, json={"id": 1, "nombre": "Puesto 1", "estado": "Inactivo", "capacidad": 1}
            ),
            RUTA_CONFIG: httpx.Response(200, json=despues),
        }
    )

    consulta, mensaje = pulsar(configuracion.confirmar_desactivar_puesto, contexto_de(api), "pue:si:10:1")

    assert consulta.botones_quitados
    texto, _ = mensaje.enviados[0]
    assert texto.splitlines()[:2] == ["✅ Puesto «Puesto 1» desactivado.", "📍 Puestos (capacidad: 1):"]


def test_ac_109_en_el_bot_rechazo_por_capacidad_con_cantidad_y_lista():
    datos = {
        "motivo": "capacidad",
        "cantidad": 1,
        "reservas": [{"inicio": "2026-12-07T09:00:00-05:00"}, {"inicio": "2026-12-07T09:30:00-05:00"}],
    }
    api = ApiFalsa(
        {
            ("POST", "/v1/lavaderos/10/puestos/1/desactivacion"): httpx.Response(
                409, json={"codigo": "cambio_rechazado", "mensaje": "", "datos": datos}
            )
        }
    )

    _, mensaje = pulsar(configuracion.confirmar_desactivar_puesto, contexto_de(api), "pue:si:10:1")

    assert mensaje.enviados[0][0].splitlines() == [
        "❌ No se puede: quedarían más reservas que puestos activos.",
        "Habría que cancelar o mover 1 reserva de estas:",
        "• lun 7 dic 2026, 9:00 a. m.",
        "• lun 7 dic 2026, 9:30 a. m.",
        "👉 Cancele o mueva 1 reserva y vuelva a intentarlo.",
    ]


def test_br_111_no_confirmar_no_llama_a_la_api():
    api = ApiFalsa({})
    consulta, _ = pulsar(configuracion.cancelar_desactivacion, contexto_de(api), "pue:no")
    assert consulta.editados[-1][0] == textos.DESACTIVACION_CANCELADA
    assert api.rutas() == []


def test_rf_102_agregar_puesto_pide_el_nombre_y_lo_crea():
    api = ApiFalsa(
        {
            ("POST", "/v1/lavaderos/10/puestos"): httpx.Response(
                201, json={"id": 4, "nombre": "Puesto 4", "estado": "Activo", "capacidad": 3}
            ),
            RUTA_CONFIG: httpx.Response(200, json=CONFIG),
        }
    )
    contexto = contexto_de(api)
    consulta, _ = pulsar(configuracion.pedir_texto, contexto, "cfg:t:puesto:10")
    assert consulta.editados[-1][0] == textos.PEDIR_NOMBRE_PUESTO

    estado, mensaje = _escribir(contexto, "Puesto 4")

    assert estado == ConversationHandler.END
    assert api.llamadas[0] == ("POST", "/v1/lavaderos/10/puestos", {"nombre": "Puesto 4"})
    assert mensaje.enviados[0][0].startswith("✅ Puesto «Puesto 4» agregado.")
    assert configuracion.CLAVE_TEXTO not in contexto.user_data


@pytest.mark.parametrize(
    ("respuesta", "primera_linea"),
    [
        (
            httpx.Response(409, json={"codigo": "nombre_duplicado", "mensaje": "", "datos": {}}),
            "❌ Ya existe uno con ese nombre en su lavadero.",
        ),
        (
            httpx.Response(422, json={"codigo": "dato_invalido", "mensaje": "", "datos": {"campo": "nombre", "regla": "maximo_100"}}),
            "❌ El nombre debe tener máximo 100 caracteres.",
        ),
    ],
)
def test_br_108_nombre_rechazado_se_vuelve_a_pedir(respuesta, primera_linea):
    api = ApiFalsa({("POST", "/v1/lavaderos/10/puestos"): respuesta})
    contexto = contexto_de(api)
    pulsar(configuracion.pedir_texto, contexto, "cfg:t:puesto:10")

    estado, mensaje = _escribir(contexto, "Puesto 1")

    assert estado == configuracion.ESPERAR_TEXTO
    texto, teclado = mensaje.enviados[0]
    assert texto.splitlines()[0] == primera_linea
    assert texto.splitlines()[-1] == textos.PEDIR_NOMBRE_PUESTO
    assert _callbacks(teclado) == ["cfg:cancelar"]


def test_guia_de_estilo_textos_de_puestos():
    assert len(textos.BOTONES_OPCION["puestos"]) <= 24 and len(textos.BOTON_AGREGAR_PUESTO) <= 24
    assert len(textos.boton_elemento("Desactivar", "Puesto con un nombre muy largo")) <= 24
    for texto in (textos.resumen_desactivar_puesto("Puesto 1", 2), textos.PEDIR_NOMBRE_PUESTO, textos.DESACTIVACION_CANCELADA):
        assert not _es_trato_de_tu(texto)
        assert 1 <= _emojis_del_cuerpo(texto) <= 2


def _aplicacion():
    aplicacion = ApplicationBuilder().token("123:ABC").build()
    registrar_handlers(aplicacion)
    return aplicacion


@pytest.mark.parametrize(
    ("data", "esperado"),
    [
        ("op:puestos", configuracion.abrir_puestos),
        ("pue:des:10:1", configuracion.resumen_desactivar_puesto),
        ("pue:si:10:1", configuracion.confirmar_desactivar_puesto),
        ("pue:no", configuracion.cancelar_desactivacion),
        ("pue:rea:10:3", configuracion.reactivar_puesto),
        ("cfg:cancelar", configuracion.cancelar_texto_terminado),
    ],
)
def test_hu_101_los_botones_llegan_a_su_handler(data, esperado):
    atendidos = [
        h.callback
        for h in _aplicacion().handlers[0]
        if isinstance(h, CallbackQueryHandler) and h.pattern is not None and h.pattern.match(data)
    ]
    assert atendidos == [esperado]
    assert "puestos" in teclados.OPCIONES_IMPLEMENTADAS


def test_agregar_puesto_es_un_formulario_en_su_propio_grupo():
    formularios = _aplicacion().handlers[configuracion.GRUPO_CONFIGURACION]
    assert any(
        isinstance(f, ConversationHandler) and any(e.pattern.match("cfg:t:puesto:10") for e in f.entry_points)
        for f in formularios
    )
