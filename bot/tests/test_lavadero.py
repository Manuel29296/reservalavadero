"""HU-003 y HU-002 (SPEC-001 v1.4) en el bot: registrar lavadero y asociarse como cliente.

Se usa una API falsa: el bot solo pinta lo que la API decide (contexto 3.2).
AC verificados del lado del bot: AC-007 a, b y c (resumen y confirmación, BR-005),
AC-006 a, b y c y AC-026 a, b y c (mensajes y botones).
Datos ficticios.
"""

import asyncio
from types import SimpleNamespace

import httpx
import pytest
from telegram.ext import ApplicationBuilder, ConversationHandler

from bot import textos
from bot.api_cliente import ApiNoDisponible
from bot.handlers import inicio, lavadero
from bot.main import registrar_handlers
from test_inicio import (
    AVISO,
    AVISO_REQUERIDO,
    TEXTO_DEC_020,
    YO_SIN_ROL,
    ApiFalsa,
    ConsultaFalsa,
    MensajeFalso,
    _botones,
    _es_trato_de_tu,
    _usuario,
)

COMUNES = ["asociarse_lavadero", "registrar_lavadero", "ingresar_codigo"]
SOL = {"lavadero_id": 10, "lavadero_nombre": "Lavadero El Sol"}
DATOS_EL_SOL = {
    "nombre": "Lavadero El Sol",
    "direccion": "Calle 10 # 5-20",
    "ciudad": "Manizales",
    "telefono": "3001234567",
}
SIN_ERRORES = httpx.Response(200, json={"errores": []})


def _yo(roles: list[dict], eleccion: dict | None) -> dict:
    return {
        "id": 1,
        "nombre": "Laura Gómez",
        "alias": "laura_g",
        "eleccion": eleccion,
        "requiere_eleccion": False,
        "roles": roles,
        "opciones": COMUNES if eleccion is None or eleccion["rol"] != "administrador" else [],
    }


def _contexto(api, user_data=None, args=None):
    return SimpleNamespace(bot_data={"api": api}, user_data={} if user_data is None else user_data, args=args or [])


def _escribir(api, contexto, texto, usuario=None) -> tuple[int, MensajeFalso]:
    mensaje = MensajeFalso()
    mensaje.text = texto
    update = SimpleNamespace(
        effective_user=usuario or _usuario(), effective_message=mensaje, callback_query=None
    )
    estado = asyncio.run(lavadero.recibir_dato(update, contexto))
    return estado, mensaje


def _pulsar(funcion, contexto, data, usuario=None):
    mensaje = MensajeFalso()
    consulta = ConsultaFalsa(data, mensaje)
    update = SimpleNamespace(
        effective_user=usuario or _usuario(), effective_message=mensaje, callback_query=consulta
    )
    estado = asyncio.run(funcion(update, contexto))
    return estado, consulta, mensaje


def _callbacks(teclado) -> list[str]:
    return [b.callback_data for fila in teclado.inline_keyboard for b in fila] if teclado else []


def _formulario_completo(api) -> SimpleNamespace:
    contexto = _contexto(api)
    contexto.user_data[lavadero.CLAVE_FORMULARIO] = {
        "datos": dict(DATOS_EL_SOL),
        "paso": 3,
        "corrigiendo": False,
    }
    return contexto


# ---------------------------------------------------------------- AC-007 (HU-003)


def test_ac_007_b_el_resumen_muestra_los_cuatro_datos_y_todavia_no_registra():
    api = ApiFalsa({("POST", "/v1/lavaderos/validacion"): SIN_ERRORES})
    contexto = _contexto(api)

    estado, consulta, _ = _pulsar(lavadero.iniciar_registro, contexto, "op:registrar_lavadero")
    assert estado == lavadero.PEDIR_DATO
    assert consulta.editados[0][0] == textos.pregunta_lavadero("nombre", 1, 4)
    for valor in DATOS_EL_SOL.values():
        estado, mensaje = _escribir(api, contexto, valor)

    assert estado == lavadero.CONFIRMAR
    texto, teclado = mensaje.enviados[-1]
    assert texto.splitlines() == [
        "📍 Confirme el registro del lavadero:",
        "Nombre: Lavadero El Sol",
        "Dirección: Calle 10 # 5-20",
        "Ciudad: Manizales",
        "Teléfono: 3001234567",
    ]
    assert _callbacks(teclado) == ["lav:si", "lav:corregir", "lav:cancelar"]
    # Solo se validó cada dato; el lavadero aún no se pidió crear.
    assert [r for r in api.rutas()] == [("POST", "/v1/lavaderos/validacion")] * 4
    assert [j for _, _, j in api.llamadas] == [{c: v} for c, v in DATOS_EL_SOL.items()]


