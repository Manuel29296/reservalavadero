"""COMP-005. Disponibilidad y reservas (SPEC-003; ARQ-001 12C).

- consultar_disponibilidad (HU-200): horas de inicio disponibles de una fecha, sin retener cupo
  (RF-200, RF-201, BR-210).
- resumir_reserva y crear_reserva (HU-201): resumen sin efectos y creación al confirmar, con
  asignación de puesto y reacomodo (RF-202 a RF-204, RF-207, RF-210).
- Solicitud repetida y máximo de reservas activas (HU-204): pasos 3 y 4 de BR-209 (RF-206, BR-208).

Cada caso de uso verifica en el backend el usuario, su lavadero y el rol cliente elegidos (RF-210,
BR-200) antes de leer nada. Todas las fechas y horas se evalúan en America/Bogota (BR-214).
Crear toma el bloqueo del lavadero, vuelve a verificar permisos y valida después (ARQ-001 12C,
pasos 1 a 5); ningún mensaje a Telegram sale dentro de la transacción (DEC-212: no hay avisos).
"""

from datetime import date, datetime, timedelta
from typing import Any

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.errores import ErrorDominio
from app.dominio import disponibilidad as reglas
from app.dominio.configuracion import combinacion_ofrecida
from app.dominio.reacomodo import ubicar_nueva
from app.persistencia import bloqueos
from app.persistencia.modelos import Lavadero, Reserva, Usuario
from app.persistencia.repositorios import configuracion as repositorio_configuracion
from app.persistencia.repositorios import reservas as repositorio
from app.reloj import ZONA_BOGOTA, Reloj, a_bogota
from app.servicios import auditoria, ganchos_pruebas, permisos, recordatorios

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
    sesion: Session, lavadero: Lavadero, fecha: date, duracion_min: int, ahora: datetime,
    excluir_reserva_id: int | None = None,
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
    # SPEC-004 BR-303 paso 5, CL-302: al modificar, la propia reserva no cuenta.
    ocupacion = [
        o for o in repositorio.ocupacion_del_dia(sesion, lavadero.id, fecha, ahora) if o.reserva_id != excluir_reserva_id
    ]
    duracion = timedelta(minutes=duracion_min)
    return [h for h in candidatas if ubicar_nueva(h, h + duracion, puestos, ocupacion) is not None]


# BR-208, DEC-206: el cliente ya tiene el máximo de reservas activas en ese lavadero.
def _en_el_maximo(sesion: Session, usuario: Usuario, lavadero: Lavadero, ahora: datetime) -> bool:
    return repositorio.contar_activas(sesion, usuario.id, lavadero.id, ahora) >= lavadero.max_reservas_activas


def _maximo_alcanzado(lavadero: Lavadero) -> ErrorDominio:
    maximo = lavadero.max_reservas_activas
    return ErrorDominio(
        409, "maximo_alcanzado",
        f"Ya tiene el máximo de {maximo} {'reserva activa' if maximo == 1 else 'reservas activas'} en este lavadero.",
        {"maximo": maximo},
    )


def _ya_tienes_esa_reserva() -> ErrorDominio:
    # RF-206, DEC-210: texto literal de la SPEC (DEC-570).
    return ErrorDominio(409, "ya_tienes_esa_reserva", "ya tienes esa reserva")


