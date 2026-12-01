"""AC-200 (SPEC-003 v1.2, BR-200, RF-210, RF-211, RNF-201): solo el cliente de A, con A y el rol
cliente elegidos, consulta disponibilidad y reserva en A, por el bot o directamente en el backend.

- La lista de operaciones del cliente sale de app/api/operaciones.py (DEC-548): cada una se envía
  con los usuarios de los ejemplos a, b, c, d y e, y debe responder 403 con el mensaje de BR-002,
  sin datos ajenos y sin cambiar ninguna fila.
- f: el operario de A asociado como cliente, con el rol cliente elegido (BR-018 de SPEC-001), sí pasa.
- g: el cliente y el operario de A no desactivan un puesto de A; lo cubre
  test_guardia_operaciones_administrador.py (todas las operaciones de administrador, también
  POST .../puestos/{puesto_id}/desactivacion, con el cliente y el operario de A).
- h: con el rol operario o administrador elegido, el menú no muestra reservar.
Datos ficticios; ids de Telegram de la serie 7000201xx.
"""

import pytest

from app.api import operaciones
from app.servicios import permisos
from tests.api.test_guardia_operaciones_administrador import _foto_de_la_base, _ruta_con_valores
from tests.api.test_hu200_disponibilidad import LUNES_7_00, bogota
from tests.fabricas import (
    crear_asociacion,
    crear_cliente,
    crear_lavadero_con_oferta,
    crear_reserva,
    crear_usuario,
    crear_vinculacion,
)

pytestmark = pytest.mark.p1

MENSAJE_BR_002 = "No tiene permiso para esa operación."
OPERACIONES_CLIENTE = operaciones.operaciones_de_cliente()
# Datos de ejemplo de cada operación del cliente (sin ellos, la validación respondería 422).
EJEMPLOS: dict[tuple[str, str], dict] = {
    ("GET", "/v1/lavaderos/{lavadero_id}/disponibilidad"): {
        "params": {"servicio_id": "{servicio_id}", "tipo_vehiculo_id": "{tipo_id}", "fecha": "2026-12-07"}
    },
    ("POST", "/v1/lavaderos/{lavadero_id}/reservas/resumen"): {
        "json": {"servicio_id": "{servicio_id}", "tipo_vehiculo_id": "{tipo_id}", "inicio": "2026-12-07T09:00:00-05:00"}
    },
    ("POST", "/v1/lavaderos/{lavadero_id}/reservas"): {
        "json": {"servicio_id": "{servicio_id}", "tipo_vehiculo_id": "{tipo_id}", "inicio": "2026-12-07T09:00:00-05:00"}
    },
    # SPEC-004 AC-300 a, b y c: cancelar y modificar (la reserva {reserva_id} es de Carla en A).
    ("POST", "/v1/lavaderos/{lavadero_id}/reservas/{reserva_id}/cancelacion"): {"json": {"version_esperada": 1}},
    ("POST", "/v1/lavaderos/{lavadero_id}/reservas/{reserva_id}/modificacion"): {
        "json": {"version_esperada": 1, "nuevo_inicio": "2026-12-10T14:00:00-05:00"}
    },
}


def _tg(usuario) -> dict[str, str]:
    return {"X-Telegram-Id": str(usuario.telegram_id)}


def _elegir(sesion, usuario, lavadero_id, rol) -> None:
    usuario.lavadero_elegido_id, usuario.rol_elegido = lavadero_id, rol
    sesion.flush()


@pytest.fixture
def escenario(sesion, reloj):
    reloj.fijar(LUNES_7_00)
    ahora = reloj.ahora()
    a = crear_lavadero_con_oferta(sesion, ahora)
    b = crear_lavadero_con_oferta(sesion, ahora, nombre="Lavadero La Peña", direccion="Carrera 23 # 60-15")
    la, lb = a["lavadero"].id, b["lavadero"].id

    pia = crear_usuario(sesion, ahora, 700020101, nombre="Pía Salas")  # a) sin rol
    beto = crear_usuario(sesion, ahora, 700020102, nombre="Beto Pérez")  # b) operario de A
    crear_vinculacion(sesion, ahora, beto.id, la, "operario")
    _elegir(sesion, beto, la, "operario")
    bruno = crear_cliente(sesion, ahora, 700020103, lb, "Bruno Toro")  # c) cliente solo de B
    ana = crear_usuario(sesion, ahora, 700020104, nombre="Ana Ríos")  # d) administradora de A
    crear_vinculacion(sesion, ahora, ana.id, la, "administrador")
    crear_asociacion(sesion, ahora, ana.id, la)
    _elegir(sesion, ana, la, "administrador")
    carlos = crear_cliente(sesion, ahora, 700020105, la, "Carlos Mejía")  # e) cliente de A y de B
    crear_asociacion(sesion, ahora, carlos.id, lb)
    _elegir(sesion, carlos, lb, "cliente")
    carla = crear_usuario(sesion, ahora, 700020106, nombre="Carla Mora")  # f) operaria y cliente de A
    crear_vinculacion(sesion, ahora, carla.id, la, "operario")
    crear_asociacion(sesion, ahora, carla.id, la)
    _elegir(sesion, carla, la, "cliente")
    reserva = crear_reserva(  # SPEC-004: reserva futura de Carla en A, dentro del plazo
        sesion, ahora, lavadero_id=la, cliente_id=carla.id, servicio_id=a["servicio"].id,
        tipo_vehiculo_id=a["tipo"].id, puesto_id=a["puestos"][0].id, inicio=bogota(12, 9, 10),
    )
    return {
        "a": a["lavadero"], "b": b["lavadero"], "pia": pia, "beto": beto, "bruno": bruno, "ana": ana,
        "carlos": carlos, "carla": carla,
        "parametros": {"lavadero_id": la, "servicio_id": a["servicio"].id, "tipo_id": a["tipo"].id,
                       "reserva_id": reserva.id},
    }


