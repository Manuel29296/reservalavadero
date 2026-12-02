"""HU-300 y HU-301 (SPEC-004 v1.3) en el bot: el cliente cancela o cambia la hora de su reserva.

AC verificados del lado del bot: AC-301 (resumen, confirmación y resultado con el resumen en la misma
respuesta), AC-303 b (fuera de plazo con plazo, hora límite y teléfono), AC-305 a (no confirmar no
llama a la API), AC-300 h (la opción del menú) y, para HU-301, AC-306 (resumen con la hora anterior y la
nueva). API falsa; datos ficticios.
"""

import httpx

from bot import teclados, textos
from bot.handlers import gestion
from test_codigos import SOL, _callbacks
from test_hu100_horario import contexto_de, pulsar
from test_inicio import ApiFalsa

YO = {
    "id": 3, "nombre": "Carlos Mejía", "alias": None, "eleccion": {**SOL, "rol": "cliente"},
    "requiere_eleccion": False, "roles": [{**SOL, "rol": "cliente"}],
    "opciones": ["reservar", "mis_reservas_activas", "modificar_cancelar", "historial"],
}
R = {"id": 21, "servicio_id": 5, "servicio": "Lavado básico", "tipo_vehiculo_id": 7, "tipo_vehiculo": "Automóvil",
     "fecha": "2026-12-09", "inicio": "2026-12-09T10:00:00-05:00", "fin": "2026-12-09T11:00:00-05:00",
     "duracion_min": 60, "precio": 30000, "estado": "Confirmada", "version": 1}
ACTIVAS = {"lavaderos": [{"lavadero_id": 10, "lavadero": "Lavadero El Sol", "reservas": [R]}]}
RUTA_ACTIVAS = ("GET", "/v1/yo/reservas-activas")
RUTA_CANCELAR = ("POST", "/v1/lavaderos/10/reservas/21/cancelacion")


def _api(extra=None):
    return ApiFalsa({("GET", "/v1/yo"): httpx.Response(200, json=YO), RUTA_ACTIVAS: httpx.Response(200, json=ACTIVAS),
                     **(extra or {})})


def test_ac_300_h_la_opcion_esta_en_el_menu_e_implementada():
    assert "modificar_cancelar" in teclados.OPCIONES_IMPLEMENTADAS
    assert len(textos.BOTONES_OPCION["modificar_cancelar"]) <= 24


def test_hu_300_lista_las_reservas_del_lavadero_elegido_y_sus_acciones():
    consulta, _ = pulsar(gestion.abrir, contexto_de(_api()), "op:modificar_cancelar")
    texto, teclado = consulta.editados[-1]
    assert texto == textos.ELIJA_RESERVA
    assert _callbacks(teclado) == ["ge:r:21", "menu"]

    consulta, _ = pulsar(gestion.ver, contexto_de(_api()), "ge:r:21")
    assert _callbacks(consulta.editados[-1][1]) == ["ge:m:21", "ge:c:21", "menu"]


def test_ac_301_resumen_confirmacion_y_resultado():
    consulta, _ = pulsar(gestion.resumen_cancelar, contexto_de(_api()), "ge:c:21")
    texto, teclado = consulta.editados[-1]
    assert texto.splitlines()[0] == "⚠️ Confirme que quiere cancelar esta reserva:"
    assert "Hora: 10:00 a. m. a 11:00 a. m." in texto
    assert _callbacks(teclado) == ["ge:cs:10:21:1", "ge:no"]

    cancelada = {**R, "lavadero_id": 10, "lavadero": "Lavadero El Sol", "estado": "Cancelada", "cancelado_por": "cliente",
                 "version": 2}
    api = _api({RUTA_CANCELAR: httpx.Response(200, json=cancelada)})
    consulta, mensaje = pulsar(gestion.confirmar_cancelar, contexto_de(api), "ge:cs:10:21:1")

    assert consulta.botones_quitados
    assert api.llamadas[0] == ("POST", "/v1/lavaderos/10/reservas/21/cancelacion", {"version_esperada": 1})
    assert mensaje.enviados[0][0].splitlines()[0] == "✅ Reserva cancelada:"
    assert "Estado: Cancelada" in mensaje.enviados[0][0]


def test_ac_303_b_fuera_de_plazo_indica_plazo_hora_limite_y_telefono():
    datos = {"plazo_h": 2, "hora_limite": "2026-12-09T08:00:00-05:00", "telefono": "3000000000"}
    api = _api({RUTA_CANCELAR: httpx.Response(409, json={"codigo": "fuera_de_plazo", "mensaje": "", "datos": datos})})

    _, mensaje = pulsar(gestion.confirmar_cancelar, contexto_de(api), "ge:cs:10:21:1")

    assert mensaje.enviados[0][0].splitlines() == [
        "❌ Ya pasó el plazo de 2 horas para cambiar o cancelar: la hora límite era mié 9 dic 2026, 8:00 a. m.",
        "👉 Comuníquese con el lavadero al 3000000000.",
    ]


def test_ac_305_a_no_confirmar_no_llama_a_la_api():
    api = _api()
    consulta, _ = pulsar(gestion.no_confirmar, contexto_de(api), "ge:no")
    assert consulta.editados[-1][0] == textos.GESTION_SIN_CAMBIOS
    assert api.llamadas == []


# ---------------------------------------------------------------- HU-301

RUTA_DISP = ("GET", "/v1/lavaderos/10/disponibilidad")
RUTA_MODIFICAR = ("POST", "/v1/lavaderos/10/reservas/21/modificacion")