def test_ac_007_a_al_confirmar_registra_quita_botones_y_muestra_que_es_administrador():
    """DEC-574: tras registrar, pasa al contexto de administrador del lavadero nuevo, con los pasos para
    configurarlo; el menú va en otro mensaje (DEC-546)."""
    yo = _yo([{**SOL, "rol": "administrador"}], {**SOL, "rol": "administrador"})
    api = ApiFalsa(
        {
            ("POST", "/v1/lavaderos"): httpx.Response(
                201, json={"id": 10, **DATOS_EL_SOL, "estado": "En configuración"}
            ),
            ("PUT", "/v1/yo/eleccion"): httpx.Response(200, json=yo),
            ("GET", "/v1/yo"): httpx.Response(200, json=yo),
        }
    )
    contexto = _formulario_completo(api)

    estado, consulta, mensaje = _pulsar(lavadero.confirmar_registro, contexto, "lav:si")

    assert estado == ConversationHandler.END
    assert consulta.botones_quitados  # guía: evita el doble clic
    assert api.llamadas[0] == ("POST", "/v1/lavaderos", DATOS_EL_SOL)
    assert api.llamadas[1] == ("PUT", "/v1/yo/eleccion", {"lavadero_id": 10, "rol": "administrador"})
    texto, teclado = mensaje.enviados[0]
    lineas = texto.splitlines()
    assert lineas[0] == "✅ Lavadero «Lavadero El Sol» registrado. Ahora usted lo administra."
    assert "puestos, tipos de vehículo, servicios y tarifas, y horario de atención" in lineas[1]
    assert "Activar lavadero" in lineas[2]
    assert teclado is None
    texto_menu, _ = mensaje.enviados[1]
    assert texto_menu.splitlines()[0] == "📍 Lavadero El Sol · 👤 Administrador"
    assert lavadero.CLAVE_FORMULARIO not in contexto.user_data


def test_ac_007_c_administrador_de_a_registra_b_y_pasa_a_administrar_b():
    """DEC-574: aunque su elección estaba en A, queda como administrador de B (lo valida la API)."""
    andes = {"lavadero_id": 5, "lavadero_nombre": "Lavadero Andes"}
    bahia = {"lavadero_id": 11, "lavadero_nombre": "Lavadero Bahía"}
    yo = _yo([{**andes, "rol": "administrador"}, {**bahia, "rol": "administrador"}], {**bahia, "rol": "administrador"})
    yo["opciones"] = ["cambiar_contexto"]
    api = ApiFalsa(
        {
            ("POST", "/v1/lavaderos"): httpx.Response(
                201, json={"id": 11, **DATOS_EL_SOL, "nombre": "Lavadero Bahía", "estado": "En configuración"}
            ),
            ("PUT", "/v1/yo/eleccion"): httpx.Response(200, json=yo),
        }
    )

    _, _, mensaje = _pulsar(lavadero.confirmar_registro, _formulario_completo(api), "lav:si")

    assert api.llamadas[1] == ("PUT", "/v1/yo/eleccion", {"lavadero_id": 11, "rol": "administrador"})
    assert mensaje.enviados[0][0] == textos.lavadero_registrado_con_pasos("Lavadero Bahía")
    texto_menu, teclado = mensaje.enviados[1]
    assert texto_menu.splitlines()[0] == "📍 Lavadero Bahía · 👤 Administrador"
    assert "op:cambiar_contexto" in _callbacks(teclado)
    assert textos.PISTA_CAMBIAR_CONTEXTO not in texto_menu


def test_dec_574_si_no_se_pudo_pasar_a_administrador_se_indica_como_cambiar():
    """Respaldo: si la elección no se guardó, queda el comportamiento anterior (DEC-013, DEC-524)."""
    andes = {"lavadero_id": 5, "lavadero_nombre": "Lavadero Andes"}
    yo = _yo(
        [{**andes, "rol": "administrador"}, {"lavadero_id": 11, "lavadero_nombre": "Lavadero Bahía", "rol": "administrador"}],
        {**andes, "rol": "administrador"},
    )
    yo["opciones"] = ["cambiar_contexto"]
    api = ApiFalsa(
        {
            ("POST", "/v1/lavaderos"): httpx.Response(
                201, json={"id": 11, **DATOS_EL_SOL, "nombre": "Lavadero Bahía", "estado": "En configuración"}
            ),
            ("PUT", "/v1/yo/eleccion"): ApiNoDisponible("ReadTimeout"),
            ("GET", "/v1/yo"): httpx.Response(200, json=yo),
        }
    )

    _, _, mensaje = _pulsar(lavadero.confirmar_registro, _formulario_completo(api), "lav:si")

    texto, teclado = mensaje.enviados[0]
    assert texto.splitlines()[:3] == [
        textos.lavadero_registrado("Lavadero Bahía"),
        textos.PISTA_CAMBIAR_CONTEXTO,
        "📍 Lavadero Andes · 👤 Administrador",
    ]
    assert "op:cambiar_contexto" in _callbacks(teclado)


def test_ac_007_dato_con_problema_se_indica_y_se_vuelve_a_pedir():
    """RF-006, E2: la regla la decide la API; el bot la traduce y no avanza."""
    api = ApiFalsa(
        {
            ("POST", "/v1/lavaderos/validacion"): httpx.Response(
                200,
                json={"errores": [{"campo": "telefono", "regla": "telefono_10_digitos", "mensaje": ""}]},
            )
        }
    )
    contexto = _contexto(api)
    contexto.user_data[lavadero.CLAVE_FORMULARIO] = {
        "datos": {k: DATOS_EL_SOL[k] for k in ("nombre", "direccion", "ciudad")},
        "paso": 3,
        "corrigiendo": False,
    }

    estado, mensaje = _escribir(api, contexto, "300 123 4567")

    assert estado == lavadero.PEDIR_DATO
    texto, teclado = mensaje.enviados[0]
    assert texto.splitlines() == [
        "❌ El teléfono debe tener solo dígitos, exactamente 10.",
        "👉 Escriba el dato de nuevo.",
        *textos.pregunta_lavadero("telefono", 4, 4).splitlines(),
    ]
    assert _callbacks(teclado) == ["lav:volver", "lav:cancelar"]
    assert "telefono" not in contexto.user_data[lavadero.CLAVE_FORMULARIO]["datos"]


