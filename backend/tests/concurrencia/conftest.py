"""Base de las pruebas de concurrencia de reservas (ARQ-001 12C, "Prueba automática bajo concurrencia").

- Corren contra PostgreSQL real (la base de pruebas del contenedor db), nunca contra SQLite.
- Cada hilo llama al servicio con su propia sesión y su propia conexión, con commit real, y todos
  arrancan juntos con threading.Barrier (_en_paralelo).
- El gancho de pausa duerme unos milisegundos después de leer la capacidad y antes de escribir,
  para forzar el cruce; con el bloqueo del lavadero la segunda operación espera.
- invariantes() es la consulta SQL de 12C: ninguna pareja de reservas no Canceladas del mismo puesto
  se cruza, en ningún instante hay más reservas no Canceladas que puestos Activos y ninguna queda
  fuera del horario.
- Al terminar se borra todo lo creado (también lo que crearon las pruebas).
"""

import time as reloj_de_pared
from collections.abc import Callable
from datetime import datetime, timedelta

import pytest
from sqlalchemy import delete, select, text
from sqlalchemy.orm import Session

from app.dominio.disponibilidad import dentro_del_horario
from app.persistencia.modelos import (
    AsociacionCliente,
    CambioEstadoReserva,
    HorarioDia,
    Lavadero,
    Puesto,
    Recordatorio,
    RegistroAuditoria,
    Reserva,
    Servicio,
    Tarifa,
    TipoVehiculo,
    Usuario,
    Vinculacion,
)
from app.persistencia.repositorios import configuracion as repositorio_configuracion
from app.reloj import RelojFijo
from app.servicios import ganchos_pruebas
from app.servicios.reservas import crear_reserva
from tests.concurrencia.test_ac_079_081_082_lavadero_y_asociacion import _en_paralelo
from tests.fabricas import crear_cliente, crear_lavadero_con_oferta, crear_reserva as crear_reserva_dada

PAUSA_S = 0.05


@pytest.fixture
def pausa(monkeypatch):
    """Activa el punto de pausa del servicio (solo en pruebas)."""
    monkeypatch.setattr(ganchos_pruebas, "pausa", lambda _punto: reloj_de_pared.sleep(PAUSA_S))


@pytest.fixture
def escenario_reservas(motor):
    """Prepara un lavadero con commit real y lo borra al final.

    preparar(ahora, nombre, clientes, puestos=..., dadas=[(puesto_idx, inicio, duracion[, cliente_idx])], **oferta)
    Las reservas dadas son del último cliente, salvo que se indique otro.
    devuelve un dict con ids: lavadero, puestos, servicio, tipo, clientes y reservas dadas.
    """
    lavaderos: list[int] = []
    telegram_ids: list[int] = []

    def preparar(ahora: datetime, nombre: str, clientes: list[int], dadas=(), **opciones) -> dict:
        with Session(motor) as sesion:
            e = crear_lavadero_con_oferta(sesion, ahora, nombre=nombre, direccion=f"Calle {nombre}", **opciones)
            la = e["lavadero"].id
            lavaderos.append(la)
            usuarios = [crear_cliente(sesion, ahora, tg, la, f"Cliente {tg}") for tg in clientes]
            telegram_ids.extend(clientes)
            dueno = usuarios[-1]
            reservas = [
                crear_reserva_dada(
                    sesion, ahora, lavadero_id=la, cliente_id=(usuarios[resto[0]] if resto else dueno).id,
                    servicio_id=e["servicio"].id, tipo_vehiculo_id=e["tipo"].id, puesto_id=e["puestos"][idx].id,
                    inicio=inicio, duracion_min=duracion,
                ).id
                for idx, inicio, duracion, *resto in dadas
            ]
            sesion.commit()
            return {
                "lavadero": la,
                "puestos": [p.id for p in e["puestos"]],
                "servicio": e["servicio"].id,
                "tipo": e["tipo"].id,
                "clientes": [u.id for u in usuarios],
                "dadas": reservas,
            }

    yield preparar

    with Session(motor) as sesion:
        usuarios = select(Usuario.id).where(Usuario.telegram_id.in_(telegram_ids))
        sesion.execute(delete(Recordatorio).where(Recordatorio.lavadero_id.in_(lavaderos)))  # Inc 5
        sesion.execute(delete(CambioEstadoReserva).where(CambioEstadoReserva.lavadero_id.in_(lavaderos)))
        sesion.execute(delete(Reserva).where(Reserva.lavadero_id.in_(lavaderos)))
        sesion.execute(delete(RegistroAuditoria).where(RegistroAuditoria.lavadero_id.in_(lavaderos)))
        sesion.execute(delete(Tarifa).where(Tarifa.lavadero_id.in_(lavaderos)))
        sesion.execute(delete(Servicio).where(Servicio.lavadero_id.in_(lavaderos)))
        sesion.execute(delete(TipoVehiculo).where(TipoVehiculo.lavadero_id.in_(lavaderos)))
        sesion.execute(delete(Puesto).where(Puesto.lavadero_id.in_(lavaderos)))
        sesion.execute(delete(HorarioDia).where(HorarioDia.lavadero_id.in_(lavaderos)))
        sesion.execute(delete(AsociacionCliente).where(AsociacionCliente.lavadero_id.in_(lavaderos)))
        sesion.execute(delete(Vinculacion).where(Vinculacion.lavadero_id.in_(lavaderos)))
        sesion.execute(delete(Usuario).where(Usuario.id.in_(usuarios)))
        sesion.execute(delete(Lavadero).where(Lavadero.id.in_(lavaderos)))
        sesion.commit()


