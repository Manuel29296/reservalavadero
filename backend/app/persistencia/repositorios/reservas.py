"""COMP-009. Acceso a datos de reservas (SPEC-003, ARQ-001 12A).

Todas las consultas filtran por lavadero o por cliente (contexto 3.3, BR-200).
Ocupan un puesto las reservas que no están Canceladas (restricción de exclusión de 12A).
"""

from datetime import date, datetime

from sqlalchemy import and_, func, or_, select, update
from sqlalchemy.orm import Session

from app.dominio.reacomodo import Ocupacion
from app.persistencia.modelos import (
    ESTADO_CANCELADA,
    ESTADO_CONFIRMADA,
    CambioEstadoReserva,
    Lavadero,
    Puesto,
    Reserva,
    Servicio,
    Tarifa,
    TipoVehiculo,
    Usuario,
    Vinculacion,
)
from app.reloj import a_bogota


def puestos_activos(sesion: Session, lavadero_id: int) -> list[int]:
    """BR-204: ids de los puestos Activos, en orden de creación."""
    return list(
        sesion.scalars(
            select(Puesto.id)
            .where(Puesto.lavadero_id == lavadero_id, Puesto.estado == "Activo")
            .order_by(Puesto.id)
        )
    )


def oferta(sesion: Session, lavadero_id: int, servicio_id: int, tipo_vehiculo_id: int):
    """BR-201: (servicio, tipo, tarifa) de la combinación del lavadero, o None si no existe.
    Quien llama revisa que el servicio y el tipo estén Activos."""
    return sesion.execute(
        select(Servicio, TipoVehiculo, Tarifa)
        .join(Tarifa, Tarifa.servicio_id == Servicio.id)
        .join(TipoVehiculo, TipoVehiculo.id == Tarifa.tipo_vehiculo_id)
        .where(
            Tarifa.lavadero_id == lavadero_id,
            Servicio.id == servicio_id,
            TipoVehiculo.id == tipo_vehiculo_id,
        )
        .execution_options(populate_existing=True)
    ).first()


def ocupacion_del_dia(sesion: Session, lavadero_id: int, fecha_local: date, ahora: datetime) -> list[Ocupacion]:
    """BR-203, BR-205: reservas no Canceladas del lavadero ese día que aún no terminan. Las que ya
    empezaron (inicio <= ahora, en curso) quedan fijas (DEC-213)."""
    filas = sesion.execute(
        select(Reserva.id, Reserva.inicio, Reserva.fin, Reserva.puesto_id)
        .where(
            Reserva.lavadero_id == lavadero_id,
            Reserva.fecha_local == fecha_local,
            Reserva.estado != ESTADO_CANCELADA,
            Reserva.fin > ahora,
        )
        .order_by(Reserva.id)
    ).all()
    return [Ocupacion(rid, inicio, fin, puesto, fija=inicio <= ahora) for rid, inicio, fin, puesto in filas]


def mover(sesion: Session, movimientos: dict[int, int], ahora: datetime) -> None:
    """BR-205, ADR-011: cambia el puesto sin subir la versión (el cliente no ve el puesto)."""
    for reserva_id, puesto_id in movimientos.items():
        sesion.execute(
            update(Reserva).where(Reserva.id == reserva_id).values(puesto_id=puesto_id, actualizado_en=ahora)
        )


def insertar_reserva(
    sesion: Session,
    *,
    lavadero_id: int,
    cliente_id: int,
    servicio_id: int,
    tipo_vehiculo_id: int,
    puesto_id: int,
    inicio: datetime,
    fin: datetime,
    duracion_min: int,
    precio: int,
    ahora: datetime,
) -> Reserva:
    """RF-203, BR-211, BR-212: nace Confirmada, con versión 1, la duración y el precio vigentes, y
    con la fila de creación en cambio_estado_reserva (responsable: el cliente, RF-210)."""
    reserva = Reserva(
        lavadero_id=lavadero_id,
        cliente_id=cliente_id,
        servicio_id=servicio_id,
        tipo_vehiculo_id=tipo_vehiculo_id,
        puesto_id=puesto_id,
        inicio=inicio,
        fin=fin,
        fecha_local=a_bogota(inicio).date(),
        duracion_min=duracion_min,
        precio=precio,
        estado=ESTADO_CONFIRMADA,
        version=1,
        creado_en=ahora,
        actualizado_en=ahora,
    )
    sesion.add(reserva)
    sesion.flush()
    sesion.add(
        CambioEstadoReserva(
            reserva_id=reserva.id,
            lavadero_id=lavadero_id,
            estado_anterior=None,
            estado_nuevo=ESTADO_CONFIRMADA,
            responsable_id=cliente_id,
            creado_en=ahora,
        )
    )
    sesion.flush()
    return reserva


