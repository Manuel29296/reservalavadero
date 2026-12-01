"""HU-201 (SPEC-003 v1.2) en el bot: resumen antes de confirmar y confirmación de la reserva.

AC verificados del lado del bot: AC-211 (resumen con todos los datos, Confirmar, Corregir y Cancelar;
cancelar no crea nada; no se pide placa), AC-213 (la confirmación con el resumen va como mensaje
nuevo y el menú aparte, DEC-546), AC-229 (las 16:00 se muestran como 4:00 p. m.), AC-230 (motivo del
rechazo) y RF-211 (la opción "📅 Reservar" se pinta para el cliente). API falsa; datos ficticios.
"""

import httpx
import pytest

from bot import teclados, textos
from bot.handlers import reservas
from test_codigos import _callbacks, _emojis_del_cuerpo
from test_hu100_horario import contexto_de, pulsar
from test_hu200_reservar import YO_CLIENTE
from test_inicio import ApiFalsa, _es_trato_de_tu

RESUMEN = {
    "lavadero_id": 10, "lavadero": "Lavadero El Sol", "servicio_id": 5, "servicio": "Lavado básico",
    "tipo_vehiculo_id": 7, "tipo_vehiculo": "Automóvil", "fecha": "2026-12-07",
    "inicio": "2026-12-07T16:00:00-05:00", "fin": "2026-12-07T17:00:00-05:00", "duracion_min": 60, "precio": 30000,
}
CREADA = {**RESUMEN, "id": 31, "estado": "Confirmada", "version": 1}
RUTA_RESUMEN = ("POST", "/v1/lavaderos/10/reservas/resumen")
RUTA_CREAR = ("POST", "/v1/lavaderos/10/reservas")
DATA_HORA = "res:h:10:7:5:202612071600"
DATA_SI = "res:si:10:7:5:202612071600"
LINEAS = [
    "Lavadero: Lavadero El Sol",
    "Servicio: Lavado básico",
    "Vehículo: Automóvil",
    "Fecha: lun 7 dic 2026",
    "Hora: 4:00 p. m. a 5:00 p. m.",
    "Duración: 60 min",
    "Precio: $ 30.000",
]


def _error(codigo, datos=None):
    return httpx.Response(409, json={"codigo": codigo, "mensaje": "", "datos": datos or {}})


def test_ac_211_ac_229_resumen_con_todos_los_datos_y_tres_botones():
    api = ApiFalsa({RUTA_RESUMEN: httpx.Response(200, json=RESUMEN)})

    consulta, _ = pulsar(reservas.ver_resumen, contexto_de(api), DATA_HORA)

    texto, teclado = consulta.editados[-1]
    assert texto.splitlines() == ["📅 Revise su reserva:", *LINEAS]
    assert _callbacks(teclado) == [DATA_SI, "res:f:10:7:5:20261207", "res:no"]
    # DEC-567: la hora viaja sin zona (hora de Bogotá); solo servicio, tipo e inicio, sin placa.
    assert api.llamadas == [
        ("POST", "/v1/lavaderos/10/reservas/resumen",
         {"servicio_id": 5, "tipo_vehiculo_id": 7, "inicio": "2026-12-07T16:00"}),
    ]


def test_ac_213_confirmar_envia_la_confirmacion_como_mensaje_nuevo_y_el_menu_aparte():
    api = ApiFalsa({RUTA_CREAR: httpx.Response(201, json=CREADA), ("GET", "/v1/yo"): httpx.Response(200, json=YO_CLIENTE)})

    consulta, mensaje = pulsar(reservas.confirmar_reserva, contexto_de(api), DATA_SI)

    assert consulta.botones_quitados  # evita el doble clic
    confirmacion, sin_botones = mensaje.enviados[0]
    assert confirmacion.splitlines() == ["✅ Reserva confirmada:", *LINEAS, "Estado: Confirmada"]
    assert sin_botones is None  # DEC-546: el resultado no lleva botones
    assert "reservar" in _callbacks(mensaje.enviados[1][1])[0]  # el menú va en otro mensaje
    assert api.rutas()[0] == RUTA_CREAR


def test_ac_211_cancelar_no_llama_a_la_api():
    api = ApiFalsa({})
    consulta, _ = pulsar(reservas.cancelar_reserva, contexto_de(api), "res:no")
    assert consulta.editados[-1][0] == textos.RESERVA_CANCELADA and api.llamadas == []


@pytest.mark.parametrize(
    ("codigo", "datos", "texto"),
    [
        pytest.param("franja_invalida", {"intervalo_min": 30, "apertura": "08:00"},
                     "❌ No es una hora de inicio válida; las franjas son cada 30 minutos desde las 8:00 a. m.", id="a"),
        pytest.param("fuera_de_horario", {"cierre": "17:00"},
                     "❌ El servicio terminaría después del cierre (5:00 p. m.).", id="b"),
        pytest.param("dia_cerrado", {}, "❌ El lavadero no atiende ese día.", id="c"),
        pytest.param("anticipacion", {"anticipacion_h": 1}, "❌ No cumple la anticipación mínima de 1 hora.", id="d"),
        pytest.param("horizonte", {"horizonte_d": 30}, "❌ Supera el horizonte de 30 días.", id="ac-205"),
        pytest.param("no_ofrecido", {}, "❌ El servicio ya no está disponible.", id="ac-201-c"),
    ],
)
def test_ac_230_motivo_del_rechazo_al_confirmar(codigo, datos, texto):
    api = ApiFalsa({RUTA_CREAR: _error(codigo, datos)})

    _, mensaje = pulsar(reservas.confirmar_reserva, contexto_de(api), DATA_SI)

    recibido, teclado = mensaje.enviados[-1]
    assert recibido.splitlines()[0] == texto
    assert recibido.splitlines()[1].startswith("👉")
    assert _callbacks(teclado) == ["res:s:10:7:5", "menu"]
    assert not _es_trato_de_tu(recibido) and _emojis_del_cuerpo(recibido) <= 2


def test_ac_230_rechazo_en_el_resumen_tambien_muestra_el_motivo():
    api = ApiFalsa({RUTA_RESUMEN: _error("dia_cerrado")})
    consulta, _ = pulsar(reservas.ver_resumen, contexto_de(api), DATA_HORA)
    assert consulta.editados[-1][0].startswith("❌ El lavadero no atiende ese día.")


def test_rf_211_el_cliente_ve_reservar_en_el_menu():
    assert "reservar" in teclados.OPCIONES_IMPLEMENTADAS
    teclado = teclados.teclado_menu(YO_CLIENTE["opciones"])
    assert _callbacks(teclado)[0] == "op:reservar"


def test_guia_de_estilo_resumen_y_confirmacion():
    for texto in (textos.resumen_reserva(RESUMEN), textos.reserva_confirmada(CREADA)):
        assert _emojis_del_cuerpo(texto) == 1 and not _es_trato_de_tu(texto)
        assert "puesto" not in texto.lower()  # BR-204
