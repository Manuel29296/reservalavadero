"""Base de pruebas (ARQ-001 12D y 12E): base de datos de pruebas, reloj fijo y notificador falso.

- La base de pruebas es <base>_test (o TEST_DATABASE_URL). Se recrea al iniciar la sesión
  de pytest y se migra con Alembic, así las pruebas validan también la migración.
- Cada prueba corre dentro de una transacción que se deshace al final.
  Las pruebas de concurrencia (Inc 3) usarán conexiones propias con commit real.
"""

from collections.abc import Iterator
from datetime import datetime
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from app.api.dependencias import obtener_notificador, obtener_reloj
from app.config import obtener_configuracion
from app.integraciones.telegram import NotificadorFalso
from app.main import crear_app
from app.persistencia.sesion import obtener_sesion
from app.reloj import ZONA_BOGOTA, RelojFijo

RAIZ_BACKEND = Path(__file__).resolve().parents[1]
# Instante de referencia de los ejemplos de SPEC-001 (2026-11-20 09:00, hora de Bogotá).
INSTANTE_BASE = datetime(2026, 11, 20, 9, 0, tzinfo=ZONA_BOGOTA)


def _url_pruebas() -> str:
    import os

    explicita = os.environ.get("TEST_DATABASE_URL")
    if explicita:
        return explicita
    url = make_url(obtener_configuracion().database_url)
    return url.set(database=f"{url.database}_test").render_as_string(hide_password=False)


def _recrear_base(url_pruebas: str) -> None:
    url = make_url(url_pruebas)
    administrador = create_engine(url.set(database="postgres"), isolation_level="AUTOCOMMIT")
    with administrador.connect() as conexion:
        conexion.execute(text(f'DROP DATABASE IF EXISTS "{url.database}" WITH (FORCE)'))
        conexion.execute(text(f'CREATE DATABASE "{url.database}"'))
    administrador.dispose()


def _migrar(url_pruebas: str) -> None:
    config = Config(str(RAIZ_BACKEND / "alembic.ini"))
    config.set_main_option("script_location", str(RAIZ_BACKEND / "alembic"))
    config.attributes["url"] = url_pruebas
    config.attributes["configurar_logs"] = False
    command.upgrade(config, "head")


@pytest.fixture(scope="session")
def motor() -> Iterator[Engine]:
    url = _url_pruebas()
    _recrear_base(url)
    _migrar(url)
    motor = create_engine(url)
    yield motor
    motor.dispose()


@pytest.fixture
def sesion(motor: Engine) -> Iterator[Session]:
    conexion = motor.connect()
    transaccion = conexion.begin()
    sesion = Session(bind=conexion, join_transaction_mode="create_savepoint")
    try:
        yield sesion
    finally:
        sesion.close()
        transaccion.rollback()
        conexion.close()


@pytest.fixture
def reloj() -> RelojFijo:
    return RelojFijo(INSTANTE_BASE)


@pytest.fixture
def notificador() -> NotificadorFalso:
    return NotificadorFalso()


@pytest.fixture
def cliente(sesion: Session, reloj: RelojFijo, notificador: NotificadorFalso) -> Iterator[TestClient]:
    """Cliente HTTP de la API con la clave de servicio válida y dependencias de prueba."""
    app = crear_app()
    app.dependency_overrides[obtener_sesion] = lambda: sesion
    app.dependency_overrides[obtener_reloj] = lambda: reloj
    app.dependency_overrides[obtener_notificador] = lambda: notificador
    with TestClient(
        app, headers={"X-Clave-Servicio": obtener_configuracion().api_clave_servicio}
    ) as cliente_http:
        yield cliente_http