def test_ac_007_duplicado_permite_corregir_o_cancelar_sin_datos_ajenos():
    api = ApiFalsa(
        {
            ("POST", "/v1/lavaderos"): httpx.Response(
                409, json={"codigo": "lavadero_duplicado", "mensaje": "", "datos": {}}
            )
        }
    )
    contexto = _formulario_completo(api)

    estado, _, mensaje = _pulsar(lavadero.confirmar_registro, contexto, "lav:si")

    assert estado == lavadero.CONFIRMAR
    texto, teclado = mensaje.enviados[0]
    assert texto == textos.ERRORES_API["lavadero_duplicado"]
    assert _callbacks(teclado) == ["lav:corregir", "lav:cancelar"]


def test_ac_007_corregir_un_dato_vuelve_al_resumen():
    api = ApiFalsa({("POST", "/v1/lavaderos/validacion"): SIN_ERRORES})
    contexto = _formulario_completo(api)

    _, consulta, _ = _pulsar(lavadero.corregir, contexto, "lav:corregir")
    assert _callbacks(consulta.editados[0][1]) == [
        "lav:campo:0", "lav:campo:1", "lav:campo:2", "lav:campo:3", "lav:cancelar"
    ]
    _pulsar(lavadero.elegir_dato_a_corregir, contexto, "lav:campo:2")
    estado, mensaje = _escribir(api, contexto, "Pereira")

    assert estado == lavadero.CONFIRMAR
    assert "Ciudad: Pereira" in mensaje.enviados[0][0].splitlines()


def test_ac_007_volver_pide_el_dato_anterior():
    contexto = _contexto(ApiFalsa({}))
    contexto.user_data[lavadero.CLAVE_FORMULARIO] = {"datos": {}, "paso": 2, "corrigiendo": False}

    estado, consulta, _ = _pulsar(lavadero.volver, contexto, "lav:volver")

    assert estado == lavadero.PEDIR_DATO
    assert consulta.editados[0][0] == textos.pregunta_lavadero("direccion", 2, 4)


def test_ac_007_cancelar_no_llama_a_la_api_ni_guarda_nada():
    api = ApiFalsa({})
    contexto = _formulario_completo(api)

    estado, consulta, _ = _pulsar(lavadero.cancelar_registro, contexto, "lav:cancelar")

    assert estado == ConversationHandler.END
    assert api.llamadas == []
    assert consulta.editados[0][0] == textos.REGISTRO_CANCELADO
    assert lavadero.CLAVE_FORMULARIO not in contexto.user_data


def test_ac_007_si_la_api_no_responde_al_confirmar_se_puede_reintentar():
    api = ApiFalsa({("POST", "/v1/lavaderos"): ApiNoDisponible("ReadTimeout")})

    estado, _, mensaje = _pulsar(lavadero.confirmar_registro, _formulario_completo(api), "lav:si")

    assert estado == lavadero.CONFIRMAR
    assert mensaje.enviados[0][0] == textos.SERVICIO_NO_DISPONIBLE
    assert "lav:si" in _callbacks(mensaje.enviados[0][1])


def test_ac_031_b_persona_sin_registrar_que_empieza_el_registro_ve_el_aviso():
    api = ApiFalsa(
        {("POST", "/v1/lavaderos/validacion"): AVISO_REQUERIDO, ("GET", "/v1/aviso"): AVISO}
    )
    contexto = _contexto(api)
    contexto.user_data[lavadero.CLAVE_FORMULARIO] = {"datos": {}, "paso": 0, "corrigiendo": False}

    estado, mensaje = _escribir(api, contexto, "Lavadero El Sol")

    assert estado == ConversationHandler.END
    assert mensaje.enviados[0][0] == TEXTO_DEC_020
    assert ("POST", "/v1/lavaderos") not in api.rutas()


# ---------------------------------------------------------------- AC-006 y AC-026 (HU-002)


def _start(api, args, usuario=None) -> MensajeFalso:
    mensaje = MensajeFalso()
    update = SimpleNamespace(
        effective_user=usuario or _usuario(), effective_message=mensaje, callback_query=None
    )
    asyncio.run(inicio.cmd_start(update, _contexto(api, args=args)))
    return mensaje


def _asociacion(estado: int, ya_asociado: bool, yo: dict) -> httpx.Response:
    return httpx.Response(
        estado,
        json={"ya_asociado": ya_asociado, "lavadero": {"id": 10, "nombre": "Lavadero El Sol"}, "yo": yo},
    )


@pytest.fixture(autouse=True)
def _perfil_al_dia():
    """El perfil ya se envió: así las pruebas solo ven las llamadas de HU-002 y HU-003."""
    from bot import perfil

    perfil.marcar_enviado(700000001, "Laura Gómez", "laura_g")
    yield
    perfil.olvidar_todo()


