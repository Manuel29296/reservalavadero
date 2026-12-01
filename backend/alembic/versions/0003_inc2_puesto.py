"""Inc 2, HU-101: puestos del lavadero (ARQ-001 v1.2, 12A; SPEC-002 RF-102, BR-102, BR-108).

Revision ID: 0003
Revises: 0002
Create Date: 2026-11-30
"""

import sqlalchemy as sa
from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "puesto",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("lavadero_id", sa.BigInteger(), nullable=False),
        sa.Column("nombre", sa.Text(), nullable=False),
        sa.Column("nombre_norm", sa.Text(), nullable=False),
        sa.Column("estado", sa.Text(), nullable=False),
        sa.Column("creado_en", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_puesto"),
        sa.ForeignKeyConstraint(["lavadero_id"], ["lavadero.id"], name="fk_puesto_lavadero_id_lavadero"),
        sa.CheckConstraint(
            "char_length(btrim(nombre)) BETWEEN 1 AND 100", name="ck_puesto_nombre_longitud"
        ),
        sa.CheckConstraint("estado IN ('Activo', 'Inactivo')", name="ck_puesto_estado_valido"),
        # BR-108: sin nombres repetidos dentro del lavadero (comparados como en DEC-011).
        sa.UniqueConstraint("lavadero_id", "nombre_norm", name="uq_puesto_nombre"),
        # Para la FK compuesta desde reserva (Inc 3), que impide mezclar lavaderos.
        sa.UniqueConstraint("id", "lavadero_id", name="uq_puesto_id_lavadero"),
    )


def downgrade() -> None:
    op.drop_table("puesto")
