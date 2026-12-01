"""HU-201 (SPEC-003 v1.2): el cliente revisa el resumen y confirma; la reserva nace Confirmada con la
duración y la tarifa vigentes, en un puesto asignado (reacomodando si hace falta).

AC P1: AC-207, AC-208, AC-209, AC-210, AC-211, AC-213 y AC-230; además AC-201 c, AC-205 (confirmar)
y AC-229 (resumen y confirmación). Las reglas puras de asignación están en tests/unit/test_reacomodo.py.
Escenario de la sección 11 (lunes a viernes 8:00 a 17:00, intervalo 30, anticipación 1 h, horizonte
30 días, máximo 3; ahora = lunes 7/12/2026 7:00, hora de Bogotá).
Datos ficticios; ids de Telegram de la serie 7000202xx.
"""

import pytest
from sqlalchemy import select

from app.persistencia.modelos import (
    CambioEstadoReserva,
    Lavadero,
    RegistroAuditoria,
    Reserva,
    Servicio,
    Tarifa,
)
from tests.api.test_hu200_disponibilidad import LUNES_7_00, bogota
from tests.fabricas import crear_cliente, crear_lavadero_con_oferta, crear_reserva, crear_servicio, crear_usuario

pytestmark = pytest.mark.p1


def _tg(usuario) -> dict[str, str]:
    return {"X-Telegram-Id": str(usuario.telegram_id)}


@pytest.fixture
def escenario(sesion, reloj):
    reloj.fijar(LUNES_7_00)
    datos = crear_lavadero_con_oferta(sesion, reloj.ahora())
    la = datos["lavadero"].id
    datos["carlos"] = crear_cliente(sesion, reloj.ahora(), 700020201, la, "Carlos Mejía")
    datos["diana"] = crear_cliente(sesion, reloj.ahora(), 700020202, la, "Diana Ruiz")
    datos["otros"] = [crear_usuario(sesion, reloj.ahora(), 700020210 + i) for i in range(3)]
    return datos


def _cuerpo(e, inicio, servicio=None) -> dict:
    return {"servicio_id": (servicio or e["servicio"]).id, "tipo_vehiculo_id": e["tipo"].id, "inicio": inicio}


def _reservar(cliente, e, inicio, quien="carlos", servicio=None):
    return cliente.post(
        f"/v1/lavaderos/{e['lavadero'].id}/reservas", json=_cuerpo(e, inicio, servicio), headers=_tg(e[quien])
    )


def _dada(sesion, e, i, puesto, inicio, duracion=60):
    """Reserva existente de otro cliente (el "Dado")."""
    return crear_reserva(
        sesion, LUNES_7_00, lavadero_id=e["lavadero"].id, cliente_id=e["otros"][i].id,
        servicio_id=e["servicio"].id, tipo_vehiculo_id=e["tipo"].id, puesto_id=puesto.id,
        inicio=inicio, duracion_min=duracion,
    )


def _servicio_corto(sesion, e, minutos=30):
    corto = crear_servicio(sesion, e["lavadero"].id, "Aspirado")
    sesion.add(Tarifa(lavadero_id=e["lavadero"].id, servicio_id=corto.id, tipo_vehiculo_id=e["tipo"].id,
                      duracion_min=minutos, precio=10000))
    sesion.flush()
    return corto


def _puesto_de(sesion, reserva_id) -> int:
    sesion.expire_all()
    return sesion.get(Reserva, reserva_id).puesto_id


# ---------------------------------------------------------------- AC-207


def test_ac_207_asignacion_al_primer_puesto_libre_sin_mostrar_el_puesto(cliente, sesion, escenario):
    p1, p2 = escenario["puestos"]
    _dada(sesion, escenario, 0, p1, bogota(12, 7, 9))

    primera = _reservar(cliente, escenario, "2026-12-07T09:30:00-05:00")
    segunda = _reservar(cliente, escenario, "2026-12-07T10:00:00-05:00", quien="diana")

    assert primera.status_code == 201 and segunda.status_code == 201
    assert _puesto_de(sesion, primera.json()["id"]) == p2.id
    assert _puesto_de(sesion, segunda.json()["id"]) == p1.id
    for respuesta in (primera, segunda):
        assert "puesto" not in respuesta.text.lower() and "P1" not in respuesta.text and "P2" not in respuesta.text


# ---------------------------------------------------------------- AC-208 a AC-210


def test_ac_208_reacomodo_r2_pasa_a_p1_sin_avisar(cliente, sesion, escenario, notificador):
    p1, p2 = escenario["puestos"]
    _dada(sesion, escenario, 0, p1, bogota(12, 7, 10))
    r2 = _dada(sesion, escenario, 1, p2, bogota(12, 7, 11))

    respuesta = _reservar(cliente, escenario, "2026-12-07T10:30:00-05:00")

    assert respuesta.status_code == 201, respuesta.text
    assert _puesto_de(sesion, respuesta.json()["id"]) == p2.id
    assert _puesto_de(sesion, r2.id) == p1.id
    assert sesion.get(Reserva, r2.id).version == 1  # ADR-011: el reacomodo no sube la versión
    assert notificador.enviados == []


