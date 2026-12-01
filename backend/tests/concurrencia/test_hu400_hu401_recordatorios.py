"""HU-400 y HU-401 (SPEC-005 v1.4): recordatorio al cliente y su anulación o reprogramación.

La tarea procesar(ahora) usa su propia conexión dedicada (ARQ-001 12C paso 8, O-01), así que los
datos se confirman de verdad: por eso estas pruebas viven aquí, con el escenario de commit real.
AC P1: AC-401, AC-402 a b c, AC-405 a b, AC-406 a b c, AC-410, AC-411 a b, AC-423 a b c d.
Lógica P2 con prueba mínima: AC-403 a b, AC-404 a b, AC-408.
Datos ficticios; ids de Telegram 7004000xx.
"""

import threading
import time
import zlib
from datetime import timedelta

import pytest
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.integraciones.telegram import NotificadorFalso
from app.persistencia.modelos import Lavadero, Recordatorio, Reserva, Usuario
from app.reloj import RelojFijo
from app.servicios import atencion, ganchos_pruebas
from app.servicios.recordatorios import procesar
from tests.api.test_hu200_disponibilidad import bogota
from tests.concurrencia.conftest import reservar
from tests.fabricas import crear_vinculacion

pytestmark = pytest.mark.p1
CREACION = bogota(12, 7, 7)  # R confirmada el 7/12/2026 a las 7:00 (M = 9/12/2026 7:00)
INICIO_R = bogota(12, 9, 10)


class NotificadorConInstante(NotificadorFalso):
    def __init__(self, falla: bool = False, error: Exception | None = None):
        super().__init__(falla)
        self.instantes: list[float] = []
        self.error = error

    def enviar(self, telegram_id, texto):
        if self.error is not None:
            raise self.error
        self.instantes.append(time.monotonic())
        return super().enviar(telegram_id, texto)


@pytest.fixture
def r(motor, escenario_reservas, request):
    """Lavadero con R de Carlos (cliente 0) creada por el servicio el 7/12 a las 7:00; Ana (1) administra."""
    base = 700400000 + 10 * (zlib.crc32(request.node.name.encode()) % 99_000)
    e = escenario_reservas(CREACION, f"Lavadero Recordatorio {request.node.name[-40:]}", [base + 1, base + 2])
    with Session(motor) as sesion:
        crear_vinculacion(sesion, CREACION, e["clientes"][1], e["lavadero"], "administrador")
        sesion.commit()
    e["r"] = reservar(motor, CREACION, e, 0, INICIO_R)["id"]
    e["telegram"] = base + 1
    return e


def _recordatorios(motor, reserva_id) -> list[tuple]:
    with Session(motor) as sesion:
        return [
            (x.estado, x.momento_m)
            for x in sesion.scalars(select(Recordatorio).where(Recordatorio.reserva_id == reserva_id).order_by(Recordatorio.id))
        ]


def _cancelar(motor, e, ahora, como="cliente"):
    with Session(motor) as sesion:
        idx = 0 if como == "cliente" else 1
        u = sesion.get(Usuario, e["clientes"][idx])
        u.lavadero_elegido_id, u.rol_elegido = e["lavadero"], ("cliente" if como == "cliente" else "administrador")
        sesion.flush()
        funcion = atencion.cancelar_cliente if como == "cliente" else atencion.cancelar_lavadero
        return funcion(sesion, RelojFijo(ahora), u, lavadero_id=e["lavadero"], reserva_id=e["r"], version_esperada=_version(motor, e))


def _modificar(motor, e, ahora, nuevo):
    with Session(motor) as sesion:
        u = sesion.get(Usuario, e["clientes"][0])
        return atencion.modificar(
            sesion, RelojFijo(ahora), u, lavadero_id=e["lavadero"], reserva_id=e["r"], nuevo_inicio=nuevo,
            version_esperada=_version(motor, e),
        )


def _version(motor, e) -> int:
    with Session(motor) as sesion:
        return sesion.get(Reserva, e["r"]).version


# ---------------------------------------------------------------- HU-400


