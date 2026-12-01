"""HU-100 (SPEC-002 v1.1) en el bot: horario de atención.

AC verificados del lado del bot: AC-116 a (define lunes de 8:00 a 17:00 y deja el domingo cerrado),
AC-116 b (rechazo de la API con el día y la regla), AC-117 a (confirmar guarda), AC-117 b y c y
AC-128 a (rechazo con la cantidad y la lista de reservas), BR-111 (confirmación y cancelar sin
cambios). Se usa una API falsa: el bot solo pinta lo que la API decide (contexto 3.2). Datos ficticios.
"""

import asyncio
from types import SimpleNamespace

import httpx
import pytest
from telegram.ext import ApplicationBuilder, CallbackQueryHandler

from bot import teclados, textos
from bot.api_cliente import ApiNoDisponible
from bot.handlers import configuracion
from bot.main import registrar_handlers
from test_codigos import SOL, _callbacks, _emojis_del_cuerpo
from test_inicio import ApiFalsa, ConsultaFalsa, MensajeFalso, _es_trato_de_tu, _usuario

OPCIONES_ADMIN_INC2 = [
    "generar_codigo",
    "ver_enlace",
    "editar_datos_lavadero",
    "horario_atencion",
    "puestos",
    "tipos_vehiculo",
    "servicios_tarifas",
    "parametros_reserva",
    "activar_lavadero",
    "asociarse_lavadero",
    "registrar_lavadero",
    "ingresar_codigo",
]
YO_ADMIN = {
    "id": 1,
    "nombre": "Ana Ríos",
    "alias": "ana",
    "eleccion": {**SOL, "rol": "administrador"},
    "requiere_eleccion": False,
    "roles": [{**SOL, "rol": "administrador"}],
    "opciones": OPCIONES_ADMIN_INC2,
}


def horario_api(dias: dict[int, tuple[str, str]]) -> list[dict]:
    return [
        {
            "dia_semana": d,
            "atiende": d in dias,
            "apertura": dias[d][0] if d in dias else None,
            "cierre": dias[d][1] if d in dias else None,
        }
        for d in range(7)
    ]


CONFIG_ADMIN = {
    "rol": "administrador",
    "lavadero": {"id": 10, "nombre": "Lavadero El Sol", "estado": "En configuración"},
    "horario": horario_api({4: ("08:00", "17:00")}),
}


def contexto_de(api, user_data=None):
    return SimpleNamespace(bot_data={"api": api}, user_data={} if user_data is None else user_data, args=[])


def pulsar(funcion, contexto, data):
    mensaje = MensajeFalso()
    consulta = ConsultaFalsa(data, mensaje)
    update = SimpleNamespace(effective_user=_usuario(), effective_message=mensaje, callback_query=consulta)
    asyncio.run(funcion(update, contexto))
    return consulta, mensaje


def _abrir(api):
    contexto = contexto_de(api)
    consulta, _ = pulsar(configuracion.abrir_horario, contexto, "op:horario_atencion")
    return contexto, consulta


def _api_abierta(extra=None):
    return ApiFalsa(
        {
            ("GET", "/v1/yo"): httpx.Response(200, json=YO_ADMIN),
            ("GET", "/v1/lavaderos/10/configuracion"): httpx.Response(200, json=CONFIG_ADMIN),
            **(extra or {}),
        }
    )


def _secuencia(contexto, *datos):
    ultima = None
    for data in datos:
        ultima, _ = pulsar(configuracion.boton_horario, contexto, data)
    return ultima


