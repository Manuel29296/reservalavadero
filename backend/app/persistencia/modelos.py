"""COMP-009. Modelos de las tablas (ARQ-001 v1.2, 12A y 12E).

Inc 1: usuario, lavadero, vinculacion, asociacion_cliente, codigo_invitacion y registro_auditoria.
Inc 2 (SPEC-002): horario_dia (HU-100) y las demás tablas de configuración en sus HU.
Las fechas y horas se guardan como timestamptz en UTC (ADR-007).
Las restricciones de unicidad viven en la base (ADR-010).
"""

from datetime import date, datetime, time
from typing import Any

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Identity,
    Index,
    Integer,
    MetaData,
    Text,
    Time,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

# TQ-006: alfabeto de los códigos de invitación y del código público del lavadero.
ALFABETO_CODIGOS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"

ROLES_ELEGIBLES = ("administrador", "operario", "cliente")
ROLES_TRABAJO = ("administrador", "operario")
ESTADOS_LAVADERO = ("En configuración", "Activo")
ESTADOS_VINCULACION = ("Activa", "Desvinculada")
ESTADOS_CODIGO = ("Pendiente", "Usado", "Anulado")  # Vencido es derivado (BR-010)


def _en(valores: tuple[str, ...]) -> str:
    return ", ".join(f"'{v}'" for v in valores)


CONVENCION_NOMBRES = {
    "pk": "pk_%(table_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "ix": "ix_%(table_name)s_%(column_0_name)s",
}


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=CONVENCION_NOMBRES)


def _id() -> Mapped[int]:
    return mapped_column(BigInteger, Identity(), primary_key=True)


def _instante(nulo: bool = False) -> Any:
    return mapped_column(DateTime(timezone=True), nullable=nulo)


class Usuario(Base):
    """Tabla de plataforma (RF-001, RF-003, RF-011, BR-001)."""

    __tablename__ = "usuario"

    id: Mapped[int] = _id()
    telegram_id: Mapped[int] = mapped_column(BigInteger, nullable=False, unique=True)  # AC-003
    nombre: Mapped[str] = mapped_column(Text, nullable=False)
    alias: Mapped[str | None] = mapped_column(Text)
    telefono: Mapped[str | None] = mapped_column(Text)
    aviso_version: Mapped[int] = mapped_column(Integer, nullable=False)
    aviso_aceptado_en: Mapped[datetime] = _instante()
    lavadero_elegido_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("lavadero.id"))
    rol_elegido: Mapped[str | None] = mapped_column(Text)
    creado_en: Mapped[datetime] = _instante()

    __table_args__ = (
        CheckConstraint("telefono ~ '^[0-9]{10}$'", name="telefono_formato"),
        CheckConstraint("aviso_version = 1", name="aviso_version_valida"),
        CheckConstraint(f"rol_elegido IN ({_en(ROLES_ELEGIBLES)})", name="rol_elegido_valido"),
        CheckConstraint(
            "(lavadero_elegido_id IS NULL) = (rol_elegido IS NULL)",
            name="eleccion_completa",
        ),
    )


