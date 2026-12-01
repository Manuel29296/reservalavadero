"""HU-100 (SPEC-002 v1.1): editar datos y definir días y horario de atención.

AC P1: AC-116 (a y b por la API; c en tests/unit/test_disponibilidad_horario.py), AC-117 y AC-128.
- AC-117 b y c y AC-128 necesitan reservas futuras. La tabla reserva llega en el Inc 3 (DEC-552):
  aquí se reemplaza la fuente de reservas por intervalos de prueba y se verifica la respuesta
  completa de la API (409, cantidad, lista y horario sin cambios). La misma prueba con reservas
  reales de la tabla queda omitida hasta el Inc 3 (DEC-553).
- AC-100 para editar datos y cambiar el horario: test_guardia_operaciones_administrador.py.
- Pruebas mínimas de lógica implementada con prioridad P2 (DEC-554): AC-102 (editar teléfono)
  y AC-126 d (último día con el lavadero Activo).
Datos ficticios; ids de Telegram de la serie 7000010xx.
"""

from datetime import datetime, time

import pytest
from sqlalchemy import select

from app.dominio.disponibilidad import IntervaloReserva
from app.persistencia.modelos import HorarioDia, Lavadero, RegistroAuditoria
from app.persistencia.repositorios import configuracion as repositorio
from app.reloj import ZONA_BOGOTA
from tests.fabricas import crear_horario, crear_lavadero, crear_usuario, crear_vinculacion

pytestmark = pytest.mark.p1

LUNES, VIERNES, DOMINGO = 0, 4, 6


def _tg(telegram_id: int) -> dict[str, str]:
    return {"X-Telegram-Id": str(telegram_id)}


@pytest.fixture
def escenario(sesion, reloj):
    """Lavadero A En configuración, administrado por Ana (con A y el rol administrador elegidos)."""
    ahora = reloj.ahora()
    a = crear_lavadero(sesion, ahora, nombre="Lavadero El Sol", estado="En configuración")
    ana = crear_usuario(sesion, ahora, telegram_id=700001001, nombre="Ana Ríos")
    crear_vinculacion(sesion, ahora, ana.id, a.id, "administrador")
    ana.lavadero_elegido_id, ana.rol_elegido = a.id, "administrador"
    sesion.flush()
    return {"a": a, "ana": ana}


def _horario_en_base(sesion, lavadero_id) -> list[tuple[int, time, time]]:
    sesion.expire_all()
    filas = sesion.scalars(
        select(HorarioDia).where(HorarioDia.lavadero_id == lavadero_id).order_by(HorarioDia.dia_semana)
    ).all()
    return [(f.dia_semana, f.apertura, f.cierre) for f in filas]


def _poner_horario(cliente, escenario, dias):
    return cliente.put(
        f"/v1/lavaderos/{escenario['a'].id}/horario", headers=_tg(escenario["ana"].telegram_id), json=dias
    )


def _con_reservas(monkeypatch, reservas: list[IntervaloReserva]) -> None:
    """DEC-552: hasta el Inc 3 la fuente de reservas futuras se reemplaza en la prueba."""
    monkeypatch.setattr(repositorio, "reservas_futuras_activas", lambda *_: reservas)


def _bogota(dia: int, hora: int, minuto: int = 0) -> datetime:
    return datetime(2026, 12, dia, hora, minuto, tzinfo=ZONA_BOGOTA)


# ---------------------------------------------------------------- AC-116


def test_ac_116_a_lunes_de_8_a_17_y_domingo_sin_marcar_queda_cerrado(cliente, sesion, escenario):
    respuesta = _poner_horario(
        cliente, escenario, [{"dia_semana": LUNES, "apertura": "08:00", "cierre": "17:00"}]
    )

    assert respuesta.status_code == 200, respuesta.text
    assert _horario_en_base(sesion, escenario["a"].id) == [(LUNES, time(8), time(17))]
    consulta = cliente.get(
        f"/v1/lavaderos/{escenario['a'].id}/configuracion", headers=_tg(escenario["ana"].telegram_id)
    ).json()
    horario = consulta["horario"]
    assert len(horario) == 7
    assert horario[LUNES] == {"dia_semana": 0, "atiende": True, "apertura": "08:00", "cierre": "17:00"}
    assert horario[DOMINGO] == {"dia_semana": 6, "atiende": False, "apertura": None, "cierre": None}