def reservar(motor, ahora: datetime, e: dict, cliente_idx: int, inicio: datetime, servicio_id: int | None = None):
    """Una solicitud de reserva en su propia sesión y conexión (un hilo)."""
    with Session(motor) as sesion:
        usuario = sesion.get(Usuario, e["clientes"][cliente_idx])
        return crear_reserva(
            sesion, RelojFijo(ahora), usuario, lavadero_id=e["lavadero"],
            servicio_id=servicio_id or e["servicio"], tipo_vehiculo_id=e["tipo"], inicio=inicio,
        )


def en_paralelo(tareas: list[Callable[[], object]]):
    return _en_paralelo(tareas)


def codigos(errores: list[BaseException]) -> list[str]:
    return sorted(getattr(e, "codigo", type(e).__name__) for e in errores)


def invariantes(motor, lavadero_id: int) -> None:
    """ARQ-001 12C: consulta de invariantes sobre lo que quedó confirmado en la base."""
    with Session(motor) as sesion:
        superpuestas = sesion.execute(
            text(
                "SELECT count(*) FROM reserva a JOIN reserva b ON a.puesto_id = b.puesto_id AND a.id < b.id "
                "WHERE a.lavadero_id = :l AND a.estado <> 'Cancelada' AND b.estado <> 'Cancelada' "
                "AND tstzrange(a.inicio, a.fin, '[)') && tstzrange(b.inicio, b.fin, '[)')"
            ),
            {"l": lavadero_id},
        ).scalar_one()
        assert superpuestas == 0, "dos reservas se cruzan en un mismo puesto"

        activos = sesion.scalar(
            select(text("count(*)")).select_from(Puesto).where(Puesto.lavadero_id == lavadero_id, Puesto.estado == "Activo")
        )
        reservas = sesion.execute(
            select(Reserva.inicio, Reserva.fin, Reserva.puesto_id).where(
                Reserva.lavadero_id == lavadero_id, Reserva.estado != "Cancelada"
            )
        ).all()
        for inicio, _, _ in reservas:
            simultaneas = sum(1 for i, f, _ in reservas if i <= inicio < f)
            assert simultaneas <= activos, f"sobrecupo a las {inicio}: {simultaneas} reservas con {activos} puestos"
        assert all(puesto in _activos(sesion, lavadero_id) for _, _, puesto in reservas), "reserva en puesto Inactivo"

        horario = repositorio_configuracion.horario_del_lavadero(sesion, lavadero_id)
        assert all(dentro_del_horario(i, f, horario) for i, f, _ in reservas), "reserva fuera del horario"


def _activos(sesion, lavadero_id: int) -> set[int]:
    return set(sesion.scalars(select(Puesto.id).where(Puesto.lavadero_id == lavadero_id, Puesto.estado == "Activo")))


def contar_reservas(motor, lavadero_id: int, cliente_id: int | None = None) -> int:
    with Session(motor) as sesion:
        consulta = select(text("count(*)")).select_from(Reserva).where(
            Reserva.lavadero_id == lavadero_id, Reserva.estado != "Cancelada"
        )
        if cliente_id is not None:
            consulta = consulta.where(Reserva.cliente_id == cliente_id)
        return sesion.scalar(consulta)


def puesto_de(motor, reserva_id: int) -> int:
    with Session(motor) as sesion:
        return sesion.get(Reserva, reserva_id).puesto_id


def minutos(n: int) -> timedelta:
    return timedelta(minutes=n)
