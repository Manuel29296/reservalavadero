"""DEC-582 y DEC-583: desactivar y reactivar tipos y servicios, y editar los datos del lavadero.
Solo usan endpoints que ya existen (RF-100, RF-103, RF-104, BR-109, BR-111, BR-113). API falsa; datos ficticios."""

import asyncio
from types import SimpleNamespace

import httpx
import pytest

from bot import teclados, textos
from bot.handlers import configuracion
from test_codigos import _callbacks
from test_hu100_horario import YO_ADMIN, contexto_de, horario_api, pulsar
from test_inicio import ApiFalsa, MensajeFalso, _usuario

TIPOS = [
    {"id": 1, "nombre": "Carro", "estado": "Activo"},
    {"id": 2, "nombre": "Moto", "estado": "Inactivo"},
]
SERVICIOS = [
    {"id": 5, "nombre": "Lavado simple", "estado": "Activo"},
    {"id": 6, "nombre": "Polichado", "estado": "Inactivo"},
]
LAVADERO = {
    "id": 10, "nombre": "Lavadero El Sol", "direccion": "Calle 10 # 5-20", "ciudad": "Manizales",
    "telefono": "3001234567", "estado": "En configuración",
}


def _config(tipos=TIPOS, servicios=SERVICIOS, lavadero=LAVADERO):
    return {
        "rol": "administrador", "lavadero": lavadero, "horario": horario_api({}), "puestos": [], "capacidad": 0,
        "tipos_vehiculo": tipos, "servicios": servicios, "tarifas": [], "ofertas": [],
    }


def _api(extra=None, config=None):
    return ApiFalsa(
        {
            ("GET", "/v1/yo"): httpx.Response(200, json=YO_ADMIN),
            ("GET", "/v1/lavaderos/10/configuracion"): httpx.Response(200, json=config or _config()),
            **(extra or {}),
        }
    )


def _botones(teclado):
    return [b.text for fila in teclado.inline_keyboard for b in fila]


# ---------------------------------------------------------------- DEC-582


def test_dec_582_tipos_y_servicios_ofrecen_desactivar_o_reactivar_cada_uno():
    consulta, _ = pulsar(configuracion.abrir_tipos, contexto_de(_api()), "op:tipos_vehiculo")
    _, teclado = consulta.editados[-1]
    assert {"tip:des:10:1", "tip:rea:10:2"} <= set(_callbacks(teclado))
    assert "Desactivar Carro" in _botones(teclado) and "Reactivar Moto" in _botones(teclado)
    consulta, _ = pulsar(configuracion.abrir_servicios, contexto_de(_api()), "op:servicios_tarifas")
    _, teclado = consulta.editados[-1]
    assert {"ser:des:10:5", "ser:rea:10:6"} <= set(_callbacks(teclado))
    assert all(len(t) <= 24 for t in _botones(teclado))
    assert teclado.inline_keyboard[-1][-1].callback_data == "menu"


@pytest.mark.parametrize(
    "prefijo,elemento,palabra", [("tip", 1, "tipo de vehículo «Carro»"), ("ser", 5, "servicio «Lavado simple»")]
)
def test_dec_582_desactivar_pide_confirmacion_y_cancelar_no_cambia_nada(prefijo, elemento, palabra):
    api = _api()
    consulta, _ = pulsar(configuracion.resumen_desactivar_catalogo, contexto_de(api), f"{prefijo}:des:10:{elemento}")
    texto, teclado = consulta.editados[-1]
    assert palabra in texto and "reservas que ya existen se mantienen" in texto
    assert _callbacks(teclado) == [f"{prefijo}:si:10:{elemento}", f"{prefijo}:no"]
    assert all(m != "POST" for m, _, _ in api.llamadas)
    consulta, _ = pulsar(configuracion.cancelar_desactivacion, contexto_de(api), f"{prefijo}:no")
    assert consulta.editados[-1][0] == textos.DESACTIVACION_CANCELADA
    assert all(m != "POST" for m, _, _ in api.llamadas)