@pytest.mark.parametrize(
    ("apertura", "cierre"),
    [pytest.param("17:00", "08:00", id="cierre-antes-de-apertura"), pytest.param("08:00", "08:00", id="igual")],
)
def test_ac_116_b_apertura_igual_o_posterior_al_cierre_se_rechaza_sin_cambios(
    cliente, sesion, escenario, apertura, cierre
):
    crear_horario(sesion, escenario["a"].id, LUNES, time(8), time(17))

    respuesta = _poner_horario(
        cliente, escenario, [{"dia_semana": LUNES, "apertura": apertura, "cierre": cierre}]
    )

    assert respuesta.status_code == 422
    assert respuesta.json()["datos"] == {
        "campo": "cierre",
        "regla": "apertura_antes_de_cierre",
        "dia_semana": LUNES,
    }
    assert _horario_en_base(sesion, escenario["a"].id) == [(LUNES, time(8), time(17))]


# ---------------------------------------------------------------- AC-117


def test_ac_117_a_sin_reservas_fuera_del_horario_el_horario_nuevo_queda_guardado(
    cliente, sesion, escenario
):
    crear_horario(sesion, escenario["a"].id, LUNES, time(8), time(17))
    crear_horario(sesion, escenario["a"].id, VIERNES, time(8), time(17))

    respuesta = _poner_horario(
        cliente,
        escenario,
        [
            {"dia_semana": LUNES, "apertura": "07:30", "cierre": "16:00"},
            {"dia_semana": 5, "apertura": "09:00", "cierre": "13:00"},
        ],
    )

    assert respuesta.status_code == 200, respuesta.text
    assert _horario_en_base(sesion, escenario["a"].id) == [
        (LUNES, time(7, 30), time(16)),
        (5, time(9), time(13)),
    ]
    # RF-112, BR-110: fecha, hora y responsable del cambio.
    registro = sesion.scalars(
        select(RegistroAuditoria).where(RegistroAuditoria.accion == "configuracion_cambiada")
    ).one()
    assert registro.responsable_id == escenario["ana"].id
    assert registro.lavadero_id == escenario["a"].id
    assert registro.datos["cambio"] == "horario"


@pytest.mark.parametrize(
    ("reservas", "cantidad", "lista"),
    [
        pytest.param(
            [IntervaloReserva(1, _bogota(4, 16), _bogota(4, 17))],
            1,
            ["2026-12-04T16:00:00-05:00"],
            id="b-una-reserva",
        ),
        pytest.param(
            [
                IntervaloReserva(2, _bogota(4, 16), _bogota(4, 17)),
                IntervaloReserva(1, _bogota(4, 9), _bogota(4, 10)),
            ],
            2,
            ["2026-12-04T09:00:00-05:00", "2026-12-04T16:00:00-05:00"],
            id="c-dos-reservas",
        ),
    ],
)
def test_ac_117_b_c_cerrar_los_viernes_con_reservas_se_rechaza_e_informa(
    cliente, sesion, escenario, monkeypatch, reservas, cantidad, lista
):
    crear_horario(sesion, escenario["a"].id, VIERNES, time(8), time(17))
    crear_horario(sesion, escenario["a"].id, LUNES, time(8), time(17))
    _con_reservas(monkeypatch, reservas)

    respuesta = _poner_horario(
        cliente, escenario, [{"dia_semana": LUNES, "apertura": "08:00", "cierre": "17:00"}]
    )

    assert respuesta.status_code == 409
    cuerpo = respuesta.json()
    assert cuerpo["codigo"] == "cambio_rechazado"
    assert cuerpo["datos"]["cantidad"] == cantidad
    assert [r["inicio"] for r in cuerpo["datos"]["reservas"]] == lista
    assert _horario_en_base(sesion, escenario["a"].id) == [
        (LUNES, time(8), time(17)),
        (VIERNES, time(8), time(17)),
    ]


