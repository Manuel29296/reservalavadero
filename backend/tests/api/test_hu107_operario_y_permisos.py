"""HU-107 (SPEC-002 v1.1): el operario consulta sin modificar, y ninguna operación de configuración
se ejecuta sin permiso.

AC P1: AC-100 (todas las operaciones de configuración de SPEC-002 × todos los actores de AC-100,
enviadas directamente al backend: 403 con el mensaje de BR-002, sin cambios y sin datos de A).
Prueba mínima P2 de lógica implementada (DEC-554): AC-123 (consulta del operario).
Las operaciones se leen de app/api/operaciones.py; las de configuración son las rutas de SPEC-002.
Datos ficticios; ids de Telegram de la serie 7000017xx.
"""

from datetime import time

import pytest

from app.api import operaciones
from tests.api.test_guardia_operaciones_administrador import (
    CUERPOS_DE_EJEMPLO,
    MENSAJE_BR_002,
    _foto_de_la_base,
    _ruta_con_valores,
)
from tests.fabricas import (
    crear_asociacion,
    crear_horario,
    crear_lavadero,
    crear_puesto,
    crear_servicio,
    crear_tarifa,
    crear_tipo_vehiculo,
    crear_usuario,
    crear_vinculacion,
)

pytestmark = pytest.mark.p1

_SEGMENTOS_SPEC_002 = ("horario", "puestos", "tipos-vehiculo", "servicios", "tarifas", "parametros", "activacion")
# AC-100: editar datos, horario, crear o desactivar puesto, servicio o tipo, duración o tarifa,
# parámetros y activar (más reactivar, que también es configuración).
OPERACIONES_CONFIGURACION = [
    (metodo, ruta)
    for metodo, ruta in operaciones.operaciones_de_administrador()
    if (metodo, ruta) == ("PATCH", "/v1/lavaderos/{lavadero_id}")
    or any(f"/{segmento}" in ruta for segmento in _SEGMENTOS_SPEC_002)
]


def _tg(telegram_id: int) -> dict[str, str]:
    return {"X-Telegram-Id": str(telegram_id)}


def _elegir(sesion, usuario, lavadero_id, rol) -> None:
    usuario.lavadero_elegido_id, usuario.rol_elegido = lavadero_id, rol
    sesion.flush()


@pytest.fixture
def escenario(sesion, reloj):
    """A En configuración con configuración completa; Ana la administra y es cliente de B.
    Beto opera A; Carlos es cliente de A; Bruno administra B; Pía no tiene rol."""
    ahora = reloj.ahora()
    a = crear_lavadero(sesion, ahora, nombre="Lavadero El Sol", estado="En configuración")
    b = crear_lavadero(sesion, ahora, nombre="Lavadero La Luna", direccion="Calle 2 # 2-02")
    p1 = crear_puesto(sesion, ahora, a.id, "Puesto Norte")
    crear_puesto(sesion, ahora, a.id, "Puesto Sur", estado="Inactivo")
    crear_horario(sesion, a.id, 0, time(8), time(17))
    auto = crear_tipo_vehiculo(sesion, a.id, "Automóvil")
    basico = crear_servicio(sesion, a.id, "Lavado básico")
    crear_tarifa(sesion, a.id, basico.id, auto.id, 45, 30000)

    ana = crear_usuario(sesion, ahora, telegram_id=700001701, nombre="Ana Ríos")
    crear_vinculacion(sesion, ahora, ana.id, a.id, "administrador")
    crear_asociacion(sesion, ahora, ana.id, b.id)
    beto = crear_usuario(sesion, ahora, telegram_id=700001702, nombre="Beto Pérez")
    crear_vinculacion(sesion, ahora, beto.id, a.id, "operario")
    _elegir(sesion, beto, a.id, "operario")
    carlos = crear_usuario(sesion, ahora, telegram_id=700001703, nombre="Carlos Mejía")
    crear_asociacion(sesion, ahora, carlos.id, a.id)
    _elegir(sesion, carlos, a.id, "cliente")
    bruno = crear_usuario(sesion, ahora, telegram_id=700001704, nombre="Bruno Toro")
    crear_vinculacion(sesion, ahora, bruno.id, b.id, "administrador")
    _elegir(sesion, bruno, b.id, "administrador")
    pia = crear_usuario(sesion, ahora, telegram_id=700001705, nombre="Pía Salas")
    return {
        "a": a, "b": b, "ana": ana, "beto": beto, "carlos": carlos, "bruno": bruno, "pia": pia,
        "parametros": {"lavadero_id": a.id, "puesto_id": p1.id, "tipo_id": auto.id, "servicio_id": basico.id},
    }