def test_ac_209_reacomodo_todo_o_nada_rechaza_por_cupo_y_nada_se_mueve(cliente, sesion, escenario):
    p1, p2 = escenario["puestos"]
    r1 = _dada(sesion, escenario, 0, p1, bogota(12, 7, 10))
    r2 = _dada(sesion, escenario, 1, p2, bogota(12, 7, 10, 30))
    corto = _servicio_corto(sesion, escenario)

    respuesta = _reservar(cliente, escenario, "2026-12-07T10:30:00-05:00", servicio=corto)

    assert respuesta.status_code == 409
    assert respuesta.json()["codigo"] == "cupo_agotado"
    assert (_puesto_de(sesion, r1.id), _puesto_de(sesion, r2.id)) == (p1.id, p2.id)
    assert sesion.scalar(select(Reserva).where(Reserva.cliente_id == escenario["carlos"].id)) is None


def test_ac_210_las_reservas_iniciadas_no_se_mueven(cliente, sesion, escenario, reloj):
    p1, p2 = escenario["puestos"]
    sesion.get(Lavadero, escenario["lavadero"].id).anticipacion_h = 0
    r1 = _dada(sesion, escenario, 0, p2, bogota(12, 7, 10), duracion=90)  # en curso a las 10:30
    r3 = _dada(sesion, escenario, 1, p1, bogota(12, 7, 11, 30))
    reloj.fijar(bogota(12, 7, 10, 30))

    respuesta = _reservar(cliente, escenario, "2026-12-07T11:00:00-05:00")

    assert respuesta.status_code == 201, respuesta.text
    assert _puesto_de(sesion, respuesta.json()["id"]) == p1.id
    assert (_puesto_de(sesion, r3.id), _puesto_de(sesion, r1.id)) == (p2.id, p2.id)


# ---------------------------------------------------------------- AC-211 y AC-213


def test_ac_211_el_resumen_tiene_todos_los_datos_y_no_crea_nada(cliente, sesion, escenario):
    respuesta = cliente.post(
        f"/v1/lavaderos/{escenario['lavadero'].id}/reservas/resumen",
        json=_cuerpo(escenario, "2026-12-07T09:00:00-05:00"),
        headers=_tg(escenario["carlos"]),
    )

    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.json() == {
        "lavadero_id": escenario["lavadero"].id,
        "lavadero": "Lavadero El Sol",
        "servicio_id": escenario["servicio"].id,
        "servicio": "Lavado básico",
        "tipo_vehiculo_id": escenario["tipo"].id,
        "tipo_vehiculo": "Automóvil",
        "fecha": "2026-12-07",
        "inicio": "2026-12-07T09:00:00-05:00",
        "fin": "2026-12-07T10:00:00-05:00",
        "duracion_min": 60,
        "precio": 30000,
    }
    assert sesion.scalars(select(Reserva)).all() == []


def test_ac_211_no_se_pide_placa_ni_otros_datos(cliente, sesion, escenario):
    cuerpo = {**_cuerpo(escenario, "2026-12-07T09:00:00-05:00"), "placa": "ABC123"}
    respuesta = cliente.post(
        f"/v1/lavaderos/{escenario['lavadero'].id}/reservas", json=cuerpo, headers=_tg(escenario["carlos"])
    )
    assert respuesta.status_code == 422
    assert sesion.scalars(select(Reserva)).all() == []


def test_ac_213_confirmacion_automatica_con_resumen_responsable_y_sin_avisos(cliente, sesion, escenario, notificador):
    respuesta = _reservar(cliente, escenario, "2026-12-07T09:00:00-05:00")

    assert respuesta.status_code == 201, respuesta.text
    cuerpo = respuesta.json()
    assert (cuerpo["estado"], cuerpo["version"]) == ("Confirmada", 1)
    assert (cuerpo["inicio"], cuerpo["fin"], cuerpo["precio"]) == (
        "2026-12-07T09:00:00-05:00", "2026-12-07T10:00:00-05:00", 30000,
    )
    reserva = sesion.get(Reserva, cuerpo["id"])
    assert (reserva.duracion_min, reserva.precio, reserva.cliente_id) == (60, 30000, escenario["carlos"].id)
    cambio = sesion.scalars(select(CambioEstadoReserva).where(CambioEstadoReserva.reserva_id == reserva.id)).one()
    assert (cambio.estado_anterior, cambio.estado_nuevo, cambio.responsable_id) == (None, "Confirmada", escenario["carlos"].id)
    assert cambio.creado_en == LUNES_7_00
    registro = sesion.scalars(select(RegistroAuditoria).where(RegistroAuditoria.accion == "reserva_creada")).one()
    assert (registro.responsable_id, registro.entidad_id, registro.creado_en) == (escenario["carlos"].id, reserva.id, LUNES_7_00)
    assert notificador.enviados == []  # DEC-212: ni administrador ni operario reciben aviso


