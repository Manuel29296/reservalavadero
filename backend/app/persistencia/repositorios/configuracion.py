"""COMP-009. Acceso a datos de la configuración del lavadero (SPEC-002, ARQ-001 12A).

Todas las consultas filtran por lavadero_id (BR-101: la configuración de cada lavadero
está separada de la de los demás).
"""

from datetime import datetime

from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.dominio.configuracion import Tramo
from app.dominio.disponibilidad import IntervaloReserva
from app.persistencia.modelos import ESTADO_CONFIRMADA, HorarioDia, Puesto, Reserva, Servicio, Tarifa, TipoVehiculo

# Puesto, tipo de vehículo y servicio: mismas columnas nombre, nombre_norm y estado (ARQ-001 12A).
Elemento = type[Puesto] | type[TipoVehiculo] | type[Servicio]


# ---------------------------------------------------------------- horario (HU-100)


def horario_del_lavadero(sesion: Session, lavadero_id: int) -> dict[int, Tramo]:
    filas = sesion.scalars(
        select(HorarioDia).where(HorarioDia.lavadero_id == lavadero_id).order_by(HorarioDia.dia_semana)
    ).all()
    return {f.dia_semana: Tramo(f.apertura, f.cierre) for f in filas}


# RF-101, BR-103: el horario nuevo reemplaza completo al anterior (los días ausentes quedan cerrados).
def reemplazar_horario(sesion: Session, lavadero_id: int, horario: dict[int, Tramo]) -> None:
    sesion.execute(delete(HorarioDia).where(HorarioDia.lavadero_id == lavadero_id))
    sesion.add_all(
        HorarioDia(lavadero_id=lavadero_id, dia_semana=dia, apertura=t.apertura, cierre=t.cierre)
        for dia, t in sorted(horario.items())
    )
    sesion.flush()


# ---------------------------------------------------------------- puestos, tipos y servicios


# BR-108, ADR-010, CL-103: el duplicado lo rechaza el índice único (lavadero_id, nombre_norm),
# también si dos solicitudes iguales llegan al mismo tiempo. Devuelve None si ya existía.
def insertar_elemento_si_no_existe(
    sesion: Session, modelo: Elemento, *, lavadero_id: int, nombre: str, nombre_norm: str, ahora: datetime
) -> int | None:
    valores = {"lavadero_id": lavadero_id, "nombre": nombre, "nombre_norm": nombre_norm, "estado": "Activo"}
    if hasattr(modelo, "creado_en"):
        valores["creado_en"] = ahora
    sentencia = (
        insert(modelo)
        .values(**valores)
        .on_conflict_do_nothing(index_elements=["lavadero_id", "nombre_norm"])
        .returning(modelo.id)
    )
    return sesion.execute(sentencia).scalar_one_or_none()


def elementos_del_lavadero(sesion: Session, modelo: Elemento, lavadero_id: int) -> list:
    """En orden de creación (id)."""
    return list(
        sesion.scalars(select(modelo).where(modelo.lavadero_id == lavadero_id).order_by(modelo.id)).all()
    )


def buscar_elemento(sesion: Session, modelo: Elemento, lavadero_id: int, elemento_id: int):
    """BR-101: solo lo encuentra si es de ese lavadero."""
    return sesion.scalars(
        select(modelo)
        .where(modelo.id == elemento_id, modelo.lavadero_id == lavadero_id)
        .execution_options(populate_existing=True)
    ).one_or_none()


# ---------------------------------------------------------------- tarifas (HU-102)


def tarifas_del_lavadero(sesion: Session, lavadero_id: int) -> list[Tarifa]:
    return list(
        sesion.scalars(
            select(Tarifa).where(Tarifa.lavadero_id == lavadero_id).order_by(Tarifa.servicio_id, Tarifa.tipo_vehiculo_id)
        ).all()
    )


# RF-105, BR-112: define o cambia la duración y la tarifa de la combinación (una por servicio y tipo).
def guardar_tarifa(
    sesion: Session, *, lavadero_id: int, servicio_id: int, tipo_vehiculo_id: int, duracion_min: int, precio: int
) -> None:
    sentencia = insert(Tarifa).values(
        lavadero_id=lavadero_id,
        servicio_id=servicio_id,
        tipo_vehiculo_id=tipo_vehiculo_id,
        duracion_min=duracion_min,
        precio=precio,
    )
    sesion.execute(
        sentencia.on_conflict_do_update(
            constraint="uq_tarifa_combinacion",
            set_={"duracion_min": sentencia.excluded.duracion_min, "precio": sentencia.excluded.precio},
        )
    )


# ---------------------------------------------------------------- reservas futuras (RF-111)


# RF-111, BR-107. DEC-552: desde el Inc 3 lee la tabla reserva: reservas futuras activas del
# lavadero (Confirmadas que todavía no han empezado, DEC-206), en orden de inicio.
def reservas_futuras_activas(
    sesion: Session, lavadero_id: int, ahora: datetime
) -> list[IntervaloReserva]:
    filas = sesion.execute(
        select(Reserva.id, Reserva.inicio, Reserva.fin)
        .where(
            Reserva.lavadero_id == lavadero_id,
            Reserva.estado == ESTADO_CONFIRMADA,
            Reserva.inicio > ahora,
        )
        .order_by(Reserva.inicio, Reserva.id)
    ).all()
    return [IntervaloReserva(rid, inicio, fin) for rid, inicio, fin in filas]
