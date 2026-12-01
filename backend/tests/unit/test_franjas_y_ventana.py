"""HU-200 (SPEC-003 v1.2): reglas puras de franjas (BR-202), hora inválida (AC-230) y ventana de
anticipación y horizonte (BR-207), en hora de Bogotá (BR-214). Datos de ejemplo de la sección 11."""

from datetime import date, datetime, time

import pytest

from app.dominio import disponibilidad as reglas
from app.dominio.configuracion import Tramo
from app.reloj import ZONA_BOGOTA

pytestmark = pytest.mark.p1

LUNES = date(2026, 12, 7)
HORARIO = {d: Tramo(time(8), time(17)) for d in range(5)}  # lunes a viernes de 8:00 a 17:00


def _h(dia: date, hora: int, minuto: int = 0) -> datetime:
    return datetime(dia.year, dia.month, dia.day, hora, minuto, tzinfo=ZONA_BOGOTA)


def _texto(horas: list[datetime]) -> list[str]:
    return [h.strftime("%H:%M") for h in horas]


def test_ac_202_a_intervalo_30_de_8_00_hasta_16_00():
    horas = _texto(reglas.franjas(LUNES, Tramo(time(8), time(17)), 30, 60))
    assert horas[0] == "08:00" and horas[1] == "08:30" and horas[-1] == "16:00"
    assert "16:30" not in horas and len(horas) == 17


def test_ac_202_b_intervalo_60_sin_medias_horas():
    horas = _texto(reglas.franjas(LUNES, Tramo(time(8), time(17)), 60, 60))
    assert horas == [f"{h:02d}:00" for h in range(8, 17)]


def test_ac_202_c_apertura_8_15_cuenta_desde_la_apertura():
    horas = _texto(reglas.franjas(date(2026, 12, 8), Tramo(time(8, 15), time(17)), 30, 60))
    assert horas[:2] == ["08:15", "08:45"] and horas[-1] == "15:45" and "16:15" not in horas


def test_ac_202_d_dia_cerrado_sin_horas():
    assert reglas.franjas(date(2026, 12, 13), None, 30, 60) == []


def test_cl_201_termina_exactamente_al_cierre_se_permite():
    assert reglas.motivo_hora_invalida(_h(LUNES, 16), 60, HORARIO, 30) is None


@pytest.mark.parametrize(
    ("inicio", "motivo"),
    [
        pytest.param(_h(LUNES, 8, 15), reglas.FRANJA_INVALIDA, id="a-8-15-fuera-de-franja"),
        pytest.param(_h(LUNES, 16, 30), reglas.FUERA_DE_HORARIO, id="b-16-30-pasa-del-cierre"),
        pytest.param(_h(date(2026, 12, 13), 8), reglas.DIA_CERRADO, id="c-domingo-cerrado"),
        pytest.param(_h(LUNES, 7, 30), reglas.FRANJA_INVALIDA, id="antes-de-la-apertura"),
    ],
)
def test_ac_230_a_b_c_motivo_de_la_hora_invalida(inicio, motivo):
    assert reglas.motivo_hora_invalida(inicio, 60, HORARIO, 30) == motivo


@pytest.mark.parametrize(
    ("ahora", "inicio", "motivo"),
    [
        pytest.param(_h(LUNES, 8), _h(LUNES, 9), None, id="a-ahora-8-00-las-9-00-si"),
        pytest.param(_h(LUNES, 8), _h(LUNES, 8, 30), reglas.ANTICIPACION, id="a-ahora-8-00-las-8-30-no"),
        pytest.param(_h(LUNES, 8, 10), _h(LUNES, 9), reglas.ANTICIPACION, id="b-ahora-8-10-las-9-00-no"),
        pytest.param(_h(LUNES, 8, 10), _h(LUNES, 9, 30), None, id="b-ahora-8-10-las-9-30-si"),
    ],
)
def test_ac_204_anticipacion_de_1_hora_con_borde_incluido(ahora, inicio, motivo):
    assert reglas.motivo_fuera_de_ventana(inicio, ahora, 1, 30) == motivo


def test_ac_205_horizonte_de_30_dias_con_borde_incluido():
    ahora = _h(LUNES, 8)
    assert reglas.motivo_fuera_de_ventana(_h(date(2027, 1, 6), 8), ahora, 1, 30) is None
    assert reglas.motivo_fuera_de_ventana(_h(date(2027, 1, 6), 8, 30), ahora, 1, 30) == reglas.HORIZONTE


def test_ac_229_borde_de_anticipacion_al_minuto_en_hora_de_bogota():
    assert reglas.motivo_fuera_de_ventana(_h(LUNES, 8), _h(LUNES, 7), 1, 30) is None
    assert reglas.motivo_fuera_de_ventana(_h(LUNES, 8), _h(LUNES, 7, 1), 1, 30) == reglas.ANTICIPACION
    # ADR-007: se compara al minuto (7:00:40 cuenta como 7:00).
    assert reglas.motivo_fuera_de_ventana(_h(LUNES, 8), _h(LUNES, 7).replace(second=40), 1, 30) is None
