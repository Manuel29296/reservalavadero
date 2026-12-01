"""HU-103 (SPEC-002 v1.1): parámetros de reserva del lavadero.

AC P1: AC-121 (a a i). AC-100 para cambiar parámetros: test_guardia_operaciones_administrador.py.
Datos ficticios; ids de Telegram de la serie 7000013xx.
"""

import pytest
from sqlalchemy import select

from app.persistencia.modelos import Lavadero, RegistroAuditoria
from tests.fabricas import crear_lavadero, crear_usuario, crear_vinculacion

pytestmark = pytest.mark.p1

INICIALES = {
    "intervalo_min": 30,
    "anticipacion_h": 1,
    "horizonte_d": 30,
    "plazo_h": 2,
    "max_reservas_activas": 3,
}


def _tg(telegram_id: int) -> dict[str, str]:
    return {"X-Telegram-Id": str(telegram_id)}


@pytest.fixture
def escenario(sesion, reloj):
    ahora = reloj.ahora()
    a = crear_lavadero(sesion, ahora, nombre="Lavadero El Sol", estado="En configuración")
    ana = crear_usuario(sesion, ahora, telegram_id=700001301, nombre="Ana Ríos")
    crear_vinculacion(sesion, ahora, ana.id, a.id, "administrador")
    ana.lavadero_elegido_id, ana.rol_elegido = a.id, "administrador"
    sesion.flush()
    return {"a": a, "ana": ana, "h": _tg(ana.telegram_id)}


def _parametros_en_base(sesion, lavadero_id) -> dict[str, int]:
    sesion.expire_all()
    lavadero = sesion.get(Lavadero, lavadero_id)
    return {nombre: getattr(lavadero, nombre) for nombre in INICIALES}


def _cambiar(cliente, escenario, cuerpo):
    return cliente.patch(f"/v1/lavaderos/{escenario['a'].id}/parametros", headers=escenario["h"], json=cuerpo)


def test_ac_121_a_un_lavadero_nuevo_tiene_los_valores_iniciales(cliente, sesion, reloj):
    """Se registra por la API (HU-003) y se consultan sus parámetros."""
    dora = crear_usuario(sesion, reloj.ahora(), telegram_id=700001302, nombre="Dora Gil")
    registro = cliente.post(
        "/v1/lavaderos",
        headers=_tg(dora.telegram_id),
        json={"nombre": "Lavadero Nuevo", "direccion": "Calle 9 # 9-09", "ciudad": "Manizales", "telefono": "3009998877"},
    )
    assert registro.status_code == 201, registro.text

    consulta = cliente.get(f"/v1/lavaderos/{registro.json()['id']}/configuracion", headers=_tg(dora.telegram_id))

    assert consulta.status_code == 200, consulta.text
    assert consulta.json()["parametros"] == INICIALES


@pytest.mark.parametrize(
    ("nombre", "aceptados", "rechazados"),
    [
        pytest.param("intervalo_min", [15, 60], [20], id="b-intervalo"),
        pytest.param("anticipacion_h", [0, 24], [25], id="c-anticipacion"),
        pytest.param("horizonte_d", [1, 90], [0, 91], id="d-horizonte"),
        pytest.param("plazo_h", [0, 48], [49], id="e-plazo"),
        pytest.param("max_reservas_activas", [1, 10], [0, 11], id="f-maximo"),
    ],
)
def test_ac_121_b_a_f_limites_de_cada_parametro(cliente, sesion, escenario, nombre, aceptados, rechazados):
    for valor in aceptados:
        respuesta = _cambiar(cliente, escenario, {nombre: valor})
        assert respuesta.status_code == 200, (valor, respuesta.text)
        assert _parametros_en_base(sesion, escenario["a"].id)[nombre] == valor
    antes = _parametros_en_base(sesion, escenario["a"].id)
    for valor in rechazados:
        respuesta = _cambiar(cliente, escenario, {nombre: valor})
        assert respuesta.status_code == 422, valor
        assert respuesta.json()["datos"]["campo"] == nombre
        assert respuesta.json()["datos"]["regla"] == "fuera_de_limite"
    assert _parametros_en_base(sesion, escenario["a"].id) == antes


@pytest.mark.parametrize(
    "cuerpo",
    [
        pytest.param({"anticipacion_h": 1.5}, id="anticipacion-1-5"),
        pytest.param({"anticipacion_h": "1,5"}, id="anticipacion-1-coma-5"),
        pytest.param({"horizonte_d": 2.5}, id="horizonte-2-5"),
        pytest.param({"plazo_h": "2,5"}, id="plazo-2-5"),
        pytest.param({"max_reservas_activas": "tres"}, id="maximo-no-numerico"),
    ],
)
def test_ac_121_g_valores_no_enteros_se_rechazan_sin_cambios(cliente, sesion, escenario, cuerpo):
    respuesta = _cambiar(cliente, escenario, cuerpo)

    assert respuesta.status_code == 422
    assert respuesta.json()["datos"]["regla"] == "no_entero"
    assert _parametros_en_base(sesion, escenario["a"].id) == INICIALES


def test_ac_121_g_un_valor_invalido_entre_varios_no_cambia_ninguno(cliente, sesion, escenario):
    respuesta = _cambiar(cliente, escenario, {"intervalo_min": 15, "plazo_h": 49})
    assert respuesta.status_code == 422
    assert _parametros_en_base(sesion, escenario["a"].id) == INICIALES


def test_ac_121_h_confirmacion_manual_se_rechaza_sin_cambios(cliente, sesion, escenario):
    respuesta = _cambiar(cliente, escenario, {"confirmacion_manual": True})

    assert respuesta.status_code == 422
    assert respuesta.json()["datos"]["campo"] == "confirmacion_manual"
    assert _parametros_en_base(sesion, escenario["a"].id) == INICIALES
    consulta = cliente.get(f"/v1/lavaderos/{escenario['a'].id}/configuracion", headers=escenario["h"]).json()
    assert set(consulta["parametros"]) == set(INICIALES)  # solo los cinco de BR-106


def test_ac_121_i_cambiar_un_parametro_no_pide_confirmacion_y_queda_auditado(cliente, sesion, escenario):
    respuesta = _cambiar(cliente, escenario, {"max_reservas_activas": "5"})

    assert respuesta.status_code == 200
    assert respuesta.json()["parametros"]["max_reservas_activas"] == 5
    registro = sesion.scalars(
        select(RegistroAuditoria).where(RegistroAuditoria.accion == "configuracion_cambiada")
    ).one()
    assert registro.responsable_id == escenario["ana"].id
    assert registro.datos == {"cambio": "parametros", "max_reservas_activas": 5}