def test_ac_006_a_start_con_enlace_asocia_como_cliente_y_muestra_el_menu():
    yo_cliente = _yo([{**SOL, "rol": "cliente"}], {**SOL, "rol": "cliente"})
    api = ApiFalsa(
        {
            ("GET", "/v1/yo"): httpx.Response(200, json=YO_SIN_ROL),
            ("POST", "/v1/asociaciones"): _asociacion(201, False, yo_cliente),
        }
    )

    mensaje = _start(api, ["LAV-AB23CD"])

    assert api.llamadas[-1] == ("POST", "/v1/asociaciones", {"codigo_publico": "LAV-AB23CD"})
    texto, teclado = mensaje.enviados[0]
    assert texto.splitlines() == [
        "✅ Ahora es cliente de Lavadero El Sol.",
        "📍 Lavadero El Sol · 👤 Cliente",
        textos.MENU_ELIJA_OPCION,
    ]
    assert not {"op:generar_codigo", "op:ver_operarios"} & set(_callbacks(teclado))


def test_ac_006_b_cliente_ya_asociado_recibe_el_aviso_de_que_ya_esta_asociado():
    yo_cliente = _yo([{**SOL, "rol": "cliente"}], {**SOL, "rol": "cliente"})
    api = ApiFalsa(
        {
            ("GET", "/v1/yo"): httpx.Response(200, json=yo_cliente),
            ("POST", "/v1/asociaciones"): _asociacion(200, True, yo_cliente),
        }
    )

    mensaje = _start(api, ["LAV-AB23CD"])

    assert mensaje.enviados[0][0].splitlines()[0] == "✅ Ya está asociado a Lavadero El Sol."


def test_ac_006_c_operario_de_a_queda_cliente_y_sigue_trabajando_como_operario():
    yo_beto = _yo(
        [{**SOL, "rol": "operario"}, {**SOL, "rol": "cliente"}], {**SOL, "rol": "operario"}
    )
    api = ApiFalsa(
        {
            ("GET", "/v1/yo"): httpx.Response(200, json=yo_beto),
            ("POST", "/v1/asociaciones"): _asociacion(201, False, yo_beto),
        }
    )

    mensaje = _start(api, ["LAV-AB23CD"])

    assert mensaje.enviados[0][0].splitlines()[:3] == [
        "✅ Ahora es cliente de Lavadero El Sol.",
        textos.PISTA_CAMBIAR_CONTEXTO,
        "📍 Lavadero El Sol · 👤 Operario",
    ]


def test_ac_026_a_la_lista_muestra_solo_los_lavaderos_que_entrega_la_api():
    api = ApiFalsa(
        {
            ("GET", "/v1/lavaderos/activos"): httpx.Response(200, json=[{"id": 10, "nombre": "Lavadero El Sol"}]),
            ("GET", "/v1/yo"): httpx.Response(200, json=YO_SIN_ROL),
        }
    )

    _, consulta, _ = _pulsar(lavadero.mostrar_lavaderos, _contexto(api), "op:asociarse_lavadero")

    texto, teclado = consulta.editados[0]
    assert texto == textos.ELIJA_LAVADERO
    assert _botones(teclado) == ["Lavadero El Sol", textos.BOTON_ESCRIBIR_CODIGO, textos.BOTON_MENU]
    assert _callbacks(teclado) == ["asoc:10", "asoc:codigo", "menu"]


def test_dec_573_la_lista_no_muestra_los_lavaderos_donde_ya_tiene_un_rol():
    """Presentación: administrador, operario o cliente en un lavadero lo quitan de la lista (la API no cambia)."""
    activos = [{"id": 10, "nombre": "Lavadero El Sol"}, {"id": 20, "nombre": "Lavadero Luna"},
               {"id": 30, "nombre": "Lavadero Estrella"}, {"id": 40, "nombre": "Lavadero Mar"}]
    roles = [{"lavadero_id": 10, "lavadero_nombre": "Lavadero El Sol", "rol": "administrador"},
             {"lavadero_id": 20, "lavadero_nombre": "Lavadero Luna", "rol": "operario"},
             {"lavadero_id": 30, "lavadero_nombre": "Lavadero Estrella", "rol": "cliente"}]
    yo = _yo(roles, roles[0])
    api = ApiFalsa(
        {
            ("GET", "/v1/lavaderos/activos"): httpx.Response(200, json=activos),
            ("GET", "/v1/yo"): httpx.Response(200, json=yo),
        }
    )

    _, consulta, _ = _pulsar(lavadero.mostrar_lavaderos, _contexto(api), "op:asociarse_lavadero")

    texto, teclado = consulta.editados[0]
    assert texto == textos.ELIJA_LAVADERO
    assert _callbacks(teclado) == ["asoc:40", "asoc:codigo", "menu"]


