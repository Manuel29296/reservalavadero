"""HU-102 (SPEC-002 v1.1): tipos de vehículo, servicios, duración y tarifa por combinación.

AC P1: AC-119 (a, b, c; d en lo que no depende de reservas).
- AC-119 d con una reserva ya creada necesita la tabla reserva: omitida hasta el Inc 3 (DEC-553).
- AC-100 para crear, desactivar y reactivar tipos y servicios y para definir tarifas:
  test_guardia_operaciones_administrador.py.
- Pruebas mínimas de lógica implementada con prioridad P2 (DEC-554): AC-120 a (desactivar y
  reactivar), AC-126 b y c (último servicio o tipo con combinación, lavadero Activo).
Datos ficticios; ids de Telegram de la serie 7000012xx.
"""

import pytest
from sqlalchemy import select

from app.persistencia.modelos import RegistroAuditoria, Servicio, Tarifa
from tests.fabricas import (
    crear_lavadero,
    crear_servicio,
    crear_tarifa,
    crear_tipo_vehiculo,
    crear_usuario,
    crear_vinculacion,
)

pytestmark = pytest.mark.p1



def _tg(telegram_id: int) -> dict[str, str]:
    return {"X-Telegram-Id": str(telegram_id)}


@pytest.fixture
def escenario(sesion, reloj):
    ahora = reloj.ahora()
    a = crear_lavadero(sesion, ahora, nombre="Lavadero El Sol", estado="En configuración")
    ana = crear_usuario(sesion, ahora, telegram_id=700001201, nombre="Ana Ríos")
    crear_vinculacion(sesion, ahora, ana.id, a.id, "administrador")
    ana.lavadero_elegido_id, ana.rol_elegido = a.id, "administrador"
    basico = crear_servicio(sesion, a.id, "Lavado básico")
    automovil = crear_tipo_vehiculo(sesion, a.id, "Automóvil")
    moto = crear_tipo_vehiculo(sesion, a.id, "Moto")
    sesion.flush()
    return {"a": a, "ana": ana, "h": _tg(ana.telegram_id), "basico": basico, "automovil": automovil, "moto": moto}


def _tarifa(cliente, e, tipo, cuerpo):
    return cliente.put(
        f"/v1/lavaderos/{e['a'].id}/tarifas/{e['basico'].id}/{e[tipo].id}", headers=e["h"], json=cuerpo
    )


def _ofertas(cliente, e) -> list[tuple[str, str, int, int]]:
    config = cliente.get(f"/v1/lavaderos/{e['a'].id}/configuracion", headers=e["h"]).json()
    return [(o["servicio"], o["tipo_vehiculo"], o["duracion_min"], o["precio"]) for o in config["ofertas"]]


def test_ac_119_a_definir_45_minutos_y_30000_pesos_deja_la_combinacion_ofrecida(cliente, sesion, escenario):
    respuesta = _tarifa(cliente, escenario, "automovil", {"duracion_min": 45, "precio": 30000})

    # Sin confirmación: una sola llamada la deja guardada (DEC-106).
    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.json()["ofrecida"] is True
    assert _ofertas(cliente, escenario) == [("Lavado básico", "Automóvil", 45, 30000)]
    registro = sesion.scalars(
        select(RegistroAuditoria).where(RegistroAuditoria.accion == "configuracion_cambiada")
    ).one()
    assert registro.responsable_id == escenario["ana"].id
    assert registro.datos["cambio"] == "tarifa"


def test_ac_119_a_los_valores_tambien_pueden_llegar_como_texto_de_digitos(cliente, escenario):
    """El bot envía lo que la persona escribió; la API decide si es entero (DEC-559)."""
    respuesta = _tarifa(cliente, escenario, "automovil", {"duracion_min": "45", "precio": " 30000 "})
    assert respuesta.status_code == 200
    assert (respuesta.json()["duracion_min"], respuesta.json()["precio"]) == (45, 30000)


@pytest.mark.parametrize(
    ("cuerpo", "campo"),
    [
        pytest.param({"duracion_min": 0, "precio": 30000}, "duracion_min", id="duracion-0"),
        pytest.param({"duracion_min": -15, "precio": 30000}, "duracion_min", id="duracion-negativa"),
        pytest.param({"duracion_min": 45.5, "precio": 30000}, "duracion_min", id="duracion-decimal"),
        pytest.param({"duracion_min": "1,5", "precio": 30000}, "duracion_min", id="duracion-decimal-texto"),
        pytest.param({"duracion_min": 45, "precio": 0}, "precio", id="tarifa-0"),
        pytest.param({"duracion_min": 45, "precio": -100}, "precio", id="tarifa-negativa"),
        pytest.param({"duracion_min": 45, "precio": 30000.5}, "precio", id="tarifa-decimal"),
        pytest.param({"duracion_min": 45, "precio": "treinta mil"}, "precio", id="tarifa-no-numerica"),
        pytest.param({"duracion_min": 45, "precio": True}, "precio", id="tarifa-booleana"),
    ],
)
def test_ac_119_b_duracion_o_tarifa_invalida_se_rechaza_sin_cambios(cliente, sesion, escenario, cuerpo, campo):
    respuesta = _tarifa(cliente, escenario, "automovil", cuerpo)

    assert respuesta.status_code == 422
    assert respuesta.json()["datos"] == {"campo": campo, "regla": "entero_mayor_que_cero"}
    assert sesion.scalars(select(Tarifa)).all() == []