def test_ac_116_a_define_lunes_de_8_a_17_y_el_domingo_queda_cerrado():
    api = _api_abierta(
        {
            ("PUT", "/v1/lavaderos/10/horario"): httpx.Response(
                200, json={"horario": horario_api({0: ("08:00", "17:00"), 4: ("08:00", "17:00")})}
            )
        }
    )
    contexto, consulta = _abrir(api)
    texto, teclado = consulta.editados[-1]
    assert "vie: 8:00 a. m. a 5:00 p. m." in texto and "lun: cerrado" in texto
    assert "hor:d:0" in _callbacks(teclado) and "hor:guardar" in _callbacks(teclado)

    consulta = _secuencia(contexto, "hor:d:0", "hor:a:0", "hor:ah:0:8", "hor:am:0:8:0", "hor:ch:0:17", "hor:cm:0:17:0")
    texto, _ = consulta.editados[-1]
    assert "lun: 8:00 a. m. a 5:00 p. m." in texto
    assert "dom: cerrado" in texto
    assert ("PUT", "/v1/lavaderos/10/horario") not in api.rutas()  # nada se guarda sin confirmar

    consulta, _ = pulsar(configuracion.resumen_horario, contexto, "hor:guardar")
    texto, teclado = consulta.editados[-1]
    assert texto.startswith("🕒 Confirme el nuevo horario:")
    assert _callbacks(teclado) == ["hor:si", "hor:corregir", "hor:cancelar"]

    consulta, mensaje = pulsar(configuracion.confirmar_horario, contexto, "hor:si")
    assert consulta.botones_quitados
    assert api.llamadas[-2][2] == [
        {"dia_semana": 0, "apertura": "08:00", "cierre": "17:00"},
        {"dia_semana": 4, "apertura": "08:00", "cierre": "17:00"},
    ]
    assert mensaje.enviados[0][0].startswith(textos.HORARIO_GUARDADO)
    assert configuracion.CLAVE_HORARIO not in contexto.user_data


def test_ac_116_a_marcar_cerrado_quita_el_dia_del_borrador():
    contexto, _ = _abrir(_api_abierta())
    consulta = _secuencia(contexto, "hor:d:4", "hor:c:4")
    assert "vie: cerrado" in consulta.editados[-1][0]
    assert contexto.user_data[configuracion.CLAVE_HORARIO]["dias"] == {}


def test_ac_116_b_rechazo_de_la_api_indica_el_dia_y_permite_corregir():
    api = _api_abierta(
        {
            ("PUT", "/v1/lavaderos/10/horario"): httpx.Response(
                422,
                json={
                    "codigo": "dato_invalido",
                    "mensaje": "",
                    "datos": {"campo": "cierre", "regla": "apertura_antes_de_cierre", "dia_semana": 0},
                },
            )
        }
    )
    contexto, _ = _abrir(api)
    _secuencia(contexto, "hor:a:0", "hor:ah:0:17", "hor:am:0:17:0", "hor:ch:0:8", "hor:cm:0:8:0")

    _, mensaje = pulsar(configuracion.confirmar_horario, contexto, "hor:si")

    texto, teclado = mensaje.enviados[0]
    assert texto.startswith("❌ Lunes: la hora de cierre debe ser posterior a la de apertura.")
    assert _callbacks(teclado) == ["hor:corregir", "hor:cancelar"]
    assert configuracion.CLAVE_HORARIO in contexto.user_data  # el borrador sigue para corregirlo


@pytest.mark.parametrize(
    ("datos", "lineas"),
    [
        pytest.param(
            {"motivo": "horario", "cantidad": 1, "reservas": [{"inicio": "2026-12-04T16:00:00-05:00"}]},
            [
                "❌ No se puede: 1 reserva quedaría fuera del horario:",
                "• vie 4 dic 2026, 4:00 p. m.",
                "👉 Cancele o mueva esa reserva y vuelva a intentarlo.",
            ],
            id="ac-117-b-y-ac-128-a",
        ),
        pytest.param(
            {
                "motivo": "horario",
                "cantidad": 2,
                "reservas": [{"inicio": "2026-12-04T09:00:00-05:00"}, {"inicio": "2026-12-04T16:00:00-05:00"}],
            },
            [
                "❌ No se puede: 2 reservas quedarían fuera del horario:",
                "• vie 4 dic 2026, 9:00 a. m.",
                "• vie 4 dic 2026, 4:00 p. m.",
                "👉 Cancele o mueva esas reservas y vuelva a intentarlo.",
            ],
            id="ac-117-c",
        ),
    ],
)
def test_ac_117_b_c_y_ac_128_a_rechazo_con_cantidad_y_lista_de_reservas(datos, lineas):
    api = _api_abierta(
        {
            ("PUT", "/v1/lavaderos/10/horario"): httpx.Response(
                409, json={"codigo": "cambio_rechazado", "mensaje": "", "datos": datos}
            )
        }
    )
    contexto, _ = _abrir(api)
    _secuencia(contexto, "hor:d:4", "hor:c:4")

    _, mensaje = pulsar(configuracion.confirmar_horario, contexto, "hor:si")

    texto, teclado = mensaje.enviados[0]
    assert texto.splitlines() == lineas
    assert _callbacks(teclado) == ["hor:corregir", "hor:cancelar"]