# ---------------------------------------------------------------- AC-230, AC-201 c, AC-205 y AC-229


@pytest.mark.parametrize(
    ("ahora", "inicio", "codigo", "mensaje"),
    [
        pytest.param(LUNES_7_00, "2026-12-07T08:15:00-05:00", "franja_invalida",
                     "No es una hora de inicio válida; las franjas son cada 30 minutos desde las 8:00.", id="a"),
        pytest.param(LUNES_7_00, "2026-12-07T16:30:00-05:00", "fuera_de_horario",
                     "El servicio terminaría después del cierre (17:00).", id="b"),
        pytest.param(LUNES_7_00, "2026-12-13T08:00:00-05:00", "dia_cerrado", "El lavadero no atiende ese día.", id="c"),
        pytest.param(bogota(12, 7, 8, 10), "2026-12-07T09:00:00-05:00", "anticipacion",
                     "No cumple la anticipación mínima de 1 hora.", id="d"),
    ],
)
def test_ac_230_rechazo_al_confirmar_una_hora_invalida(cliente, sesion, escenario, reloj, ahora, inicio, codigo, mensaje):
    reloj.fijar(ahora)

    respuesta = _reservar(cliente, escenario, inicio)

    assert respuesta.status_code == 409
    assert (respuesta.json()["codigo"], respuesta.json()["mensaje"]) == (codigo, mensaje)
    assert sesion.scalars(select(Reserva)).all() == []


def test_ac_201_c_servicio_desactivado_entre_el_resumen_y_la_confirmacion(cliente, sesion, escenario):
    ruta = f"/v1/lavaderos/{escenario['lavadero'].id}/reservas"
    cuerpo = _cuerpo(escenario, "2026-12-07T09:00:00-05:00")
    assert cliente.post(f"{ruta}/resumen", json=cuerpo, headers=_tg(escenario["carlos"])).status_code == 200
    sesion.get(Servicio, escenario["servicio"].id).estado = "Inactivo"
    sesion.flush()

    respuesta = cliente.post(ruta, json=cuerpo, headers=_tg(escenario["carlos"]))

    assert respuesta.status_code == 409
    assert (respuesta.json()["codigo"], respuesta.json()["mensaje"]) == ("no_ofrecido", "El servicio ya no está disponible.")
    assert sesion.scalars(select(Reserva)).all() == []


def test_ac_205_confirmar_mas_alla_del_horizonte_se_rechaza(cliente, escenario, reloj):
    reloj.fijar(bogota(12, 7, 8))
    rechazada = _reservar(cliente, escenario, "2027-01-06T08:30:00-05:00")
    aceptada = _reservar(cliente, escenario, "2027-01-06T08:00:00-05:00")
    assert rechazada.status_code == 409
    assert (rechazada.json()["codigo"], rechazada.json()["mensaje"]) == ("horizonte", "Supera el horizonte de 30 días.")
    assert aceptada.status_code == 201


def test_ac_229_las_16_00_se_muestran_como_16_00_en_resumen_y_confirmacion(cliente, escenario):
    ruta = f"/v1/lavaderos/{escenario['lavadero'].id}/reservas"
    cuerpo = _cuerpo(escenario, "2026-12-07T16:00:00-05:00")
    resumen = cliente.post(f"{ruta}/resumen", json=cuerpo, headers=_tg(escenario["carlos"])).json()
    creada = cliente.post(ruta, json=cuerpo, headers=_tg(escenario["carlos"])).json()
    assert resumen["inicio"] == creada["inicio"] == "2026-12-07T16:00:00-05:00"


def test_dec_567_una_hora_sin_zona_es_hora_de_bogota(cliente, sesion, escenario):
    respuesta = _reservar(cliente, escenario, "2026-12-07T09:00")
    assert respuesta.status_code == 201
    assert respuesta.json()["inicio"] == "2026-12-07T09:00:00-05:00"


def test_dec_552_la_fuente_de_reservas_futuras_lee_la_tabla_reserva(cliente, sesion, escenario, reloj):
    from app.persistencia.repositorios import configuracion as repositorio

    creada = _reservar(cliente, escenario, "2026-12-07T09:00:00-05:00").json()
    futuras = repositorio.reservas_futuras_activas(sesion, escenario["lavadero"].id, reloj.ahora())
    assert [r.reserva_id for r in futuras] == [creada["id"]]