# RF-200, RF-201, RF-210, BR-200, BR-201, BR-208, BR-210, AC-200 a AC-206, AC-214, AC-229. Sin retener cupo.
def consultar_disponibilidad(
    sesion: Session,
    reloj: Reloj,
    usuario: Usuario,
    *,
    lavadero_id: int,
    servicio_id: int,
    tipo_vehiculo_id: int,
    fecha: date,
    excluir_reserva_id: int | None = None,
) -> dict[str, Any]:
    permisos.autorizar(sesion, usuario, lavadero_id, ROL_CLIENTE)  # BR-200
    lavadero = _lavadero_activo(sesion, lavadero_id)
    servicio, tipo, tarifa = _oferta(sesion, lavadero_id, servicio_id, tipo_vehiculo_id)
    ahora = reloj.ahora()
    duracion_min = tarifa.duracion_min
    if excluir_reserva_id is not None:
        # SPEC-004 RF-301, 12B: solo una reserva propia de ese lavadero; se usa su duración guardada
        # (BR-302) y el máximo no se recuenta (BR-303 paso 4).
        propia = sesion.get(Reserva, excluir_reserva_id)
        if propia is None or propia.cliente_id != usuario.id or propia.lavadero_id != lavadero_id:
            raise permisos.sin_permiso()
        duracion_min = propia.duracion_min
    # RF-201, BR-208: para el cliente que ya está en el máximo no hay horas disponibles (DEC-570).
    maximo_alcanzado = excluir_reserva_id is None and _en_el_maximo(sesion, usuario, lavadero, ahora)
    horas = (
        [] if maximo_alcanzado
        else _horas_disponibles(sesion, lavadero, fecha, duracion_min, ahora, excluir_reserva_id)
    )
    sesion.commit()  # DEC-514: la guardia pudo fijar la elección automática (DEC-505).
    return {
        "lavadero_id": lavadero.id,
        "fecha": fecha.isoformat(),
        "servicio_id": servicio.id,
        "servicio": servicio.nombre,
        "tipo_vehiculo_id": tipo.id,
        "tipo_vehiculo": tipo.nombre,
        "duracion_min": duracion_min,
        "precio": tarifa.precio,
        "horas": [_iso(h) for h in horas],
        "maximo_alcanzado": maximo_alcanzado,
        "maximo": lavadero.max_reservas_activas,
    }


# ---------------------------------------------------------------- HU-201: resumen y creación


def _hhmm(valor) -> str:
    return valor.strftime("%H:%M")


def _hora_invalida(motivo: str, inicio: datetime, lavadero: Lavadero, horario) -> ErrorDominio:
    """BR-202, BR-207, AC-205, AC-230: rechazo con el motivo y los datos para explicarlo."""
    tramo = horario.get(a_bogota(inicio).weekday())
    if motivo == reglas.FRANJA_INVALIDA:
        apertura = _hhmm(tramo.apertura)
        mensaje = (
            f"No es una hora de inicio válida; las franjas son cada {lavadero.intervalo_min} minutos "
            f"desde las {apertura.removeprefix('0')}."
        )
        datos = {"intervalo_min": lavadero.intervalo_min, "apertura": apertura}
    elif motivo == reglas.FUERA_DE_HORARIO:
        cierre = _hhmm(tramo.cierre)
        mensaje, datos = f"El servicio terminaría después del cierre ({cierre}).", {"cierre": cierre}
    elif motivo == reglas.DIA_CERRADO:
        mensaje, datos = "El lavadero no atiende ese día.", {}
    elif motivo == reglas.ANTICIPACION:
        horas = lavadero.anticipacion_h
        mensaje = f"No cumple la anticipación mínima de {horas} {'hora' if horas == 1 else 'horas'}."
        datos = {"anticipacion_h": horas}
    else:
        mensaje = f"Supera el horizonte de {lavadero.horizonte_d} días."
        datos = {"horizonte_d": lavadero.horizonte_d}
    return ErrorDominio(409, motivo, mensaje, datos)


def _como_bogota(inicio: datetime) -> datetime:
    """BR-214, ADR-007: una hora sin zona se entiende como hora de Bogotá (DEC-567)."""
    return inicio.replace(tzinfo=ZONA_BOGOTA) if inicio.tzinfo is None else inicio


# BR-209 paso 2: oferta (BR-201), franja y horario (BR-202), anticipación y horizonte (BR-207).
def _validar_solicitud(
    sesion: Session, lavadero: Lavadero, servicio_id: int, tipo_vehiculo_id: int, inicio: datetime, ahora: datetime
):
    servicio, tipo, tarifa = _oferta(sesion, lavadero.id, servicio_id, tipo_vehiculo_id)
    horario = repositorio_configuracion.horario_del_lavadero(sesion, lavadero.id)
    motivo = reglas.motivo_hora_invalida(inicio, tarifa.duracion_min, horario, lavadero.intervalo_min)
    if motivo is None:
        motivo = reglas.motivo_fuera_de_ventana(inicio, ahora, lavadero.anticipacion_h, lavadero.horizonte_d)
    if motivo is not None:
        raise _hora_invalida(motivo, inicio, lavadero, horario)
    return servicio, tipo, tarifa


