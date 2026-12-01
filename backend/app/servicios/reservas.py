"""COMP-005. Disponibilidad y reservas (SPEC-003; ARQ-001 12C).

- consultar_disponibilidad (HU-200): horas de inicio disponibles de una fecha, sin retener cupo
  (RF-200, RF-201, BR-210).

Cada caso de uso verifica en el backend el usuario, su lavadero y el rol cliente elegidos (RF-210,
BR-200) antes de leer nada. Todas las fechas y horas se evalúan en America/Bogota (BR-214).
"""

from datetime import date, datetime, timedelta
from typing import Any

from sqlalchemy.orm import Session

from app.api.errores import ErrorDominio
from app.dominio import disponibilidad as reglas
from app.dominio.configuracion import combinacion_ofrecida
from app.dominio.reacomodo import ubicar_nueva
from app.persistencia.modelos import Lavadero, Usuario
from app.persistencia.repositorios import configuracion as repositorio_configuracion
from app.persistencia.repositorios import reservas as repositorio
from app.reloj import Reloj, a_bogota
from app.servicios import permisos

ROL_CLIENTE = "cliente"
ESTADO_ACTIVO = "Activo"


def _lavadero_activo(sesion: Session, lavadero_id: int) -> Lavadero:
    # populate_existing: con el bloqueo tomado se lee el estado ya confirmado (ARQ-001 12C, paso 3).
    lavadero = sesion.get(Lavadero, lavadero_id, populate_existing=True)
    if lavadero is None or lavadero.estado != ESTADO_ACTIVO:
        # BR-201, BR-016 de SPEC-001, AC-201 a: un lavadero En configuración no está disponible.
        raise ErrorDominio(409, "lavadero_no_disponible", "Ese lavadero no está disponible por ahora.")
    return lavadero


# BR-201, SPEC-002 BR-104, AC-201 b y c: servicio y tipo Activos con duración y tarifa.
def _oferta(sesion: Session, lavadero_id: int, servicio_id: int, tipo_vehiculo_id: int):
    fila = repositorio.oferta(sesion, lavadero_id, servicio_id, tipo_vehiculo_id)
    if fila is None or not combinacion_ofrecida(fila[0].estado, fila[1].estado, tiene_tarifa=True):
        raise ErrorDominio(409, "no_ofrecido", "El servicio ya no está disponible.")
    return fila


def _iso(instante: datetime) -> str:
    """DEC-535, BR-214: las horas salen en hora de Bogotá (ISO 8601 con desfase)."""
    return a_bogota(instante).isoformat()


def _horas_disponibles(
    sesion: Session, lavadero: Lavadero, fecha: date, duracion_min: int, ahora: datetime
) -> list[datetime]:
    """RF-201: horas de la fecha que cumplen BR-202 (franjas), BR-207 (anticipación y horizonte)
    y BR-203 (capacidad, con asignación directa o reacomodo, BR-204 y BR-205)."""
    horario = repositorio_configuracion.horario_del_lavadero(sesion, lavadero.id)
    candidatas = [
        hora
        for hora in reglas.franjas(fecha, horario.get(fecha.weekday()), lavadero.intervalo_min, duracion_min)
        if reglas.motivo_fuera_de_ventana(hora, ahora, lavadero.anticipacion_h, lavadero.horizonte_d) is None
    ]
    if not candidatas:
        return []
    puestos = repositorio.puestos_activos(sesion, lavadero.id)
    ocupacion = repositorio.ocupacion_del_dia(sesion, lavadero.id, fecha, ahora)
    duracion = timedelta(minutes=duracion_min)
    return [h for h in candidatas if ubicar_nueva(h, h + duracion, puestos, ocupacion) is not None]


# RF-200, RF-201, RF-210, BR-200, BR-201, BR-210, AC-200 a AC-206, AC-229. Sin retener cupo.
def consultar_disponibilidad(
    sesion: Session,
    reloj: Reloj,
    usuario: Usuario,
    *,
    lavadero_id: int,
    servicio_id: int,
    tipo_vehiculo_id: int,
    fecha: date,
) -> dict[str, Any]:
    permisos.autorizar(sesion, usuario, lavadero_id, ROL_CLIENTE)  # BR-200
    lavadero = _lavadero_activo(sesion, lavadero_id)
    servicio, tipo, tarifa = _oferta(sesion, lavadero_id, servicio_id, tipo_vehiculo_id)
    horas = _horas_disponibles(sesion, lavadero, fecha, tarifa.duracion_min, reloj.ahora())
    sesion.commit()  # DEC-514: la guardia pudo fijar la elección automática (DEC-505).
    return {
        "lavadero_id": lavadero.id,
        "fecha": fecha.isoformat(),
        "servicio_id": servicio.id,
        "servicio": servicio.nombre,
        "tipo_vehiculo_id": tipo.id,
        "tipo_vehiculo": tipo.nombre,
        "duracion_min": tarifa.duracion_min,
        "precio": tarifa.precio,
        "horas": [_iso(h) for h in horas],
    }
