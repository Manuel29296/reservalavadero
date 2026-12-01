"""HU-206 (SPEC-003 v1.2, RNF-200, CL-209): AC-234 (= AC-110 de SPEC-002, DEC-553).

2 puestos Activos y 1 reserva de 9:00 a 10:00; al mismo tiempo el administrador desactiva el segundo
puesto y un cliente reserva de 9:00 a 10:00: solo una operación se acepta y nunca hay 2 reservas
simultáneas con 1 puesto Activo. Contra PostgreSQL real, con hilos y conexiones propias (ARQ-001 12C),
10 repeticiones. Datos ficticios; ids de Telegram 7002340xx.
"""

import pytest
from sqlalchemy.orm import Session

from app.persistencia.modelos import Usuario
from app.reloj import RelojFijo
from app.servicios.configuracion import desactivar_puesto
from tests.api.test_hu200_disponibilidad import LUNES_7_00, bogota
from tests.concurrencia.conftest import codigos, contar_reservas, en_paralelo, invariantes, reservar
from tests.fabricas import crear_vinculacion

pytestmark = pytest.mark.p1
REPETICIONES = range(10)


def _desactivar(motor, e: dict, admin_id: int):
    with Session(motor) as sesion:
        usuario = sesion.get(Usuario, admin_id)
        return desactivar_puesto(
            sesion, RelojFijo(LUNES_7_00), usuario, lavadero_id=e["lavadero"], puesto_id=e["puestos"][1]
        )


@pytest.mark.parametrize("repeticion", REPETICIONES)
def test_ac_234_desactivar_y_reservar(motor, escenario_reservas, pausa, repeticion):
    # El administrador se registra con el mismo prefijo de ids para que el escenario lo borre.
    e = escenario_reservas(
        LUNES_7_00, f"Lavadero Desactivar {repeticion}", [700234001 + 10 * repeticion, 700234002 + 10 * repeticion],
        dadas=[(0, bogota(12, 7, 9), 60, 1)],
    )
    admin_id = e["clientes"][1]  # el dueño de la reserva dada también administra (otro rol)
    with Session(motor) as sesion:
        ana = sesion.get(Usuario, admin_id)
        crear_vinculacion(sesion, LUNES_7_00, ana.id, e["lavadero"], "administrador")
        ana.lavadero_elegido_id, ana.rol_elegido = e["lavadero"], "administrador"
        sesion.commit()

    resultados, errores = en_paralelo(
        [
            lambda: _desactivar(motor, e, admin_id),
            lambda: reservar(motor, LUNES_7_00, e, 0, bogota(12, 7, 9)),
        ]
    )

    assert len(resultados) == 1, errores
    assert codigos(errores) in (["cupo_agotado"], ["cambio_rechazado"])
    reservas = contar_reservas(motor, e["lavadero"])
    assert reservas == (1 if codigos(errores) == ["cupo_agotado"] else 2)
    invariantes(motor, e["lavadero"])
