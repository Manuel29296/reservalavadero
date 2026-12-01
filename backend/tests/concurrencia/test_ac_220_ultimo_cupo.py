"""AC-220 (SPEC-003 v1.2, HU-202, HU-203, RNF-200, BR-210, CL-200): concurrencia, último cupo.

"Dado 1 puesto Activo sin reservas, cuando dos clientes confirman al mismo tiempo las 9:00 (servicio
de 60 minutos), entonces solo una reserva se crea y el otro cliente recibe el aviso de AC-218 y
puede elegir otra hora."

Contra PostgreSQL real, con dos hilos y conexiones propias (ARQ-001 12C), 10 repeticiones.
La prueba de control quita el bloqueo del lavadero (bandera de pruebas) y comprueba que entonces la
prueba detecta el problema: la restricción de exclusión rechaza la segunda reserva con un error de la
base en vez del aviso de cupo agotado (red de seguridad parcial de ADR-005).
Datos ficticios; ids de Telegram 7002200xx.
"""

import pytest
from sqlalchemy.exc import IntegrityError

from app.api.errores import ErrorDominio
from app.persistencia import bloqueos
from tests.api.test_hu200_disponibilidad import LUNES_7_00, bogota
from tests.concurrencia.conftest import contar_reservas, en_paralelo, invariantes, reservar

pytestmark = pytest.mark.p1
REPETICIONES = range(10)  # ARQ-001 12C: 10 repeticiones (aprobado con la v1.2)


@pytest.mark.parametrize("repeticion", REPETICIONES)
def test_ac_220_ultimo_cupo(motor, escenario_reservas, pausa, repeticion):
    e = escenario_reservas(LUNES_7_00, f"Lavadero Cupo {repeticion}", [700220001, 700220002], puestos=1)

    resultados, errores = en_paralelo(
        [lambda i=i: reservar(motor, LUNES_7_00, e, i, bogota(12, 7, 9)) for i in range(2)]
    )

    assert len(resultados) == 1, errores
    assert len(errores) == 1 and isinstance(errores[0], ErrorDominio)
    assert errores[0].codigo == "cupo_agotado"
    # El otro cliente puede elegir otra hora (AC-218 a).
    assert "2026-12-07T10:00:00-05:00" in errores[0].datos["horas_libres"]
    assert contar_reservas(motor, e["lavadero"]) == 1
    invariantes(motor, e["lavadero"])


def test_ac_220_control_sin_bloqueo_la_prueba_detecta_el_problema(motor, escenario_reservas, pausa, monkeypatch):
    monkeypatch.setattr(bloqueos, "bloquear_lavadero", lambda sesion, lavadero_id: True)
    e = escenario_reservas(LUNES_7_00, "Lavadero Cupo Control", [700220011, 700220012], puestos=1)

    resultados, errores = en_paralelo(
        [lambda i=i: reservar(motor, LUNES_7_00, e, i, bogota(12, 7, 9)) for i in range(2)]
    )

    # Sin el bloqueo, las dos leyeron el puesto libre: o hay sobrecupo, o la restricción de exclusión
    # lo detiene con un error de la base (no con el aviso de cupo agotado).
    sobrecupo = contar_reservas(motor, e["lavadero"]) > 1
    exclusion = any(isinstance(error, IntegrityError) for error in errores)
    assert sobrecupo or exclusion, (resultados, errores)
    assert not any(isinstance(error, ErrorDominio) for error in errores)
