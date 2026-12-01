"""Inc 2, HU-103: parámetros de reserva del lavadero (ARQ-001 v1.2, 12A; SPEC-002 RF-107, BR-106).

Los lavaderos que ya existen toman los valores iniciales de DEC-108.

Revision ID: 0005
Revises: 0004
Create Date: 2026-11-30
"""

import sqlalchemy as sa
from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None

# (columna, valor inicial, restricción) según BR-106 y DEC-108.
PARAMETROS = [
    ("intervalo_min", "30", "intervalo_min IN (15, 30, 60)", "intervalo_valido"),
    ("anticipacion_h", "1", "anticipacion_h BETWEEN 0 AND 24", "anticipacion_valida"),
    ("horizonte_d", "30", "horizonte_d BETWEEN 1 AND 90", "horizonte_valido"),
    ("plazo_h", "2", "plazo_h BETWEEN 0 AND 48", "plazo_valido"),
    ("max_reservas_activas", "3", "max_reservas_activas BETWEEN 1 AND 10", "max_reservas_valido"),
]


def upgrade() -> None:
    for columna, inicial, condicion, nombre in PARAMETROS:
        op.add_column(
            "lavadero", sa.Column(columna, sa.Integer(), nullable=False, server_default=sa.text(inicial))
        )
        op.create_check_constraint(f"ck_lavadero_{nombre}", "lavadero", condicion)


def downgrade() -> None:
    for columna, _, _, nombre in reversed(PARAMETROS):
        op.drop_constraint(f"ck_lavadero_{nombre}", "lavadero", type_="check")
        op.drop_column("lavadero", columna)
