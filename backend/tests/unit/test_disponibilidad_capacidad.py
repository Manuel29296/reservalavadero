"""Regla pura de capacidad frente a reservas futuras (SPEC-002 v1.1): RF-111, BR-107 a, DEC-115.

AC-109 a, b, c y d con los ejemplos literales de la SPEC (COMP-005, ARQ-001 12E). Las reservas
se representan como intervalos: la tabla reserva llega en el Inc 3 (DEC-552).
"""

from datetime import datetime

import pytest

from app.dominio.disponibilidad import IntervaloReserva, exceso_de_capacidad
from app.reloj import ZONA_BOGOTA

pytestmark = pytest.mark.p1


def _r(rid: int, dia: int, hora: int, minuto: int, hora_fin: int, minuto_fin: int = 0) -> IntervaloReserva:
    return IntervaloReserva(
        rid,
        datetime(2026, 12, dia, hora, minuto, tzinfo=ZONA_BOGOTA),
        datetime(2026, 12, dia, hora_fin, minuto_fin, tzinfo=ZONA_BOGOTA),
    )


def _ids(lista: list[IntervaloReserva]) -> list[int]:
    return [r.reserva_id for r in lista]


def test_ac_109_a_dos_reservas_que_se_cruzan_y_un_puesto_que_queda():
    """2 puestos, se desactiva uno (queda 1): 9:00-10:00 y 9:30-10:30 del 7/12/2026."""
    cantidad, conflicto = exceso_de_capacidad([_r(1, 7, 9, 0, 10), _r(2, 7, 9, 30, 10, 30)], 1)
    assert cantidad == 1
    assert _ids(conflicto) == [1, 2]


def test_ac_109_b_una_sola_reserva_no_deja_sobrecupo():
    assert exceso_de_capacidad([_r(1, 7, 9, 0, 10)], 1) == (0, [])


def test_ac_109_c_reservas_seguidas_que_no_se_cruzan():
    """9:00-10:00 y 10:00-11:00: en ningún instante hay más de una reserva simultánea."""
    assert exceso_de_capacidad([_r(1, 7, 9, 0, 10), _r(2, 7, 10, 0, 11)], 1) == (0, [])


def test_ac_109_d_dos_cruces_en_dias_distintos_son_dos_reservas_y_se_listan_las_cuatro():
    reservas = [
        _r(3, 8, 14, 0, 15),
        _r(1, 7, 9, 0, 10),
        _r(4, 8, 14, 30, 15, 30),
        _r(2, 7, 9, 30, 10, 30),
    ]
    cantidad, conflicto = exceso_de_capacidad(reservas, 1)
    assert cantidad == 2
    assert _ids(conflicto) == [1, 2, 3, 4]  # en orden de fecha y hora


def test_dec_115_solo_cuentan_las_que_sobran_no_todas_las_del_periodo():
    """Con 2 puestos y 3 reservas simultáneas sobra 1; una cuarta que no se cruza no está en la lista."""
    reservas = [_r(1, 7, 9, 0, 10), _r(2, 7, 9, 0, 10), _r(3, 7, 9, 30, 10, 30), _r(4, 7, 14, 0, 15)]
    cantidad, conflicto = exceso_de_capacidad(reservas, 2)
    assert cantidad == 1
    assert _ids(conflicto) == [1, 2, 3]


def test_dec_115_la_cantidad_es_el_minimo_aunque_una_reserva_larga_cruce_varias():
    """Una reserva larga (8:00-12:00) se cruza con dos cortas que no se cruzan entre sí: con un
    puesto basta mover la larga, así que la cantidad es 1 y no 2."""
    reservas = [_r(1, 7, 8, 0, 12), _r(2, 7, 9, 0, 10), _r(3, 7, 10, 30, 11, 30)]
    cantidad, conflicto = exceso_de_capacidad(reservas, 1)
    assert cantidad == 1
    assert _ids(conflicto) == [1, 2, 3]


def test_br_102_sin_puestos_activos_todas_sobran():
    assert exceso_de_capacidad([_r(1, 7, 9, 0, 10), _r(2, 7, 11, 0, 12)], 0)[0] == 2