@pytest.mark.parametrize(
    "prefijo,ruta,elemento,lista",
    [("tip", "tipos-vehiculo", 1, "Carro: inactivo"), ("ser", "servicios", 5, "Lavado simple (inactivo)")],
)
def test_dec_582_al_confirmar_se_desactiva_y_se_muestra_la_lista_nueva(prefijo, ruta, elemento, lista):
    nuevos_tipos = [{**TIPOS[0], "estado": "Inactivo"}, TIPOS[1]]
    nuevos_servicios = [{**SERVICIOS[0], "estado": "Inactivo"}, SERVICIOS[1]]
    api = _api(
        {
            ("POST", f"/v1/lavaderos/10/{ruta}/{elemento}/desactivacion"): httpx.Response(
                200, json={"id": elemento, "nombre": "Carro" if prefijo == "tip" else "Lavado simple", "estado": "Inactivo"}
            )
        },
        config=_config(nuevos_tipos, nuevos_servicios),
    )
    consulta, mensaje = pulsar(configuracion.confirmar_desactivar_catalogo, contexto_de(api), f"{prefijo}:si:10:{elemento}")
    assert consulta.botones_quitados
    texto, teclado = mensaje.enviados[-1]
    assert texto.splitlines()[0].startswith("✅") and "desactivado" in texto.splitlines()[0]
    assert lista in texto
    assert ("POST", f"/v1/lavaderos/10/{ruta}/{elemento}/desactivacion") in api.rutas()


@pytest.mark.parametrize("prefijo,ruta,codigo", [("tip", "tipos-vehiculo", "ultimo_tipo"), ("ser", "servicios", "ultimo_servicio")])
def test_dec_582_si_la_api_rechaza_se_muestra_el_motivo(prefijo, ruta, codigo):
    api = _api({
        ("POST", f"/v1/lavaderos/10/{ruta}/1/desactivacion"): httpx.Response(
            409, json={"codigo": codigo, "mensaje": "Un lavadero Activo necesita al menos uno.", "datos": {}}
        )
    })
    _, mensaje = pulsar(configuracion.confirmar_desactivar_catalogo, contexto_de(api), f"{prefijo}:si:10:1")
    texto, _ = mensaje.enviados[-1]
    assert texto == textos.error_api(codigo) and "al menos" in texto


def test_dec_582_un_rechazo_sin_texto_propio_muestra_el_mensaje_de_la_api():
    api = _api({
        ("POST", "/v1/lavaderos/10/servicios/5/desactivacion"): httpx.Response(
            409, json={"codigo": "otro_motivo", "mensaje": "Hay una reserva futura que lo usa.", "datos": {}}
        )
    })
    _, mensaje = pulsar(configuracion.confirmar_desactivar_catalogo, contexto_de(api), "ser:si:10:5")
    assert "Hay una reserva futura que lo usa." in mensaje.enviados[-1][0]


def test_dec_582_reactivar_no_pide_confirmacion_y_edita_el_mismo_mensaje():
    activos = [{**TIPOS[0]}, {**TIPOS[1], "estado": "Activo"}]
    api = _api(
        {("POST", "/v1/lavaderos/10/tipos-vehiculo/2/reactivacion"): httpx.Response(
            200, json={"id": 2, "nombre": "Moto", "estado": "Activo"})},
        config=_config(activos),
    )
    consulta, _ = pulsar(configuracion.reactivar_catalogo, contexto_de(api), "tip:rea:10:2")
    texto, _ = consulta.editados[-1]
    assert "reactivado" in texto and "Moto: activo" in texto


def test_dec_582_los_handlers_estan_registrados():
    from telegram.ext import ApplicationBuilder, CallbackQueryHandler
    from bot.main import registrar_handlers

    app = ApplicationBuilder().token("123456:token-de-prueba").build()
    registrar_handlers(app)
    patrones = [h.pattern.pattern for h in app.handlers[0] if isinstance(h, CallbackQueryHandler)]
    for dato in ("tip:des:10:1", "tip:si:10:1", "tip:no", "tip:rea:10:2", "ser:des:10:5", "ser:si:10:5", "ser:no",
                 "ser:rea:10:6", "op:editar_datos_lavadero", "dat:si", "dat:no"):
        assert any(__import__("re").match(p, dato) for p in patrones), dato


# ---------------------------------------------------------------- DEC-583