def test_ac_401_recordatorio_enviado_una_sola_vez(motor, r):
    notificador = NotificadorConInstante()
    assert procesar(bogota(12, 9, 6, 59), notificador, motor) == 0

    assert procesar(bogota(12, 9, 7), notificador, motor) == 1
    assert procesar(bogota(12, 9, 7, 0) + timedelta(seconds=30), notificador, motor) == 0

    ((destino, texto),) = notificador.enviados
    assert destino == r["telegram"]
    assert texto.splitlines() == [
        "⏰ Recordatorio de su reserva:",
        "Lavadero: Lavadero Recordatorio " + texto.splitlines()[1].split("Lavadero Recordatorio ", 1)[1],
        texto.splitlines()[2],
        "Servicio: Lavado básico",
        "Vehículo: Automóvil",
        "Fecha: 09/12/2026",
        "Hora: 10:00 a. m. a 11:00 a. m.",
        "👉 Puede cambiarla o cancelarla hasta el 09/12/2026 a las 8:00 a. m.",
    ]
    assert texto.splitlines()[2].startswith("Dirección: Calle ")
    assert _recordatorios(motor, r["r"])[0][0] == "Enviado"


@pytest.mark.parametrize(
    ("confirmacion", "antes", "despues", "programado"),
    [
        pytest.param(bogota(12, 9, 7), 10, 20, True, id="a-7-00"),
        pytest.param(bogota(12, 9, 7, 1), None, None, False, id="b-7-01"),
        pytest.param(bogota(12, 9, 7) + timedelta(seconds=40), 50, 60, True, id="c-7-00-40"),
    ],
)
def test_ac_402_borde_al_crear(motor, escenario_reservas, confirmacion, antes, despues, programado, request):
    base = 700402000 + 10 * ["a", "b", "c"].index(request.node.callspec.id[0])
    e = escenario_reservas(confirmacion, f"Lavadero Borde {request.node.callspec.id}", [base + 1])
    reserva = reservar(motor, confirmacion, e, 0, INICIO_R)
    assert reserva["estado"] == "Confirmada"
    notificador = NotificadorConInstante()
    if not programado:
        assert _recordatorios(motor, reserva["id"]) == []
        return
    siete = bogota(12, 9, 7)
    assert procesar(siete + timedelta(seconds=antes), notificador, motor) == 0  # la confirmación sale primero
    assert procesar(siete + timedelta(seconds=despues), notificador, motor) == 1


@pytest.mark.parametrize(("plazo", "envio"), [(0, bogota(12, 9, 9)), (48, bogota(12, 7, 9))])
def test_ac_404_plazos_extremos(motor, escenario_reservas, plazo, envio):
    base = 700404000 + plazo
    e = escenario_reservas(CREACION, f"Lavadero Plazo {plazo}", [base + 1])
    with Session(motor) as sesion:
        sesion.get(Lavadero, e["lavadero"]).plazo_h = plazo
        sesion.commit()
    reserva = reservar(motor, CREACION, e, 0, INICIO_R)
    ((_, momento),) = _recordatorios(motor, reserva["id"])
    assert momento == envio


@pytest.mark.parametrize(("plazo", "esperado"), [(1, "hasta el 09/12/2026 a las 9:00 a. m."), (4, "Teléfono del lavadero")])
def test_ac_403_cambio_de_plazo_despues_de_programar(motor, r, plazo, esperado):
    with Session(motor) as sesion:
        sesion.get(Lavadero, r["lavadero"]).plazo_h = plazo
        sesion.commit()
    notificador = NotificadorConInstante()
    assert procesar(bogota(12, 9, 7), notificador, motor) == 1
    assert esperado in notificador.enviados[0][1]


def test_ac_408_no_entregado_sin_reintento(motor, r):
    falla = NotificadorConInstante(falla=True)
    assert procesar(bogota(12, 9, 7), falla, motor) == 0
    assert procesar(bogota(12, 9, 7, 1), falla, motor) == 0
    assert [estado for estado, _ in _recordatorios(motor, r["r"])] == ["No entregado"]
    with Session(motor) as sesion:
        assert sesion.get(Reserva, r["r"]).estado == "Confirmada"