def test_hu_301_horas_sin_contar_la_propia_reserva():
    cuerpo = {"horas": ["2026-12-10T14:00:00-05:00"], "maximo_alcanzado": False}
    api = _api({RUTA_DISP: httpx.Response(200, json=cuerpo)})

    consulta, _ = pulsar(gestion.ver_horas, contexto_de(api), "ge:mf:21:20261210")

    assert _callbacks(consulta.editados[-1][1]) == ["ge:mh:21:202612101400", "ge:m:21", "ge:no"]


def test_dec_577_cambiar_la_hora_no_ofrece_fechas_sin_horas(monkeypatch):
    """Las fechas sin ninguna hora disponible (sin contar la propia reserva) no se muestran."""
    from datetime import date

    from bot.handlers import reservas

    monkeypatch.setattr(reservas, "hoy", lambda: date(2026, 12, 7))  # lunes
    config = {"rol": "cliente", "lavadero": {"id": 10, "nombre": "Lavadero El Sol", "estado": "Activo"},
              "horario": [{"dia_semana": d, "atiende": d < 5, "apertura": "08:00", "cierre": "17:00"} for d in range(7)],
              "ofertas": []}
    sin_horas = {"2026-12-07", "2026-12-08"}

    class ApiPorFecha(ApiFalsa):
        async def solicitar(self, metodo, ruta, telegram_id, json=None, params=None):
            if ruta == "/v1/lavaderos/10/disponibilidad":
                fecha = params["fecha"]
                assert params["excluir_reserva_id"] == 21
                return httpx.Response(200, json={"horas": [] if fecha in sin_horas else [f"{fecha}T10:00:00-05:00"]})
            return await super().solicitar(metodo, ruta, telegram_id, json=json, params=params)

    api = ApiPorFecha({("GET", "/v1/yo"): httpx.Response(200, json=YO), RUTA_ACTIVAS: httpx.Response(200, json=ACTIVAS),
                       ("GET", "/v1/lavaderos/10/configuracion"): httpx.Response(200, json=config)})

    consulta, _ = pulsar(gestion.elegir_fecha, contexto_de(api), "ge:m:21")

    texto, teclado = consulta.editados[-1]
    assert texto == textos.ELIJA_FECHA
    assert _callbacks(teclado)[0] == "ge:mf:21:20261209"
    assert "ge:mf:21:20261207" not in _callbacks(teclado) and "ge:mf:21:20261208" not in _callbacks(teclado)


def test_ac_306_resumen_con_hora_anterior_y_nueva_y_resultado():
    consulta, _ = pulsar(gestion.resumen_modificar, contexto_de(_api()), "ge:mh:21:202612101400")
    texto, teclado = consulta.editados[-1]
    assert texto.splitlines()[4:8] == [
        "Antes: mié 9 dic 2026, 10:00 a. m. a 11:00 a. m.",
        "Ahora: jue 10 dic 2026, 2:00 p. m. a 3:00 p. m.",
        "Duración: 60 min",
        "Precio: $ 30.000",
    ]
    assert _callbacks(teclado) == ["ge:ms:10:21:1:202612101400", "ge:no"]

    cambiada = {**R, "lavadero_id": 10, "lavadero": "Lavadero El Sol", "inicio": "2026-12-10T14:00:00-05:00",
                "fin": "2026-12-10T15:00:00-05:00", "version": 2, "cancelado_por": None,
                "anterior": {"inicio": R["inicio"], "fin": R["fin"]}}
    api = _api({RUTA_MODIFICAR: httpx.Response(200, json=cambiada)})
    _, mensaje = pulsar(gestion.confirmar_modificar, contexto_de(api), "ge:ms:10:21:1:202612101400")

    assert api.llamadas[0][2] == {"version_esperada": 1, "nuevo_inicio": "2026-12-10T14:00:00-05:00"}
    assert mensaje.enviados[0][0].splitlines()[:2] == [
        "✅ Reserva cambiada:", "Antes: mié 9 dic 2026, 10:00 a. m. a 11:00 a. m."
    ]


def test_ac_308_sin_cupo_ofrece_las_horas_libres():
    datos = {"horas_libres": ["2026-12-10T13:00:00-05:00"], "otra_fecha": False}
    api = _api({RUTA_MODIFICAR: httpx.Response(409, json={"codigo": "cupo_agotado", "mensaje": "", "datos": datos})})

    _, mensaje = pulsar(gestion.confirmar_modificar, contexto_de(api), "ge:ms:10:21:1:202612101400")

    texto, teclado = mensaje.enviados[0]
    assert texto == textos.CUPO_AGOTADO_HORAS
    assert _callbacks(teclado)[0] == "ge:mh:21:202612101300"


# ---------------------------------------------------------------- HU-306


def test_ac_323_historial_agrupado_con_quien_cancelo_y_paginas():
    cuerpo = {"pagina": 1, "total": 12, "hay_mas": True, "lavaderos": [
        {"lavadero_id": 10, "lavadero": "Lavadero El Sol", "reservas": [
            {**R, "estado": "Cancelada", "estado_visible": "Cancelada", "cancelado_por": "lavadero"}]}]}
    api = ApiFalsa({("GET", "/v1/yo/historial"): httpx.Response(200, json=cuerpo)})

    consulta, _ = pulsar(gestion.ver_historial, contexto_de(api), "op:historial")

    texto, teclado = consulta.editados[-1]
    assert texto.splitlines() == [
        "🧾 Su historial (página 1):", "", "🏪 Lavadero El Sol",
        "• mié 9 dic 2026, 10:00 a. m. a 11:00 a. m.", "  Lavado básico · Automóvil · $ 30.000",
        "  Cancelada, canceló el lavadero",
    ]
    assert _callbacks(teclado) == ["hi:p:2", "menu"]
    assert "historial" in teclados.OPCIONES_IMPLEMENTADAS