def test_dec_573_si_ya_tiene_rol_en_todos_se_informa_que_no_hay_lavaderos():
    roles = [{"lavadero_id": 10, "lavadero_nombre": "Lavadero El Sol", "rol": "cliente"}]
    api = ApiFalsa(
        {
            ("GET", "/v1/lavaderos/activos"): httpx.Response(200, json=[{"id": 10, "nombre": "Lavadero El Sol"}]),
            ("GET", "/v1/yo"): httpx.Response(200, json=_yo(roles, roles[0])),
        }
    )

    _, consulta, _ = _pulsar(lavadero.mostrar_lavaderos, _contexto(api), "op:asociarse_lavadero")

    assert consulta.editados[0][0] == textos.SIN_LAVADEROS_ACTIVOS
    assert _callbacks(consulta.editados[0][1]) == ["asoc:codigo", "menu"]


def test_ac_026_a_sin_lavaderos_activos_se_informa_y_se_ofrece_escribir_el_codigo():
    api = ApiFalsa(
        {("GET", "/v1/lavaderos/activos"): httpx.Response(200, json=[]), ("GET", "/v1/yo"): httpx.Response(200, json=YO_SIN_ROL)}
    )

    _, consulta, _ = _pulsar(lavadero.mostrar_lavaderos, _contexto(api), "op:asociarse_lavadero")

    texto, teclado = consulta.editados[0]
    assert texto == textos.SIN_LAVADEROS_ACTIVOS
    assert _callbacks(teclado) == ["asoc:codigo", "menu"]


def test_ac_006_a_elegir_un_lavadero_de_la_lista_lo_asocia():
    yo_cliente = _yo([{**SOL, "rol": "cliente"}], {**SOL, "rol": "cliente"})
    api = ApiFalsa({("POST", "/v1/asociaciones"): _asociacion(201, False, yo_cliente)})

    _, consulta, _ = _pulsar(lavadero.asociar_desde_lista, _contexto(api), "asoc:10")

    assert api.llamadas == [("POST", "/v1/asociaciones", {"lavadero_id": 10})]
    assert consulta.editados[0][0].splitlines()[0] == "✅ Ahora es cliente de Lavadero El Sol."


def test_ac_006_a_codigo_escrito_a_mano_se_envia_a_la_api():
    yo_cliente = _yo([{**SOL, "rol": "cliente"}], {**SOL, "rol": "cliente"})
    api = ApiFalsa(
        {
            ("GET", "/v1/yo"): httpx.Response(200, json=YO_SIN_ROL),
            ("POST", "/v1/asociaciones"): _asociacion(201, False, yo_cliente),
        }
    )
    estado, consulta, _ = _pulsar(lavadero.pedir_codigo, _contexto(api), "asoc:codigo")
    assert estado == lavadero.ESPERAR_CODIGO
    assert consulta.editados[0][0] == textos.PEDIR_CODIGO_LAVADERO

    mensaje = MensajeFalso()
    mensaje.text = "LAV-AB23CD"
    update = SimpleNamespace(effective_user=_usuario(), effective_message=mensaje, callback_query=None)
    estado = asyncio.run(lavadero.recibir_codigo(update, _contexto(api)))

    assert estado == ConversationHandler.END
    assert api.llamadas[-1] == ("POST", "/v1/asociaciones", {"codigo_publico": "LAV-AB23CD"})


@pytest.mark.parametrize(
    ("codigo", "ac"),
    [("lavadero_no_disponible", "AC-026 b"), ("codigo_lavadero_invalido", "AC-026 c")],
)
def test_ac_026_b_y_c_rechazo_informa_sin_mostrar_otros_lavaderos(codigo, ac):
    api = ApiFalsa(
        {
            ("GET", "/v1/yo"): httpx.Response(200, json=YO_SIN_ROL),
            ("POST", "/v1/asociaciones"): httpx.Response(
                409, json={"codigo": codigo, "mensaje": "", "datos": {}}
            ),
        }
    )

    mensaje = _start(api, ["LAV-NOEXISTE"])

    texto, _ = mensaje.enviados[0]
    assert texto.splitlines()[:2] == textos.ERRORES_API[codigo].splitlines(), ac
    assert texto.splitlines()[2] == "📍 Sin lavadero · 👤 Sin rol"
    assert "Lavadero" not in texto.split("\n", 2)[0]
    assert ("GET", "/v1/lavaderos/activos") not in api.rutas()  # no muestra otros lavaderos


@pytest.mark.parametrize("codigo", ["lavadero_no_disponible", "codigo_lavadero_invalido"])
def test_ac_026_b_rechazo_desde_la_lista_informa_y_solo_ofrece_volver_al_menu(codigo):
    """QA. AC-026 b, DEC-522: un botón viejo de la lista (lavadero que dejó de estar disponible)
    se rechaza con el texto de la guía, sin datos del lavadero y sin volver a pedir la lista."""
    api = ApiFalsa(
        {
            ("POST", "/v1/asociaciones"): httpx.Response(
                409, json={"codigo": codigo, "mensaje": "", "datos": {}}
            )
        }
    )

    _, consulta, _ = _pulsar(lavadero.asociar_desde_lista, _contexto(api), "asoc:10")

    texto, teclado = consulta.editados[0]
    assert texto == textos.ERRORES_API[codigo]
    assert _callbacks(teclado) == ["menu"]
    assert api.rutas() == [("POST", "/v1/asociaciones")]