@pytest.mark.parametrize(
    ("ahora", "enviado", "estado"),
    [
        pytest.param(bogota(12, 9, 7, 40), True, "Enviado", id="a-7-40"),
        pytest.param(bogota(12, 9, 8), True, "Enviado", id="b-8-00"),
        pytest.param(bogota(12, 9, 8, 1), False, "Descartado", id="c-8-01"),
    ],
)
def test_ac_423_recordatorio_atrasado(motor, r, ahora, enviado, estado):
    notificador = NotificadorConInstante()
    assert procesar(ahora, notificador, motor) == (1 if enviado else 0)
    assert _recordatorios(motor, r["r"])[0][0] == estado
    if enviado:
        assert "hasta el 09/12/2026 a las 8:00 a. m." in notificador.enviados[0][1]


def test_ac_423_d_cancelada_antes_de_la_caida_no_se_envia(motor, r):
    _cancelar(motor, r, bogota(12, 9, 6, 45))
    notificador = NotificadorConInstante()
    assert procesar(bogota(12, 9, 7, 40), notificador, motor) == 0
    assert notificador.enviados == []


# ---------------------------------------------------------------- HU-401


@pytest.mark.parametrize("como", ["cliente", "lavadero"])
def test_ac_405_cancelacion_anula(motor, r, como):
    _cancelar(motor, r, bogota(12, 8, 15), como)
    notificador = NotificadorConInstante()
    assert procesar(bogota(12, 9, 7), notificador, motor) == 0
    assert [estado for estado, _ in _recordatorios(motor, r["r"])] == ["Anulado"]


def test_ac_406_a_modificacion_reprograma(motor, r):
    _modificar(motor, r, bogota(12, 8, 15), bogota(12, 10, 14))
    notificador = NotificadorConInstante()
    assert procesar(bogota(12, 9, 7), notificador, motor) == 0
    assert procesar(bogota(12, 10, 11), notificador, motor) == 1
    assert "Fecha: 10/12/2026" in notificador.enviados[0][1] and "2:00 p. m. a 3:00 p. m." in notificador.enviados[0][1]
    assert [estado for estado, _ in _recordatorios(motor, r["r"])] == ["Anulado", "Enviado"]


def test_ac_406_b_modificacion_despues_de_m_no_reprograma(motor, r):
    _modificar(motor, r, bogota(12, 8, 13, 30), bogota(12, 8, 16))
    assert [estado for estado, _ in _recordatorios(motor, r["r"])] == ["Anulado"]
    assert procesar(bogota(12, 9, 7), NotificadorConInstante(), motor) == 0


def test_ac_406_c_reserva_sin_recordatorio_que_se_modifica(motor, escenario_reservas):
    e = escenario_reservas(bogota(12, 9, 7, 30), "Lavadero R2", [700406031])
    e["r"] = reservar(motor, bogota(12, 9, 7, 30), e, 0, INICIO_R)["id"]
    assert _recordatorios(motor, e["r"]) == []
    _modificar(motor, e, bogota(12, 9, 7, 45), bogota(12, 10, 14))
    notificador = NotificadorConInstante()
    assert procesar(bogota(12, 10, 11), notificador, motor) == 1


def test_ac_411_a_varias_modificaciones_un_solo_recordatorio(motor, r):
    _modificar(motor, r, bogota(12, 8, 15), bogota(12, 10, 14))
    _modificar(motor, r, bogota(12, 8, 16), bogota(12, 11, 9))
    notificador = NotificadorConInstante()
    for instante in (bogota(12, 9, 7), bogota(12, 10, 11), bogota(12, 11, 6)):
        procesar(instante, notificador, motor)
    assert len(notificador.enviados) == 1 and "Fecha: 11/12/2026" in notificador.enviados[0][1]
    with Session(motor) as sesion:
        programados = sesion.scalars(
            select(Recordatorio).where(Recordatorio.reserva_id == r["r"], Recordatorio.estado == "Programado")
        ).all()
    assert programados == []


# ---------------------------------------------------------------- AC-410 y AC-411 b (12C paso 8)


