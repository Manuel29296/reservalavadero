"""Reglas puras de horario (SPEC-002 v1.1): BR-103, BR-107 b, RF-111 (COMP-005, ARQ-001 12E).

AC-116 b y c, AC-117 b y c, AC-128 a, b y c con los ejemplos literales de la SPEC. Las reservas
se representan como intervalos: la tabla reserva llega en el Inc 3 (DEC-552).
"""

from datetime import datetime, time

import pytest

from app.dominio.configuracion import DatoInvalido, Tramo, validar_horario
from app.dominio.disponibilidad import (
    IntervaloReserva,
    dentro_del_horario,
    puede_iniciar,
    reservas_fuera_de_horario,
)
from app.reloj import ZONA_BOGOTA

pytestmark = pytest.mark.p1

LUNES, VIERNES, DOMINGO = 0, 4, 6
DE_8_A_17 = Tramo(time(8, 0), time(17, 0))


def _bogota(dia: int, hora: int, minuto: int = 0) -> datetime:
    return datetime(2026, 12, dia, hora, minuto, tzinfo=ZONA_BOGOTA)


def _reserva(rid: int, dia: int, hora: int, minuto: int, hora_fin: int, minuto_fin: int = 0):
    return IntervaloReserva(rid, _bogota(dia, hora, minuto), _bogota(dia, hora_fin, minuto_fin))


# ---------------------------------------------------------------- AC-116


def test_ac_116_a_lunes_con_tramo_y_domingo_sin_marcar_es_cerrado():
    horario = validar_horario([(LUNES, time(8, 0), time(17, 0))])
    assert horario == {LUNES: DE_8_A_17}
    # 7 de diciembre de 2026 es lunes; 6 de diciembre es domingo.
    assert dentro_del_horario(_bogota(7, 8), _bogota(7, 9), horario)
    assert not dentro_del_horario(_bogota(6, 10), _bogota(6, 11), horario)


@pytest.mark.parametrize(
    ("apertura", "cierre"),
    [pytest.param(time(17, 0), time(8, 0), id="cierre-antes"), pytest.param(time(8, 0), time(8, 0), id="igual")],
)
def test_ac_116_b_apertura_igual_o_posterior_al_cierre_se_rechaza(apertura, cierre):
    with pytest.raises(DatoInvalido) as error:
        validar_horario([(LUNES, apertura, cierre)])
    assert error.value.regla == "apertura_antes_de_cierre"
    assert error.value.datos == {"dia_semana": LUNES}


def test_br_103_un_solo_tramo_por_dia_y_dias_de_0_a_6():
    with pytest.raises(DatoInvalido):
        validar_horario([(LUNES, time(8), time(12)), (LUNES, time(14), time(17))])
    with pytest.raises(DatoInvalido):
        validar_horario([(7, time(8), time(12))])


@pytest.mark.parametrize(
    ("hora", "minuto", "puede"),
    [(15, 0, True), (16, 0, True), (16, 1, False), (16, 30, False)],
)
def test_ac_116_c_servicio_de_60_minutos_con_cierre_a_las_17_inicia_a_las_16_o_antes(hora, minuto, puede):
    horario = {LUNES: DE_8_A_17}
    assert puede_iniciar(_bogota(7, hora, minuto), 60, horario) is puede


# ---------------------------------------------------------------- AC-117 y AC-128 (BR-107 b)


def test_ac_117_b_cerrar_los_viernes_con_una_reserva_a_las_16():
    reservas = [_reserva(1, 4, 16, 0, 17)]
    nuevo = {LUNES: DE_8_A_17}  # el viernes queda cerrado
    fuera = reservas_fuera_de_horario(reservas, nuevo)
    assert [r.reserva_id for r in fuera] == [1]


def test_ac_117_c_cerrar_los_viernes_con_dos_reservas_informa_las_dos_en_orden():
    reservas = [_reserva(2, 4, 16, 0, 17), _reserva(1, 4, 9, 0, 10)]
    fuera = reservas_fuera_de_horario(reservas, {LUNES: DE_8_A_17})
    assert [(r.inicio.hour, r.reserva_id) for r in fuera] == [(9, 1), (16, 2)]


@pytest.mark.parametrize(
    ("tramo_viernes", "cantidad"),
    [
        pytest.param(Tramo(time(8), time(16, 30)), 1, id="a-cierre-16-30-se-rechaza"),
        pytest.param(Tramo(time(8), time(17)), 0, id="b-cierre-17-se-acepta"),
        pytest.param(Tramo(time(16, 30), time(18)), 1, id="c-apertura-16-30-se-rechaza"),
    ],
)
def test_ac_128_cambio_de_horario_que_corta_una_reserva(tramo_viernes, cantidad):
    """La reserva de 16:00 a 17:00 del viernes 4/12/2026 queda parcialmente fuera (DEC-116),
    aunque haya puestos libres: el horario no depende de la capacidad (DEC-114)."""
    reservas = [_reserva(1, 4, 16, 0, 17)]
    assert len(reservas_fuera_de_horario(reservas, {VIERNES: tramo_viernes})) == cantidad


def test_br_103_reserva_que_termina_otro_dia_queda_fuera():
    horario = {VIERNES: Tramo(time(8), time(23, 59))}
    reserva = IntervaloReserva(1, _bogota(4, 23, 30), datetime(2026, 12, 5, 0, 30, tzinfo=ZONA_BOGOTA))
    assert reservas_fuera_de_horario([reserva], horario) == [reserva]


def test_dec_116_el_horario_se_compara_en_hora_de_bogota_aunque_la_reserva_venga_en_utc():
    # 21:00 UTC = 16:00 en Bogotá (UTC-5).
    from datetime import timezone

    reserva = IntervaloReserva(
        1, datetime(2026, 12, 4, 21, tzinfo=timezone.utc), datetime(2026, 12, 4, 22, tzinfo=timezone.utc)
    )
    assert reservas_fuera_de_horario([reserva], {VIERNES: Tramo(time(8), time(17))}) == []
    assert len(reservas_fuera_de_horario([reserva], {VIERNES: Tramo(time(8), time(16, 30))})) == 1


# ---------------------------------------------------------------- BR-104 (HU-102)
from app.dominio.configuracion import combinacion_ofrecida, validar_entero_positivo  # noqa: E402


@pytest.mark.parametrize("valor", [0, -1, 45.5, "1,5", "2.5", "abc", "", None, True])
def test_ac_119_b_duracion_o_tarifa_no_entera_o_no_positiva_se_rechaza(valor):
    with pytest.raises(DatoInvalido):
        validar_entero_positivo("precio", valor)


@pytest.mark.parametrize(("valor", "esperado"), [(45, 45), ("30000", 30000), (" 60 ", 60)])
def test_ac_119_a_entero_positivo_se_acepta(valor, esperado):
    assert validar_entero_positivo("duracion_min", valor) == esperado


@pytest.mark.parametrize(
    ("servicio", "tipo", "tarifa", "ofrecida"),
    [
        ("Activo", "Activo", True, True),
        ("Activo", "Activo", False, False),  # AC-119 c: sin duración ni tarifa no se ofrece
        ("Inactivo", "Activo", True, False),
        ("Activo", "Inactivo", True, False),
    ],
)
def test_br_104_combinacion_ofrecida(servicio, tipo, tarifa, ofrecida):
    assert combinacion_ofrecida(servicio, tipo, tarifa) is ofrecida
