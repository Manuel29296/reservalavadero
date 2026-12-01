"""HU-200 (SPEC-003 v1.2): el cliente elige tipo, servicio y fecha y ve las horas de inicio disponibles.

AC P1: AC-200 (consulta; la guardia de todas las operaciones del cliente está en
test_hu200_permisos_cliente.py), AC-201 a y b, AC-202, AC-203, AC-204, AC-205 (consulta),
AC-206 y AC-229 (consulta). Las reglas puras están en tests/unit/test_franjas_y_ventana.py.
Escenario de la sección 11: lunes a viernes de 8:00 a 17:00, intervalo 30, anticipación 1 h,
horizonte 30 días, máximo 3; "ahora" a las 7:00 del lunes 7/12/2026 (hora de Bogotá).
Datos ficticios; ids de Telegram de la serie 7000200xx.
"""

from datetime import datetime, time

import pytest

from app.persistencia.modelos import Lavadero, Servicio, Tarifa, TipoVehiculo
from app.reloj import ZONA_BOGOTA
from tests.fabricas import (
    crear_cliente,
    crear_horario,
    crear_lavadero_con_oferta,
    crear_reserva,
    crear_servicio,
    crear_usuario,
)

pytestmark = pytest.mark.p1


def bogota(mes: int, dia: int, hora: int, minuto: int = 0, anio: int = 2026) -> datetime:
    return datetime(anio, mes, dia, hora, minuto, tzinfo=ZONA_BOGOTA)


LUNES_7_00 = bogota(12, 7, 7)


def _tg(usuario) -> dict[str, str]:
    return {"X-Telegram-Id": str(usuario.telegram_id)}


@pytest.fixture
def escenario(sesion, reloj):
    reloj.fijar(LUNES_7_00)
    datos = crear_lavadero_con_oferta(sesion, reloj.ahora())
    datos["carlos"] = crear_cliente(sesion, reloj.ahora(), 700020001, datos["lavadero"].id, "Carlos Mejía")
    datos["otro"] = crear_usuario(sesion, reloj.ahora(), 700020002, nombre="Diana Ruiz")
    return datos


def _horas(cliente, e, fecha="2026-12-07", usuario=None, servicio=None, tipo=None):
    respuesta = cliente.get(
        f"/v1/lavaderos/{e['lavadero'].id}/disponibilidad",
        params={
            "servicio_id": (servicio or e["servicio"]).id,
            "tipo_vehiculo_id": (tipo or e["tipo"]).id,
            "fecha": fecha,
        },
        headers=_tg(usuario or e["carlos"]),
    )
    return respuesta


def _lista(respuesta) -> list[str]:
    assert respuesta.status_code == 200, respuesta.text
    return [h[11:16] for h in respuesta.json()["horas"]]


def _reservar_en(sesion, e, puesto, inicio, duracion=60, cliente_id=None):
    return crear_reserva(
        sesion, LUNES_7_00, lavadero_id=e["lavadero"].id, cliente_id=cliente_id or e["otro"].id,
        servicio_id=e["servicio"].id, tipo_vehiculo_id=e["tipo"].id, puesto_id=puesto.id,
        inicio=inicio, duracion_min=duracion,
    )


# ---------------------------------------------------------------- AC-200 (consulta)


def test_ac_200_el_cliente_de_a_con_a_elegido_consulta(cliente, escenario):
    respuesta = _horas(cliente, escenario)
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert (cuerpo["servicio"], cuerpo["tipo_vehiculo"], cuerpo["duracion_min"], cuerpo["precio"]) == (
        "Lavado básico", "Automóvil", 60, 30000,
    )
    # BR-214, DEC-535: horas en hora de Bogotá.
    assert cuerpo["horas"][0] == "2026-12-07T08:00:00-05:00"


def test_ac_200_a_persona_sin_rol_rechazada_con_br_002(cliente, escenario):
    respuesta = _horas(cliente, escenario, usuario=escenario["otro"])
    assert respuesta.status_code == 403
    assert respuesta.json()["mensaje"] == "No tiene permiso para esa operación."


# ---------------------------------------------------------------- AC-201


def test_ac_201_a_lavadero_en_configuracion_no_disponible(cliente, sesion, escenario):
    sesion.get(Lavadero, escenario["lavadero"].id).estado = "En configuración"
    sesion.flush()
    respuesta = _horas(cliente, escenario)
    assert respuesta.status_code == 409
    assert respuesta.json()["codigo"] == "lavadero_no_disponible"


@pytest.mark.parametrize("caso", ["servicio-inactivo", "tipo-inactivo", "sin-duracion-ni-tarifa"])
def test_ac_201_b_combinacion_que_no_cumple_br_201_no_se_ofrece(cliente, sesion, escenario, caso):
    servicio = escenario["servicio"]
    if caso == "servicio-inactivo":
        sesion.get(Servicio, servicio.id).estado = "Inactivo"
    elif caso == "tipo-inactivo":
        sesion.get(TipoVehiculo, escenario["tipo"].id).estado = "Inactivo"
    else:
        servicio = crear_servicio(sesion, escenario["lavadero"].id, "Polichado")  # sin tarifa
    sesion.flush()

    respuesta = _horas(cliente, escenario, servicio=servicio)

    assert respuesta.status_code == 409
    assert respuesta.json()["codigo"] == "no_ofrecido"


# ---------------------------------------------------------------- AC-202


def test_ac_202_a_lunes_intervalo_30_de_8_00_a_16_00(cliente, escenario):
    horas = _lista(_horas(cliente, escenario))
    assert horas[:2] == ["08:00", "08:30"] and horas[-1] == "16:00" and "16:30" not in horas


