"""SPEC-004 v1.3 (RNF-300, BR-314; CL-311, CL-312): concurrencia de gestión y atención contra
PostgreSQL real, con hilos y conexiones propias (ARQ-001 12C), 10 repeticiones.

- AC-325 a, b y c: sobre la misma reserva solo se aplica una operación; la otra recibe el estado actual.
- AC-326: dos transiciones simultáneas: solo una se aplica.
- AC-327 a AC-331: modificación frente a reserva nueva, otra modificación, reacomodo, desactivación de
  puesto y cambio de horario: nunca sobrecupo, superposición ni reservas fuera del horario.
Datos ficticios; ids de Telegram 7003250xx a 7003310xx.
"""

from datetime import time

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.persistencia.modelos import CambioEstadoReserva, Reserva, Usuario
from app.reloj import RelojFijo
from app.servicios import atencion
from app.servicios.configuracion import cambiar_horario, desactivar_puesto
from tests.api.test_hu200_disponibilidad import bogota
from tests.concurrencia.conftest import codigos, contar_reservas, en_paralelo, invariantes, reservar
from tests.fabricas import crear_vinculacion

pytestmark = pytest.mark.p1
REPETICIONES = range(10)
AHORA = bogota(12, 8, 15)  # dentro del plazo de una reserva del 9/12 a las 10:00


def _con_rol(motor, usuario_id: int, lavadero_id: int, rol: str) -> None:
    with Session(motor) as sesion:
        crear_vinculacion(sesion, AHORA, usuario_id, lavadero_id, rol)
        sesion.commit()


def _usuario(sesion, usuario_id, lavadero_id, rol) -> Usuario:
    usuario = sesion.get(Usuario, usuario_id)
    usuario.lavadero_elegido_id, usuario.rol_elegido = lavadero_id, rol
    sesion.flush()
    return usuario


def _cancelar(motor, e, cliente_idx, reserva_id, ahora=AHORA):
    with Session(motor) as sesion:
        u = _usuario(sesion, e["clientes"][cliente_idx], e["lavadero"], "cliente")
        return atencion.cancelar_cliente(
            sesion, RelojFijo(ahora), u, lavadero_id=e["lavadero"], reserva_id=reserva_id, version_esperada=1
        )


def _modificar(motor, e, cliente_idx, reserva_id, nuevo, ahora=AHORA):
    with Session(motor) as sesion:
        u = _usuario(sesion, e["clientes"][cliente_idx], e["lavadero"], "cliente")
        return atencion.modificar(
            sesion, RelojFijo(ahora), u, lavadero_id=e["lavadero"], reserva_id=reserva_id, nuevo_inicio=nuevo,
            version_esperada=1,
        )


def _cancelar_lavadero(motor, e, admin_idx, reserva_id, ahora=AHORA):
    with Session(motor) as sesion:
        u = _usuario(sesion, e["clientes"][admin_idx], e["lavadero"], "administrador")
        return atencion.cancelar_lavadero(
            sesion, RelojFijo(ahora), u, lavadero_id=e["lavadero"], reserva_id=reserva_id, version_esperada=1
        )


def _transicion(motor, e, operario_idx, reserva_id, nuevo, ahora):
    with Session(motor) as sesion:
        u = _usuario(sesion, e["clientes"][operario_idx], e["lavadero"], "operario")
        return atencion.cambiar_estado(
            sesion, RelojFijo(ahora), u, lavadero_id=e["lavadero"], reserva_id=reserva_id, nuevo_estado=nuevo,
            version_esperada=1,
        )


def _fila(motor, reserva_id) -> Reserva:
    with Session(motor) as sesion:
        return sesion.get(Reserva, reserva_id)


