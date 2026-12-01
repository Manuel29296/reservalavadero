"""HU-402 a HU-406 (SPEC-005 v1.4) en el bot: reportes y historial de un cliente.

AC verificados del lado del bot: AC-400 f (opción "Reportes" con los cinco reportes), AC-412 (muestra
el texto que arma la API con el rango), AC-414 (el rango va tal cual y el rechazo indica el motivo),
AC-426 (un botón por cliente) y AC-428 (historial de un cliente; sin reservas pasadas, mensaje claro).
API falsa; datos ficticios.
"""

import asyncio
from types import SimpleNamespace

import httpx

from bot import teclados, textos
from bot.handlers import reportes
from test_codigos import SOL, _callbacks
from test_hu100_horario import contexto_de, pulsar
from test_inicio import ApiFalsa, MensajeFalso, _usuario

YO_ADMIN = {"id": 1, "nombre": "Ana", "alias": None, "eleccion": {**SOL, "rol": "administrador"},
            "requiere_eleccion": False, "roles": [{**SOL, "rol": "administrador"}], "opciones": ["reportes"]}
RUTA_YO = ("GET", "/v1/yo")


def _comando(texto, api):
    mensaje = MensajeFalso()
    mensaje.text = texto
    update = SimpleNamespace(effective_user=_usuario(), effective_message=mensaje, callback_query=None)
    contexto = contexto_de(api)
    contexto.args = texto.split()[1:]
    asyncio.run(reportes.comando(update, contexto))
    return mensaje


def test_ac_400_f_opcion_reportes_con_los_cinco():
    api = ApiFalsa({RUTA_YO: httpx.Response(200, json=YO_ADMIN)})
    consulta, _ = pulsar(reportes.abrir, contexto_de(api), "op:reportes")
    texto, teclado = consulta.editados[-1]
    assert texto == textos.MENU_REPORTES
    assert _callbacks(teclado) == ["rp:estados", "rp:ingresos", "rp:servicios", "rp:ocupacion", "rp:clientes", "menu"]
    assert "reportes" in teclados.OPCIONES_IMPLEMENTADAS


def test_ac_412_el_comando_muestra_el_texto_de_la_api():
    cuerpo = {"tipo": "estados", "texto": "📊 Reservas por estado\nRango: 01/12/2026 a 31/12/2026\nConfirmada: 1"}
    api = ApiFalsa({RUTA_YO: httpx.Response(200, json=YO_ADMIN),
                    ("GET", "/v1/lavaderos/10/reportes/estados"): httpx.Response(200, json=cuerpo)})

    mensaje = _comando("/estados 01/12/2026 31/12/2026", api)

    assert mensaje.enviados[0][0] == cuerpo["texto"]


def test_ac_414_rango_invalido_indica_el_motivo():
    error = {"codigo": "rango_invalido", "mensaje": "", "datos": {"motivo": "se requieren dos fechas, inicial y final"}}
    api = ApiFalsa({RUTA_YO: httpx.Response(200, json=YO_ADMIN),
                    ("GET", "/v1/lavaderos/10/reportes/estados"): httpx.Response(422, json=error)})

    mensaje = _comando("/estados 01/12/2026", api)

    assert mensaje.enviados[0][0].splitlines()[0] == "❌ Rango no válido: se requieren dos fechas, inicial y final."


def test_ac_426_clientes_con_un_boton_por_cliente():
    cuerpo = {"tipo": "clientes", "texto": "👥 Clientes", "clientes": [{"id": 4, "nombre": "Carlos Mejía"}], "hay_mas": False}
    api = ApiFalsa({RUTA_YO: httpx.Response(200, json=YO_ADMIN),
                    ("GET", "/v1/lavaderos/10/reportes/clientes"): httpx.Response(200, json=cuerpo)})

    _, mensaje = pulsar(reportes.boton_reporte, contexto_de(api), "rp:clientes")

    assert _callbacks(mensaje.enviados[0][1]) == ["hc:10:4:1", "menu"]


def test_ac_428_historial_de_un_cliente_y_sin_reservas_pasadas():
    r = {"id": 1, "servicio": "Lavado básico", "tipo_vehiculo": "Automóvil", "fecha": "2026-12-01",
         "inicio": "2026-12-01T09:00:00-05:00", "fin": "2026-12-01T10:00:00-05:00", "precio": 30000,
         "estado": "Finalizada", "estado_visible": "Finalizada", "cancelado_por": None}
    cuerpo = {"cliente_id": 4, "cliente": "Carlos Mejía", "pagina": 1, "total": 1, "hay_mas": False,
              "lavaderos": [{"lavadero_id": 10, "lavadero": "Lavadero El Sol", "reservas": [r]}]}
    api = ApiFalsa({("GET", "/v1/lavaderos/10/clientes/4/historial"): httpx.Response(200, json=cuerpo)})
    _, mensaje = pulsar(reportes.historial_cliente, contexto_de(api), "hc:10:4:1")
    assert mensaje.enviados[0][0].splitlines()[0] == "🧾 Historial de Carlos Mejía (página 1):"

    vacio = {**cuerpo, "cliente": "Hernán Ruiz", "total": 0, "lavaderos": []}
    api = ApiFalsa({("GET", "/v1/lavaderos/10/clientes/4/historial"): httpx.Response(200, json=vacio)})
    _, mensaje = pulsar(reportes.historial_cliente, contexto_de(api), "hc:10:4:1")
    assert mensaje.enviados[0][0] == "🧾 Hernán Ruiz no tiene reservas pasadas ni canceladas en el lavadero."
