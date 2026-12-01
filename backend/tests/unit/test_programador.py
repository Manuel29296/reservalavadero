"""COMP-007, ARQ-001 12H (TQ-002, DEC-416): la tarea de recordatorios se registra cada 10 segundos,
con una sola instancia a la vez y con ejecución al arrancar. La aplicación de las pruebas no la arranca."""

import pytest

from app.main import crear_app
from app.programador import INTERVALO_S, crear_programador

pytestmark = pytest.mark.p1


def test_dec_416_tarea_cada_10_s_una_instancia_y_al_arrancar():
    programador = crear_programador()
    (tarea,) = programador.get_jobs()
    assert tarea.id == "recordatorios"
    assert tarea.trigger.interval.total_seconds() == INTERVALO_S == 10
    assert tarea.max_instances == 1
    assert tarea.next_run_time is not None  # corre al arrancar


def test_las_pruebas_no_arrancan_el_programador():
    assert crear_app().router.lifespan_context.__name__ != "_con_programador"
