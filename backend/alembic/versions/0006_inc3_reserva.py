"""Inc 3 (SPEC-003): tablas reserva y cambio_estado_reserva (ARQ-001 v1.2, 12A; ADR-005, ADR-010, ADR-011).

- reserva: FK compuestas (servicio, tipo de vehículo y puesto del mismo lavadero), CHECK de fin,
  estado, cancelado_por y version; restricción de exclusión diferible por puesto e intervalo para
  reservas no Canceladas (red de seguridad de BR-203); índice único parcial de solicitudes
  idénticas (red de seguridad de BR-209); índices de disponibilidad y de "Mis reservas activas".
- cambio_estado_reserva: historial de estados; en el Inc 3 solo la fila de creación.

Revision ID: 0006
Revises: 0005
Create Date: 2026-12-01
"""

import sqlalchemy as sa
from alembic import op

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None

ESTADOS_RESERVA = "'Confirmada', 'En atención', 'Finalizada', 'No asistió', 'Cancelada'"


def upgrade() -> None:
    # ADR-005: la restricción de exclusión con "=" sobre bigint necesita btree_gist.
    op.execute("CREATE EXTENSION IF NOT EXISTS btree_gist")
    op.create_table(
        "reserva",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("lavadero_id", sa.BigInteger(), nullable=False),
        sa.Column("cliente_id", sa.BigInteger(), nullable=False),
        sa.Column("servicio_id", sa.BigInteger(), nullable=False),
        sa.Column("tipo_vehiculo_id", sa.BigInteger(), nullable=False),
        sa.Column("puesto_id", sa.BigInteger(), nullable=False),
        sa.Column("inicio", sa.DateTime(timezone=True), nullable=False),
        sa.Column("fin", sa.DateTime(timezone=True), nullable=False),
        sa.Column("fecha_local", sa.Date(), nullable=False),
        sa.Column("duracion_min", sa.Integer(), nullable=False),
        sa.Column("precio", sa.Integer(), nullable=False),
        sa.Column("estado", sa.Text(), nullable=False),
        sa.Column("cancelado_por", sa.Text(), nullable=True),
        sa.Column("version", sa.Integer(), nullable=False, server_default=sa.text("1")),
        sa.Column("creado_en", sa.DateTime(timezone=True), nullable=False),
        sa.Column("actualizado_en", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_reserva"),
        sa.UniqueConstraint("id", "lavadero_id", name="uq_reserva_id_lavadero"),
        sa.ForeignKeyConstraint(["lavadero_id"], ["lavadero.id"], name="fk_reserva_lavadero_id_lavadero"),
        sa.ForeignKeyConstraint(["cliente_id"], ["usuario.id"], name="fk_reserva_cliente_id_usuario"),
        sa.ForeignKeyConstraint(
            ["servicio_id", "lavadero_id"], ["servicio.id", "servicio.lavadero_id"],
            name="fk_reserva_servicio_lavadero",
        ),
        sa.ForeignKeyConstraint(
            ["tipo_vehiculo_id", "lavadero_id"], ["tipo_vehiculo.id", "tipo_vehiculo.lavadero_id"],
            name="fk_reserva_tipo_vehiculo_lavadero",
        ),
        sa.ForeignKeyConstraint(
            ["puesto_id", "lavadero_id"], ["puesto.id", "puesto.lavadero_id"],
            name="fk_reserva_puesto_lavadero",
        ),
        # BR-203, DEC-204: la reserva ocupa [inicio, inicio + duración).
        sa.CheckConstraint("fin = inicio + make_interval(mins => duracion_min)", name="ck_reserva_fin_valido"),
        sa.CheckConstraint("duracion_min > 0", name="ck_reserva_duracion_positiva"),
        sa.CheckConstraint("precio > 0", name="ck_reserva_precio_positivo"),
        sa.CheckConstraint(f"estado IN ({ESTADOS_RESERVA})", name="ck_reserva_estado_valido"),
        sa.CheckConstraint(
            "(cancelado_por IS NULL AND estado <> 'Cancelada') OR "
            "(cancelado_por IN ('cliente', 'lavadero') AND estado = 'Cancelada')",
            name="ck_reserva_cancelado_por_valido",
        ),
        sa.CheckConstraint("version >= 1", name="ck_reserva_version_valida"),
    )
    # ADR-005, BR-203: red de seguridad; diferible para que el reacomodo intercambie puestos
    # dentro de la transacción. No cubre el sobrecupo frente a los puestos Activos (H-10).
    op.execute(
        "ALTER TABLE reserva ADD CONSTRAINT ex_reserva_puesto_intervalo "
        "EXCLUDE USING gist (puesto_id WITH =, tstzrange(inicio, fin, '[)') WITH &&) "
        "WHERE (estado <> 'Cancelada') DEFERRABLE INITIALLY DEFERRED"
    )
    # ADR-010, BR-209: una sola reserva Confirmada idéntica por cliente.
    op.create_index(
        "uq_reserva_identica",
        "reserva",
        ["cliente_id", "lavadero_id", "servicio_id", "tipo_vehiculo_id", "inicio"],
        unique=True,
        postgresql_where=sa.text("estado = 'Confirmada'"),
    )
    op.create_index("ix_reserva_lavadero_fecha", "reserva", ["lavadero_id", "fecha_local", "inicio"])
    op.create_index("ix_reserva_cliente_estado", "reserva", ["cliente_id", "estado", "inicio"])

    op.create_table(
        "cambio_estado_reserva",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("reserva_id", sa.BigInteger(), nullable=False),
        sa.Column("lavadero_id", sa.BigInteger(), nullable=False),
        sa.Column("estado_anterior", sa.Text(), nullable=True),
        sa.Column("estado_nuevo", sa.Text(), nullable=False),
        sa.Column("responsable_id", sa.BigInteger(), nullable=False),
        sa.Column("creado_en", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_cambio_estado_reserva"),
        sa.ForeignKeyConstraint(
            ["reserva_id", "lavadero_id"], ["reserva.id", "reserva.lavadero_id"],
            name="fk_cambio_estado_reserva_reserva_lavadero",
        ),
        sa.ForeignKeyConstraint(
            ["responsable_id"], ["usuario.id"], name="fk_cambio_estado_reserva_responsable_id_usuario"
        ),
    )
    op.create_index("ix_cambio_estado_reserva_reserva", "cambio_estado_reserva", ["reserva_id", "creado_en"])


def downgrade() -> None:
    op.drop_index("ix_cambio_estado_reserva_reserva", table_name="cambio_estado_reserva")
    op.drop_table("cambio_estado_reserva")
    op.drop_index("ix_reserva_cliente_estado", table_name="reserva")
    op.drop_index("ix_reserva_lavadero_fecha", table_name="reserva")
    op.drop_index("uq_reserva_identica", table_name="reserva")
    op.drop_table("reserva")