def _escribir(contexto, texto):
    mensaje = MensajeFalso()
    mensaje.text = texto
    update = SimpleNamespace(effective_user=_usuario(), effective_message=mensaje, callback_query=None)
    asyncio.run(configuracion.recibir_texto(update, contexto))
    return mensaje


def test_dec_583_el_menu_del_administrador_ofrece_datos_del_lavadero():
    teclado = teclados.teclado_menu(YO_ADMIN["opciones"])
    assert "✏️ Datos del lavadero" in _botones(teclado)
    assert "op:editar_datos_lavadero" in _callbacks(teclado)


def test_dec_583_se_ven_los_cuatro_datos_con_un_boton_para_cada_uno():
    consulta, _ = pulsar(configuracion.abrir_datos_lavadero, contexto_de(_api()), "op:editar_datos_lavadero")
    texto, teclado = consulta.editados[-1]
    assert texto.splitlines()[1:] == [
        "Nombre: Lavadero El Sol", "Dirección: Calle 10 # 5-20", "Ciudad: Manizales", "Teléfono: 3001234567"
    ]
    assert {f"cfg:t:dato:10:{c}" for c in ("nombre", "direccion", "ciudad", "telefono")} <= set(_callbacks(teclado))


def test_dec_583_cambiar_un_dato_muestra_resumen_y_solo_guarda_al_confirmar():
    api = _api({
        ("PATCH", "/v1/lavaderos/10"): httpx.Response(200, json={**LAVADERO, "telefono": "3109876543"})
    })
    contexto = contexto_de(api)
    consulta, _ = pulsar(configuracion.pedir_texto, contexto, "cfg:t:dato:10:telefono")
    assert "hoy: 3001234567" in consulta.editados[-1][0]
    mensaje = _escribir(contexto, "3109876543")
    texto, teclado = mensaje.enviados[-1]
    assert "Teléfono: 3001234567 → 3109876543" in texto
    assert _callbacks(teclado) == ["dat:si", "cfg:t:dato:10:telefono", "dat:no"]
    assert ("PATCH", "/v1/lavaderos/10") not in api.rutas()  # nada se guarda sin confirmar

    consulta, mensaje = pulsar(configuracion.confirmar_dato_lavadero, contexto, "dat:si")
    assert consulta.botones_quitados
    assert api.llamadas[-1] == ("PATCH", "/v1/lavaderos/10", {"telefono": "3109876543"})
    texto, _ = mensaje.enviados[-1]
    assert texto.splitlines()[0] == "✅ Teléfono guardado." and "Teléfono: 3109876543" in texto


def test_dec_583_cancelar_no_cambia_nada():
    api = _api()
    contexto = contexto_de(api)
    pulsar(configuracion.pedir_texto, contexto, "cfg:t:dato:10:nombre")
    _escribir(contexto, "Otro nombre")
    consulta, _ = pulsar(configuracion.cancelar_dato_lavadero, contexto, "dat:no")
    assert consulta.editados[-1][0] == textos.DATO_CANCELADO
    assert all(m != "PATCH" for m, _, _ in api.llamadas)


@pytest.mark.parametrize(
    "respuesta,esperado",
    [
        (httpx.Response(422, json={"codigo": "dato_invalido", "mensaje": "", "datos": {"campo": "telefono", "regla": "telefono_10_digitos"}}),
         "exactamente 10"),
        (httpx.Response(409, json={"codigo": "lavadero_duplicado", "mensaje": "", "datos": {}}), "Ya existe un lavadero"),
    ],
)
def test_dec_583_si_la_api_rechaza_se_muestra_el_motivo_y_se_ofrece_corregir(respuesta, esperado):
    api = _api({("PATCH", "/v1/lavaderos/10"): respuesta})
    contexto = contexto_de(api)
    pulsar(configuracion.pedir_texto, contexto, "cfg:t:dato:10:telefono")
    _escribir(contexto, "123")
    _, mensaje = pulsar(configuracion.confirmar_dato_lavadero, contexto, "dat:si")
    texto, teclado = mensaje.enviados[-1]
    assert esperado in texto
    assert _callbacks(teclado) == ["cfg:t:dato:10:telefono", "dat:no"]