def test_ac_026_c_codigo_escrito_que_no_existe_informa_no_valido_sin_mostrar_lavaderos():
    """QA. AC-026 c, CL-021: también al escribir el código a mano (sin enlace)."""
    api = ApiFalsa(
        {
            ("GET", "/v1/yo"): httpx.Response(200, json=YO_SIN_ROL),
            ("POST", "/v1/asociaciones"): httpx.Response(
                409, json={"codigo": "codigo_lavadero_invalido", "mensaje": "", "datos": {}}
            ),
        }
    )
    mensaje = MensajeFalso()
    mensaje.text = "LAV-NOEXISTE"
    update = SimpleNamespace(effective_user=_usuario(), effective_message=mensaje, callback_query=None)

    estado = asyncio.run(lavadero.recibir_codigo(update, _contexto(api)))

    assert estado == ConversationHandler.END
    texto, teclado = mensaje.enviados[0]
    assert texto.splitlines()[:2] == textos.ERRORES_API["codigo_lavadero_invalido"].splitlines()
    assert ("GET", "/v1/lavaderos/activos") not in api.rutas()
    assert not [c for c in _callbacks(teclado) if c.startswith("asoc:")]


def test_ac_031_b_persona_sin_registrar_que_pulsa_un_lavadero_de_la_lista_ve_el_aviso():
    """QA. AC-031 b, BR-001: la API responde aviso_requerido; el bot muestra el aviso literal
    y no informa ninguna asociación."""
    api = ApiFalsa(
        {("POST", "/v1/asociaciones"): AVISO_REQUERIDO, ("GET", "/v1/aviso"): AVISO}
    )

    _, consulta, _ = _pulsar(lavadero.asociar_desde_lista, _contexto(api), "asoc:10")

    assert consulta.editados[0][0] == TEXTO_DEC_020
    assert not [t for t, _ in consulta.editados if t.startswith("✅")]


def test_ac_031_b_persona_sin_registrar_que_confirma_un_registro_viejo_ve_el_aviso():
    """QA. AC-031 b: si la confirmación llega sin registro (p. ej. la cuenta se borró), se
    muestra el aviso, se cierra el formulario y no se informa un lavadero creado."""
    api = ApiFalsa({("POST", "/v1/lavaderos"): AVISO_REQUERIDO, ("GET", "/v1/aviso"): AVISO})
    contexto = _formulario_completo(api)

    estado, _, mensaje = _pulsar(lavadero.confirmar_registro, contexto, "lav:si")

    assert estado == ConversationHandler.END
    assert mensaje.enviados[0][0] == TEXTO_DEC_020
    assert lavadero.CLAVE_FORMULARIO not in contexto.user_data


def _emojis_del_cuerpo(texto: str) -> int:
    """Guía, sección 5 y DEC-518: emojis de inicio de línea, sin contar el encabezado 📍 · 👤."""
    marcas = ("✅", "❌", "⚠️", "👉", "📍", "🔑", "✏️")
    return sum(
        1
        for linea in texto.splitlines()
        if " · 👤 " not in linea and linea.startswith(marcas)
    )


@pytest.mark.parametrize(
    ("resultado", "yo", "lavadero_id", "rol"),
    [
        pytest.param(
            textos.lavadero_registrado("Lavadero Bahía"),
            _yo([{**SOL, "rol": "administrador"}], {**SOL, "rol": "administrador"}),
            11,
            "administrador",
            id="ac-007-c-con-pista",
        ),
        pytest.param(
            textos.asociado("Lavadero El Sol", False),
            _yo([{**SOL, "rol": "operario"}], {**SOL, "rol": "operario"}),
            10,
            "cliente",
            id="ac-006-c-con-pista",
        ),
        pytest.param(
            textos.ERRORES_API["codigo_lavadero_invalido"],
            _yo([{**SOL, "rol": "cliente"}], {**SOL, "rol": "cliente"}),
            None,
            None,
            id="ac-026-c-con-eleccion",
        ),
        pytest.param(
            textos.ERRORES_API["codigo_lavadero_invalido"],
            {**_yo([{**SOL, "rol": "cliente"}, {**SOL, "rol": "operario"}], None), "requiere_eleccion": True},
            None,
            None,
            id="ac-026-c-sin-eleccion",  # DEC-528: resuelto, ya no es xfail
        ),
    ],
)
def test_guia_estilo_mensajes_compuestos_de_hu_003_y_hu_002(resultado, yo, lavadero_id, rol):
    """QA. Guía de estilo, secciones 4 y 5 (DEC-518): el resultado más el menú cabe en
    4 líneas y el cuerpo lleva uno o dos emojis."""
    texto, _ = inicio.vista_resultado(resultado, yo, lavadero_id, rol)

    assert len(texto.splitlines()) <= 4, texto
    assert _emojis_del_cuerpo(texto) <= 2, texto


def test_ac_026_c_el_texto_dice_que_no_es_valido_y_el_b_que_no_esta_disponible():
    assert "no es válido" in textos.ERRORES_API["codigo_lavadero_invalido"]
    assert "no está disponible" in textos.ERRORES_API["lavadero_no_disponible"]


# ---------------------------------------------------------------- Enrutamiento y estilo