def _resumen(lavadero: Lavadero, servicio, tipo, inicio: datetime, duracion_min: int, precio: int) -> dict[str, Any]:
    """RF-202, DEC-208: lavadero, servicio, tipo de vehículo, fecha, hora de inicio y fin, duración y
    precio. Nunca incluye el puesto (BR-204)."""
    return {
        "lavadero_id": lavadero.id,
        "lavadero": lavadero.nombre,
        "servicio_id": servicio.id,
        "servicio": servicio.nombre,
        "tipo_vehiculo_id": tipo.id,
        "tipo_vehiculo": tipo.nombre,
        "fecha": a_bogota(inicio).date().isoformat(),
        "inicio": _iso(inicio),
        "fin": _iso(inicio + timedelta(minutes=duracion_min)),
        "duracion_min": duracion_min,
        "precio": precio,
    }


# RF-202, DEC-208, AC-211: resumen con la duración y el precio vigentes, sin efectos.
def resumir_reserva(
    sesion: Session, reloj: Reloj, usuario: Usuario, *, lavadero_id: int, servicio_id: int,
    tipo_vehiculo_id: int, inicio: datetime,
) -> dict[str, Any]:
    permisos.autorizar(sesion, usuario, lavadero_id, ROL_CLIENTE)  # BR-200
    lavadero = _lavadero_activo(sesion, lavadero_id)
    inicio = _como_bogota(inicio)
    servicio, tipo, tarifa = _validar_solicitud(sesion, lavadero, servicio_id, tipo_vehiculo_id, inicio, reloj.ahora())
    sesion.commit()  # DEC-514
    return _resumen(lavadero, servicio, tipo, inicio, tarifa.duracion_min, tarifa.precio)


# RF-205, BR-210, DEC-209, DEC-218, AC-218: no cabe ni reacomodando. Se informa el motivo y las horas
# libres actualizadas de esa fecha y servicio o, si no queda ninguna, la invitación a otra fecha.
def _cupo_agotado(
    sesion: Session, lavadero: Lavadero, servicio, tipo, inicio: datetime, duracion_min: int, ahora: datetime
) -> ErrorDominio:
    fecha = a_bogota(inicio).date()
    libres = [_iso(h) for h in _horas_disponibles(sesion, lavadero, fecha, duracion_min, ahora)]
    mensaje = "Ya no hay cupo para esa hora." + (
        " Puede elegir otra hora de ese día." if libres else " No quedan horas ese día; elija otra fecha."
    )
    return ErrorDominio(
        409,
        "cupo_agotado",
        mensaje,
        {
            "fecha": fecha.isoformat(),
            "servicio_id": servicio.id,
            "tipo_vehiculo_id": tipo.id,
            "horas_libres": libres,
            "otra_fecha": not libres,
        },
    )