def _bloqueos_consultivos(motor, reserva_id) -> list[int]:
    with motor.connect() as conexion:
        return list(
            conexion.execute(
                text("SELECT pid FROM pg_locks WHERE locktype = 'advisory' AND objid = :id AND classid = 0 AND granted"),
                {"id": reserva_id},
            ).scalars()
        )


@pytest.mark.parametrize("repeticion", range(10))
@pytest.mark.parametrize("operacion", ["cancelacion", "modificacion"])
def test_ac_410_ac_411_b_operacion_durante_el_envio(motor, r, monkeypatch, operacion, repeticion):
    """[cancelacion-durante-envio] y [conexion-dedicada]: la tarea se pausa después de marcar Enviado,
    con el bloqueo consultivo de la reserva tomado; la operación espera y confirma después del envío."""
    pids: list[int] = []
    durante: dict[str, list[int]] = {}
    monkeypatch.setattr(ganchos_pruebas, "pids_tarea", pids)

    def pausa(punto):
        if punto == "recordatorio_enviado":
            time.sleep(0.2)
            durante["bloqueos"] = _bloqueos_consultivos(motor, r["r"])
            time.sleep(0.3)

    monkeypatch.setattr(ganchos_pruebas, "pausa", pausa)
    notificador = NotificadorConInstante()
    siete = bogota(12, 9, 7)
    fin_operacion: list[float] = []

    def operar():
        time.sleep(0.1)  # arranca cuando la tarea ya tiene el bloqueo
        if operacion == "cancelacion":
            _cancelar(motor, r, siete)
        else:
            _modificar(motor, r, siete, bogota(12, 10, 14))
        fin_operacion.append(time.monotonic())

    hilo = threading.Thread(target=operar)
    hilo.start()
    assert procesar(siete, notificador, motor) == 1
    hilo.join(timeout=15)

    assert len(notificador.enviados) == 1 and "Fecha: 09/12/2026" in notificador.enviados[0][1]
    assert notificador.instantes[0] < fin_operacion[0]  # nunca después de registrada la operación
    assert durante["bloqueos"] == pids  # un solo dueño del bloqueo: la conexión de la tarea
    assert _bloqueos_consultivos(motor, r["r"]) == []  # liberado y conexión cerrada
    estados = [estado for estado, _ in _recordatorios(motor, r["r"])]
    if operacion == "cancelacion":
        assert estados == ["Enviado"]
    else:  # AC-411 b 1): luego recibe el de la hora nueva; nunca dos Programados
        assert estados == ["Enviado", "Programado"]
        assert procesar(bogota(12, 10, 11), notificador, motor) == 1


@pytest.mark.parametrize("repeticion", range(10))
def test_ac_410_cancelacion_antes_que_la_tarea(motor, r, monkeypatch, repeticion):
    """[cancelacion-antes]: la cancelación toma primero el bloqueo; la tarea no lo obtiene y en la
    siguiente pasada el recordatorio está Anulado: cero envíos."""
    monkeypatch.setattr(ganchos_pruebas, "pausa", lambda punto: time.sleep(0.5) if punto == "cancelar" else None)
    siete = bogota(12, 9, 7)
    hilo = threading.Thread(target=lambda: _cancelar(motor, r, siete))
    hilo.start()
    time.sleep(0.2)
    notificador = NotificadorConInstante()
    assert procesar(siete, notificador, motor) == 0
    hilo.join(timeout=15)
    assert procesar(siete + timedelta(seconds=10), notificador, motor) == 0
    assert notificador.enviados == []
    assert [estado for estado, _ in _recordatorios(motor, r["r"])] == ["Anulado"]


@pytest.mark.parametrize("repeticion", range(10))
def test_ac_410_error_inesperado_cierra_la_conexion(motor, r, repeticion):
    """[error-inesperado]: la conexión de la tarea se cierra, no queda el bloqueo y una cancelación
    posterior se aplica sin esperar."""
    with pytest.raises(RuntimeError):
        procesar(bogota(12, 9, 7), NotificadorConInstante(error=RuntimeError("falla no prevista")), motor)
    assert _bloqueos_consultivos(motor, r["r"]) == []
    inicio = time.monotonic()
    _cancelar(motor, r, bogota(12, 9, 7, 1))
    assert time.monotonic() - inicio < 2