# AC-100: persona sin rol, cliente de A, operario de A, administrador de otro lavadero y el
# administrador de A con otro lavadero o con otro rol elegido.
ACTORES = [
    pytest.param("pia", None, id="sin-rol"),
    pytest.param("carlos", None, id="cliente-de-a"),
    pytest.param("beto", None, id="operario-de-a"),
    pytest.param("bruno", None, id="administrador-de-otro-lavadero"),
    pytest.param("ana", "otro-lavadero", id="administrador-de-a-con-otro-lavadero-elegido"),
]


def test_ac_100_estan_todas_las_operaciones_de_configuracion():
    # datos, horario, 3 de puestos, 3 de tipos, 3 de servicios, tarifa, parámetros y activación
    assert len(OPERACIONES_CONFIGURACION) == 14


@pytest.mark.parametrize(("metodo", "plantilla"), OPERACIONES_CONFIGURACION)
@pytest.mark.parametrize(("quien", "eleccion"), ACTORES)
def test_ac_100_operacion_de_configuracion_sin_permiso_se_rechaza_sin_cambios(
    cliente, sesion, escenario, metodo, plantilla, quien, eleccion
):
    usuario = escenario[quien]
    if eleccion == "otro-lavadero":
        _elegir(sesion, usuario, escenario["b"].id, "cliente")
    antes = _foto_de_la_base(sesion)

    respuesta = cliente.request(
        metodo,
        _ruta_con_valores(plantilla, escenario["parametros"]),
        headers=_tg(usuario.telegram_id),
        json=CUERPOS_DE_EJEMPLO.get((metodo, plantilla)),
    )

    assert respuesta.status_code == 403, f"{metodo} {plantilla}: {respuesta.text}"
    cuerpo = respuesta.json()
    assert cuerpo["mensaje"].startswith(MENSAJE_BR_002)
    assert cuerpo["datos"] == {}
    for dato in ("Lavadero El Sol", escenario["a"].codigo_publico, "Lavado básico", "Puesto Norte", "Automóvil"):
        assert dato not in respuesta.text
    sesion.expire_all()
    assert _foto_de_la_base(sesion) == antes


# ---------------------------------------------------------------- lógica P2 implementada (DEC-554)


@pytest.mark.p2
def test_ac_123_el_operario_ve_servicios_duraciones_horario_y_puestos_activos(cliente, escenario):
    respuesta = cliente.get(
        f"/v1/lavaderos/{escenario['a'].id}/configuracion", headers=_tg(escenario["beto"].telegram_id)
    )

    assert respuesta.status_code == 200, respuesta.text
    cuerpo = respuesta.json()
    assert cuerpo["rol"] == "operario"
    assert cuerpo["ofertas"] == [
        {"servicio_id": escenario["parametros"]["servicio_id"], "servicio": "Lavado básico",
         "tipo_vehiculo_id": escenario["parametros"]["tipo_id"], "tipo_vehiculo": "Automóvil", "duracion_min": 45}
    ]  # sin tarifas (DEC-109)
    assert cuerpo["puestos"] == [{"id": escenario["parametros"]["puesto_id"], "nombre": "Puesto Norte"}]
    assert cuerpo["horario"][0]["atiende"] is True
    assert "parametros" not in cuerpo and "telefono" not in respuesta.text


@pytest.mark.p2
def test_ac_123_el_menu_del_operario_ofrece_consultar_y_nada_de_configurar(cliente, escenario):
    opciones = cliente.get("/v1/yo", headers=_tg(escenario["beto"].telegram_id)).json()["opciones"]
    assert opciones[:2] == ["agenda", "ver_servicios_horario"]  # SPEC-004 RF-309: la agenda primero
    assert not {"horario_atencion", "puestos", "servicios_tarifas", "parametros_reserva"} & set(opciones)