@pytest.mark.parametrize("repeticion", REPETICIONES)
@pytest.mark.parametrize("caso", ["a-dos-cancelaciones", "b-modificar-y-cancelar-lavadero", "c-cancelar-y-modificar"])
def test_ac_325_misma_reserva(motor, escenario_reservas, pausa, caso, repeticion):
    base = 700325000 + 100 * ["a", "b", "c"].index(caso[0]) + 10 * repeticion
    e = escenario_reservas(AHORA, f"Lavadero Misma {caso} {repeticion}", [base + 1, base + 2],
                           dadas=[(0, bogota(12, 9, 10), 60, 0)])
    r = e["dadas"][0]
    nuevo = bogota(12, 10, 14)
    if caso.startswith("a"):
        tareas = [lambda: _cancelar(motor, e, 0, r)] * 2
    elif caso.startswith("b"):
        _con_rol(motor, e["clientes"][1], e["lavadero"], "administrador")
        tareas = [lambda: _modificar(motor, e, 0, r, nuevo), lambda: _cancelar_lavadero(motor, e, 1, r)]
    else:
        tareas = [lambda: _cancelar(motor, e, 0, r), lambda: _modificar(motor, e, 0, r, nuevo)]

    resultados, errores = en_paralelo(tareas)

    assert len(resultados) == 1, errores
    assert codigos(errores) == ["reserva_cambio"]
    fila = _fila(motor, r)
    assert fila.version == 2
    assert (fila.estado, fila.inicio) in (("Cancelada", bogota(12, 9, 10)), ("Confirmada", nuevo))
    with Session(motor) as sesion:
        cancelaciones = sesion.scalars(
            select(CambioEstadoReserva).where(CambioEstadoReserva.reserva_id == r, CambioEstadoReserva.estado_nuevo == "Cancelada")
        ).all()
    assert len(cancelaciones) == (1 if fila.estado == "Cancelada" else 0)
    invariantes(motor, e["lavadero"])


@pytest.mark.parametrize("repeticion", REPETICIONES)
def test_ac_326_dos_transiciones(motor, escenario_reservas, pausa, repeticion):
    base = 700326000 + 10 * repeticion
    e = escenario_reservas(AHORA, f"Lavadero Transiciones {repeticion}", [base + 1, base + 2, base + 3],
                           dadas=[(0, bogota(12, 9, 10), 60, 0)])
    for idx in (1, 2):
        _con_rol(motor, e["clientes"][idx], e["lavadero"], "operario")
    r, ahora = e["dadas"][0], bogota(12, 9, 10, 10)

    resultados, errores = en_paralelo(
        [lambda: _transicion(motor, e, 1, r, "En atención", ahora), lambda: _transicion(motor, e, 2, r, "No asistió", ahora)]
    )

    assert len(resultados) == 1, errores
    assert codigos(errores) == ["reserva_cambio"]
    assert errores[0].datos["estado"] in ("En atención", "No asistió")
    assert _fila(motor, r).version == 2


@pytest.mark.parametrize("repeticion", REPETICIONES)
def test_ac_327_modificacion_y_reserva_por_el_ultimo_cupo(motor, escenario_reservas, pausa, repeticion):
    base = 700327000 + 10 * repeticion
    # Carlos (0) con R el 9/12 10:00 en P2; otro cliente (2) ocupa P1 el 10/12 14:00; Diana (1) reserva.
    e = escenario_reservas(AHORA, f"Lavadero Ultimo Cupo {repeticion}", [base + 1, base + 2, base + 3],
                           dadas=[(1, bogota(12, 9, 10), 60, 0), (0, bogota(12, 10, 14), 60, 2)])
    r = e["dadas"][0]
    nuevo = bogota(12, 10, 14)

    resultados, errores = en_paralelo(
        [lambda: _modificar(motor, e, 0, r, nuevo), lambda: reservar(motor, AHORA, e, 1, nuevo)]
    )

    assert len(resultados) == 1, errores
    assert codigos(errores) == ["cupo_agotado"]
    fila = _fila(motor, r)
    if isinstance(resultados[0], dict) and "anterior" not in resultados[0]:
        assert (fila.inicio, fila.puesto_id) == (bogota(12, 9, 10), e["puestos"][1])  # conserva hora y puesto
    invariantes(motor, e["lavadero"])


