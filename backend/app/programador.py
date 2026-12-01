"""COMP-007. Tarea periódica de recordatorios (ADR-004, TQ-002; ARQ-001 12H).

APScheduler en segundo plano: cada 10 segundos y una vez al arrancar, con una sola instancia a la
vez (max_instances=1). La tabla recordatorio es la única fuente de verdad; el programador no guarda
nada propio. Solo lo arranca la aplicación real (app.main.app), nunca las pruebas.
"""

import logging

from apscheduler.schedulers.background import BackgroundScheduler

from app.config import obtener_configuracion
from app.integraciones.telegram import NotificadorTelegram
from app.persistencia.sesion import obtener_motor
from app.reloj import RelojSistema
from app.servicios import recordatorios

INTERVALO_S = 10
_log = logging.getLogger(__name__)


def _pasada() -> None:
    try:
        recordatorios.procesar(
            RelojSistema().ahora(), NotificadorTelegram(obtener_configuracion().telegram_token), obtener_motor()
        )
    except Exception:  # la conexión de la tarea ya se cerró (O-01); se reintenta en la siguiente pasada
        _log.exception("Error en la pasada de recordatorios")


def crear_programador(intervalo_s: int = INTERVALO_S) -> BackgroundScheduler:
    from datetime import datetime, timezone

    programador = BackgroundScheduler(timezone="UTC")
    programador.add_job(
        _pasada, "interval", seconds=intervalo_s, id="recordatorios", max_instances=1, coalesce=True,
        next_run_time=datetime.now(timezone.utc),  # TQ-002: también al arrancar
    )
    return programador
