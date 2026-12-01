"""Inc 2, HU-102: tipos de vehículo, servicios y tarifas (ARQ-001 v1.2, 12A; SPEC-002 RF-103 a RF-106).

Revision ID: 0004
Revises: 0003
Create Date: 2026-11-30
"""

import sqlalchemy as sa
from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def _elemento(tabla: str) -> None:
    """Tipo de vehículo y servicio: nombre único por lavadero (BR-108) y estado (BR-111)."""
    op.create_table(
        tabla,
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("lavadero_id", sa.BigInteger(), nullable=False),
        sa.Column("nombre", sa.Text(), nullable=False),
        sa.Column("nombre_norm", sa.Text(), nullable=False),
        sa.Column("estado", sa.Text(), nullable=False),
        sa.PrimaryKeyConstraint("id", name=f"pk_{tabla}"),
        sa.ForeignKeyConstraint(["lavadero_id"], ["lavadero.id"], name=f"fk_{tabla}_lavadero_id_lavadero"),
        sa.CheckConstraint(
            "char_length(btrim(nombre)) BETWEEN 1 AND 100", name=f"ck_{tabla}_nombre_longitud"
        ),
        sa.CheckConstraint("estado IN ('Activo', 'Inactivo')", name=f"ck_{tabla}_estado_valido"),
        sa.UniqueConstraint("lavadero_id", "nombre_norm", name=f"uq_{tabla}_nombre"),
        sa.UniqueConstraint("id", "lavadero_id", name=f"uq_{tabla}_id_lavadero"),
    )


def upgrade() -> None:
    _elemento("tipo_vehiculo")
    _elemento("servicio")
    op.create_table(
        "tarifa",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("lavadero_id", sa.BigInteger(), nullable=False),
        sa.Column("servicio_id", sa.BigInteger(), nullable=False),
        sa.Column("tipo_vehiculo_id", sa.BigInteger(), nullable=False),
        sa.Column("duracion_min", sa.Integer(), nullable=False),
        sa.Column("precio", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("id", name="pk_tarifa"),
        sa.ForeignKeyConstraint(["lavadero_id"], ["lavadero.id"], name="fk_tarifa_lavadero_id_lavadero"),
        # FK compuestas: el servicio y el tipo deben ser del mismo lavadero que la tarifa.
        sa.ForeignKeyConstraint(
            ["servicio_id", "lavadero_id"], ["servicio.id", "servicio.lavadero_id"],
            name="fk_tarifa_servicio_lavadero",
        ),
        sa.ForeignKeyConstraint(
            ["tipo_vehiculo_id", "lavadero_id"], ["tipo_vehiculo.id", "tipo_vehiculo.lavadero_id"],
            name="fk_tarifa_tipo_vehiculo_lavadero",
        ),
        sa.CheckConstraint("duracion_min > 0", name="ck_tarifa_duracion_positiva"),  # DEC-103
        sa.CheckConstraint("precio > 0", name="ck_tarifa_precio_positivo"),  # DEC-104
        sa.UniqueConstraint("servicio_id", "tipo_vehiculo_id", name="uq_tarifa_combinacion"),
    )


def downgrade() -> None:
    op.drop_table("tarifa")
    op.drop_table("servicio")
    op.drop_table("tipo_vehiculo")
