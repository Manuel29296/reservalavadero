"""HU-200 (SPEC-003 v1.2) en el bot: el cliente elige tipo de vehículo, servicio y fecha y ve las horas
de inicio disponibles que entrega la API.

AC verificados del lado del bot: AC-201 b y c (no ofrecido, mensaje sin datos ajenos), AC-202 y
AC-229 (muestra las horas que entrega la API, en hora de Bogotá), RF-211 (handler de "op:reservar").
API falsa; datos ficticios.
"""

from datetime import date, timedelta

import httpx
import pytest
from telegram.ext import ApplicationBuilder, CallbackQueryHandler

from bot import textos
from bot.handlers import reservas
from bot.main import registrar_handlers
from test_codigos import SOL, _callbacks, _emojis_del_cuerpo
from test_hu100_horario import contexto_de, horario_api, pulsar
from test_inicio import ApiFalsa, _es_trato_de_tu

YO_CLIENTE = {
    "id": 3,
    "nombre": "Carlos Mejía",
    "alias": None,
    "eleccion": {**SOL, "rol": "cliente"},
    "requiere_eleccion": False,
    "roles": [{**SOL, "rol": "cliente"}],
    "opciones": ["reservar", "ver_servicios_horario", "asociarse_lavadero", "registrar_lavadero", "ingresar_codigo"],
}
OFERTAS = [
    {"servicio_id": 5, "servicio": "Lavado básico", "tipo_vehiculo_id": 7, "tipo_vehiculo": "Automóvil",
     "duracion_min": 60, "precio": 30000},
    {"servicio_id": 6, "servicio": "Polichado", "tipo_vehiculo_id": 7, "tipo_vehiculo": "Automóvil",
     "duracion_min": 60, "precio": 80000},
    {"servicio_id": 5, "servicio": "Lavado básico", "tipo_vehiculo_id": 8, "tipo_vehiculo": "Moto",
     "duracion_min": 60, "precio": 15000},
]
CONFIG = {
    "rol": "cliente",
    "lavadero": {"id": 10, "nombre": "Lavadero El Sol", "estado": "Activo"},
    "horario": horario_api({d: ("08:00", "17:00") for d in range(5)}),
    "ofertas": OFERTAS,
}
RUTA_CONFIG = ("GET", "/v1/lavaderos/10/configuracion")
RUTA_DISPONIBILIDAD = ("GET", "/v1/lavaderos/10/disponibilidad")


def disponibilidad(horas):
    return {
        "lavadero_id": 10, "fecha": "2026-12-07", "servicio_id": 5, "servicio": "Lavado básico",
        "tipo_vehiculo_id": 7, "tipo_vehiculo": "Automóvil", "duracion_min": 60, "precio": 30000, "horas": horas,
    }


class ApiPorFecha(ApiFalsa):
    """API falsa cuya disponibilidad depende de la fecha pedida (DEC-577). Por defecto, todas tienen horas."""

    def __init__(self, respuestas, sin_horas=(), maximo=False):
        super().__init__(respuestas)
        self.sin_horas = set(sin_horas)
        self.maximo = maximo
        self.fechas_pedidas = []

    async def solicitar(self, metodo, ruta, telegram_id, json=None, params=None):
        if (metodo, ruta) == RUTA_DISPONIBILIDAD and RUTA_DISPONIBILIDAD not in self.respuestas:
            self.llamadas.append((metodo, ruta, json))
            fecha = params["fecha"]
            self.fechas_pedidas.append(fecha)
            horas = [] if fecha in self.sin_horas or self.maximo else [f"{fecha}T10:00:00-05:00"]
            cuerpo = {**disponibilidad(horas), "fecha": fecha, "maximo_alcanzado": self.maximo, "maximo": 3}
            return httpx.Response(200, json=cuerpo)
        return await super().solicitar(metodo, ruta, telegram_id, json=json, params=params)


def _api(extra=None, **opciones):
    return ApiPorFecha(
        {
            ("GET", "/v1/yo"): httpx.Response(200, json=YO_CLIENTE),
            RUTA_CONFIG: httpx.Response(200, json=CONFIG),
            **(extra or {}),
        },
        **opciones,
    )


def test_hu_200_reservar_muestra_los_tipos_de_vehiculo_ofrecidos_sin_repetir():
    consulta, _ = pulsar(reservas.abrir_reservar, contexto_de(_api()), "op:reservar")

    texto, teclado = consulta.editados[-1]
    assert texto == textos.ELIJA_TIPO_VEHICULO
    assert _callbacks(teclado) == ["res:t:10:7", "res:t:10:8", "res:no"]


