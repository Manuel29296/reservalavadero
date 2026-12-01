"""Inc 2, HU-100: horario de atención por día de la semana (ARQ-001 v1.2, 12A; SPEC-002 RF-101, BR-103).

Revision ID: 0002
Revises: 0001
Create Date: 2026-11-30
"""

import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "horario_dia",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("lavadero_id", sa.BigInteger(), nullable=False),
        sa.Column("dia_semana", sa.Integer(), nullable=False),
        sa.Column("apertura", sa.Time(), nullable=False),
        sa.Column("cierre", sa.Time(), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_horario_dia"),
        sa.ForeignKeyConstraint(
            ["lavadero_id"], ["lavadero.id"], name="fk_horario_dia_lavadero_id_lavadero"
        ),
        sa.CheckConstraint("dia_semana BETWEEN 0 AND 6", name="ck_horario_dia_dia_semana_valido"),
        # AC-116 b: la apertura va antes del cierre.
        sa.CheckConstraint("apertura < cierre", name="ck_horario_dia_apertura_antes_de_cierre"),
        # BR-103: a lo sumo un tramo por día.
        sa.UniqueConstraint("lavadero_id", "dia_semana", name="uq_horario_dia"),
    )


def downgrade() -> None:
    op.drop_table("horario_dia")