# ---------------------------------------------------------------- HU-206 (BR-206)


def en_curso_en_puesto(sesion: Session, lavadero_id: int, puesto_id: int, ahora: datetime) -> Reserva | None:
    """BR-206, DEC-213, CL-208: reserva no Cancelada del puesto con inicio <= ahora < fin."""
    return sesion.scalars(
        select(Reserva)
        .where(
            Reserva.lavadero_id == lavadero_id,
            Reserva.puesto_id == puesto_id,
            Reserva.estado != ESTADO_CANCELADA,
            Reserva.inicio <= ahora,
            Reserva.fin > ahora,
        )
        .order_by(Reserva.fin.desc())
    ).first()


def fechas_con_reservas_en_puesto(sesion: Session, lavadero_id: int, puesto_id: int, ahora: datetime) -> list[date]:
    """BR-206: días (de Bogotá) en que el puesto tiene reservas futuras no Canceladas."""
    return list(
        sesion.scalars(
            select(Reserva.fecha_local)
            .where(
                Reserva.lavadero_id == lavadero_id,
                Reserva.puesto_id == puesto_id,
                Reserva.estado != ESTADO_CANCELADA,
                Reserva.inicio > ahora,
            )
            .distinct()
            .order_by(Reserva.fecha_local)
        )
    )


# ---------------------------------------------------------------- HU-204 (BR-208, BR-209)


def contar_activas(sesion: Session, cliente_id: int, lavadero_id: int, ahora: datetime) -> int:
    """BR-208, DEC-206: activas = Confirmadas que todavía no han empezado, por cliente y lavadero."""
    return sesion.scalar(
        select(func.count())
        .select_from(Reserva)
        .where(
            Reserva.cliente_id == cliente_id,
            Reserva.lavadero_id == lavadero_id,
            Reserva.estado == ESTADO_CONFIRMADA,
            Reserva.inicio > ahora,
        )
    )


def existe_identica(
    sesion: Session, *, cliente_id: int, lavadero_id: int, servicio_id: int, tipo_vehiculo_id: int,
    inicio: datetime, ahora: datetime,
) -> bool:
    """BR-209, DEC-210: misma solicitud (lavadero, servicio, tipo y hora) de una reserva activa."""
    return sesion.scalar(
        select(func.count())
        .select_from(Reserva)
        .where(
            Reserva.cliente_id == cliente_id,
            Reserva.lavadero_id == lavadero_id,
            Reserva.servicio_id == servicio_id,
            Reserva.tipo_vehiculo_id == tipo_vehiculo_id,
            Reserva.inicio == inicio,
            Reserva.estado == ESTADO_CONFIRMADA,
            Reserva.inicio > ahora,
        )
    ) > 0


# ---------------------------------------------------------------- HU-205 (BR-213)


def activas_del_cliente(sesion: Session, cliente_id: int, ahora: datetime) -> list[tuple]:
    """BR-213, DEC-211: reservas activas propias (solo del cliente, BR-200), con el nombre del
    lavadero, del servicio y del tipo; de la más próxima a la más lejana."""
    return list(
        sesion.execute(
            select(Reserva, Lavadero.nombre, Servicio.nombre, TipoVehiculo.nombre)
            .join(Lavadero, Lavadero.id == Reserva.lavadero_id)
            .join(Servicio, Servicio.id == Reserva.servicio_id)
            .join(TipoVehiculo, TipoVehiculo.id == Reserva.tipo_vehiculo_id)
            .where(
                Reserva.cliente_id == cliente_id,
                Reserva.estado == ESTADO_CONFIRMADA,
                Reserva.inicio > ahora,
            )
            .order_by(Reserva.inicio, Reserva.id)
        ).all()
    )


# ---------------------------------------------------------------- Inc 4 (SPEC-004)

ESTADOS_FINALES_HISTORIAL = ("Finalizada", "No asistió", "Cancelada")
TAMANO_PAGINA = 10  # BR-312