def test_hu_200_sin_ofertas_lo_dice_y_vuelve_al_menu():
    api = _api({RUTA_CONFIG: httpx.Response(200, json={**CONFIG, "ofertas": []})})
    consulta, _ = pulsar(reservas.abrir_reservar, contexto_de(api), "op:reservar")
    assert consulta.editados[-1][0] == textos.SIN_OFERTAS
    assert _callbacks(consulta.editados[-1][1]) == ["menu"]


def test_dec_208_servicios_del_tipo_con_duracion_y_precio():
    consulta, _ = pulsar(reservas.elegir_tipo, contexto_de(_api()), "res:t:10:7")

    texto, teclado = consulta.editados[-1]
    assert texto.splitlines() == [
        "💲 Servicios para Automóvil:",
        "Lavado básico: 60 min, $ 30.000",
        "Polichado: 60 min, $ 80.000",
    ]
    assert _callbacks(teclado) == ["res:s:10:7:5", "res:s:10:7:6", "op:reservar", "res:no"]


def test_ac_201_b_tipo_que_ya_no_se_ofrece():
    consulta, _ = pulsar(reservas.elegir_tipo, contexto_de(_api()), "res:t:10:99")
    assert consulta.editados[-1][0] == textos.error_api("no_ofrecido")


def test_rf_200_fechas_de_atencion_desde_hoy_6_por_pagina(monkeypatch):
    monkeypatch.setattr(reservas, "hoy", lambda: date(2026, 12, 7))  # lunes

    consulta, _ = pulsar(reservas.elegir_fecha, contexto_de(_api()), "res:s:10:7:5")

    texto, teclado = consulta.editados[-1]
    assert texto == textos.ELIJA_FECHA
    assert [b.text for fila in teclado.inline_keyboard for b in fila][:6] == [
        "lun 7 dic", "mar 8 dic", "mié 9 dic", "jue 10 dic", "vie 11 dic", "lun 14 dic",
    ]
    assert _callbacks(teclado)[:1] == ["res:f:10:7:5:20261207"]
    assert "res:p:10:7:5:1" in _callbacks(teclado)  # 📅 Más fechas
    assert _callbacks(teclado)[-2:] == ["res:t:10:7", "res:no"]


def test_rf_200_segunda_pagina_de_fechas(monkeypatch):
    monkeypatch.setattr(reservas, "hoy", lambda: date(2026, 12, 7))
    consulta, _ = pulsar(reservas.elegir_fecha, contexto_de(_api()), "res:p:10:7:5:1")
    assert _callbacks(consulta.editados[-1][1])[0] == "res:f:10:7:5:20261215"


def test_dec_577_no_ofrece_fechas_sin_ninguna_hora_disponible(monkeypatch):
    """Por ejemplo, hoy cuando ya pasó la hora de cierre: la API no entrega horas y la fecha no se muestra."""
    monkeypatch.setattr(reservas, "hoy", lambda: date(2026, 12, 7))  # lunes
    api = _api(sin_horas={"2026-12-07", "2026-12-09"})

    consulta, _ = pulsar(reservas.elegir_fecha, contexto_de(api), "res:s:10:7:5")

    texto, teclado = consulta.editados[-1]
    assert texto == textos.ELIJA_FECHA
    assert [b.text for fila in teclado.inline_keyboard for b in fila][:5] == [
        "mar 8 dic", "jue 10 dic", "vie 11 dic", "lun 14 dic", "mar 15 dic",
    ]
    assert "res:f:10:7:5:20261207" not in _callbacks(teclado)
    assert "res:f:10:7:5:20261209" not in _callbacks(teclado)


def test_dec_577_la_segunda_pagina_cuenta_solo_las_fechas_con_horas(monkeypatch):
    monkeypatch.setattr(reservas, "hoy", lambda: date(2026, 12, 7))
    api = _api(sin_horas={"2026-12-07"})

    consulta, _ = pulsar(reservas.elegir_fecha, contexto_de(api), "res:p:10:7:5:1")

    # Con hoy sin horas, las seis primeras son 8, 9, 10, 11, 14 y 15 de dic; la segunda página empieza el 16.
    assert _callbacks(consulta.editados[-1][1])[0] == "res:f:10:7:5:20261216"


def test_dec_577_pregunta_solo_las_fechas_necesarias(monkeypatch):
    """No consulta todo el horizonte: se detiene al reunir las de la página y una más ("Más fechas")."""
    monkeypatch.setattr(reservas, "hoy", lambda: date(2026, 12, 7))
    api = _api()

    pulsar(reservas.elegir_fecha, contexto_de(api), "res:s:10:7:5")

    assert len(api.fechas_pedidas) == reservas.FECHAS_POR_PAGINA + 1


