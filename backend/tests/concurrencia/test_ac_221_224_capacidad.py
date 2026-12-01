"""HU-203 (SPEC-003 v1.2, RNF-200, BR-203, BR-205, BR-210; CL-200, CL-206): ninguna reserva se
superpone ni excede los puestos Activos, ni siquiera con solicitudes simultáneas.

- AC-221 a y b: tres clientes piden al mismo tiempo la misma hora con 2 puestos Activos.
- AC-224: dos clientes piden al mismo tiempo una hora que solo cabe reacomodando.
- Red de seguridad de la base (ADR-005, 12A): la restricción de exclusión diferible impide dos
  reservas superpuestas en un puesto al confirmar la transacción, y deja intercambiar puestos dentro
  de ella (reacomodo).
Contra PostgreSQL real, con hilos y conexiones propias (ARQ-001 12C), 10 repeticiones cada una.
Datos ficticios; ids de Telegram 7002210xx y 7002240xx.
"""

import pytest
from sqlalchemy import update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.errores import ErrorDominio
from app.persistencia.modelos import Reserva
from tests.api.test_hu200_disponibilidad import LUNES_7_00, bogota
from tests.concurrencia.conftest import codigos, contar_reservas, en_paralelo, invariantes, puesto_de, reservar
from tests.fabricas import crear_reserva as crear_reserva_dada

pytestmark = pytest.mark.p1
REPETICIONES = range(10)
TRES_CLIENTES = [700221001, 700221002, 700221003, 700221004]  # el cuarto es dueño de las reservas dadas


@pytest.mark.parametrize("repeticion", REPETICIONES)
@pytest.mark.parametrize(
    ("dadas", "creadas"),
    [
        pytest.param([], 2, id="a-sin-reservas"),
        pytest.param([(0, bogota(12, 7, 9), 60)], 1, id="b-con-una-reserva"),
    ],
)
def test_ac_221_varios_solicitantes(motor, escenario_reservas, pausa, dadas, creadas, repeticion):
    e = escenario_reservas(LUNES_7_00, f"Lavadero Varios {len(dadas)} {repeticion}", TRES_CLIENTES, dadas=dadas)

    resultados, errores = en_paralelo(
        [lambda i=i: reservar(motor, LUNES_7_00, e, i, bogota(12, 7, 9)) for i in range(3)]
    )

    assert len(resultados) == creadas, errores
    assert codigos(errores) == ["cupo_agotado"] * (3 - creadas)
    assert contar_reservas(motor, e["lavadero"]) == creadas + len(dadas)
    invariantes(motor, e["lavadero"])


@pytest.mark.parametrize("repeticion", REPETICIONES)
def test_ac_224_concurrencia_con_reacomodo(motor, escenario_reservas, pausa, repeticion):
    dadas = [(0, bogota(12, 7, 10), 60), (1, bogota(12, 7, 11), 60)]  # R1 en P1 y R2 en P2
    e = escenario_reservas(
        LUNES_7_00, f"Lavadero Reacomodo {repeticion}", [700224001, 700224002, 700224003], dadas=dadas
    )

    resultados, errores = en_paralelo(
        [lambda i=i: reservar(motor, LUNES_7_00, e, i, bogota(12, 7, 10, 30)) for i in range(2)]
    )

    assert len(resultados) == 1, errores
    assert len(errores) == 1 and isinstance(errores[0], ErrorDominio) and errores[0].codigo == "cupo_agotado"
    p1, p2 = e["puestos"]
    r1, r2 = e["dadas"]
    # El aceptado quedó en P2 y R2 pasó a P1 (AC-208); nunca 3 simultáneas de 10:30 a 11:00.
    assert puesto_de(motor, resultados[0]["id"]) == p2
    assert (puesto_de(motor, r1), puesto_de(motor, r2)) == (p1, p1)
    invariantes(motor, e["lavadero"])


def test_adr_005_la_restriccion_de_exclusion_impide_superponer_en_un_puesto(motor, escenario_reservas):
    """Red de seguridad: una reserva superpuesta en el mismo puesto falla al confirmar (commit)."""
    e = escenario_reservas(LUNES_7_00, "Lavadero Red", [700224101], puestos=1, dadas=[(0, bogota(12, 7, 9), 60)])

    with Session(motor) as sesion:
        crear_reserva_dada(
            sesion, LUNES_7_00, lavadero_id=e["lavadero"], cliente_id=e["clientes"][0],
            servicio_id=e["servicio"], tipo_vehiculo_id=e["tipo"], puesto_id=e["puestos"][0],
            inicio=bogota(12, 7, 9, 30),
        )
        with pytest.raises(IntegrityError, match="ex_reserva_puesto_intervalo"):
            sesion.commit()
    assert contar_reservas(motor, e["lavadero"]) == 1


def test_adr_005_la_restriccion_es_diferible_y_deja_intercambiar_puestos(motor, escenario_reservas):
    """El reacomodo puede dejar un momento dos reservas en el mismo puesto dentro de la transacción."""
    dadas = [(0, bogota(12, 7, 9), 60, 0), (1, bogota(12, 7, 9), 60, 1)]
    e = escenario_reservas(LUNES_7_00, "Lavadero Intercambio", [700224201, 700224202], dadas=dadas)
    (r1, r2), (p1, p2) = e["dadas"], e["puestos"]

    with Session(motor) as sesion:
        sesion.execute(update(Reserva).where(Reserva.id == r1).values(puesto_id=p2))  # momentáneamente cruzadas
        sesion.execute(update(Reserva).where(Reserva.id == r2).values(puesto_id=p1))
        sesion.commit()

    assert (puesto_de(motor, r1), puesto_de(motor, r2)) == (p2, p1)
    invariantes(motor, e["lavadero"])
