"""AC-080 (SPEC-001 v1.4, HU-005, RNF-004, CL-006, BR-010): el mismo código ingresado al mismo tiempo.

"Dado un código Pendiente del lavadero A que no ha vencido, cuando dos usuarios lo ingresan
al mismo tiempo, entonces solo uno queda como operario de A, el código queda Usado y el otro
usuario recibe un mensaje de código no válido."

AC P2 (ARQ-001 12F); QA lo adelanta en la pasada P1 de HU-005 porque la garantía ya está
implementada (bloqueo del lavadero + UPDATE condicionado, DEC-537). Pruebas QA.
Usan conexiones propias con commit real (no la transacción que se deshace del conftest)
y al final borran lo que crearon. Datos ficticios; ids de Telegram de la serie 7000091xx.
"""

import threading
import time
from datetime import timedelta

import pytest
from sqlalchemy import delete, func, or_, select
from sqlalchemy.orm import Session

from app.api.errores import ErrorDominio
from app.persistencia.modelos import (
    CodigoInvitacion,
    Lavadero,
    RegistroAuditoria,
    Usuario,
    Vinculacion,
)
from app.reloj import RelojFijo
from app.servicios.identidad import canjear_codigo
from tests.conftest import INSTANTE_BASE
from tests.concurrencia.test_ac_079_081_082_lavadero_y_asociacion import _en_paralelo
from tests.fabricas import (
    crear_codigo_pendiente,
    crear_lavadero,
    crear_usuario,
    crear_vinculacion,
)

pytestmark = pytest.mark.p2

# El código se genera a las 09:00 y se ingresa a las 09:30 (no ha vencido).
INGRESO = INSTANTE_BASE + timedelta(minutes=30)


@pytest.fixture
def escenario(motor):
    """Lavadero A con su administradora y un código Pendiente, más los usuarios pedidos.

    Todo con commit real; al terminar se borra lo creado (también lo que crearon las pruebas).
    """
    telegram_ids: list[int] = []
    lavaderos: list[int] = []

    def preparar(admin_tg: int, *otros_tg: int) -> tuple[int, int, str, list[int]]:
        with Session(motor) as sesion:
            a = crear_lavadero(
                sesion, INSTANTE_BASE, nombre=f"Lavadero Canje {admin_tg}", direccion=f"Calle {admin_tg}"
            )
            lavaderos.append(a.id)
            ana = crear_usuario(sesion, INSTANTE_BASE, admin_tg, nombre="Ana Ríos")
            telegram_ids.append(admin_tg)
            crear_vinculacion(sesion, INSTANTE_BASE, ana.id, a.id, "administrador")
            codigo = crear_codigo_pendiente(sesion, INSTANTE_BASE, a.id, ana.id)
            otros = [crear_usuario(sesion, INSTANTE_BASE, t, nombre=f"Usuario {t}") for t in otros_tg]
            telegram_ids.extend(otros_tg)
            sesion.commit()
            return a.id, codigo.id, codigo.codigo, [u.id for u in otros]

    yield preparar

    with Session(motor) as sesion:
        usuarios = select(Usuario.id).where(Usuario.telegram_id.in_(telegram_ids))
        sesion.execute(
            delete(RegistroAuditoria).where(
                or_(
                    RegistroAuditoria.responsable_id.in_(usuarios),
                    RegistroAuditoria.lavadero_id.in_(lavaderos),
                )
            )
        )
        sesion.execute(delete(Vinculacion).where(Vinculacion.lavadero_id.in_(lavaderos)))
        sesion.execute(delete(CodigoInvitacion).where(CodigoInvitacion.lavadero_id.in_(lavaderos)))
        sesion.execute(delete(Usuario).where(Usuario.telegram_id.in_(telegram_ids)))
        sesion.execute(delete(Lavadero).where(Lavadero.id.in_(lavaderos)))
        sesion.commit()


def _canjear(motor, usuario_id: int, codigo: str, sesion_cls=Session, **kwargs) -> int:
    with sesion_cls(motor, **kwargs) as sesion:
        usuario = sesion.get(Usuario, usuario_id)
        return canjear_codigo(sesion, RelojFijo(INGRESO), usuario, codigo=codigo).vinculacion.usuario_id


def _operarios_de(motor, lavadero_id: int) -> list[int]:
    with Session(motor) as sesion:
        return list(
            sesion.scalars(
                select(Vinculacion.usuario_id).where(
                    Vinculacion.lavadero_id == lavadero_id, Vinculacion.rol == "operario"
                )
            )
        )


def _estado_codigo(motor, codigo_id: int) -> tuple[str, int | None]:
    with Session(motor) as sesion:
        codigo = sesion.get(CodigoInvitacion, codigo_id)
        return codigo.estado, codigo.usado_por


def _usos_auditados(motor, codigo_id: int) -> int:
    with Session(motor) as sesion:
        return sesion.scalar(
            select(func.count())
            .select_from(RegistroAuditoria)
            .where(RegistroAuditoria.accion == "codigo_usado", RegistroAuditoria.entidad_id == codigo_id)
        )


