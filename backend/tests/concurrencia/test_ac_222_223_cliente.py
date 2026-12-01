"""HU-204 (SPEC-003 v1.2, RNF-200, BR-208, BR-209; CL-204, CL-205): máximo por cliente y solicitud
idéntica con solicitudes simultáneas del mismo cliente.

- AC-222: máximo 3 y 2 activas; dos solicitudes distintas a la vez: solo una se acepta y la otra
  se rechaza indicando el máximo.
- AC-223: dos solicitudes idénticas a la vez: una sola reserva; la otra recibe "ya tienes esa reserva".
- Control: sin el bloqueo del lavadero, el cliente queda con más reservas activas que el máximo.
Contra PostgreSQL real, con hilos y conexiones propias (ARQ-001 12C), 10 repeticiones.
Datos ficticios; ids de Telegram 7002220xx y 7002230xx.
"""

import pytest

from app.persistencia import bloqueos
from tests.api.test_hu200_disponibilidad import LUNES_7_00, bogota
from tests.concurrencia.conftest import codigos, contar_reservas, en_paralelo, invariantes, reservar

pytestmark = pytest.mark.p1
REPETICIONES = range(10)
DOS_ACTIVAS = [(0, bogota(12, 8, 9), 60), (0, bogota(12, 9, 9), 60)]  # del (único) cliente


@pytest.mark.parametrize("repeticion", REPETICIONES)
def test_ac_222_maximo_por_cliente(motor, escenario_reservas, pausa, repeticion):
    e = escenario_reservas(LUNES_7_00, f"Lavadero Maximo {repeticion}", [700222001], dadas=DOS_ACTIVAS)
    cliente = e["clientes"][0]

    resultados, errores = en_paralelo(
        [
            lambda: reservar(motor, LUNES_7_00, e, 0, bogota(12, 10, 9)),
            lambda: reservar(motor, LUNES_7_00, e, 0, bogota(12, 11, 14)),
        ]
    )

    assert len(resultados) == 1, errores
    assert codigos(errores) == ["maximo_alcanzado"]
    assert errores[0].datos == {"maximo": 3}
    assert contar_reservas(motor, e["lavadero"], cliente) == 3
    invariantes(motor, e["lavadero"])


@pytest.mark.parametrize("repeticion", REPETICIONES)
def test_ac_223_solicitud_identica(motor, escenario_reservas, pausa, repeticion):
    e = escenario_reservas(LUNES_7_00, f"Lavadero Identica {repeticion}", [700223001])

    resultados, errores = en_paralelo([lambda: reservar(motor, LUNES_7_00, e, 0, bogota(12, 9, 9))] * 2)

    assert len(resultados) == 1, errores
    assert codigos(errores) == ["ya_tienes_esa_reserva"]
    assert contar_reservas(motor, e["lavadero"], e["clientes"][0]) == 1


def test_ac_222_control_sin_bloqueo_se_pasa_el_maximo(motor, escenario_reservas, pausa, monkeypatch):
    monkeypatch.setattr(bloqueos, "bloquear_lavadero", lambda sesion, lavadero_id: True)
    e = escenario_reservas(LUNES_7_00, "Lavadero Maximo Control", [700222011], dadas=DOS_ACTIVAS)

    en_paralelo(
        [
            lambda: reservar(motor, LUNES_7_00, e, 0, bogota(12, 10, 9)),
            lambda: reservar(motor, LUNES_7_00, e, 0, bogota(12, 11, 14)),
        ]
    )

    # Sin bloqueo las dos leyeron 2 activas y ambas se crearon: 4 activas con máximo 3.
    assert contar_reservas(motor, e["lavadero"], e["clientes"][0]) == 4