def test_ac_202_b_intervalo_60(cliente, sesion, escenario):
    sesion.get(Lavadero, escenario["lavadero"].id).intervalo_min = 60
    sesion.flush()
    assert _lista(_horas(cliente, escenario)) == [f"{h:02d}:00" for h in range(8, 17)]


def test_ac_202_c_martes_de_8_15_a_17_00(cliente, sesion, escenario):
    from app.persistencia.modelos import HorarioDia

    sesion.query(HorarioDia).filter_by(lavadero_id=escenario["lavadero"].id, dia_semana=1).one().apertura = time(8, 15)
    sesion.flush()
    horas = _lista(_horas(cliente, escenario, fecha="2026-12-08"))
    assert horas[:2] == ["08:15", "08:45"] and horas[-1] == "15:45" and "16:15" not in horas


def test_ac_202_d_domingo_cerrado_sin_horas(cliente, escenario):
    assert _lista(_horas(cliente, escenario, fecha="2026-12-13")) == []


# ---------------------------------------------------------------- AC-203


def test_ac_203_duracion_real_y_fin_excluido(cliente, sesion, reloj):
    reloj.fijar(LUNES_7_00)
    e = crear_lavadero_con_oferta(sesion, reloj.ahora(), puestos=1)
    e["carlos"] = crear_cliente(sesion, reloj.ahora(), 700020011, e["lavadero"].id)
    e["otro"] = crear_usuario(sesion, reloj.ahora(), 700020012)
    _reservar_en(sesion, e, e["puestos"][0], bogota(12, 7, 9))

    horas = _lista(_horas(cliente, e))

    assert "08:00" in horas and "10:00" in horas
    assert not {"08:30", "09:00", "09:30"} & set(horas)


# ---------------------------------------------------------------- AC-204


@pytest.mark.parametrize(
    ("ahora", "si", "no"),
    [
        pytest.param(bogota(12, 7, 8), "09:00", "08:30", id="a-ahora-8-00"),
        pytest.param(bogota(12, 7, 8, 10), "09:30", "09:00", id="b-ahora-8-10"),
    ],
)
def test_ac_204_anticipacion(cliente, escenario, reloj, ahora, si, no):
    reloj.fijar(ahora)
    horas = _lista(_horas(cliente, escenario))
    assert si in horas and no not in horas


# ---------------------------------------------------------------- AC-205 (consulta)


def test_ac_205_horizonte_el_6_1_2027_solo_las_8_00(cliente, escenario, reloj):
    reloj.fijar(bogota(12, 7, 8))
    horas = _lista(_horas(cliente, escenario, fecha="2027-01-06"))
    assert horas == ["08:00"]


# ---------------------------------------------------------------- AC-206


def test_ac_206_a_dos_puestos_ocupados_no_cabe_un_servicio_de_30_a_las_9_30(cliente, sesion, escenario):
    corto = crear_servicio(sesion, escenario["lavadero"].id, "Aspirado")
    sesion.add(Tarifa(lavadero_id=escenario["lavadero"].id, servicio_id=corto.id,
                      tipo_vehiculo_id=escenario["tipo"].id, duracion_min=30, precio=10000))
    for i, puesto in enumerate(escenario["puestos"]):
        dueno = crear_usuario(sesion, LUNES_7_00, 700020030 + i)
        _reservar_en(sesion, escenario, puesto, bogota(12, 7, 9), cliente_id=dueno.id)

    horas = _lista(_horas(cliente, escenario, servicio=corto))

    assert "09:30" not in horas and "09:00" not in horas and "10:00" in horas


def test_ac_206_b_puesto_inactivo_no_cuenta_en_la_capacidad(cliente, sesion, reloj):
    reloj.fijar(LUNES_7_00)
    e = crear_lavadero_con_oferta(sesion, reloj.ahora(), puestos=2, puestos_inactivos=1)
    e["carlos"] = crear_cliente(sesion, reloj.ahora(), 700020021, e["lavadero"].id)
    e["otro"] = crear_usuario(sesion, reloj.ahora(), 700020022)
    for i, puesto in enumerate(e["puestos"][:2]):
        dueno = crear_usuario(sesion, LUNES_7_00, 700020040 + i)
        _reservar_en(sesion, e, puesto, bogota(12, 7, 9), cliente_id=dueno.id)

    assert "09:00" not in _lista(_horas(cliente, e))


# ---------------------------------------------------------------- AC-229 (consulta)


@pytest.mark.parametrize(
    ("ahora", "disponible"),
    [pytest.param(bogota(12, 7, 7), True, id="ahora-7-00"), pytest.param(bogota(12, 7, 7, 1), False, id="ahora-7-01")],
)
def test_ac_229_zona_horaria_borde_de_anticipacion(cliente, escenario, reloj, ahora, disponible):
    reloj.fijar(ahora)
    assert ("08:00" in _lista(_horas(cliente, escenario))) is disponible


def test_br_214_un_dia_de_atencion_de_bogota_no_cambia_con_utc(cliente, sesion, escenario):
    """Las 19:00 de Bogotá ya son el día siguiente en UTC: las franjas siguen siendo del sábado."""
    crear_horario(sesion, escenario["lavadero"].id, 5, time(18), time(21))  # sábado de 18:00 a 21:00
    horas = _lista(_horas(cliente, escenario, fecha="2026-12-12"))
    assert horas[0] == "18:00" and horas[-1] == "20:00"
