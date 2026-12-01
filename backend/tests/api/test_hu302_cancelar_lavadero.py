"""HU-302 (SPEC-004 v1.3): el administrador cancela una reserva no iniciada y se avisa al cliente.

AC P1: AC-300 f, AC-313 (Ana), AC-314 a y b. Lógica P2 con prueba mínima: AC-315.
AC-325 b (concurrencia) en tests/concurrencia/test_ac_325_331_spec004.py.
"""

import pytest

from app.integraciones.telegram import NotificadorFalso
from app.persistencia.modelos import Puesto, Reserva
from tests.api.escenario_spec004 import bogota, dar, elegir, escenario4, tg  # noqa: F401
from tests.fabricas import crear_asociacion

pytestmark = pytest.mark.p1


def _cancelar(cliente, e, r, quien="ana", version=1):
    return cliente.post(
        f"/v1/lavaderos/{r.lavadero_id}/reservas/{r.id}/cancelacion-lavadero",
        json={"version_esperada": version}, headers=tg(e[quien]),
    )


def _estado(sesion, r):
    sesion.expire_all()
    x = sesion.get(Reserva, r.id)
    return x.estado, x.cancelado_por


def test_ac_314_a_cancelacion_por_el_administrador_con_aviso(cliente, sesion, escenario4, reloj, notificador):
    e = escenario4
    e["a"]["lavadero"].anticipacion_h = 0
    r = dar(sesion, e, "carlos", bogota(12, 9, 10), puesto=0)
    dar(sesion, e, "diana", bogota(12, 9, 10), puesto=1)
    reloj.fijar(bogota(12, 9, 9, 30))  # fuera del plazo del cliente

    respuesta = _cancelar(cliente, e, r)

    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.json()["aviso_entregado"] is True
    assert _estado(sesion, r) == ("Cancelada", "lavadero")
    agenda = cliente.get(f"/v1/lavaderos/{e['la']}/agenda", params={"fecha": "2026-12-09"}, headers=tg(e["ana"])).json()
    assert r.id not in [x["id"] for x in agenda["reservas"]]
    a = e["a"]
    horas = cliente.get(
        f"/v1/lavaderos/{e['la']}/disponibilidad",
        params={"servicio_id": a["servicio"].id, "tipo_vehiculo_id": a["tipo"].id, "fecha": "2026-12-09"},
        headers=tg(e["diana"]),
    ).json()["horas"]
    assert "2026-12-09T10:00:00-05:00" in horas
    ((destino, texto),) = notificador.enviados
    assert destino == e["carlos"].telegram_id
    assert all(dato in texto for dato in ("Lavadero El Sol", "Lavado básico", "09/12/2026", "10:00 a. m."))


def test_ac_314_b_aviso_no_entregado_la_cancelacion_se_mantiene(cliente, sesion, escenario4, reloj):
    from app.api.dependencias import obtener_notificador

    e = escenario4
    r = dar(sesion, e, "carlos", bogota(12, 9, 10))
    falla = NotificadorFalso(falla=True)
    cliente.app.dependency_overrides[obtener_notificador] = lambda: falla

    respuesta = _cancelar(cliente, e, r)

    assert (respuesta.status_code, respuesta.json()["aviso_entregado"]) == (200, False)
    assert _estado(sesion, r) == ("Cancelada", "lavadero")
    assert falla.enviados == []


@pytest.mark.parametrize(("estado", "codigo"), [("Confirmada", "reserva_iniciada"), ("En atención", "estado_no_permite")])
def test_ac_313_ana_no_cancela_una_reserva_iniciada_o_en_atencion(cliente, sesion, escenario4, reloj, estado, codigo):
    e = escenario4
    r = dar(sesion, e, "carlos", bogota(12, 9, 10), estado=estado)
    reloj.fijar(bogota(12, 9, 10, 30))

    respuesta = _cancelar(cliente, e, r)

    assert (respuesta.status_code, respuesta.json()["codigo"]) == (409, codigo)
    assert _estado(sesion, r)[0] == estado


def test_ac_300_f_ana_con_el_rol_cliente_requiere_el_rol_administrador(cliente, sesion, escenario4, reloj):
    e = escenario4
    crear_asociacion(sesion, reloj.ahora(), e["ana"].id, e["la"])
    elegir(sesion, e["ana"], e["la"], "cliente")
    r = dar(sesion, e, "carlos", bogota(12, 9, 10))

    respuesta = _cancelar(cliente, e, r)

    assert (respuesta.status_code, respuesta.json()["codigo"]) == (403, "requiere_rol_administrador")
    assert _estado(sesion, r)[0] == "Confirmada"


@pytest.mark.parametrize("quien", ["beto", "bruno"])
def test_ac_300_c_e_operario_o_administrador_de_otro_lavadero_no_cancelan(cliente, sesion, escenario4, quien):
    e = escenario4
    r = dar(sesion, e, "carlos", bogota(12, 9, 10))

    respuesta = _cancelar(cliente, e, r, quien=quien)

    assert respuesta.status_code == 403
    assert _estado(sesion, r)[0] == "Confirmada"


def test_ac_315_cancelar_para_destrabar_la_desactivacion_de_un_puesto(cliente, sesion, escenario4):
    e = escenario4
    p1, p2 = e["a"]["puestos"]
    r9 = dar(sesion, e, "carlos", bogota(12, 7, 9), puesto=0)
    r930 = dar(sesion, e, "diana", bogota(12, 7, 9, 30), puesto=1)
    desactivar = lambda: cliente.post(  # noqa: E731
        f"/v1/lavaderos/{e['la']}/puestos/{p2.id}/desactivacion", headers=tg(e["ana"])
    )
    primera = desactivar()
    assert (primera.status_code, primera.json()["datos"]["cantidad"]) == (409, 1)

    assert _cancelar(cliente, e, r930).status_code == 200
    assert desactivar().status_code == 200

    sesion.expire_all()
    assert sesion.get(Puesto, p2.id).estado == "Inactivo"
    assert sesion.get(Reserva, r9.id).puesto_id == p1.id
