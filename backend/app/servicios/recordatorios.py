"""COMP-007. Recordatorios (SPEC-005, HU-400 y HU-401; ARQ-001 12C paso 8 y 12H; ADR-004).

- programar_recordatorio: en la misma transacción de la creación o la modificación, M = inicio -
  (plazo vigente + 1 h) y se programa si truncar_minuto(ahora) <= M (BR-400, BR-401, DEC-415).
- anular_recordatorio: el Programado pasa a Anulado al cancelar o modificar (BR-402).
- procesar(ahora): la tarea periódica (cada 10 s y al arrancar). Abre una conexión dedicada, fuera
  del pool de las solicitudes (O-01), y en ella, por cada Programado con M <= ahora y creado hace 20 s
  o más: a) pg_try_advisory_lock(reserva_id) (si no lo obtiene, lo deja para la siguiente pasada);
  b) transacción corta que decide Anulado, Descartado o Enviado (12H) y confirma; c) envía fuera de
  la transacción, un solo intento (BR-404); d) si falla, No entregado; e) libera el bloqueo. Al
  terminar, o ante un error inesperado, cierra la conexión (PostgreSQL libera el bloqueo de sesión).
"""

import logging
from datetime import datetime, timedelta
from functools import lru_cache

from sqlalchemy import Engine, create_engine, select, text, update
from sqlalchemy.orm import Session
from sqlalchemy.pool import NullPool

from app.integraciones.telegram import Notificador
from app.persistencia.modelos import Lavadero, Recordatorio, Reserva, Servicio, TipoVehiculo, Usuario
from app.reloj import a_bogota, truncar_minuto
from app.servicios import ganchos_pruebas

_log = logging.getLogger(__name__)

PROGRAMADO, ENVIADO, NO_ENTREGADO, ANULADO, DESCARTADO = (
    "Programado", "Enviado", "No entregado", "Anulado", "Descartado"
)
ESPERA_TRAS_CONFIRMAR = timedelta(seconds=20)  # 12H: la confirmación sale antes que el recordatorio


def momento_m(inicio: datetime, plazo_h: int) -> datetime:
    """BR-400: M = inicio - (plazo + 1 h)."""
    return inicio - timedelta(hours=plazo_h + 1)


# RF-400, BR-400, BR-401, DEC-401, DEC-402, DEC-415, AC-402, AC-404.
def programar_recordatorio(sesion: Session, reserva: Reserva, ahora: datetime) -> None:
    lavadero = sesion.get(Lavadero, reserva.lavadero_id)
    m = momento_m(reserva.inicio, lavadero.plazo_h)  # plazo vigente al confirmar (DEC-401)
    if truncar_minuto(ahora) > m:
        return  # BR-401: sin recordatorio; la reserva se crea o modifica igual
    sesion.add(
        Recordatorio(reserva_id=reserva.id, lavadero_id=reserva.lavadero_id, momento_m=m, estado=PROGRAMADO, creado_en=ahora)
    )
    sesion.flush()


# RF-402, BR-402, DEC-403, AC-405, AC-406: el Programado pasa a Anulado.
def anular_recordatorio(sesion: Session, reserva: Reserva, ahora: datetime) -> None:
    sesion.execute(
        update(Recordatorio)
        .where(Recordatorio.reserva_id == reserva.id, Recordatorio.estado == PROGRAMADO)
        .values(estado=ANULADO, procesado_en=ahora)
    )


# ---------------------------------------------------------------- envío (tarea periódica)


def _fecha(instante: datetime) -> str:
    return a_bogota(instante).strftime("%d/%m/%Y")


def _hora(instante: datetime) -> str:
    local = a_bogota(instante)
    return f"{local.hour % 12 or 12}:{local.minute:02d} {'a. m.' if local.hour < 12 else 'p. m.'}"


# BR-403, DEC-404, AC-401, AC-403: lavadero, dirección, servicio, tipo, fecha, inicio y fin y hora
# límite con el plazo vigente al enviar; si ya pasó, el texto alterno con el teléfono. Sin botones.
def texto_recordatorio(lavadero: Lavadero, servicio: str, tipo: str, reserva: Reserva, ahora: datetime) -> str:
    limite = reserva.inicio - timedelta(hours=lavadero.plazo_h)
    lineas = [
        "⏰ Recordatorio de su reserva:",
        f"Lavadero: {lavadero.nombre}",
        f"Dirección: {lavadero.direccion}",
        f"Servicio: {servicio}",
        f"Vehículo: {tipo}",
        f"Fecha: {_fecha(reserva.inicio)}",
        f"Hora: {_hora(reserva.inicio)} a {_hora(reserva.fin)}",
    ]
    if truncar_minuto(ahora) > limite:
        lineas.append(f"👉 Ya no se puede cambiar ni cancelar desde el bot. Teléfono del lavadero: {lavadero.telefono}.")
    else:
        lineas.append(f"👉 Puede cambiarla o cancelarla hasta el {_fecha(limite)} a las {_hora(limite)}")
    return "\n".join(lineas)


