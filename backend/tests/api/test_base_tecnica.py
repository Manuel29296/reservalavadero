"""Prueba básica de la Fase A (base técnica, ARQ-001 12D y 12E). No verifica un AC.

Comprueba que la migración 0001 deja las tablas y restricciones del Inc 1,
que las fábricas y la sesión de pruebas funcionan, y que la API exige la
clave de servicio y un X-Telegram-Id numérico (ADR-006).
"""

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import inspect, text
from sqlalchemy.exc import IntegrityError

from app.api.dependencias import TelegramId, verificar_clave_servicio
from app.api.errores import registrar_manejadores
from app.config import obtener_configuracion
from app.integraciones.telegram import NotificadorTelegram
from app.persistencia.bloqueos import bloquear_lavadero
from app.servicios.auditoria import registrar
from tests.fabricas import crear_lavadero, crear_usuario

TABLAS_INC1 = {
    "usuario",
    "lavadero",
    "vinculacion",
    "asociacion_cliente",
    "codigo_invitacion",
    "registro_auditoria",
}


def _cabeza_de_alembic() -> str:
    from alembic.config import Config
    from alembic.script import ScriptDirectory

    from tests.conftest import RAIZ_BACKEND

    config = Config(str(RAIZ_BACKEND / "alembic.ini"))
    config.set_main_option("script_location", str(RAIZ_BACKEND / "alembic"))
    return ScriptDirectory.from_config(config).get_current_head()


def test_migracion_0001_crea_tablas_del_inc1(sesion):
    tablas = set(inspect(sesion.connection()).get_table_names())
    assert TABLAS_INC1 <= tablas
    version = sesion.execute(text("SELECT version_num FROM alembic_version")).scalar_one()
    # La base queda en la última migración (Inc 2 agrega 0002 en adelante).
    assert version == _cabeza_de_alembic()
    extension = sesion.execute(
        text("SELECT 1 FROM pg_extension WHERE extname = 'btree_gist'")
    ).scalar()
    assert extension == 1


def test_fabricas_crean_filas_validas_y_bloqueo_del_lavadero(sesion, reloj):
    usuario = crear_usuario(sesion, reloj.ahora(), telegram_id=900000001, nombre="Ána Ñandú 🚗")
    lavadero = crear_lavadero(sesion, reloj.ahora())
    registrar(
        sesion,
        accion="prueba_base",
        ahora=reloj.ahora(),
        responsable_id=usuario.id,
        lavadero_id=lavadero.id,
    )
    sesion.flush()
    assert bloquear_lavadero(sesion, lavadero.id) is True
    assert bloquear_lavadero(sesion, 999_999_999) is False


def test_restriccion_de_formato_activa_en_la_base(sesion, reloj):
    lavadero = crear_lavadero(sesion, reloj.ahora())
    with pytest.raises(IntegrityError):
        with sesion.begin_nested():
            lavadero.codigo_publico = "LAV-000000"  # 0 no está en el alfabeto de TQ-006
            sesion.flush()


def _app_con_guardia() -> TestClient:
    app = FastAPI()
    registrar_manejadores(app)

    @app.get("/eco", dependencies=[Depends(verificar_clave_servicio)])
    def eco(telegram_id: TelegramId) -> dict:
        return {"telegram_id": telegram_id}

    return TestClient(app)


def test_api_exige_clave_de_servicio_y_telegram_id_numerico():
    cliente = _app_con_guardia()
    clave = obtener_configuracion().api_clave_servicio

    sin_clave = cliente.get("/eco", headers={"X-Telegram-Id": "123"})
    assert sin_clave.status_code == 401
    assert sin_clave.json()["codigo"] == "clave_servicio_invalida"

    clave_mala = cliente.get("/eco", headers={"X-Clave-Servicio": "x", "X-Telegram-Id": "123"})
    assert clave_mala.status_code == 401

    id_no_numerico = cliente.get("/eco", headers={"X-Clave-Servicio": clave, "X-Telegram-Id": "abc"})
    assert id_no_numerico.status_code == 422

    valido = cliente.get("/eco", headers={"X-Clave-Servicio": clave, "X-Telegram-Id": "123"})
    assert valido.status_code == 200
    assert valido.json() == {"telegram_id": 123}


def test_cliente_de_pruebas_de_la_api_arranca(cliente):
    assert cliente.get("/openapi.json").status_code == 200


def test_notificador_no_expone_el_token():
    assert "secreto" not in repr(NotificadorTelegram("secreto"))