# ---------------------------------------------------------------- AC-128


@pytest.mark.parametrize(
    ("apertura", "cierre", "aceptado"),
    [
        pytest.param("08:00", "16:30", False, id="a-cierre-16-30"),
        pytest.param("08:00", "17:00", True, id="b-cierre-17-00"),
        pytest.param("16:30", "18:00", False, id="c-apertura-16-30"),
    ],
)
def test_ac_128_cambio_de_horario_que_corta_una_reserva(
    cliente, sesion, escenario, monkeypatch, apertura, cierre, aceptado
):
    """Reserva del viernes 4/12/2026 de 16:00 a 17:00; se rechaza aunque haya puestos libres
    (la capacidad no interviene en BR-107 b)."""
    crear_horario(sesion, escenario["a"].id, VIERNES, time(8), time(18))
    _con_reservas(monkeypatch, [IntervaloReserva(1, _bogota(4, 16), _bogota(4, 17))])

    respuesta = _poner_horario(
        cliente, escenario, [{"dia_semana": VIERNES, "apertura": apertura, "cierre": cierre}]
    )

    horario = _horario_en_base(sesion, escenario["a"].id)
    if aceptado:
        assert respuesta.status_code == 200, respuesta.text
        assert horario == [(VIERNES, time(8), time(17))]
    else:
        assert respuesta.status_code == 409
        assert respuesta.json()["datos"] == {
            "motivo": "horario",
            "cantidad": 1,
            "reservas": [{"inicio": "2026-12-04T16:00:00-05:00"}],
        }
        assert horario == [(VIERNES, time(8), time(18))]


def _reservas_reales(sesion, escenario, inicios: list[datetime]) -> None:
    """DEC-553 (Inc 3): las reservas futuras salen de la tabla reserva."""
    from tests.fabricas import crear_cliente, crear_puesto, crear_reserva, crear_servicio, crear_tarifa, crear_tipo_vehiculo

    from tests.conftest import INSTANTE_BASE as ahora
    a = escenario["a"].id
    tipo, servicio = crear_tipo_vehiculo(sesion, a, "Automóvil"), crear_servicio(sesion, a, "Lavado básico")
    crear_tarifa(sesion, a, servicio.id, tipo.id, 60, 30000)
    puestos = [crear_puesto(sesion, ahora, a, f"P{i}") for i in (1, 2)]
    carlos = crear_cliente(sesion, ahora, 700001009, a, "Carlos Mejía")
    for i, inicio in enumerate(inicios):
        crear_reserva(sesion, ahora, lavadero_id=a, cliente_id=carlos.id, servicio_id=servicio.id,
                      tipo_vehiculo_id=tipo.id, puesto_id=puestos[i % 2].id, inicio=inicio)


@pytest.mark.parametrize(
    ("dias", "inicios", "codigo", "datos"),
    [
        pytest.param([VIERNES, LUNES], [_bogota(4, 16)], "cambio_rechazado",
                     {"motivo": "horario", "cantidad": 1, "reservas": [{"inicio": "2026-12-04T16:00:00-05:00"}]},
                     id="ac-117-b"),
        pytest.param([VIERNES, LUNES], [_bogota(4, 16), _bogota(4, 9)], "cambio_rechazado",
                     {"motivo": "horario", "cantidad": 2, "reservas": [{"inicio": "2026-12-04T09:00:00-05:00"},
                                                                     {"inicio": "2026-12-04T16:00:00-05:00"}]},
                     id="ac-117-c"),
        pytest.param([VIERNES], [_bogota(4, 16)], "cambio_rechazado",
                     {"motivo": "horario", "cantidad": 1, "reservas": [{"inicio": "2026-12-04T16:00:00-05:00"}]},
                     id="ac-128-a"),
    ],
)
def test_ac_117_ac_128_con_reservas_reales_de_la_tabla_reserva(cliente, sesion, escenario, dias, inicios, codigo, datos):
    """DEC-553: AC-117 b y c (cerrar los viernes) y AC-128 a (cierre 16:30) con la tabla reserva."""
    for dia in dias:
        crear_horario(sesion, escenario["a"].id, dia, time(8), time(17))
    _reservas_reales(sesion, escenario, inicios)
    nuevo = (
        [{"dia_semana": LUNES, "apertura": "08:00", "cierre": "17:00"}]
        if LUNES in dias
        else [{"dia_semana": VIERNES, "apertura": "08:00", "cierre": "16:30"}]
    )

    respuesta = _poner_horario(cliente, escenario, nuevo)

    assert respuesta.status_code == 409
    assert (respuesta.json()["codigo"], respuesta.json()["datos"]) == (codigo, datos)