@pytest.mark.parametrize(
    ("data", "esperado"),
    [
        ("op:registrar_lavadero", lavadero.iniciar_registro),
        ("op:asociarse_lavadero", lavadero.mostrar_lavaderos),
        ("asoc:10", lavadero.asociar_desde_lista),
        ("asoc:codigo", lavadero.pedir_codigo),
    ],
)
def test_ac_007_y_ac_006_los_botones_llegan_a_su_handler(data, esperado):
    aplicacion = ApplicationBuilder().token("123:ABC").build()
    registrar_handlers(aplicacion)
    callbacks = []
    for grupo in aplicacion.handlers.values():
        for h in grupo:
            candidatos = h.entry_points if isinstance(h, ConversationHandler) else [h]
            callbacks += [
                c.callback
                for c in candidatos
                if getattr(c, "pattern", None) is not None and c.pattern.match(data)
            ]
    assert callbacks == [esperado]


def test_guia_estilo_textos_de_hu_003_y_hu_002_usan_usted_y_botones_cortos():
    textos_nuevos = [
        *(textos.pregunta_lavadero(c, 1, 4) for c in lavadero.CAMPOS),
        *(textos.error_dato_lavadero(c, r) for c in lavadero.CAMPOS for r in ("obligatorio", "maximo_100")),
        textos.error_dato_lavadero("telefono", "telefono_10_digitos"),
        textos.resumen_lavadero(DATOS_EL_SOL),
        textos.lavadero_registrado("Lavadero El Sol"),
        textos.ELIJA_LAVADERO,
        textos.SIN_LAVADEROS_ACTIVOS,
        textos.PEDIR_CODIGO_LAVADERO,
        textos.PISTA_CAMBIAR_CONTEXTO,
        textos.REGISTRO_CANCELADO,
        *(textos.ERRORES_API[c] for c in ("lavadero_duplicado", "lavadero_no_disponible", "codigo_lavadero_invalido")),
    ]
    assert not [t for t in textos_nuevos if _es_trato_de_tu(t)]
    assert all(len(t.splitlines()) <= 5 for t in textos_nuevos)  # el resumen lleva 4 datos
    assert len(textos.BOTON_ESCRIBIR_CODIGO) <= 24
    assert all(len(n) <= 24 for n in textos.NOMBRES_CAMPO_LAVADERO.values())


def test_dec_511_nombre_de_lavadero_largo_se_recorta_en_el_boton():
    nombre = "Lavadero y Servicentro Automotriz Los Andes de Manizales"
    assert textos.boton_lavadero(nombre).endswith("…")
    assert len(textos.boton_lavadero(nombre)) == textos.LARGO_MAXIMO_BOTON_LAVADERO


# ---------------------------------------------------------------- Observaciones del QA (DEC-528 a DEC-533)


def test_dec_528_rechazo_sin_eleccion_pide_elegir_sin_advertencia_extra():
    yo = {
        **_yo([{**SOL, "rol": "cliente"}, {**SOL, "rol": "operario"}], None),
        "requiere_eleccion": True,
    }
    texto, teclado = inicio.vista_resultado(textos.ERRORES_API["codigo_lavadero_invalido"], yo)

    assert texto.splitlines()[-1] == textos.MENU_ELIJA_CONTEXTO_TRAS_RESULTADO
    assert "⚠️" not in texto
    assert _callbacks(teclado) == ["ctx:10:cliente", "ctx:10:operario"]


def test_dec_528_sin_resultado_el_menu_conserva_su_advertencia():
    """El menú solo (HU-008) no cambia: sigue con ⚠️ (DEC-507)."""
    yo = {**_yo([{**SOL, "rol": "cliente"}, {**SOL, "rol": "operario"}], None), "requiere_eleccion": True}
    texto, _ = inicio._vista_menu(yo)
    assert texto.splitlines()[-1] == textos.MENU_ELIJA_CONTEXTO


def test_dec_529_sin_lavaderos_indica_el_boton_para_escribir_el_codigo():
    assert f"«{textos.BOTON_ESCRIBIR_CODIGO}»" in textos.SIN_LAVADEROS_ACTIVOS
    assert "escríbalo" not in textos.SIN_LAVADEROS_ACTIVOS


def test_dec_530_ac_007_a_el_texto_dice_que_el_lavadero_queda_en_configuracion():
    texto = textos.lavadero_registrado("Lavadero El Sol")
    assert texto.startswith("✅ Lavadero «Lavadero El Sol» registrado")
    assert "el lavadero queda en configuración" in texto
    assert "usted lo administra" in texto
    assert len(texto.splitlines()) == 1


def test_dec_531_ac_079_segunda_confirmacion_simultanea_recibe_texto_neutro():
    """AC-079: si la doble confirmación llega igual, la segunda (409) no confunde: indica que, si
    lo registró usted, el lavadero está en «Cambiar lavadero o rol»."""
    yo = _yo([{**SOL, "rol": "administrador"}], {**SOL, "rol": "administrador"})
    creado = httpx.Response(201, json={"id": 10, **DATOS_EL_SOL, "estado": "En configuración"})
    duplicado = httpx.Response(409, json={"codigo": "lavadero_duplicado", "mensaje": "", "datos": {}})
    primera = ApiFalsa(
        {
            ("POST", "/v1/lavaderos"): creado,
            ("PUT", "/v1/yo/eleccion"): httpx.Response(200, json=yo),
            ("GET", "/v1/yo"): httpx.Response(200, json=yo),
        }
    )
    segunda = ApiFalsa({("POST", "/v1/lavaderos"): duplicado})

    _, consulta, _ = _pulsar(lavadero.confirmar_registro, _formulario_completo(primera), "lav:si")
    _, _, mensaje = _pulsar(lavadero.confirmar_registro, _formulario_completo(segunda), "lav:si")

    assert consulta.botones_quitados  # al primer clic se quitan los botones del resumen
    texto = mensaje.enviados[0][0]
    assert texto == textos.ERRORES_API["lavadero_duplicado"]
    assert "Cambiar lavadero o rol" in texto
    assert len(texto.splitlines()) == 2