def _rechazos(errores: list[BaseException]) -> list[tuple[int, str]]:
    return [(e.estado_http, e.codigo) for e in errores if isinstance(e, ErrorDominio)]


# ---------------------------------------------------------------- AC-080


def test_ac_080_dos_usuarios_ingresan_el_mismo_codigo_a_la_vez_solo_uno_queda_operario(motor, escenario):
    """AC-080: dos usuarios a la vez (barrera). Uno gana; el otro recibe 409 "codigo_no_valido"."""
    a, codigo_id, codigo, (pia, tito) = escenario(700009101, 700009102, 700009103)

    resultados, errores = _en_paralelo(
        [lambda: _canjear(motor, pia, codigo), lambda: _canjear(motor, tito, codigo)]
    )

    assert len(resultados) == 1 and len(errores) == 1
    assert _rechazos(errores) == [(409, "codigo_no_valido")]
    ganador = resultados[0]
    assert ganador in (pia, tito)
    assert _operarios_de(motor, a) == [ganador]  # una sola vinculación
    assert _estado_codigo(motor, codigo_id) == ("Usado", ganador)
    assert _usos_auditados(motor, codigo_id) == 1  # el código se usó una sola vez


class _SesionQueEsperaAlConfirmar(Session):
    """Retiene el commit hasta que la prueba lo libere, para forzar el cruce de solicitudes."""

    def __init__(self, *args, liberar: threading.Event, **kwargs):
        super().__init__(*args, **kwargs)
        self._liberar = liberar

    def commit(self) -> None:
        self._liberar.wait(timeout=10)
        super().commit()


def test_ac_080_cruce_forzado_el_segundo_espera_y_recibe_codigo_no_valido(motor, escenario):
    """AC-080, DEC-537: el primero ya marcó el código y no ha confirmado; el segundo queda
    esperando (bloqueo del lavadero) y, al confirmar el primero, recibe "codigo_no_valido"."""
    a, codigo_id, codigo, (pia, tito) = escenario(700009111, 700009112, 700009113)
    liberar = threading.Event()
    resultados: dict[str, object] = {}

    def primero() -> None:
        resultados["pia"] = _canjear(
            motor, pia, codigo, sesion_cls=_SesionQueEsperaAlConfirmar, liberar=liberar
        )

    def segundo() -> None:
        try:
            resultados["tito"] = _canjear(motor, tito, codigo)
        except ErrorDominio as error:
            resultados["tito"] = error

    hilo_1 = threading.Thread(target=primero)
    hilo_1.start()
    time.sleep(0.3)  # Pía ya tomó el bloqueo, marcó el código y espera para confirmar
    hilo_2 = threading.Thread(target=segundo)
    hilo_2.start()
    time.sleep(0.3)
    assert hilo_2.is_alive()  # la base hace esperar a Tito hasta que Pía confirme
    liberar.set()
    hilo_1.join(timeout=10)
    hilo_2.join(timeout=10)

    assert resultados["pia"] == pia
    rechazo = resultados["tito"]
    assert isinstance(rechazo, ErrorDominio)
    assert (rechazo.estado_http, rechazo.codigo) == (409, "codigo_no_valido")
    assert _operarios_de(motor, a) == [pia]
    assert _estado_codigo(motor, codigo_id) == ("Usado", pia)
    assert _usos_auditados(motor, codigo_id) == 1


def test_ac_080_cinco_usuarios_a_la_vez_solo_uno_queda_operario(motor, escenario):
    """AC-080, RNF-004 (más carga): cinco usuarios distintos a la vez; uno gana, cuatro rechazos."""
    ids_tg = (700009122, 700009123, 700009124, 700009125, 700009126)
    a, codigo_id, codigo, usuarios = escenario(700009121, *ids_tg)

    resultados, errores = _en_paralelo([lambda u=u: _canjear(motor, u, codigo) for u in usuarios])

    assert len(resultados) == 1
    assert _rechazos(errores) == [(409, "codigo_no_valido")] * 4 and len(errores) == 4
    assert _operarios_de(motor, a) == resultados
    assert _estado_codigo(motor, codigo_id) == ("Usado", resultados[0])
    assert _usos_auditados(motor, codigo_id) == 1


def test_rnf_004_el_mismo_usuario_envia_el_codigo_dos_veces_a_la_vez_queda_una_vinculacion(
    motor, escenario
):
    """RNF-004 (doble envío del mismo usuario): una sola vinculación y ningún error interno."""
    a, codigo_id, codigo, (pia,) = escenario(700009131, 700009132)

    resultados, errores = _en_paralelo([lambda: _canjear(motor, pia, codigo)] * 2)

    assert resultados == [pia]
    # El segundo ya encuentra su vinculación (DEC-539: el rol se revisa antes que el código).
    assert _rechazos(errores) == [(409, "ya_tiene_rol")] and len(errores) == 1
    assert _operarios_de(motor, a) == [pia]
    assert _estado_codigo(motor, codigo_id) == ("Usado", pia)
