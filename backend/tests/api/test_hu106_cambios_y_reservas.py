"""HU-106 (SPEC-002 v1.1): los cambios de configuración no dejan reservas futuras en sobrecupo,
superpuestas o fuera de horario.

AC P1: AC-109, AC-110, AC-117 y AC-128.
- AC-109: regla pura en tests/unit/test_disponibilidad_capacidad.py; aquí, la respuesta completa
  de la API al desactivar un puesto, con la fuente de reservas reemplazada (DEC-552).
- AC-117 y AC-128: tests/api/test_hu100_datos_y_horario.py y tests/unit/test_disponibilidad_horario.py.
- Con reservas reales (tabla reserva) y la concurrencia de AC-110 (contra PostgreSQL real, ARQ-001
  12C) se activan en el Inc 3 (DEC-553): aquí quedan omitidas con su motivo.
Datos ficticios; ids de Telegram de la serie 7000016xx.
"""

from datetime import datetime

import pytest

from app.dominio.disponibilidad import IntervaloReserva
from app.persistencia.modelos import Puesto
from app.persistencia.repositorios import configuracion as repositorio
from app.reloj import ZONA_BOGOTA
from tests.fabricas import crear_lavadero, crear_puesto, crear_usuario, crear_vinculacion

pytestmark = pytest.mark.p1

MOTIVO_INC_3 = "Se activa en el Inc 3: necesita reservas reales de la tabla reserva (DEC-553)"
MOTIVO_AC_110 = (
    "Se activa en el Inc 3: concurrencia entre desactivar un puesto y crear una reserva contra "
    "PostgreSQL real (ARQ-001 12C); la reserva aún no existe (DEC-553)"
)


def _tg(telegram_id: int) -> dict[str, str]:
    return {"X-Telegram-Id": str(telegram_id)}


def _r(rid: int, dia: int, hora: int, minuto: int, hora_fin: int, minuto_fin: int = 0) -> IntervaloReserva:
    return IntervaloReserva(
        rid,
        datetime(2026, 12, dia, hora, minuto, tzinfo=ZONA_BOGOTA),
        datetime(2026, 12, dia, hora_fin, minuto_fin, tzinfo=ZONA_BOGOTA),
    )


@pytest.fixture
def escenario(sesion, reloj):
    """Lavadero A Activo con 2 puestos Activos; Ana lo administra."""
    ahora = reloj.ahora()
    a = crear_lavadero(sesion, ahora, nombre="Lavadero El Sol")
    ana = crear_usuario(sesion, ahora, telegram_id=700001601, nombre="Ana Ríos")
    crear_vinculacion(sesion, ahora, ana.id, a.id, "administrador")
    ana.lavadero_elegido_id, ana.rol_elegido = a.id, "administrador"
    p1 = crear_puesto(sesion, ahora, a.id, "Puesto 1")
    p2 = crear_puesto(sesion, ahora, a.id, "Puesto 2")
    return {"a": a, "ana": ana, "p1": p1, "p2": p2}


def _desactivar_p1(cliente, monkeypatch, escenario, reservas):
    # DEC-552: hasta el Inc 3 la fuente de reservas futuras se reemplaza en la prueba.
    monkeypatch.setattr(repositorio, "reservas_futuras_activas", lambda *_: reservas)
    return cliente.post(
        f"/v1/lavaderos/{escenario['a'].id}/puestos/{escenario['p1'].id}/desactivacion",
        headers=_tg(escenario["ana"].telegram_id),
    )


def _estados(sesion, escenario) -> list[str]:
    sesion.expire_all()
    return [sesion.get(Puesto, escenario[p].id).estado for p in ("p1", "p2")]


def test_ac_109_a_dos_reservas_que_se_cruzan_rechaza_informa_1_y_lista_las_2(cliente, sesion, monkeypatch, escenario):
    respuesta = _desactivar_p1(cliente, monkeypatch, escenario, [_r(1, 7, 9, 0, 10), _r(2, 7, 9, 30, 10, 30)])

    assert respuesta.status_code == 409
    assert respuesta.json()["codigo"] == "cambio_rechazado"
    assert respuesta.json()["datos"] == {
        "motivo": "capacidad",
        "cantidad": 1,
        "reservas": [{"inicio": "2026-12-07T09:00:00-05:00"}, {"inicio": "2026-12-07T09:30:00-05:00"}],
    }
    assert _estados(sesion, escenario) == ["Activo", "Activo"]


@pytest.mark.parametrize(
    "reservas",
    [
        pytest.param([_r(1, 7, 9, 0, 10)], id="b-una-reserva"),
        pytest.param([_r(1, 7, 9, 0, 10), _r(2, 7, 10, 0, 11)], id="c-seguidas-sin-cruce"),
    ],
)
def test_ac_109_b_c_sin_sobrecupo_el_puesto_queda_inactivo(cliente, sesion, monkeypatch, escenario, reservas):
    respuesta = _desactivar_p1(cliente, monkeypatch, escenario, reservas)

    assert respuesta.status_code == 200, respuesta.text
    assert _estados(sesion, escenario) == ["Inactivo", "Activo"]


def test_ac_109_d_dos_cruces_informa_2_y_lista_las_4(cliente, sesion, monkeypatch, escenario):
    reservas = [_r(1, 7, 9, 0, 10), _r(2, 7, 9, 30, 10, 30), _r(3, 8, 14, 0, 15), _r(4, 8, 14, 30, 15, 30)]

    respuesta = _desactivar_p1(cliente, monkeypatch, escenario, reservas)

    assert respuesta.status_code == 409
    datos = respuesta.json()["datos"]
    assert datos["cantidad"] == 2
    assert [r["inicio"] for r in datos["reservas"]] == [
        "2026-12-07T09:00:00-05:00",
        "2026-12-07T09:30:00-05:00",
        "2026-12-08T14:00:00-05:00",
        "2026-12-08T14:30:00-05:00",
    ]
    assert _estados(sesion, escenario) == ["Activo", "Activo"]


def test_dec_552_sin_reservas_en_el_inc_2_la_fuente_esta_vacia(sesion, escenario, reloj):
    assert repositorio.reservas_futuras_activas(sesion, escenario["a"].id, reloj.ahora()) == []


@pytest.mark.skip(reason=MOTIVO_INC_3)
def test_ac_109_con_reservas_reales_de_la_tabla_reserva():
    """Repite AC-109 a, b, c y d creando las reservas en la tabla reserva (Inc 3)."""


@pytest.mark.skip(reason=MOTIVO_AC_110)
def test_ac_110_desactivar_puesto_y_reservar_al_mismo_tiempo():
    """2 puestos, 1 reserva de 9:00 a 10:00; al mismo tiempo se desactiva un puesto y se intenta
    otra reserva de 9:00 a 10:00: se acepta una de las dos (tests/concurrencia, Inc 3)."""