# RF-203 a RF-207, RF-210, BR-203 a BR-205, BR-208 a BR-212, AC-207 a AC-216, AC-230.
def crear_reserva(
    sesion: Session, reloj: Reloj, usuario: Usuario, *, lavadero_id: int, servicio_id: int,
    tipo_vehiculo_id: int, inicio: datetime,
) -> dict[str, Any]:
    inicio = _como_bogota(inicio)
    # BR-209 paso 1 (permisos) y ARQ-001 12C pasos 1 y 2: guardia, bloqueo del lavadero y guardia otra vez.
    permisos.autorizar(sesion, usuario, lavadero_id, ROL_CLIENTE)
    if ganchos_pruebas.bloqueo_activo:
        bloqueos.bloquear_lavadero(sesion, lavadero_id)
    permisos.autorizar(sesion, usuario, lavadero_id, ROL_CLIENTE)
    ahora = reloj.ahora()
    lavadero = _lavadero_activo(sesion, lavadero_id)
    # BR-209 paso 2, BR-211: con la duración y la tarifa vigentes al confirmar (CL-203).
    servicio, tipo, tarifa = _validar_solicitud(sesion, lavadero, servicio_id, tipo_vehiculo_id, inicio, ahora)
    duracion_min, precio = tarifa.duracion_min, tarifa.precio
    fin = inicio + timedelta(minutes=duracion_min)
    # BR-209 paso 3, RF-206, DEC-210: la solicitud idéntica a una reserva activa no crea otra.
    if repositorio.existe_identica(
        sesion, cliente_id=usuario.id, lavadero_id=lavadero_id, servicio_id=servicio.id,
        tipo_vehiculo_id=tipo.id, inicio=inicio, ahora=ahora,
    ):
        raise _ya_tienes_esa_reserva()
    # BR-209 paso 4, BR-208: máximo de reservas activas por cliente y por lavadero.
    if _en_el_maximo(sesion, usuario, lavadero, ahora):
        raise _maximo_alcanzado(lavadero)

    # BR-209 paso 5: capacidad (BR-203), asignación directa (BR-204) o reacomodo (BR-205).
    puestos = repositorio.puestos_activos(sesion, lavadero_id)
    ocupacion = repositorio.ocupacion_del_dia(sesion, lavadero_id, a_bogota(inicio).date(), ahora)
    ganchos_pruebas.pausar("crear_reserva")
    ubicacion = ubicar_nueva(inicio, fin, puestos, ocupacion)
    if ubicacion is None:
        raise _cupo_agotado(sesion, lavadero, servicio, tipo, inicio, duracion_min, ahora)
    puesto_id, movimientos = ubicacion

    # BR-205, ADR-011: el reacomodo cambia puestos sin subir la versión ni avisar (BR-204).
    repositorio.mover(sesion, movimientos, ahora)
    try:
        reserva = repositorio.insertar_reserva(
            sesion, lavadero_id=lavadero_id, cliente_id=usuario.id, servicio_id=servicio.id,
            tipo_vehiculo_id=tipo.id, puesto_id=puesto_id, inicio=inicio, fin=fin,
            duracion_min=duracion_min, precio=precio, ahora=ahora,
        )
    except IntegrityError as error:
        # ADR-010: red de seguridad de BR-209 (índice único parcial uq_reserva_identica).
        sesion.rollback()
        if "uq_reserva_identica" in str(error.orig):
            raise _ya_tienes_esa_reserva() from None
        raise
    # RF-210: fecha, hora y responsable de la reserva creada (además de cambio_estado_reserva).
    auditoria.registrar(
        sesion, accion="reserva_creada", ahora=ahora, responsable_id=usuario.id, lavadero_id=lavadero_id,
        entidad="reserva", entidad_id=reserva.id,
        datos={"servicio_id": servicio.id, "tipo_vehiculo_id": tipo.id, "inicio": _iso(inicio),
               "duracion_min": duracion_min, "precio": precio, "reacomodadas": len(movimientos)},
    )
    recordatorios.programar_recordatorio(sesion, reserva, ahora)  # COMP-007: vacío hasta el Inc 5 (12E)
    sesion.commit()  # aquí se verifica la restricción de exclusión diferida (ADR-005)
    # BR-212, RF-207: la respuesta es el mensaje de confirmación con el resumen (sin avisar a nadie más).
    return {
        "id": reserva.id,
        "estado": reserva.estado,
        "version": reserva.version,
        **_resumen(lavadero, servicio, tipo, reserva.inicio, reserva.duracion_min, reserva.precio),
    }


# ---------------------------------------------------------------- HU-205: Mis reservas activas


# RF-208, RF-211, BR-200, BR-213, DEC-211, AC-225, AC-226: solo las propias, Confirmadas y no
# iniciadas, de todos sus lavaderos, agrupadas por lavadero y de la más próxima a la más lejana.
def mis_reservas_activas(sesion: Session, reloj: Reloj, usuario: Usuario) -> dict[str, Any]:
    # RF-211, 12B: la guardia exige el rol cliente elegido, en cualquiera de sus lavaderos.
    eleccion = permisos.eleccion_vigente(sesion, usuario)
    if eleccion is None or eleccion.rol != ROL_CLIENTE:
        raise permisos.sin_permiso()
    filas = repositorio.activas_del_cliente(sesion, usuario.id, reloj.ahora())
    sesion.commit()  # DEC-514: la guardia pudo fijar la elección automática (DEC-505).
    grupos: dict[int, dict[str, Any]] = {}
    for reserva, lavadero, servicio, tipo in filas:  # ya vienen de la más próxima a la más lejana
        grupo = grupos.setdefault(reserva.lavadero_id, {"lavadero_id": reserva.lavadero_id, "lavadero": lavadero, "reservas": []})
        grupo["reservas"].append(
            {
                "id": reserva.id,
                "servicio_id": reserva.servicio_id,  # SPEC-004 RF-301: para consultar horas al modificar
                "servicio": servicio,
                "tipo_vehiculo_id": reserva.tipo_vehiculo_id,
                "tipo_vehiculo": tipo,
                "fecha": a_bogota(reserva.inicio).date().isoformat(),
                "inicio": _iso(reserva.inicio),
                "fin": _iso(reserva.fin),
                "duracion_min": reserva.duracion_min,
                "precio": reserva.precio,  # BR-211: el precio guardado al crearla (AC-212)
                "estado": reserva.estado,
                "version": reserva.version,
            }
        )
    return {"lavaderos": list(grupos.values())}