def test_dec_577_sin_ninguna_fecha_con_horas_lo_dice(monkeypatch):
    monkeypatch.setattr(reservas, "hoy", lambda: date(2026, 12, 7))
    api = _api(sin_horas={(date(2026, 12, 7) + timedelta(days=n)).isoformat() for n in range(91)})

    consulta, _ = pulsar(reservas.elegir_fecha, contexto_de(api), "res:s:10:7:5")

    texto, teclado = consulta.editados[-1]
    assert texto == textos.SIN_FECHAS
    assert _callbacks(teclado) == ["res:t:10:7", "res:no"]


def test_dec_577_en_el_maximo_de_reservas_activas_lo_dice_en_vez_de_las_fechas(monkeypatch):
    monkeypatch.setattr(reservas, "hoy", lambda: date(2026, 12, 7))

    consulta, _ = pulsar(reservas.elegir_fecha, contexto_de(_api(maximo=True)), "res:s:10:7:5")

    assert consulta.editados[-1][0] == textos.maximo_alcanzado(3)
    assert _callbacks(consulta.editados[-1][1]) == ["menu"]


def test_ac_202_ac_229_horas_que_entrega_la_api_en_hora_de_bogota():
    horas = ["2026-12-07T08:00:00-05:00", "2026-12-07T08:30:00-05:00", "2026-12-07T16:00:00-05:00"]
    api = _api({RUTA_DISPONIBILIDAD: httpx.Response(200, json=disponibilidad(horas))})

    consulta, _ = pulsar(reservas.ver_horas, contexto_de(api), "res:f:10:7:5:20261207")

    texto, teclado = consulta.editados[-1]
    assert texto.splitlines() == [
        "🕒 Horas disponibles el lun 7 dic 2026:",
        "Lavado básico · Automóvil · 60 min",
    ]
    assert [b.text for b in teclado.inline_keyboard[0]] == ["8:00 a. m.", "8:30 a. m.", "4:00 p. m."]
    assert _callbacks(teclado) == [
        "res:h:10:7:5:202612070800", "res:h:10:7:5:202612070830", "res:h:10:7:5:202612071600",
        "res:s:10:7:5", "res:no",
    ]
    assert api.llamadas[-1] == ("GET", "/v1/lavaderos/10/disponibilidad", None)


def test_ac_202_d_sin_horas_invita_a_otra_fecha():
    api = _api({RUTA_DISPONIBILIDAD: httpx.Response(200, json=disponibilidad([]))})
    consulta, _ = pulsar(reservas.ver_horas, contexto_de(api), "res:f:10:7:5:20261213")
    texto, teclado = consulta.editados[-1]
    assert texto == textos.SIN_HORAS
    assert _callbacks(teclado) == ["res:s:10:7:5", "res:no"]


def test_ac_200_rechazo_de_la_api_sin_datos_ajenos():
    api = _api({RUTA_DISPONIBILIDAD: httpx.Response(403, json={"codigo": "sin_permiso", "mensaje": "", "datos": {}})})
    consulta, _ = pulsar(reservas.ver_horas, contexto_de(api), "res:f:10:7:5:20261207")
    assert consulta.editados[-1][0] == textos.SIN_PERMISO


def test_br_211_cancelar_no_crea_nada():
    api = _api()
    consulta, _ = pulsar(reservas.cancelar_reserva, contexto_de(api), "res:no")
    assert consulta.editados[-1][0] == textos.RESERVA_CANCELADA
    assert api.llamadas == []


@pytest.mark.parametrize(
    "texto",
    [textos.ELIJA_TIPO_VEHICULO, textos.SIN_OFERTAS, textos.ELIJA_FECHA, textos.SIN_FECHAS, textos.RESERVA_CANCELADA, textos.SIN_HORAS,
     textos.error_api("no_ofrecido")],
)
def test_guia_de_estilo_textos_de_reservar(texto):
    assert len(texto.splitlines()) <= 4
    assert _emojis_del_cuerpo(texto) <= 2
    assert not _es_trato_de_tu(texto)


@pytest.mark.parametrize(
    ("data", "funcion"),
    [
        ("op:reservar", reservas.abrir_reservar),
        ("res:t:10:7", reservas.elegir_tipo),
        ("res:s:10:7:5", reservas.elegir_fecha),
        ("res:p:10:7:5:2", reservas.elegir_fecha),
        ("res:f:10:7:5:20261207", reservas.ver_horas),
        ("res:no", reservas.cancelar_reserva),
    ],
)
def test_hu_200_cada_boton_llega_a_su_handler(data, funcion):
    aplicacion = ApplicationBuilder().token("123:ABC").build()
    registrar_handlers(aplicacion)
    atendidos = [
        h.callback
        for h in aplicacion.handlers[0]
        if isinstance(h, CallbackQueryHandler) and h.pattern is not None and h.pattern.match(data)
    ]
    assert atendidos == [funcion]
    assert len(textos.BOTONES_OPCION["reservar"]) <= 24