def test_ac_119_c_moto_sin_duracion_ni_tarifa_no_se_ofrece(cliente, sesion, escenario):
    crear_tarifa(sesion, escenario["a"].id, escenario["basico"].id, escenario["automovil"].id, 45, 30000)

    ofertas = _ofertas(cliente, escenario)

    assert ofertas == [("Lavado básico", "Automóvil", 45, 30000)]
    assert not any(tipo == "Moto" for _, tipo, _, _ in ofertas)


def test_ac_119_d_cambiar_a_60_minutos_y_35000_aplica_a_lo_nuevo(cliente, sesion, escenario):
    """Parte sin reservas: la combinación queda con los valores nuevos para las reservas nuevas."""
    crear_tarifa(sesion, escenario["a"].id, escenario["basico"].id, escenario["automovil"].id, 45, 30000)

    respuesta = _tarifa(cliente, escenario, "automovil", {"duracion_min": 60, "precio": 35000})

    assert respuesta.status_code == 200
    assert _ofertas(cliente, escenario) == [("Lavado básico", "Automóvil", 60, 35000)]
    assert len(sesion.scalars(select(Tarifa)).all()) == 1  # una sola tarifa por combinación


def test_ac_119_d_la_reserva_ya_creada_conserva_45_minutos_y_30000(cliente, sesion, escenario):
    """BR-112, DEC-553: la reserva creada antes del cambio conserva su duración y su precio."""
    from datetime import datetime

    from app.persistencia.modelos import Reserva
    from app.reloj import ZONA_BOGOTA
    from tests.conftest import INSTANTE_BASE
    from tests.fabricas import crear_cliente, crear_puesto, crear_reserva

    a = escenario["a"].id
    crear_tarifa(sesion, a, escenario["basico"].id, escenario["automovil"].id, 45, 30000)
    carlos = crear_cliente(sesion, INSTANTE_BASE, 700001209, a, "Carlos Mejía")
    reserva = crear_reserva(
        sesion, INSTANTE_BASE, lavadero_id=a, cliente_id=carlos.id, servicio_id=escenario["basico"].id,
        tipo_vehiculo_id=escenario["automovil"].id, puesto_id=crear_puesto(sesion, INSTANTE_BASE, a, "P1").id,
        inicio=datetime(2026, 12, 7, 9, tzinfo=ZONA_BOGOTA), duracion_min=45, precio=30000,
    )

    assert _tarifa(cliente, escenario, "automovil", {"duracion_min": 60, "precio": 35000}).status_code == 200

    sesion.expire_all()
    guardada = sesion.get(Reserva, reserva.id)
    assert (guardada.duracion_min, guardada.precio) == (45, 30000)

def test_rf_103_rf_104_crear_tipo_y_servicio(cliente, escenario):
    tipo = cliente.post(f"/v1/lavaderos/{escenario['a'].id}/tipos-vehiculo", headers=escenario["h"], json={"nombre": "Camioneta"})
    servicio = cliente.post(f"/v1/lavaderos/{escenario['a'].id}/servicios", headers=escenario["h"], json={"nombre": "Polichado"})
    assert (tipo.status_code, tipo.json()["estado"]) == (201, "Activo")
    assert (servicio.status_code, servicio.json()["nombre"]) == (201, "Polichado")
    repetido = cliente.post(
        f"/v1/lavaderos/{escenario['a'].id}/servicios", headers=escenario["h"], json={"nombre": "  lavado basico "}
    )
    assert repetido.status_code == 409


def test_br_104_servicio_inactivo_no_se_ofrece_aunque_tenga_tarifa(cliente, sesion, escenario):
    escenario["basico"].estado = "Inactivo"
    crear_tarifa(sesion, escenario["a"].id, escenario["basico"].id, escenario["automovil"].id, 45, 30000)
    assert _ofertas(cliente, escenario) == []


# ---------------------------------------------------------------- lógica P2 implementada (DEC-554)


@pytest.mark.p2
def test_ac_120_a_desactivar_y_reactivar_un_servicio(cliente, sesion, escenario):
    base = f"/v1/lavaderos/{escenario['a'].id}/servicios/{escenario['basico'].id}"
    assert cliente.post(f"{base}/desactivacion", headers=escenario["h"]).json()["estado"] == "Inactivo"
    assert cliente.post(f"{base}/reactivacion", headers=escenario["h"]).json()["estado"] == "Activo"


@pytest.mark.p2
@pytest.mark.parametrize(("entidad", "clave", "codigo"), [("servicios", "basico", "ultimo_servicio"), ("tipos-vehiculo", "automovil", "ultimo_tipo")])
def test_ac_126_b_c_ultimo_servicio_o_tipo_con_combinacion_en_lavadero_activo(
    cliente, sesion, escenario, entidad, clave, codigo
):
    escenario["a"].estado = "Activo"
    crear_tarifa(sesion, escenario["a"].id, escenario["basico"].id, escenario["automovil"].id, 45, 30000)

    respuesta = cliente.post(
        f"/v1/lavaderos/{escenario['a'].id}/{entidad}/{escenario[clave].id}/desactivacion", headers=escenario["h"]
    )

    assert respuesta.status_code == 409
    assert respuesta.json()["codigo"] == codigo
    sesion.expire_all()
    assert sesion.get(Servicio, escenario["basico"].id).estado == "Activo"