def reserva_para_operar(sesion: Session, lavadero_id: int, reserva_id: int) -> Reserva | None:
    """ARQ-001 12C, paso 4: fila de la reserva con FOR UPDATE, solo del lavadero de la ruta (BR-300)."""
    return sesion.scalars(
        select(Reserva)
        .where(Reserva.id == reserva_id, Reserva.lavadero_id == lavadero_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    ).first()


def nombres_de(sesion: Session, reserva: Reserva) -> tuple[str, str, str]:
    """(lavadero, servicio, tipo de vehículo) de una reserva."""
    return (
        sesion.get(Lavadero, reserva.lavadero_id).nombre,
        sesion.get(Servicio, reserva.servicio_id).nombre,
        sesion.get(TipoVehiculo, reserva.tipo_vehiculo_id).nombre,
    )


def agenda(sesion: Session, lavadero_id: int, fecha_local: date) -> list[tuple]:
    """BR-309, DEC-306: reservas no Canceladas del lavadero ese día, por hora de inicio y luego por
    puesto (orden de creación del puesto). Solo del lavadero de la ruta (BR-003)."""
    return list(
        sesion.execute(
            select(Reserva, Usuario.nombre, Usuario.telefono, TipoVehiculo.nombre, Servicio.nombre, Puesto.nombre)
            .join(Usuario, Usuario.id == Reserva.cliente_id)
            .join(TipoVehiculo, TipoVehiculo.id == Reserva.tipo_vehiculo_id)
            .join(Servicio, Servicio.id == Reserva.servicio_id)
            .join(Puesto, Puesto.id == Reserva.puesto_id)
            .where(
                Reserva.lavadero_id == lavadero_id,
                Reserva.fecha_local == fecha_local,
                Reserva.estado != ESTADO_CANCELADA,
            )
            .order_by(Reserva.inicio, Puesto.id, Reserva.id)
        ).all()
    )


def cambios_de_estado(sesion: Session, lavadero_id: int, reserva_ids: list[int]) -> list[tuple]:
    """BR-310, BR-311: cambios de estado (sin la fila de creación) con el nombre vigente del
    responsable y si sigue vinculado al lavadero (vinculación Activa)."""
    if not reserva_ids:
        return []
    vinculado = (
        select(func.count())
        .select_from(Vinculacion)
        .where(
            Vinculacion.usuario_id == CambioEstadoReserva.responsable_id,
            Vinculacion.lavadero_id == lavadero_id,
            Vinculacion.estado == "Activa",
        )
        .scalar_subquery()
    )
    return list(
        sesion.execute(
            select(CambioEstadoReserva.reserva_id, CambioEstadoReserva.estado_nuevo, CambioEstadoReserva.creado_en,
                   Usuario.nombre, vinculado)
            .join(Usuario, Usuario.id == CambioEstadoReserva.responsable_id)
            .where(
                CambioEstadoReserva.lavadero_id == lavadero_id,
                CambioEstadoReserva.reserva_id.in_(reserva_ids),
                CambioEstadoReserva.estado_anterior.is_not(None),
            )
            .order_by(CambioEstadoReserva.creado_en, CambioEstadoReserva.id)
        ).all()
    )


def _condicion_historial(ahora: datetime):
    """BR-312, DEC-308, DEC-312: Finalizadas, No asistió, Canceladas, y Confirmadas o En atención
    cuya hora de fin ya pasó."""
    return or_(
        Reserva.estado.in_(ESTADOS_FINALES_HISTORIAL),
        and_(Reserva.estado.in_((ESTADO_CONFIRMADA, "En atención")), Reserva.fin <= ahora),
    )


def historial(
    sesion: Session, cliente_id: int, ahora: datetime, pagina: int, lavadero_id: int | None = None
) -> tuple[list[tuple], int]:
    """BR-312 (y SPEC-005 BR-414 con lavadero_id): página de 10, de la más reciente a la más antigua.
    Devuelve (filas, total)."""
    condiciones = [Reserva.cliente_id == cliente_id, _condicion_historial(ahora)]
    if lavadero_id is not None:
        condiciones.append(Reserva.lavadero_id == lavadero_id)
    total = sesion.scalar(select(func.count()).select_from(Reserva).where(*condiciones))
    filas = sesion.execute(
        select(Reserva, Lavadero.nombre, Servicio.nombre, TipoVehiculo.nombre)
        .join(Lavadero, Lavadero.id == Reserva.lavadero_id)
        .join(Servicio, Servicio.id == Reserva.servicio_id)
        .join(TipoVehiculo, TipoVehiculo.id == Reserva.tipo_vehiculo_id)
        .where(*condiciones)
        .order_by(Reserva.inicio.desc(), Reserva.id.desc())
        .offset((pagina - 1) * TAMANO_PAGINA)
        .limit(TAMANO_PAGINA)
    ).all()
    return list(filas), total


def tiene_reservas_en_lavadero(sesion: Session, usuario_id: int, lavadero_id: int) -> bool:
    """SPEC-005 BR-406, DEC-428: alguna reserva del usuario en el lavadero, en cualquier estado."""
    return sesion.scalar(
        select(func.count()).select_from(Reserva).where(Reserva.cliente_id == usuario_id, Reserva.lavadero_id == lavadero_id)
    ) > 0
