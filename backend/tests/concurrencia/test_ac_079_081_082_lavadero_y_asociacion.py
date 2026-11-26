"""Concurrencia de HU-003 y HU-002 (SPEC-001 v1.4, RNF-004, ADR-010). Pruebas QA.

- AC-079: la confirmación del registro de un lavadero llega dos veces al mismo tiempo (mismo usuario).
- AC-081: dos usuarios distintos registran al mismo tiempo lavaderos duplicados según BR-012 (CL-020).
- AC-082: dos (o más) asociaciones al mismo lavadero llegan al mismo tiempo (CL-023).

Son AC P2 (ARQ-001 12F); se agregan en la pasada P1 de HU-003 y HU-002 porque la garantía
(índices únicos uq_lavadero_identidad y uq_asociacion_cliente) ya está implementada.
Usan conexiones propias con commit real (no la transacción que se deshace del conftest)
y al final borran lo que crearon. Datos ficticios; ids de Telegram de la serie 7000090xx.
"""

import threading
import time
from collections.abc import Callable

import pytest
from sqlalchemy import delete, func, or_, select
from sqlalchemy.orm import Session

from app.api.errores import ErrorDominio
from app.persistencia.modelos import (
    AsociacionCliente,
    Lavadero,
    RegistroAuditoria,
    Usuario,
    Vinculacion,
)
from app.reloj import RelojFijo
from app.servicios.identidad import asociar_cliente, registrar_lavadero
from tests.conftest import INSTANTE_BASE
from tests.fabricas import crear_lavadero, crear_usuario

pytestmark = pytest.mark.p2

EL_SOL = {
    "nombre": "Lavadero El Sol",
    "direccion": "Calle 10 # 5-20",
    "ciudad": "Manizales",
    "telefono": "3001234567",
}


@pytest.fixture
def escenario(motor):
    """Crea filas con commit real y las borra al terminar (también las que crearon las pruebas)."""
    telegram_ids: list[int] = []
    lavaderos_previos: list[int] = []

    def crear_usuarios(*ids: int) -> list[int]:
        with Session(motor) as sesion:
            usuarios = [crear_usuario(sesion, INSTANTE_BASE, t, nombre=f"Usuario {t}") for t in ids]
            sesion.commit()
            telegram_ids.extend(ids)
            return [u.id for u in usuarios]

    def crear_lavadero_activo(**datos) -> int:
        with Session(motor) as sesion:
            lavadero = crear_lavadero(sesion, INSTANTE_BASE, estado="Activo", **datos)
            sesion.commit()
            lavaderos_previos.append(lavadero.id)
            return lavadero.id

    yield crear_usuarios, crear_lavadero_activo

    with Session(motor) as sesion:
        usuarios = select(Usuario.id).where(Usuario.telegram_id.in_(telegram_ids))
        lavaderos_creados = select(Vinculacion.lavadero_id).where(Vinculacion.usuario_id.in_(usuarios))
        ids_lavaderos = set(sesion.scalars(lavaderos_creados)) | set(lavaderos_previos)
        sesion.execute(
            delete(RegistroAuditoria).where(
                or_(
                    RegistroAuditoria.responsable_id.in_(usuarios),
                    RegistroAuditoria.lavadero_id.in_(ids_lavaderos),
                )
            )
        )
        sesion.execute(delete(Vinculacion).where(Vinculacion.usuario_id.in_(usuarios)))
        sesion.execute(delete(AsociacionCliente).where(AsociacionCliente.usuario_id.in_(usuarios)))
        sesion.execute(delete(Usuario).where(Usuario.telegram_id.in_(telegram_ids)))
        sesion.execute(delete(Lavadero).where(Lavadero.id.in_(ids_lavaderos)))
        sesion.commit()


def _en_paralelo(tareas: list[Callable[[], object]]) -> tuple[list[object], list[BaseException]]:
    """Lanza las tareas a la vez (barrera) y devuelve sus resultados y errores."""
    barrera = threading.Barrier(len(tareas))
    resultados: list[object] = []
    errores: list[BaseException] = []
    candado = threading.Lock()

    def correr(tarea: Callable[[], object]) -> None:
        try:
            barrera.wait(timeout=10)
            resultado = tarea()
            with candado:
                resultados.append(resultado)
        except BaseException as error:  # se revisa en las aserciones
            with candado:
                errores.append(error)

    hilos = [threading.Thread(target=correr, args=(t,)) for t in tareas]
    for hilo in hilos:
        hilo.start()
    for hilo in hilos:
        hilo.join(timeout=20)
    return resultados, errores


def _registrar(motor, usuario_id: int, datos: dict[str, str], sesion_cls=Session, **kwargs) -> int:
    with sesion_cls(motor, **kwargs) as sesion:
        usuario = sesion.get(Usuario, usuario_id)
        return registrar_lavadero(sesion, RelojFijo(INSTANTE_BASE), usuario, **datos).id


def _contar_lavaderos(motor, ciudad: str = "Manizales") -> int:
    with Session(motor) as sesion:
        return sesion.scalar(
            select(func.count())
            .select_from(Lavadero)
            .where(Lavadero.nombre_norm == "lavadero el sol", Lavadero.ciudad_norm == ciudad.lower())
        )


def _administradores_de_el_sol(motor) -> list[int]:
    with Session(motor) as sesion:
        return list(
            sesion.scalars(
                select(Vinculacion.usuario_id)
                .join(Lavadero, Lavadero.id == Vinculacion.lavadero_id)
                .where(Lavadero.nombre_norm == "lavadero el sol", Vinculacion.rol == "administrador")
            )
        )


# ---------------------------------------------------------------- AC-079


