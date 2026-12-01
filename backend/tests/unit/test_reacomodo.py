"""HU-201 y HU-203 (SPEC-003 v1.2): asignación de puesto (BR-204) y reacomodo todo o nada (BR-205),
reglas puras. Los ejemplos son los de AC-207 a AC-210 y AC-231 (el 7/12/2026, hora de Bogotá)."""

from datetime import datetime

import pytest

from app.dominio.reacomodo import Ocupacion, movimientos, reacomodar, ubicar_nueva
from app.reloj import ZONA_BOGOTA

pytestmark = pytest.mark.p1

P1, P2, P3 = 1, 2, 3


def _h(hora: int, minuto: int = 0) -> datetime:
    return datetime(2026, 12, 7, hora, minuto, tzinfo=ZONA_BOGOTA)


def _r(rid, ini, fin, puesto, fija=False) -> Ocupacion:
    return Ocupacion(rid, _h(*ini), _h(*fin), puesto, fija)


def test_ac_207_primer_puesto_libre_por_orden_de_creacion():
    r1 = _r(1, (9, 0), (10, 0), P1)
    assert ubicar_nueva(_h(9, 30), _h(10, 30), [P1, P2], [r1]) == (P2, {})
    assert ubicar_nueva(_h(10), _h(11), [P1, P2], [r1]) == (P1, {})  # fin excluido


def test_ac_208_reacomodo_r2_pasa_a_p1_y_la_nueva_a_p2():
    r1, r2 = _r(1, (10, 0), (11, 0), P1), _r(2, (11, 0), (12, 0), P2)
    assert ubicar_nueva(_h(10, 30), _h(11, 30), [P1, P2], [r1, r2]) == (P2, {2: P1})


def test_ac_209_reacomodo_todo_o_nada_tres_simultaneas_con_dos_puestos():
    r1, r2 = _r(1, (10, 0), (11, 0), P1), _r(2, (10, 30), (11, 30), P2)
    assert ubicar_nueva(_h(10, 30), _h(11), [P1, P2], [r1, r2]) is None


def test_ac_210_la_reserva_en_curso_no_se_mueve():
    r1 = _r(1, (10, 0), (11, 30), P2, fija=True)  # en curso a las 10:30
    r3 = _r(3, (11, 30), (12, 30), P1)
    assert ubicar_nueva(_h(11), _h(12), [P1, P2], [r1, r3]) == (P1, {3: P2})


def test_ac_227_reasignar_al_desactivar_p1():
    reservas = [_r(1, (9, 0), (10, 0), P1), _r(2, (10, 0), (11, 0), P2)]
    plan = reacomodar(reservas, [P2])
    assert movimientos(plan, reservas) == {1: P2}


def test_ac_228_reasignacion_imposible():
    reservas = [_r(1, (9, 0), (10, 0), P1), _r(2, (9, 30), (10, 30), P2)]
    assert reacomodar(reservas, [P2]) is None


def test_ac_231_reasignar_con_reacomodo():
    r1 = _r(1, (9, 0), (10, 30), P1)
    a, b = _r(2, (9, 0), (9, 30), P2), _r(3, (10, 0), (10, 30), P2)
    c = _r(4, (9, 30), (10, 0), P3)
    reservas = [r1, a, b, c]
    plan = reacomodar(reservas, [P2, P3])
    assert movimientos(plan, reservas) == {4: P2, 1: P3}  # C pasa a P2 y R1 a P3; A y B se quedan


def test_tq_009_en_empate_primero_las_que_conservan_un_puesto_activo():
    """Dos reservas a la misma hora: la que está en un puesto Activo conserva su puesto."""
    reservas = [_r(1, (9, 0), (10, 0), P1), _r(2, (9, 0), (10, 0), P2)]
    plan = reacomodar(reservas, [P2, P3])
    assert movimientos(plan, reservas) == {1: P3}


def test_br_203_sin_puestos_activos_no_cabe_nada():
    assert ubicar_nueva(_h(9), _h(10), [], []) is None