@lru_cache
def _motor_de_la_tarea(url: str) -> Engine:
    """O-01: conexiones dedicadas a la tarea, fuera del pool de las solicitudes (NullPool: al cerrar
    se cierra de verdad y PostgreSQL libera los bloqueos de sesión)."""
    return create_engine(url, poolclass=NullPool)


def _decidir(sesion: Session, recordatorio_id: int, ahora: datetime) -> tuple[int, str] | None:
    """12C paso 8 b y 12H: transacción corta. Devuelve (telegram_id, texto) si hay que enviar."""
    recordatorio = sesion.scalars(
        select(Recordatorio)
        .where(Recordatorio.id == recordatorio_id, Recordatorio.estado == PROGRAMADO)
        .with_for_update()
        .execution_options(populate_existing=True)
    ).first()
    if recordatorio is None:
        sesion.commit()
        return None  # ya lo anuló una cancelación o una modificación
    reserva = sesion.get(Reserva, recordatorio.reserva_id, populate_existing=True)
    lavadero = sesion.get(Lavadero, recordatorio.lavadero_id, populate_existing=True)
    minuto = truncar_minuto(ahora)
    limite = reserva.inicio - timedelta(hours=lavadero.plazo_h)
    if reserva.estado != "Confirmada":
        recordatorio.estado = ANULADO  # BR-413, AC-423 d
    elif minuto > recordatorio.momento_m + timedelta(minutes=1) and minuto > limite:
        recordatorio.estado = DESCARTADO  # BR-413, DEC-417, AC-423 c: atrasado y ya pasó la hora límite
    else:
        recordatorio.estado = ENVIADO  # H-12: se registra y se confirma antes de llamar a Telegram
    recordatorio.procesado_en = ahora
    envio = None
    if recordatorio.estado == ENVIADO:
        cliente = sesion.get(Usuario, reserva.cliente_id)
        servicio = sesion.get(Servicio, reserva.servicio_id).nombre
        tipo = sesion.get(TipoVehiculo, reserva.tipo_vehiculo_id).nombre
        envio = (cliente.telegram_id, texto_recordatorio(lavadero, servicio, tipo, reserva, ahora))
    sesion.commit()
    return envio


# RF-401, RF-402, RNF-402, RNF-404, BR-403, BR-404, BR-413, DEC-416, DEC-417, AC-401 a AC-411, AC-423.
def procesar(ahora: datetime, notificador: Notificador, motor: Engine) -> int:
    """Una pasada de la tarea. Devuelve cuántos recordatorios se enviaron."""
    conexion = _motor_de_la_tarea(motor.url.render_as_string(hide_password=False)).connect()
    enviados = 0
    try:
        with Session(bind=conexion) as sesion:
            ganchos_pruebas.registrar_pid(sesion)
            pendientes = sesion.execute(
                select(Recordatorio.id, Recordatorio.reserva_id)
                .where(
                    Recordatorio.estado == PROGRAMADO,
                    Recordatorio.momento_m <= ahora,  # DEC-416: nunca antes de M
                    Recordatorio.creado_en <= ahora - ESPERA_TRAS_CONFIRMAR,
                )
                .order_by(Recordatorio.momento_m, Recordatorio.id)
            ).all()
            sesion.commit()
            for recordatorio_id, reserva_id in pendientes:
                # a) bloqueo consultivo de sesión; si una cancelación o modificación lo tiene, se deja.
                tomado = sesion.execute(text("SELECT pg_try_advisory_lock(:id)"), {"id": reserva_id}).scalar_one()
                sesion.commit()
                if not tomado:
                    continue
                envio = _decidir(sesion, recordatorio_id, ahora)  # b)
                if envio is not None:
                    ganchos_pruebas.pausar("recordatorio_enviado")
                    if notificador.enviar(*envio):  # c) un solo intento, máximo 10 s (COMP-010)
                        enviados += 1
                    else:  # d) BR-404, AC-408: No entregado, sin reintento
                        sesion.execute(
                            update(Recordatorio).where(Recordatorio.id == recordatorio_id)
                            .values(estado=NO_ENTREGADO, detalle="Telegram no aceptó el envío")
                        )
                        sesion.commit()
                        _log.warning("Recordatorio %s no entregado; no se reintenta", recordatorio_id)
                sesion.execute(text("SELECT pg_advisory_unlock(:id)"), {"id": reserva_id})  # e)
                sesion.commit()
    finally:
        conexion.close()  # al terminar o ante un error inesperado (O-01)
    return enviados