def test_br_111_cancelar_no_llama_a_la_api_y_el_horario_no_cambia():
    api = _api_abierta()
    contexto, _ = _abrir(api)
    _secuencia(contexto, "hor:d:4", "hor:c:4")

    consulta, _ = pulsar(configuracion.cancelar_horario, contexto, "hor:cancelar")

    assert consulta.editados[-1][0] == textos.HORARIO_CANCELADO
    assert ("PUT", "/v1/lavaderos/10/horario") not in api.rutas()
    assert configuracion.CLAVE_HORARIO not in contexto.user_data


def test_dec_532_boton_viejo_sin_borrador_indica_que_el_formulario_termino():
    consulta, _ = pulsar(configuracion.boton_horario, contexto_de(_api_abierta()), "hor:d:0")
    assert consulta.editados[-1][0] == textos.FORMULARIO_TERMINADO


def test_dec_538_sin_la_opcion_en_el_menu_muestra_el_menu_vigente():
    yo = {**YO_ADMIN, "opciones": ["asociarse_lavadero"]}
    api = ApiFalsa({("GET", "/v1/yo"): httpx.Response(200, json=yo)})
    consulta, _ = pulsar(configuracion.abrir_horario, contexto_de(api), "op:horario_atencion")
    assert api.rutas() == [("GET", "/v1/yo")]
    assert "op:asociarse_lavadero" in _callbacks(consulta.editados[-1][1])


def test_api_no_disponible_al_confirmar_ofrece_reintentar():
    api = _api_abierta({("PUT", "/v1/lavaderos/10/horario"): ApiNoDisponible("ReadTimeout")})
    contexto, _ = _abrir(api)
    _, mensaje = pulsar(configuracion.confirmar_horario, contexto, "hor:si")
    assert mensaje.enviados[0][0] == textos.SERVICIO_NO_DISPONIBLE
    assert "hor:si" in _callbacks(mensaje.enviados[0][1])


def test_guia_de_estilo_textos_y_botones_del_horario():
    assert all(len(t) <= 24 for t in (textos.BOTON_GUARDAR_HORARIO, textos.BOTONES_OPCION["horario_atencion"]))
    for texto in (
        textos.pregunta_dia(0),
        textos.pregunta_hora(0),
        textos.pregunta_hora(0, "08:00"),
        textos.HORARIO_CANCELADO,
        textos.error_horario("apertura_antes_de_cierre", 0),
    ):
        assert not _es_trato_de_tu(texto)
        assert 1 <= _emojis_del_cuerpo(texto) <= 2
    # Horas: tres por fila (guía, sección 2).
    assert all(len(fila) <= 3 for fila in teclados.teclado_horas(0, "ah").inline_keyboard)


def _aplicacion():
    aplicacion = ApplicationBuilder().token("123:ABC").build()
    registrar_handlers(aplicacion)
    return aplicacion


@pytest.mark.parametrize(
    ("data", "esperado"),
    [
        ("op:horario_atencion", configuracion.abrir_horario),
        ("hor:d:6", configuracion.boton_horario),
        ("hor:ah:0:17", configuracion.boton_horario),
        ("hor:cm:0:17:30", configuracion.boton_horario),
        ("hor:guardar", configuracion.resumen_horario),
        ("hor:si", configuracion.confirmar_horario),
        ("hor:corregir", configuracion.resumen_horario_corregir),
        ("hor:cancelar", configuracion.cancelar_horario),
    ],
)
def test_hu_100_los_botones_llegan_a_su_handler(data, esperado):
    atendidos = [
        h.callback
        for h in _aplicacion().handlers[0]
        if isinstance(h, CallbackQueryHandler) and h.pattern is not None and h.pattern.match(data)
    ]
    assert atendidos == [esperado]
    assert "horario_atencion" in teclados.OPCIONES_IMPLEMENTADAS