@pytest.mark.parametrize("data", ["lav:si", "lav:cancelar", "lav:campo:1", "asoc:cancelar"])
def test_dec_532_boton_viejo_de_formulario_terminado_responde_y_ofrece_menu(data):
    contexto = _contexto(ApiFalsa({}))

    _, consulta, _ = _pulsar(lavadero.boton_de_formulario_terminado, contexto, data)

    texto, teclado = consulta.editados[0]
    assert texto == textos.FORMULARIO_TERMINADO
    assert _callbacks(teclado) == ["menu"]


@pytest.mark.parametrize(
    ("data", "clave"),
    [("lav:si", lavadero.CLAVE_FORMULARIO), ("asoc:cancelar", lavadero.CLAVE_CODIGO)],
)
def test_dec_532_con_el_formulario_abierto_no_interfiere(data, clave):
    contexto = _contexto(ApiFalsa({}), user_data={clave: {"datos": {}, "paso": 0, "corrigiendo": False}})

    _, consulta, _ = _pulsar(lavadero.boton_de_formulario_terminado, contexto, data)

    assert consulta.editados == []


def test_dec_532_el_respaldo_esta_registrado_antes_que_los_formularios():
    aplicacion = ApplicationBuilder().token("123:ABC").build()
    registrar_handlers(aplicacion)
    respaldo = [
        h for h in aplicacion.handlers[0]
        if getattr(h, "callback", None) is lavadero.boton_de_formulario_terminado
    ]
    assert len(respaldo) == 1
    assert all(respaldo[0].pattern.match(d) for d in ("lav:si", "lav:volver", "asoc:cancelar"))
    assert not respaldo[0].pattern.match("asoc:codigo")


def test_dec_532_pedir_y_cancelar_codigo_marcan_y_desmarcan_el_formulario():
    contexto = _contexto(ApiFalsa({}))
    _pulsar(lavadero.pedir_codigo, contexto, "asoc:codigo")
    assert lavadero.CLAVE_CODIGO in contexto.user_data
    _pulsar(lavadero.cancelar_codigo, contexto, "asoc:cancelar")
    assert lavadero.CLAVE_CODIGO not in contexto.user_data


@pytest.mark.parametrize(
    ("cuerpo", "esperado"),
    [
        ({"codigo_publico": "LAV-AB23CD"}, "asocr:LAV-AB23CD"),
        ({"lavadero_id": 10}, "asoc:10"),
        ({"codigo_publico": "X" * 80}, "op:asociarse_lavadero"),
    ],
    ids=["codigo", "lista", "codigo-muy-largo"],
)
def test_dec_533_reintentar_repite_la_misma_asociacion(cuerpo, esperado):
    api = ApiFalsa({("POST", "/v1/asociaciones"): ApiNoDisponible("ConnectTimeout")})
    mensaje = MensajeFalso()

    asyncio.run(inicio.asociar_y_mostrar(api, 700000001, cuerpo, mensaje.reply_text))

    texto, teclado = mensaje.enviados[0]
    assert texto == textos.SERVICIO_NO_DISPONIBLE
    assert _callbacks(teclado) == [esperado, "menu"]
    assert all(len(c.encode()) <= 64 for c in _callbacks(teclado))


def test_dec_533_ac_006_a_el_boton_reintentar_asocia_con_el_mismo_codigo():
    yo_cliente = _yo([{**SOL, "rol": "cliente"}], {**SOL, "rol": "cliente"})
    api = ApiFalsa(
        {
            ("GET", "/v1/yo"): httpx.Response(200, json=YO_SIN_ROL),
            ("POST", "/v1/asociaciones"): _asociacion(201, False, yo_cliente),
        }
    )

    _, consulta, _ = _pulsar(lavadero.reintentar_asociacion, _contexto(api), "asocr:LAV-AB23CD")

    assert api.llamadas[-1] == ("POST", "/v1/asociaciones", {"codigo_publico": "LAV-AB23CD"})
    assert consulta.editados[0][0].splitlines()[0] == "✅ Ahora es cliente de Lavadero El Sol."


def test_dec_533_el_boton_reintentar_llega_a_su_handler():
    aplicacion = ApplicationBuilder().token("123:ABC").build()
    registrar_handlers(aplicacion)
    atendidos = [
        h.callback
        for grupo in aplicacion.handlers.values()
        for h in grupo
        if getattr(h, "pattern", None) is not None and h.pattern.match("asocr:LAV-AB23CD")
    ]
    assert atendidos == [lavadero.reintentar_asociacion]