class Lavadero(Base):
    """RF-005, RF-006, RF-016, RF-017. Fila objeto del bloqueo FOR NO KEY UPDATE (ADR-005)."""

    __tablename__ = "lavadero"

    id: Mapped[int] = _id()
    nombre: Mapped[str] = mapped_column(Text, nullable=False)
    direccion: Mapped[str] = mapped_column(Text, nullable=False)
    ciudad: Mapped[str] = mapped_column(Text, nullable=False)
    telefono: Mapped[str] = mapped_column(Text, nullable=False)
    nombre_norm: Mapped[str] = mapped_column(Text, nullable=False)
    direccion_norm: Mapped[str] = mapped_column(Text, nullable=False)
    ciudad_norm: Mapped[str] = mapped_column(Text, nullable=False)
    estado: Mapped[str] = mapped_column(
        Text, nullable=False, server_default=text("'En configuración'")
    )
    codigo_publico: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    # BR-106, DEC-108 (SPEC-002, HU-103): parámetros de reserva con sus valores iniciales.
    intervalo_min: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("30"))
    anticipacion_h: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("1"))
    horizonte_d: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("30"))
    plazo_h: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("2"))
    max_reservas_activas: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("3"))
    creado_en: Mapped[datetime] = _instante()

    __table_args__ = (
        CheckConstraint("intervalo_min IN (15, 30, 60)", name="intervalo_valido"),
        CheckConstraint("anticipacion_h BETWEEN 0 AND 24", name="anticipacion_valida"),
        CheckConstraint("horizonte_d BETWEEN 1 AND 90", name="horizonte_valido"),
        CheckConstraint("plazo_h BETWEEN 0 AND 48", name="plazo_valido"),
        CheckConstraint("max_reservas_activas BETWEEN 1 AND 10", name="max_reservas_valido"),
        CheckConstraint("char_length(btrim(nombre)) BETWEEN 1 AND 100", name="nombre_longitud"),
        CheckConstraint(
            "char_length(btrim(direccion)) BETWEEN 1 AND 100", name="direccion_longitud"
        ),
        CheckConstraint("char_length(btrim(ciudad)) BETWEEN 1 AND 100", name="ciudad_longitud"),
        CheckConstraint("telefono ~ '^[0-9]{10}$'", name="telefono_formato"),
        CheckConstraint(f"estado IN ({_en(ESTADOS_LAVADERO)})", name="estado_valido"),
        CheckConstraint(
            f"codigo_publico ~ '^LAV-[{ALFABETO_CODIGOS}]{{6}}$'", name="codigo_publico_formato"
        ),
        UniqueConstraint(
            "nombre_norm", "direccion_norm", "ciudad_norm", name="uq_lavadero_identidad"
        ),  # BR-012, AC-081
    )


class Vinculacion(Base):
    """Rol de trabajo de un usuario en un lavadero (RF-005, RF-008, RF-009, BR-008, BR-009)."""

    __tablename__ = "vinculacion"

    id: Mapped[int] = _id()
    usuario_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("usuario.id"), nullable=False)
    lavadero_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("lavadero.id"), nullable=False)
    rol: Mapped[str] = mapped_column(Text, nullable=False)
    estado: Mapped[str] = mapped_column(Text, nullable=False)
    codigo_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("codigo_invitacion.id"))
    creado_en: Mapped[datetime] = _instante()
    desvinculado_en: Mapped[datetime | None] = _instante(nulo=True)
    desvinculado_por: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("usuario.id"))

    __table_args__ = (
        CheckConstraint(f"rol IN ({_en(ROLES_TRABAJO)})", name="rol_valido"),
        CheckConstraint(f"estado IN ({_en(ESTADOS_VINCULACION)})", name="estado_valido"),
        CheckConstraint(
            "rol <> 'administrador' OR estado = 'Activa'", name="administrador_siempre_activo"
        ),
        # BR-009: un solo rol de trabajo activo por usuario y lavadero.
        Index(
            "uq_vinculacion_activa",
            "usuario_id",
            "lavadero_id",
            unique=True,
            postgresql_where=text("estado = 'Activa'"),
        ),
        # BR-008: un solo administrador por lavadero.
        Index(
            "uq_vinculacion_administrador",
            "lavadero_id",
            unique=True,
            postgresql_where=text("rol = 'administrador'"),
        ),
    )


class AsociacionCliente(Base):
    """Cliente asociado a un lavadero (RF-004, BR-009, BR-016)."""

    __tablename__ = "asociacion_cliente"

    id: Mapped[int] = _id()
    usuario_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("usuario.id"), nullable=False)
    lavadero_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("lavadero.id"), nullable=False)
    creado_en: Mapped[datetime] = _instante()

    __table_args__ = (
        UniqueConstraint("usuario_id", "lavadero_id", name="uq_asociacion_cliente"),  # AC-082
    )


