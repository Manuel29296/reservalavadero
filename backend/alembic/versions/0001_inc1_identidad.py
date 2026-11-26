"""Inc 1: tablas de identificación y roles (ARQ-001 v1.2, 12A y 12E).

usuario, lavadero (sin parámetros), vinculacion, asociacion_cliente,
codigo_invitacion y registro_auditoria. Activa btree_gist para la
restricción de exclusión de reservas del Inc 3 (ADR-005).

Revision ID: 0001
Revises:
Create Date: 2026-11-26
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

ALFABETO = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # TQ-006


def _id() -> sa.Column:
    return sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False)


def _ts(nombre: str, nulo: bool = False) -> sa.Column:
    return sa.Column(nombre, sa.DateTime(timezone=True), nullable=nulo)


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS btree_gist")

    op.create_table(
        "lavadero",
        _id(),
        sa.Column("nombre", sa.Text(), nullable=False),
        sa.Column("direccion", sa.Text(), nullable=False),
        sa.Column("ciudad", sa.Text(), nullable=False),
        sa.Column("telefono", sa.Text(), nullable=False),
        sa.Column("nombre_norm", sa.Text(), nullable=False),
        sa.Column("direccion_norm", sa.Text(), nullable=False),
        sa.Column("ciudad_norm", sa.Text(), nullable=False),
        sa.Column(
            "estado", sa.Text(), nullable=False, server_default=sa.text("'En configuración'")
        ),
        sa.Column("codigo_publico", sa.Text(), nullable=False),
        _ts("creado_en"),
        sa.PrimaryKeyConstraint("id", name="pk_lavadero"),
        sa.UniqueConstraint("codigo_publico", name="uq_lavadero_codigo_publico"),
        sa.UniqueConstraint(
            "nombre_norm", "direccion_norm", "ciudad_norm", name="uq_lavadero_identidad"
        ),
        sa.CheckConstraint(
            "char_length(btrim(nombre)) BETWEEN 1 AND 100", name="ck_lavadero_nombre_longitud"
        ),
        sa.CheckConstraint(
            "char_length(btrim(direccion)) BETWEEN 1 AND 100",
            name="ck_lavadero_direccion_longitud",
        ),
        sa.CheckConstraint(
            "char_length(btrim(ciudad)) BETWEEN 1 AND 100", name="ck_lavadero_ciudad_longitud"
        ),
        sa.CheckConstraint("telefono ~ '^[0-9]{10}$'", name="ck_lavadero_telefono_formato"),
        sa.CheckConstraint(
            "estado IN ('En configuración', 'Activo')", name="ck_lavadero_estado_valido"
        ),
        sa.CheckConstraint(
            f"codigo_publico ~ '^LAV-[{ALFABETO}]{{6}}$'",
            name="ck_lavadero_codigo_publico_formato",
        ),
    )

    op.create_table(
        "usuario",
        _id(),
        sa.Column("telegram_id", sa.BigInteger(), nullable=False),
        sa.Column("nombre", sa.Text(), nullable=False),
        sa.Column("alias", sa.Text(), nullable=True),
        sa.Column("telefono", sa.Text(), nullable=True),
        sa.Column("aviso_version", sa.Integer(), nullable=False),
        _ts("aviso_aceptado_en"),
        sa.Column("lavadero_elegido_id", sa.BigInteger(), nullable=True),
        sa.Column("rol_elegido", sa.Text(), nullable=True),
        _ts("creado_en"),
        sa.PrimaryKeyConstraint("id", name="pk_usuario"),
        sa.UniqueConstraint("telegram_id", name="uq_usuario_telegram_id"),
        sa.ForeignKeyConstraint(
            ["lavadero_elegido_id"], ["lavadero.id"], name="fk_usuario_lavadero_elegido_id_lavadero"
        ),
        sa.CheckConstraint("telefono ~ '^[0-9]{10}$'", name="ck_usuario_telefono_formato"),
        sa.CheckConstraint("aviso_version = 1", name="ck_usuario_aviso_version_valida"),
        sa.CheckConstraint(
            "rol_elegido IN ('administrador', 'operario', 'cliente')",
            name="ck_usuario_rol_elegido_valido",
        ),
        sa.CheckConstraint(
            "(lavadero_elegido_id IS NULL) = (rol_elegido IS NULL)",
            name="ck_usuario_eleccion_completa",
        ),
    )

    op.create_table(
        "codigo_invitacion",
        _id(),
        sa.Column("lavadero_id", sa.BigInteger(), nullable=False),
        sa.Column("codigo", sa.Text(), nullable=False),
        sa.Column("estado", sa.Text(), nullable=False),
        sa.Column("generado_por", sa.BigInteger(), nullable=False),
        _ts("generado_en"),
        _ts("vence_en"),
        sa.Column("usado_por", sa.BigInteger(), nullable=True),
        _ts("usado_en", nulo=True),
        sa.Column("anulado_por", sa.BigInteger(), nullable=True),
        _ts("anulado_en", nulo=True),
        sa.PrimaryKeyConstraint("id", name="pk_codigo_invitacion"),
        sa.UniqueConstraint("codigo", name="uq_codigo_invitacion_codigo"),
        sa.ForeignKeyConstraint(
            ["lavadero_id"], ["lavadero.id"], name="fk_codigo_invitacion_lavadero_id_lavadero"
        ),
        sa.ForeignKeyConstraint(
            ["generado_por"], ["usuario.id"], name="fk_codigo_invitacion_generado_por_usuario"
        ),
        sa.ForeignKeyConstraint(
            ["usado_por"], ["usuario.id"], name="fk_codigo_invitacion_usado_por_usuario"
        ),
        sa.ForeignKeyConstraint(
            ["anulado_por"], ["usuario.id"], name="fk_codigo_invitacion_anulado_por_usuario"
        ),
        sa.CheckConstraint(
            f"codigo ~ '^[{ALFABETO}]{{8}}$'", name="ck_codigo_invitacion_codigo_formato"
        ),
        sa.CheckConstraint(
            "estado IN ('Pendiente', 'Usado', 'Anulado')", name="ck_codigo_invitacion_estado_valido"
        ),
        sa.CheckConstraint(
            "vence_en = generado_en + interval '24 hours'",
            name="ck_codigo_invitacion_vence_en_24_horas",
        ),
        sa.CheckConstraint(
            "(estado = 'Pendiente' AND usado_por IS NULL AND usado_en IS NULL"
            " AND anulado_por IS NULL AND anulado_en IS NULL)"
            " OR (estado = 'Usado' AND usado_por IS NOT NULL AND usado_en IS NOT NULL"
            " AND anulado_por IS NULL AND anulado_en IS NULL)"
            " OR (estado = 'Anulado' AND anulado_por IS NOT NULL AND anulado_en IS NOT NULL"
            " AND usado_por IS NULL AND usado_en IS NULL)",
            name="ck_codigo_invitacion_coherencia_estado",
        ),
    )

    op.create_table(
        "vinculacion",
        _id(),
        sa.Column("usuario_id", sa.BigInteger(), nullable=False),
        sa.Column("lavadero_id", sa.BigInteger(), nullable=False),
        sa.Column("rol", sa.Text(), nullable=False),
        sa.Column("estado", sa.Text(), nullable=False),
        sa.Column("codigo_id", sa.BigInteger(), nullable=True),
        _ts("creado_en"),
        _ts("desvinculado_en", nulo=True),
        sa.Column("desvinculado_por", sa.BigInteger(), nullable=True),
        sa.PrimaryKeyConstraint("id", name="pk_vinculacion"),
        sa.ForeignKeyConstraint(
            ["usuario_id"], ["usuario.id"], name="fk_vinculacion_usuario_id_usuario"
        ),
        sa.ForeignKeyConstraint(
            ["lavadero_id"], ["lavadero.id"], name="fk_vinculacion_lavadero_id_lavadero"
        ),
        sa.ForeignKeyConstraint(
            ["codigo_id"],
            ["codigo_invitacion.id"],
            name="fk_vinculacion_codigo_id_codigo_invitacion",
        ),
        sa.ForeignKeyConstraint(
            ["desvinculado_por"], ["usuario.id"], name="fk_vinculacion_desvinculado_por_usuario"
        ),
        sa.CheckConstraint(
            "rol IN ('administrador', 'operario')", name="ck_vinculacion_rol_valido"
        ),
        sa.CheckConstraint(
            "estado IN ('Activa', 'Desvinculada')", name="ck_vinculacion_estado_valido"
        ),
        sa.CheckConstraint(
            "rol <> 'administrador' OR estado = 'Activa'",
            name="ck_vinculacion_administrador_siempre_activo",
        ),
    )
    # BR-009: un rol de trabajo activo por usuario y lavadero.
    op.create_index(
        "uq_vinculacion_activa",
        "vinculacion",
        ["usuario_id", "lavadero_id"],
        unique=True,
        postgresql_where=sa.text("estado = 'Activa'"),
    )
    # BR-008: un administrador por lavadero.
    op.create_index(
        "uq_vinculacion_administrador",
        "vinculacion",
        ["lavadero_id"],
        unique=True,
        postgresql_where=sa.text("rol = 'administrador'"),
    )

    op.create_table(
        "asociacion_cliente",
        _id(),
        sa.Column("usuario_id", sa.BigInteger(), nullable=False),
        sa.Column("lavadero_id", sa.BigInteger(), nullable=False),
        _ts("creado_en"),
        sa.PrimaryKeyConstraint("id", name="pk_asociacion_cliente"),
        sa.UniqueConstraint("usuario_id", "lavadero_id", name="uq_asociacion_cliente"),
        sa.ForeignKeyConstraint(
            ["usuario_id"], ["usuario.id"], name="fk_asociacion_cliente_usuario_id_usuario"
        ),
        sa.ForeignKeyConstraint(
            ["lavadero_id"], ["lavadero.id"], name="fk_asociacion_cliente_lavadero_id_lavadero"
        ),
    )

    op.create_table(
        "registro_auditoria",
        _id(),
        sa.Column("lavadero_id", sa.BigInteger(), nullable=True),
        sa.Column("responsable_id", sa.BigInteger(), nullable=True),
        sa.Column("accion", sa.Text(), nullable=False),
        sa.Column("entidad", sa.Text(), nullable=True),
        sa.Column("entidad_id", sa.BigInteger(), nullable=True),
        sa.Column("datos", postgresql.JSONB(), nullable=True),
        _ts("creado_en"),
        sa.PrimaryKeyConstraint("id", name="pk_registro_auditoria"),
        sa.ForeignKeyConstraint(
            ["lavadero_id"], ["lavadero.id"], name="fk_registro_auditoria_lavadero_id_lavadero"
        ),
        sa.ForeignKeyConstraint(
            ["responsable_id"],
            ["usuario.id"],
            name="fk_registro_auditoria_responsable_id_usuario",
        ),
    )


def downgrade() -> None:
    op.drop_table("registro_auditoria")
    op.drop_table("asociacion_cliente")
    op.drop_index("uq_vinculacion_administrador", table_name="vinculacion")
    op.drop_index("uq_vinculacion_activa", table_name="vinculacion")
    op.drop_table("vinculacion")
    op.drop_table("codigo_invitacion")
    op.drop_table("usuario")
    op.drop_table("lavadero")
    # btree_gist se conserva: es una extensión de la base, no de esta migración.
