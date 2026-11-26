"""AC-003 (SPEC-001 v1.4, HU-001, CL-002, RNF-004): dos aceptaciones del aviso al mismo tiempo.

Estas pruebas usan conexiones propias con commit real (no la transacción que se deshace
del conftest), porque la garantía la da la base de datos (ADR-010). Al final borran
lo que crearon. Datos ficticios.
"""

import threading
import time

import pytest
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.persistencia.modelos import RegistroAuditoria, Usuario
from app.reloj import RelojFijo
from app.servicios.identidad import ResultadoRegistro, registrar_usuario
from tests.conftest import INSTANTE_BASE

pytestmark = pytest.mark.p1


@pytest.fixture
def limpiar(motor):
    ids: list[int] = []
    yield ids
    with Session(motor) as sesion:
        usuarios = select(Usuario.id).where(Usuario.telegram_id.in_(ids))
        sesion.execute(delete(RegistroAuditoria).where(RegistroAuditoria.responsable_id.in_(usuarios)))
        sesion.execute(delete(Usuario).where(Usuario.telegram_id.in_(ids)))
        sesion.commit()


def _aceptar(sesion: Session, telegram_id: int, nombre: str) -> ResultadoRegistro:
    return registrar_usuario(
        sesion,
        RelojFijo(INSTANTE_BASE),
        telegram_id=telegram_id,
        acepta=True,
        version=1,
        nombre=nombre,
        alias=None,
    )


def _contar(motor, telegram_id: int) -> tuple[int, int]:
    with Session(motor) as sesion:
        usuarios = sesion.scalar(
            select(func.count()).select_from(Usuario).where(Usuario.telegram_id == telegram_id)
        )
        registros = sesion.scalar(
            select(func.count())
            .select_from(RegistroAuditoria)
            .join(Usuario, Usuario.id == RegistroAuditoria.responsable_id)
            .where(
                Usuario.telegram_id == telegram_id,
                RegistroAuditoria.accion == "usuario_registrado",
            )
        )
    return usuarios, registros


class _SesionQueEsperaAlConfirmar(Session):
    """Retiene el commit hasta que la prueba lo libere, para forzar el cruce de solicitudes."""

    def __init__(self, *args, liberar: threading.Event, **kwargs):
        super().__init__(*args, **kwargs)
        self._liberar = liberar

    def commit(self) -> None:
        self._liberar.wait(timeout=10)
        super().commit()


def test_ac_003_dos_aceptaciones_cruzadas_crean_un_solo_usuario(motor, limpiar):
    telegram_id = 700000100
    limpiar.append(telegram_id)
    liberar = threading.Event()
    resultados: dict[str, tuple[int, bool]] = {}

    def primera() -> None:
        with _SesionQueEsperaAlConfirmar(motor, liberar=liberar) as sesion:
            r = _aceptar(sesion, telegram_id, "Laura Gómez")
            resultados["primera"] = (r.usuario.id, r.creado)

    def segunda() -> None:
        with Session(motor) as sesion:
            r = _aceptar(sesion, telegram_id, "Laura Gómez")
            resultados["segunda"] = (r.usuario.id, r.creado)

    hilo_1 = threading.Thread(target=primera)
    hilo_1.start()
    time.sleep(0.3)  # la primera ya insertó y espera para confirmar
    hilo_2 = threading.Thread(target=segunda)
    hilo_2.start()
    time.sleep(0.3)
    # La segunda llegó antes de que terminara la primera: la base la hace esperar.
    assert hilo_2.is_alive()
    liberar.set()
    hilo_1.join(timeout=10)
    hilo_2.join(timeout=10)

    assert _contar(motor, telegram_id) == (1, 1)
    id_primera, creado_primera = resultados["primera"]
    id_segunda, creado_segunda = resultados["segunda"]
    assert (creado_primera, creado_segunda) == (True, False)
    assert id_primera == id_segunda


def test_ac_003_varias_aceptaciones_simultaneas_crean_un_solo_usuario(motor, limpiar):
    telegram_id = 700000101
    limpiar.append(telegram_id)
    cantidad = 5
    barrera = threading.Barrier(cantidad)
    errores: list[BaseException] = []

    def aceptar() -> None:
        try:
            with Session(motor) as sesion:
                barrera.wait(timeout=10)
                _aceptar(sesion, telegram_id, "Laura Gómez")
        except BaseException as error:  # se reporta en la aserción
            errores.append(error)

    hilos = [threading.Thread(target=aceptar) for _ in range(cantidad)]
    for hilo in hilos:
        hilo.start()
    for hilo in hilos:
        hilo.join(timeout=15)

    assert errores == []
    assert _contar(motor, telegram_id) == (1, 1)