def _solicitud(cliente, escenario, metodo, plantilla, usuario_o_tg):
    valores = escenario["parametros"]
    ejemplo = EJEMPLOS.get((metodo, plantilla), {})
    rellenar = lambda d: {k: (int(_ruta_con_valores(v, valores)) if isinstance(v, str) and v.startswith("{") else v)
                          for k, v in d.items()}
    cabeceras = usuario_o_tg if isinstance(usuario_o_tg, dict) else _tg(usuario_o_tg)
    return cliente.request(
        metodo, _ruta_con_valores(plantilla, valores), headers=cabeceras,
        params=rellenar(ejemplo["params"]) if "params" in ejemplo else None,
        json=rellenar(ejemplo["json"]) if "json" in ejemplo else None,
    )


def test_rnf_201_hay_operaciones_de_cliente_para_probar():
    assert ("GET", "/v1/lavaderos/{lavadero_id}/disponibilidad") in OPERACIONES_CLIENTE


@pytest.mark.parametrize(("metodo", "plantilla"), OPERACIONES_CLIENTE)
@pytest.mark.parametrize(
    "quien",
    [
        pytest.param("pia", id="a-persona-sin-rol"),
        pytest.param("beto", id="b-operario-de-a-con-rol-operario"),
        pytest.param("bruno", id="c-cliente-solo-de-b"),
        pytest.param("ana", id="d-administradora-de-a-con-rol-administrador"),
        pytest.param("carlos", id="e-cliente-de-a-con-b-elegido"),
    ],
)
def test_ac_200_cada_operacion_del_cliente_rechaza_sin_cambios(cliente, sesion, escenario, metodo, plantilla, quien):
    antes = _foto_de_la_base(sesion)

    respuesta = _solicitud(cliente, escenario, metodo, plantilla, escenario[quien])

    assert respuesta.status_code == 403, f"{metodo} {plantilla} no pasó por la guardia"
    cuerpo = respuesta.json()
    assert cuerpo["codigo"] == "sin_permiso"
    assert cuerpo["mensaje"] == MENSAJE_BR_002
    assert cuerpo["datos"] == {}
    assert escenario["a"].nombre not in respuesta.text and escenario["b"].nombre not in respuesta.text
    sesion.expire_all()
    assert _foto_de_la_base(sesion) == antes


@pytest.mark.parametrize(("metodo", "plantilla"), OPERACIONES_CLIENTE)
def test_ac_200_persona_sin_registrar_recibe_el_aviso_sin_cambios(cliente, sesion, escenario, metodo, plantilla):
    antes = _foto_de_la_base(sesion)
    respuesta = _solicitud(cliente, escenario, metodo, plantilla, {"X-Telegram-Id": "700020199"})
    assert respuesta.status_code == 403 and respuesta.json()["codigo"] == "aviso_requerido"
    sesion.expire_all()
    assert _foto_de_la_base(sesion) == antes


@pytest.mark.parametrize(("metodo", "plantilla"), OPERACIONES_CLIENTE)
def test_ac_200_f_operaria_de_a_con_rol_cliente_si_pasa_la_guardia(
    cliente, escenario, monkeypatch, metodo, plantilla
):
    """Control positivo: pasa la guardia, y la guardia se llamó con A y el rol cliente."""
    llamadas: list[tuple[int, str]] = []
    original = permisos.autorizar

    def espia(sesion_, usuario_, lavadero_id, rol_requerido):
        llamadas.append((lavadero_id, rol_requerido))
        return original(sesion_, usuario_, lavadero_id, rol_requerido)

    monkeypatch.setattr(permisos, "autorizar", espia)

    respuesta = _solicitud(cliente, escenario, metodo, plantilla, escenario["carla"])

    assert respuesta.status_code < 300, respuesta.text
    assert (escenario["a"].id, "cliente") in llamadas


@pytest.mark.parametrize("quien", ["beto", "ana"])
def test_ac_200_h_con_rol_operario_o_administrador_el_menu_no_ofrece_reservar(cliente, escenario, quien):
    opciones = cliente.get("/v1/yo", headers=_tg(escenario[quien])).json()["opciones"]
    assert "reservar" not in opciones


def test_rf_211_con_el_rol_cliente_elegido_el_menu_ofrece_reservar(cliente, escenario):
    opciones = cliente.get("/v1/yo", headers=_tg(escenario["carla"])).json()["opciones"]
    assert opciones[0] == "reservar"