class CodigoInvitacion(Base):
    """Código de invitación de operarios (RF-007, RF-008, RF-018, RF-019, BR-010)."""

    __tablename__ = "codigo_invitacion"

    id: Mapped[int] = _id()
    lavadero_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("lavadero.id"), nullable=False)
    codigo: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    estado: Mapped[str] = mapped_column(Text, nullable=False)
    generado_por: Mapped[int] = mapped_column(BigInteger, ForeignKey("usuario.id"), nullable=False)
    generado_en: Mapped[datetime] = _instante()
    vence_en: Mapped[datetime] = _instante()
    usado_por: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("usuario.id"))
    usado_en: Mapped[datetime | None] = _instante(nulo=True)
    anulado_por: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("usuario.id"))
    anulado_en: Mapped[datetime | None] = _instante(nulo=True)

    __table_args__ = (
        CheckConstraint(f"codigo ~ '^[{ALFABETO_CODIGOS}]{{8}}$'", name="codigo_formato"),
        CheckConstraint(f"estado IN ({_en(ESTADOS_CODIGO)})", name="estado_valido"),
        CheckConstraint("vence_en = generado_en + interval '24 hours'", name="vence_en_24_horas"),
        CheckConstraint(
            "(estado = 'Pendiente' AND usado_por IS NULL AND usado_en IS NULL"
            " AND anulado_por IS NULL AND anulado_en IS NULL)"
            " OR (estado = 'Usado' AND usado_por IS NOT NULL AND usado_en IS NOT NULL"
            " AND anulado_por IS NULL AND anulado_en IS NULL)"
            " OR (estado = 'Anulado' AND anulado_por IS NOT NULL AND anulado_en IS NOT NULL"
            " AND usado_por IS NULL AND usado_en IS NULL)",
            name="coherencia_estado",
        ),
    )


class RegistroAuditoria(Base):
    """RF-013, BR-006. Sin endpoint de consulta; se revisa con SQL (DEC-019)."""

    __tablename__ = "registro_auditoria"

    id: Mapped[int] = _id()
    lavadero_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("lavadero.id"))
    responsable_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("usuario.id"))
    accion: Mapped[str] = mapped_column(Text, nullable=False)
    entidad: Mapped[str | None] = mapped_column(Text)
    entidad_id: Mapped[int | None] = mapped_column(BigInteger)
    datos: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    creado_en: Mapped[datetime] = _instante()


class HorarioDia(Base):
    """RF-101, BR-103 (SPEC-002). Un tramo por día; un día sin fila es día cerrado."""

    __tablename__ = "horario_dia"

    id: Mapped[int] = _id()
    lavadero_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("lavadero.id"), nullable=False)
    dia_semana: Mapped[int] = mapped_column(Integer, nullable=False)  # 0 lunes a 6 domingo
    apertura: Mapped[time] = mapped_column(Time, nullable=False)
    cierre: Mapped[time] = mapped_column(Time, nullable=False)

    __table_args__ = (
        CheckConstraint("dia_semana BETWEEN 0 AND 6", name="dia_semana_valido"),
        CheckConstraint("apertura < cierre", name="apertura_antes_de_cierre"),  # AC-116 b
        UniqueConstraint("lavadero_id", "dia_semana", name="uq_horario_dia"),  # BR-103
    )


ESTADOS_ELEMENTO = ("Activo", "Inactivo")  # puesto, tipo de vehículo y servicio (BR-111)


class Puesto(Base):
    """RF-102, BR-102, BR-108 (SPEC-002). La capacidad real es el número de puestos Activos.
    El orden de creación es el orden de id (BR-204 de SPEC-003)."""

    __tablename__ = "puesto"

    id: Mapped[int] = _id()
    lavadero_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("lavadero.id"), nullable=False)
    nombre: Mapped[str] = mapped_column(Text, nullable=False)
    nombre_norm: Mapped[str] = mapped_column(Text, nullable=False)
    estado: Mapped[str] = mapped_column(Text, nullable=False)
    creado_en: Mapped[datetime] = _instante()

    __table_args__ = (
        CheckConstraint("char_length(btrim(nombre)) BETWEEN 1 AND 100", name="nombre_longitud"),
        CheckConstraint(f"estado IN ({_en(ESTADOS_ELEMENTO)})", name="estado_valido"),
        UniqueConstraint("lavadero_id", "nombre_norm", name="uq_puesto_nombre"),  # BR-108
        UniqueConstraint("id", "lavadero_id", name="uq_puesto_id_lavadero"),  # FK compuesta (Inc 3)
    )