def test_ac_128_b_con_reserva_real_cierre_17_se_acepta(cliente, sesion, escenario):
    crear_horario(sesion, escenario["a"].id, VIERNES, time(8), time(18))
    _reservas_reales(sesion, escenario, [_bogota(4, 16)])

    respuesta = _poner_horario(cliente, escenario, [{"dia_semana": VIERNES, "apertura": "08:00", "cierre": "17:00"}])

    assert respuesta.status_code == 200, respuesta.text


# ---------------------------------------------------------------- lógica P2 implementada (DEC-554)


@pytest.mark.p2
def test_ac_126_d_con_el_lavadero_activo_no_se_cierra_el_ultimo_dia(cliente, sesion, escenario):
    escenario["a"].estado = "Activo"
    crear_horario(sesion, escenario["a"].id, LUNES, time(8), time(17))

    respuesta = _poner_horario(cliente, escenario, [])

    assert respuesta.status_code == 409
    assert respuesta.json()["codigo"] == "ultimo_dia"
    assert _horario_en_base(sesion, escenario["a"].id) == [(LUNES, time(8), time(17))]


@pytest.mark.p2
def test_ac_112_en_configuracion_se_puede_dejar_sin_dias(cliente, sesion, escenario):
    crear_horario(sesion, escenario["a"].id, LUNES, time(8), time(17))
    assert _poner_horario(cliente, escenario, []).status_code == 200
    assert _horario_en_base(sesion, escenario["a"].id) == []


@pytest.mark.p2
def test_ac_102_editar_telefono_sin_confirmacion_y_con_responsable(cliente, sesion, escenario):
    respuesta = cliente.patch(
        f"/v1/lavaderos/{escenario['a'].id}",
        headers=_tg(escenario["ana"].telegram_id),
        json={"telefono": "3001234567"},
    )

    assert respuesta.status_code == 200, respuesta.text
    sesion.expire_all()
    assert sesion.get(Lavadero, escenario["a"].id).telefono == "3001234567"
    registro = sesion.scalars(
        select(RegistroAuditoria).where(RegistroAuditoria.accion == "configuracion_cambiada")
    ).one()
    assert registro.responsable_id == escenario["ana"].id
    assert "3001234567" not in str(registro.datos)


@pytest.mark.p2
def test_ac_103_editar_a_los_datos_de_otro_lavadero_se_rechaza_sin_revelarlo(
    cliente, sesion, escenario, reloj
):
    crear_lavadero(
        sesion, reloj.ahora(), nombre="Lavadero El Sol", direccion="Calle 10 # 5-20", ciudad="Manizales"
    )

    respuesta = cliente.patch(
        f"/v1/lavaderos/{escenario['a'].id}",
        headers=_tg(escenario["ana"].telegram_id),
        json={"nombre": "  lavadero el sól ", "direccion": "CALLE 10#5 - 20", "ciudad": "manizales"},
    )

    assert respuesta.status_code == 409
    assert respuesta.json()["codigo"] == "lavadero_duplicado"
    sesion.expire_all()
    assert sesion.get(Lavadero, escenario["a"].id).direccion == "Calle 1 # 1-01"