def test_ac_079_doble_confirmacion_simultanea_del_mismo_usuario_crea_un_solo_lavadero(motor, escenario):
    crear_usuarios, _ = escenario
    (laura,) = crear_usuarios(700009001)

    resultados, errores = _en_paralelo([lambda: _registrar(motor, laura, EL_SOL)] * 3)

    assert _contar_lavaderos(motor) == 1
    assert len(resultados) == 1
    assert _administradores_de_el_sol(motor) == [laura]
    # Las confirmaciones repetidas se rechazan como duplicado, sin error interno.
    assert [(e.estado_http, e.codigo) for e in errores if isinstance(e, ErrorDominio)] == [
        (409, "lavadero_duplicado")
    ] * 2
    assert len(errores) == 2


# ---------------------------------------------------------------- AC-081


class _SesionQueEsperaAlConfirmar(Session):
    """Retiene el commit hasta que la prueba lo libere, para forzar el cruce de solicitudes."""

    def __init__(self, *args, liberar: threading.Event, **kwargs):
        super().__init__(*args, **kwargs)
        self._liberar = liberar

    def commit(self) -> None:
        self._liberar.wait(timeout=10)
        super().commit()


def test_ac_081_dos_usuarios_registran_duplicados_cruzados_se_crea_uno_y_el_otro_es_rechazado(
    motor, escenario
):
    crear_usuarios, _ = escenario
    laura, mario = crear_usuarios(700009011, 700009012)
    variante = {**EL_SOL, "nombre": "LAVADERO EL SOL", "direccion": "calle 10  # 5-20"}
    liberar = threading.Event()
    resultados: dict[str, object] = {}

    def primero() -> None:
        resultados["laura"] = _registrar(
            motor, laura, EL_SOL, sesion_cls=_SesionQueEsperaAlConfirmar, liberar=liberar
        )

    def segundo() -> None:
        try:
            resultados["mario"] = _registrar(motor, mario, variante)
        except ErrorDominio as error:
            resultados["mario"] = error

    hilo_1 = threading.Thread(target=primero)
    hilo_1.start()
    time.sleep(0.3)  # Laura ya insertó y espera para confirmar
    hilo_2 = threading.Thread(target=segundo)
    hilo_2.start()
    time.sleep(0.3)
    assert hilo_2.is_alive()  # la base hace esperar a Mario hasta que Laura confirme
    liberar.set()
    hilo_1.join(timeout=10)
    hilo_2.join(timeout=10)

    assert isinstance(resultados["laura"], int)
    rechazo = resultados["mario"]
    assert isinstance(rechazo, ErrorDominio)
    assert (rechazo.estado_http, rechazo.codigo, rechazo.datos) == (409, "lavadero_duplicado", {})
    assert _contar_lavaderos(motor) == 1
    assert _administradores_de_el_sol(motor) == [laura]


def test_ac_081_varios_usuarios_simultaneos_con_duplicados_crean_un_solo_lavadero(motor, escenario):
    crear_usuarios, _ = escenario
    ids = crear_usuarios(700009021, 700009022, 700009023, 700009024)
    variantes = [
        EL_SOL,
        {**EL_SOL, "nombre": "LAVADERO EL SOL", "direccion": "calle 10  # 5-20"},
        {**EL_SOL, "nombre": "  lavadero  el sól ", "direccion": "CALLE 10#5 - 20", "ciudad": "manizales"},
        {**EL_SOL, "nombre": "Lavadero El Sol", "ciudad": " MANIZALES "},
    ]

    resultados, errores = _en_paralelo(
        [lambda u=u, d=d: _registrar(motor, u, d) for u, d in zip(ids, variantes, strict=True)]
    )

    assert _contar_lavaderos(motor) == 1
    assert len(resultados) == 1
    assert len(_administradores_de_el_sol(motor)) == 1
    assert [(e.estado_http, e.codigo) for e in errores if isinstance(e, ErrorDominio)] == [
        (409, "lavadero_duplicado")
    ] * 3
    assert len(errores) == 3


# ---------------------------------------------------------------- AC-082


def _asociar(motor, usuario_id: int, **entrada) -> bool:
    with Session(motor) as sesion:
        usuario = sesion.get(Usuario, usuario_id)
        return asociar_cliente(sesion, RelojFijo(INSTANTE_BASE), usuario, **entrada).ya_asociado


def _asociaciones(motor, usuario_id: int, lavadero_id: int) -> int:
    with Session(motor) as sesion:
        return sesion.scalar(
            select(func.count())
            .select_from(AsociacionCliente)
            .where(AsociacionCliente.usuario_id == usuario_id, AsociacionCliente.lavadero_id == lavadero_id)
        )


def test_ac_082_asociaciones_simultaneas_al_mismo_lavadero_dejan_una_sola(motor, escenario):
    crear_usuarios, crear_lavadero_activo = escenario
    (carlos,) = crear_usuarios(700009031)
    a = crear_lavadero_activo(nombre="Lavadero Concurrencia A", direccion="Calle 90 # 9-09")
    with Session(motor) as sesion:
        codigo = sesion.get(Lavadero, a).codigo_publico

    # Mezcla enlace (código) y lista (id), como si la persona tocara ambos a la vez.
    tareas = [lambda: _asociar(motor, carlos, codigo_publico=codigo)] * 3 + [
        lambda: _asociar(motor, carlos, lavadero_id=a)
    ] * 2
    resultados, errores = _en_paralelo(tareas)

    assert errores == []
    assert _asociaciones(motor, carlos, a) == 1
    # Una sola solicitud la creó; las demás informan que ya estaba asociado (AC-006 b).
    assert sorted(resultados) == [False, True, True, True, True]