@pytest.mark.parametrize("repeticion", REPETICIONES)
def test_ac_328_dos_modificaciones_por_el_ultimo_cupo(motor, escenario_reservas, pausa, repeticion):
    base = 700328000 + 10 * repeticion
    e = escenario_reservas(
        AHORA, f"Lavadero Dos Modificaciones {repeticion}", [base + 1, base + 2, base + 3],
        dadas=[(0, bogota(12, 9, 10), 60, 0), (1, bogota(12, 9, 10), 60, 1), (0, bogota(12, 10, 14), 60, 2)],
    )
    rc, rd = e["dadas"][:2]
    nuevo = bogota(12, 10, 14)

    resultados, errores = en_paralelo(
        [lambda: _modificar(motor, e, 0, rc, nuevo), lambda: _modificar(motor, e, 1, rd, nuevo)]
    )

    assert len(resultados) == 1, errores
    assert codigos(errores) == ["cupo_agotado"]
    inicios = sorted([_fila(motor, rc).inicio, _fila(motor, rd).inicio])
    assert inicios == [bogota(12, 9, 10), nuevo]
    invariantes(motor, e["lavadero"])


@pytest.mark.parametrize("repeticion", REPETICIONES)
def test_ac_329_modificacion_con_reacomodo(motor, escenario_reservas, pausa, repeticion):
    base = 700329000 + 10 * repeticion
    e = escenario_reservas(
        AHORA, f"Lavadero Reacomodo Mod {repeticion}", [base + 1, base + 2, base + 3],
        dadas=[(0, bogota(12, 10, 10), 60, 2), (1, bogota(12, 10, 11), 60, 2), (0, bogota(12, 11, 9), 60, 0)],
    )
    r3 = e["dadas"][2]
    nuevo = bogota(12, 10, 10, 30)

    resultados, errores = en_paralelo(
        [lambda: _modificar(motor, e, 0, r3, nuevo), lambda: reservar(motor, AHORA, e, 1, nuevo)]
    )

    assert len(resultados) == 1, errores
    assert codigos(errores) == ["cupo_agotado"]
    invariantes(motor, e["lavadero"])


@pytest.mark.parametrize("repeticion", REPETICIONES)
def test_ac_330_modificacion_y_desactivacion(motor, escenario_reservas, pausa, repeticion):
    base = 700330000 + 10 * repeticion
    e = escenario_reservas(
        AHORA, f"Lavadero Mod Desactivar {repeticion}", [base + 1, base + 2, base + 3],
        dadas=[(0, bogota(12, 10, 9), 60, 2), (0, bogota(12, 9, 10), 60, 0)],
    )
    _con_rol(motor, e["clientes"][1], e["lavadero"], "administrador")
    r = e["dadas"][1]

    def desactivar():
        with Session(motor) as sesion:
            u = _usuario(sesion, e["clientes"][1], e["lavadero"], "administrador")
            return desactivar_puesto(sesion, RelojFijo(AHORA), u, lavadero_id=e["lavadero"], puesto_id=e["puestos"][1])

    resultados, errores = en_paralelo([lambda: _modificar(motor, e, 0, r, bogota(12, 10, 9)), desactivar])

    assert len(resultados) == 1, errores
    assert codigos(errores) in (["cupo_agotado"], ["cambio_rechazado"])
    invariantes(motor, e["lavadero"])


@pytest.mark.parametrize("repeticion", REPETICIONES)
def test_ac_331_modificacion_y_horario(motor, escenario_reservas, pausa, repeticion):
    base = 700331000 + 10 * repeticion
    e = escenario_reservas(AHORA, f"Lavadero Mod Horario {repeticion}", [base + 1, base + 2],
                           dadas=[(0, bogota(12, 9, 10), 60, 0)])
    _con_rol(motor, e["clientes"][1], e["lavadero"], "administrador")
    r = e["dadas"][0]
    horario = [(d, time(8), time(16, 30) if d == 3 else time(17)) for d in range(5)]

    def cambiar():
        with Session(motor) as sesion:
            u = _usuario(sesion, e["clientes"][1], e["lavadero"], "administrador")
            return cambiar_horario(sesion, RelojFijo(AHORA), u, lavadero_id=e["lavadero"], dias=horario)

    resultados, errores = en_paralelo([lambda: _modificar(motor, e, 0, r, bogota(12, 10, 16)), cambiar])

    assert len(resultados) == 1, errores
    assert codigos(errores) in (["fuera_de_horario"], ["cambio_rechazado"])
    assert contar_reservas(motor, e["lavadero"]) == 1
    invariantes(motor, e["lavadero"])
