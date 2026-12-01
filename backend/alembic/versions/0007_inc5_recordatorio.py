"""Inc 5 (SPEC-005): tabla recordatorio (ARQ-001 v1.2, 12A, 12C paso 8 y 12H; ADR-004).

- Hereda el lavadero de la reserva (FK compuesta).
- Estados: Programado, Enviado, No entregado, Anulado y Descartado (SPEC-005, estados del recordatorio).
- A lo sumo un recordatorio Programado por reserva (BR-402): índice único parcial.
- Índice de la tarea periódica: Programados por momento M.

Revision ID: 0007
Revises: 0006
Create Date: 2026-12-01
"""

import sqlalchemy as sa
from alembic import op

revision = "0007"
down_revision = "0006"
branch_labels = None
depends_on = None

ESTADOS = "'Programado', 'Enviado', 'No entregado', 'Anulado', 'Descartado'"


def upgrade() -> None:
    op.create_table(
        "recordatorio",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("reserva_id", sa.BigInteger(), nullable=False),
        sa.Column("lavadero_id", sa.BigInteger(), nullable=False),
        sa.Column("momento_m", sa.DateTime(timezone=True), nullable=False),
        sa.Column("estado", sa.Text(), nullable=False),
        sa.Column("creado_en", sa.DateTime(timezone=True), nullable=False),
        sa.Column("procesado_en", sa.DateTime(timezone=True), nullable=True),
        sa.Column("detalle", sa.Text(), nullable=True),
        sa.PrimaryKeyConstraint("id", name="pk_recordatorio"),
        sa.ForeignKeyConstraint(
            ["reserva_id", "lavadero_id"], ["reserva.id", "reserva.lavadero_id"],
            name="fk_recordatorio_reserva_lavadero",
        ),
        sa.CheckConstraint(f"estado IN ({ESTADOS})", name="ck_recordatorio_estado_valido"),
    )
    op.create_index(
        "uq_recordatorio_programado", "recordatorio", ["reserva_id"], unique=True,
        postgresql_where=sa.text("estado = 'Programado'"),
    )
    op.create_index(
        "ix_recordatorio_pendientes", "recordatorio", ["momento_m"], postgresql_where=sa.text("estado = 'Programado'")
    )


def downgrade() -> None:
    op.drop_index("ix_recordatorio_pendientes", table_name="recordatorio")
    op.drop_index("uq_recordatorio_programado", table_name="recordatorio")
    op.drop_table("recordatorio")