class TipoVehiculo(Base):
    """RF-103, BR-108, BR-111, BR-113 (SPEC-002). Columnas como puesto, sin creado_en (ARQ-001 12A)."""

    __tablename__ = "tipo_vehiculo"

    id: Mapped[int] = _id()
    lavadero_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("lavadero.id"), nullable=False)
    nombre: Mapped[str] = mapped_column(Text, nullable=False)
    nombre_norm: Mapped[str] = mapped_column(Text, nullable=False)
    estado: Mapped[str] = mapped_column(Text, nullable=False)

    __table_args__ = (
        CheckConstraint("char_length(btrim(nombre)) BETWEEN 1 AND 100", name="nombre_longitud"),
        CheckConstraint(f"estado IN ({_en(ESTADOS_ELEMENTO)})", name="estado_valido"),
        UniqueConstraint("lavadero_id", "nombre_norm", name="uq_tipo_vehiculo_nombre"),  # BR-108
        UniqueConstraint("id", "lavadero_id", name="uq_tipo_vehiculo_id_lavadero"),
    )


class Servicio(Base):
    """RF-104, BR-108, BR-111, BR-113 (SPEC-002). Igual que tipo_vehiculo (ARQ-001 12A)."""

    __tablename__ = "servicio"

    id: Mapped[int] = _id()
    lavadero_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("lavadero.id"), nullable=False)
    nombre: Mapped[str] = mapped_column(Text, nullable=False)
    nombre_norm: Mapped[str] = mapped_column(Text, nullable=False)
    estado: Mapped[str] = mapped_column(Text, nullable=False)

    __table_args__ = (
        CheckConstraint("char_length(btrim(nombre)) BETWEEN 1 AND 100", name="nombre_longitud"),
        CheckConstraint(f"estado IN ({_en(ESTADOS_ELEMENTO)})", name="estado_valido"),
        UniqueConstraint("lavadero_id", "nombre_norm", name="uq_servicio_nombre"),  # BR-108
        UniqueConstraint("id", "lavadero_id", name="uq_servicio_id_lavadero"),
    )


class Tarifa(Base):
    """Combinación servicio y tipo de vehículo con duración y precio (RF-105, RF-106, BR-104).
    Las FK compuestas impiden mezclar lavaderos (ARQ-001 12A)."""

    __tablename__ = "tarifa"

    id: Mapped[int] = _id()
    lavadero_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("lavadero.id"), nullable=False)
    servicio_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    tipo_vehiculo_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    duracion_min: Mapped[int] = mapped_column(Integer, nullable=False)
    precio: Mapped[int] = mapped_column(Integer, nullable=False)

    __table_args__ = (
        CheckConstraint("duracion_min > 0", name="duracion_positiva"),  # DEC-103
        CheckConstraint("precio > 0", name="precio_positivo"),  # DEC-104
        UniqueConstraint("servicio_id", "tipo_vehiculo_id", name="uq_tarifa_combinacion"),
        ForeignKeyConstraint(
            ["servicio_id", "lavadero_id"], ["servicio.id", "servicio.lavadero_id"],
            name="fk_tarifa_servicio_lavadero",
        ),
        ForeignKeyConstraint(
            ["tipo_vehiculo_id", "lavadero_id"], ["tipo_vehiculo.id", "tipo_vehiculo.lavadero_id"],
            name="fk_tarifa_tipo_vehiculo_lavadero",
        ),
    )


# ---------------------------------------------------------------- Inc 3 (SPEC-003)

ESTADOS_RESERVA = ("Confirmada", "En atención", "Finalizada", "No asistió", "Cancelada")
ESTADO_CONFIRMADA = "Confirmada"
ESTADO_CANCELADA = "Cancelada"


class Reserva(Base):
    """RF-203, RF-204 (SPEC-003); ARQ-001 12A. Guarda la duración y el precio vigentes al crearla
    (BR-112 de SPEC-002, BR-211). La restricción de exclusión por puesto e intervalo (ADR-005) y el
    índice único parcial de solicitudes idénticas (ADR-010) viven en la migración 0006."""

    __tablename__ = "reserva"

    id: Mapped[int] = _id()
    lavadero_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("lavadero.id"), nullable=False)
    cliente_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("usuario.id"), nullable=False)
    servicio_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    tipo_vehiculo_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    puesto_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    inicio: Mapped[datetime] = _instante()
    fin: Mapped[datetime] = _instante()
    fecha_local: Mapped[date] = mapped_column(Date, nullable=False)
    duracion_min: Mapped[int] = mapped_column(Integer, nullable=False)
    precio: Mapped[int] = mapped_column(Integer, nullable=False)
    estado: Mapped[str] = mapped_column(Text, nullable=False)
    cancelado_por: Mapped[str | None] = mapped_column(Text)
    # ADR-011: sube en cancelación, modificación o transición (SPEC-004); no por reacomodo.
    version: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("1"))
    creado_en: Mapped[datetime] = _instante()
    actualizado_en: Mapped[datetime] = _instante()

    __table_args__ = (
        UniqueConstraint("id", "lavadero_id", name="uq_reserva_id_lavadero"),
        ForeignKeyConstraint(
            ["servicio_id", "lavadero_id"], ["servicio.id", "servicio.lavadero_id"],
            name="fk_reserva_servicio_lavadero",
        ),
        ForeignKeyConstraint(
            ["tipo_vehiculo_id", "lavadero_id"], ["tipo_vehiculo.id", "tipo_vehiculo.lavadero_id"],
            name="fk_reserva_tipo_vehiculo_lavadero",
        ),
        ForeignKeyConstraint(
            ["puesto_id", "lavadero_id"], ["puesto.id", "puesto.lavadero_id"],
            name="fk_reserva_puesto_lavadero",
        ),
        CheckConstraint(f"estado IN ({_en(ESTADOS_RESERVA)})", name="estado_valido"),
    )


class CambioEstadoReserva(Base):
    """Historial de estados de la reserva (ARQ-001 12A). En el Inc 3 solo la fila de creación
    (estado_anterior nulo, Confirmada, responsable = el cliente, RF-210)."""

    __tablename__ = "cambio_estado_reserva"

    id: Mapped[int] = _id()
    reserva_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    lavadero_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    estado_anterior: Mapped[str | None] = mapped_column(Text)
    estado_nuevo: Mapped[str] = mapped_column(Text, nullable=False)
    responsable_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("usuario.id"), nullable=False)
    creado_en: Mapped[datetime] = _instante()

    __table_args__ = (
        ForeignKeyConstraint(
            ["reserva_id", "lavadero_id"], ["reserva.id", "reserva.lavadero_id"],
            name="fk_cambio_estado_reserva_reserva_lavadero",
        ),
    )


# ---------------------------------------------------------------- Inc 5 (SPEC-005)

ESTADOS_RECORDATORIO = ("Programado", "Enviado", "No entregado", "Anulado", "Descartado")


class Recordatorio(Base):
    """RF-400 a RF-402, BR-400 a BR-404, BR-413 (SPEC-005); ARQ-001 12A y 12H. Hereda el lavadero de la
    reserva. A lo sumo uno Programado por reserva (índice único parcial de la migración 0007)."""

    __tablename__ = "recordatorio"

    id: Mapped[int] = _id()
    reserva_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    lavadero_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    momento_m: Mapped[datetime] = _instante()
    estado: Mapped[str] = mapped_column(Text, nullable=False)
    creado_en: Mapped[datetime] = _instante()
    procesado_en: Mapped[datetime | None] = _instante(nulo=True)
    detalle: Mapped[str | None] = mapped_column(Text)

    __table_args__ = (
        ForeignKeyConstraint(
            ["reserva_id", "lavadero_id"], ["reserva.id", "reserva.lavadero_id"],
            name="fk_recordatorio_reserva_lavadero",
        ),
        CheckConstraint(f"estado IN ({_en(ESTADOS_RECORDATORIO)})", name="estado_valido"),
    )
