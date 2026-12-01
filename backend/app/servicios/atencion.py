"""COMP-006. Gestión y atención de reservas (SPEC-004; ARQ-001 12C).

- HU-300: el cliente cancela su reserva dentro del plazo (RF-300, BR-301, BR-304).
- HU-301: el cliente cambia la fecha y la hora de su reserva (RF-301, BR-302, BR-303).
- HU-302: el administrador cancela una reserva no iniciada y se avisa al cliente (RF-303, BR-305).
- HU-303 y HU-305: agenda del operario y del administrador (RF-304, RF-305, BR-309 a BR-311).
- HU-304: registro de la atención (RF-306, BR-306, BR-307).
- HU-306: historial del cliente (RF-307, BR-312).
- HU-406 (SPEC-005, AC-428): historial de un cliente para el administrador (RF-410, BR-406, BR-414).

Orden de bloqueos (12C, paso 7): bloqueo consultivo de la reserva (solo cancelar, modificar y la
cancelación del lavadero), luego el lavadero (FOR NO KEY UPDATE), luego la fila de la reserva
(FOR UPDATE) y la comparación de la versión esperada (ADR-011). Ningún mensaje a Telegram sale
dentro de la transacción: el aviso de la cancelación del lavadero lo envía la API después del commit.
"""

from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Any

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.errores import ErrorDominio
from app.dominio import disponibilidad as reglas
from app.dominio import plazos, transiciones
from app.dominio.configuracion import combinacion_ofrecida
from app.dominio.reacomodo import ubicar_nueva
from app.persistencia import bloqueos
from app.persistencia.modelos import CambioEstadoReserva, Lavadero, Reserva, Servicio, TipoVehiculo, Usuario
from app.persistencia.repositorios import configuracion as repositorio_configuracion
from app.persistencia.repositorios import reservas as repositorio
from app.reloj import Reloj, a_bogota
from app.servicios import auditoria, ganchos_pruebas, permisos, recordatorios
from app.servicios.reservas import (
    ROL_CLIENTE,
    _como_bogota,
    _cupo_agotado,
    _hora_invalida,
    _iso,
    _ya_tienes_esa_reserva,
)

ROL_OPERARIO = "operario"
ROLES_AGENDA = (ROL_OPERARIO, permisos.ROL_ADMINISTRADOR)
CANCELO_CLIENTE = "cliente"
CANCELO_LAVADERO = "lavadero"


def _hhmm(instante: datetime) -> str:
    return a_bogota(instante).strftime("%H:%M")


def _lavadero(sesion: Session, lavadero_id: int) -> Lavadero:
    return sesion.get(Lavadero, lavadero_id, populate_existing=True)


# ---------------------------------------------------------------- comunes a cancelar y modificar


def _reserva_cambio(reserva: Reserva) -> ErrorDominio:
    """ADR-011, BR-314, AC-325, AC-326: otra operación cambió la reserva; se informa el estado actual."""
    return ErrorDominio(
        409, "reserva_cambio", f"La reserva cambió mientras tanto. Estado actual: {reserva.estado}.",
        {"estado": reserva.estado, "version": reserva.version},
    )


def _bloquear_y_leer(
    sesion: Session, usuario: Usuario, lavadero_id: int, reserva_id: int, rol: str, version_esperada: int,
    *, con_consultivo: bool,
) -> Reserva:
    """12C pasos 1, 2, 4 y 7: guardia, bloqueos en orden fijo, guardia otra vez, fila FOR UPDATE y versión."""
    def guardia() -> None:
        # BR-300: la atención la registran el operario y el administrador; lo demás, un solo rol.
        if rol == ROL_OPERARIO:
            permisos.autorizar_consulta(sesion, usuario, lavadero_id, ROLES_AGENDA)
        else:
            permisos.autorizar(sesion, usuario, lavadero_id, rol)

    guardia()
    if con_consultivo:
        bloqueos.bloquear_reserva(sesion, reserva_id)
    bloqueos.bloquear_lavadero(sesion, lavadero_id)
    guardia()  # H-11: otra vez con el bloqueo tomado (operario desvinculado mientras esperaba)
    reserva = repositorio.reserva_para_operar(sesion, lavadero_id, reserva_id)
    if reserva is None or (rol == ROL_CLIENTE and reserva.cliente_id != usuario.id):
        raise permisos.sin_permiso()  # BR-300, BR-002: sin datos de la reserva ni del lavadero
    if reserva.version != version_esperada:
        raise _reserva_cambio(reserva)
    return reserva


def _rechazo_cliente(motivo: str, reserva: Reserva, lavadero: Lavadero) -> ErrorDominio:
    """BR-301, RF-302, AC-303, AC-313: motivo, y si aplica plazo, hora límite y teléfono del lavadero."""
    if motivo == plazos.OTRO_ESTADO:
        return ErrorDominio(
            409, "estado_no_permite", f"No se puede: la reserva está {reserva.estado}.", {"estado": reserva.estado}
        )
    if motivo == plazos.INICIADA:
        return ErrorDominio(
            409, "reserva_iniciada",
            f"La reserva ya empezó. Comuníquese con el lavadero al {lavadero.telefono}.",
            {"telefono": lavadero.telefono},
        )
    limite = a_bogota(plazos.hora_limite(reserva.inicio, lavadero.plazo_h))
    horas = "hora" if lavadero.plazo_h == 1 else "horas"
    return ErrorDominio(
        409, "fuera_de_plazo",
        f"Fuera del plazo de {lavadero.plazo_h} {horas}: la hora límite era {limite.strftime('%d/%m/%Y %H:%M')}. "
        f"Comuníquese con el lavadero al {lavadero.telefono}.",
        {"plazo_h": lavadero.plazo_h, "hora_limite": limite.isoformat(), "telefono": lavadero.telefono},
    )


def _resumen(sesion: Session, reserva: Reserva) -> dict[str, Any]:
    lavadero, servicio, tipo = repositorio.nombres_de(sesion, reserva)
    return {
        "id": reserva.id,
        "lavadero_id": reserva.lavadero_id,
        "lavadero": lavadero,
        "servicio": servicio,
        "tipo_vehiculo": tipo,
        "fecha": a_bogota(reserva.inicio).date().isoformat(),
        "inicio": _iso(reserva.inicio),
        "fin": _iso(reserva.fin),
        "duracion_min": reserva.duracion_min,
        "precio": reserva.precio,
        "estado": reserva.estado,
        "cancelado_por": reserva.cancelado_por,
        "version": reserva.version,
    }


def _registrar_estado(sesion: Session, reserva: Reserva, nuevo: str, responsable: Usuario, ahora: datetime) -> None:
    """RF-308, BR-311: fecha, hora y responsable de cada cambio de estado; la versión sube (ADR-011)."""
    sesion.add(
        CambioEstadoReserva(
            reserva_id=reserva.id, lavadero_id=reserva.lavadero_id, estado_anterior=reserva.estado,
            estado_nuevo=nuevo, responsable_id=responsable.id, creado_en=ahora,
        )
    )
    reserva.estado = nuevo
    reserva.version += 1
    reserva.actualizado_en = ahora


def _cancelar(sesion: Session, reserva: Reserva, responsable: Usuario, por: str, ahora: datetime) -> None:
    """BR-304: Cancelada libera la capacidad y deja de contar para el máximo; guarda quién canceló."""
    _registrar_estado(sesion, reserva, transiciones.CANCELADA, responsable, ahora)
    reserva.cancelado_por = por
    recordatorios.anular_recordatorio(sesion, reserva, ahora)  # RF-402 (SPEC-005): vacía hasta el Inc 5
    auditoria.registrar(
        sesion, accion="reserva_cancelada", ahora=ahora, responsable_id=responsable.id,
        lavadero_id=reserva.lavadero_id, entidad="reserva", entidad_id=reserva.id, datos={"cancelado_por": por},
    )
    sesion.flush()


# ---------------------------------------------------------------- HU-300: cancelación por el cliente


# RF-300, RF-302, RF-308, RF-310, BR-300, BR-301, BR-304, AC-301 a AC-303, AC-313, AC-325.
def cancelar_cliente(
    sesion: Session, reloj: Reloj, usuario: Usuario, *, lavadero_id: int, reserva_id: int, version_esperada: int
) -> dict[str, Any]:
    reserva = _bloquear_y_leer(
        sesion, usuario, lavadero_id, reserva_id, ROL_CLIENTE, version_esperada, con_consultivo=True
    )
    ahora = reloj.ahora()
    lavadero = _lavadero(sesion, lavadero_id)
    # DEC-311: plazo vigente al confirmar.
    motivo = plazos.motivo_cliente(reserva.estado, reserva.inicio, ahora, lavadero.plazo_h)
    if motivo is not None:
        raise _rechazo_cliente(motivo, reserva, lavadero)
    ganchos_pruebas.pausar("cancelar")
    _cancelar(sesion, reserva, usuario, CANCELO_CLIENTE, ahora)
    sesion.commit()
    return _resumen(sesion, reserva)  # RF-310: el resultado con el resumen, sin avisar a nadie más


# ---------------------------------------------------------------- HU-301: modificación


def _solo_cancelar() -> ErrorDominio:
    # BR-302, CL-305, AC-310 f.
    return ErrorDominio(
        409, "solo_cancelar", "El servicio ya no está disponible; solo puede cancelar la reserva."
    )


# RF-301, RF-302, RF-308, RF-310, BR-302, BR-303, BR-314, AC-303, AC-306 a AC-312, AC-325, AC-327 a AC-331.
def modificar(
    sesion: Session, reloj: Reloj, usuario: Usuario, *, lavadero_id: int, reserva_id: int,
    nuevo_inicio: datetime, version_esperada: int,
) -> dict[str, Any]:
    nuevo_inicio = _como_bogota(nuevo_inicio)
    reserva = _bloquear_y_leer(
        sesion, usuario, lavadero_id, reserva_id, ROL_CLIENTE, version_esperada, con_consultivo=True
    )
    ahora = reloj.ahora()
    lavadero = _lavadero(sesion, lavadero_id)
    # BR-303 paso 1: plazo (DEC-311).
    motivo = plazos.motivo_cliente(reserva.estado, reserva.inicio, ahora, lavadero.plazo_h)
    if motivo is not None:
        raise _rechazo_cliente(motivo, reserva, lavadero)
    # BR-302: mismo servicio y tipo; si alguno está Inactivo, solo se puede cancelar.
    servicio = sesion.get(Servicio, reserva.servicio_id, populate_existing=True)
    tipo = sesion.get(TipoVehiculo, reserva.tipo_vehiculo_id, populate_existing=True)
    if lavadero.estado != "Activo" or not combinacion_ofrecida(servicio.estado, tipo.estado, tiene_tarifa=True):
        raise _solo_cancelar()
    # BR-303 paso 2: franja, horario, anticipación y horizonte, con la duración guardada (BR-302).
    horario = repositorio_configuracion.horario_del_lavadero(sesion, lavadero_id)
    motivo_hora = reglas.motivo_hora_invalida(nuevo_inicio, reserva.duracion_min, horario, lavadero.intervalo_min)
    if motivo_hora is None:
        motivo_hora = reglas.motivo_fuera_de_ventana(nuevo_inicio, ahora, lavadero.anticipacion_h, lavadero.horizonte_d)
    if motivo_hora is not None:
        raise _hora_invalida(motivo_hora, nuevo_inicio, lavadero, horario)
    # BR-303 paso 3, CL-306: solicitud repetida, incluida la misma reserva.
    if repositorio.existe_identica(
        sesion, cliente_id=usuario.id, lavadero_id=lavadero_id, servicio_id=reserva.servicio_id,
        tipo_vehiculo_id=reserva.tipo_vehiculo_id, inicio=nuevo_inicio, ahora=ahora,
    ):
        raise _ya_tienes_esa_reserva()
    # BR-303 paso 4: el máximo de reservas activas no se vuelve a contar (CL-304, AC-311).
    # BR-303 paso 5: capacidad sin la propia reserva, con asignación y reacomodo (CL-302).
    nuevo_fin = nuevo_inicio + timedelta(minutes=reserva.duracion_min)
    puestos = repositorio.puestos_activos(sesion, lavadero_id)
    ocupacion = [
        o for o in repositorio.ocupacion_del_dia(sesion, lavadero_id, a_bogota(nuevo_inicio).date(), ahora)
        if o.reserva_id != reserva.id
    ]
    ganchos_pruebas.pausar("modificar")
    ubicacion = ubicar_nueva(nuevo_inicio, nuevo_fin, puestos, ocupacion)
    if ubicacion is None:
        # SPEC-003 RF-205, AC-308: todo o nada; la reserva conserva su hora y su puesto.
        raise _cupo_agotado_sin_propia(sesion, lavadero, reserva, nuevo_inicio, ahora)
    puesto_id, movimientos = ubicacion
    repositorio.mover(sesion, movimientos, ahora)  # BR-205: sin subir versión ni avisar
    anterior = {"inicio": _iso(reserva.inicio), "fin": _iso(reserva.fin)}
    # DEC-314: la reserva guarda solo la hora nueva.
    reserva.inicio, reserva.fin = nuevo_inicio, nuevo_fin
    reserva.fecha_local = a_bogota(nuevo_inicio).date()
    reserva.puesto_id = puesto_id
    reserva.version += 1
    reserva.actualizado_en = ahora
    auditoria.registrar(
        sesion, accion="reserva_modificada", ahora=ahora, responsable_id=usuario.id, lavadero_id=lavadero_id,
        entidad="reserva", entidad_id=reserva.id,
        datos={"anterior": anterior["inicio"], "nueva": _iso(nuevo_inicio), "reacomodadas": len(movimientos)},
    )
    recordatorios.anular_recordatorio(sesion, reserva, ahora)  # RF-402: vacías hasta el Inc 5
    recordatorios.programar_recordatorio(sesion, reserva, ahora)
    try:
        sesion.commit()  # aquí se verifica la restricción de exclusión diferida (ADR-005)
    except IntegrityError as error:
        sesion.rollback()
        if "uq_reserva_identica" in str(error.orig):
            raise _ya_tienes_esa_reserva() from None
        raise
    return {"anterior": anterior, **_resumen(sesion, reserva)}


def _cupo_agotado_sin_propia(
    sesion: Session, lavadero: Lavadero, reserva: Reserva, nuevo_inicio: datetime, ahora: datetime
) -> ErrorDominio:
    servicio = sesion.get(Servicio, reserva.servicio_id)
    tipo = sesion.get(TipoVehiculo, reserva.tipo_vehiculo_id)
    error = _cupo_agotado(sesion, lavadero, servicio, tipo, nuevo_inicio, reserva.duracion_min, ahora)
    # Las horas libres no cuentan la propia reserva (CL-302).
    from app.servicios.reservas import _horas_disponibles

    libres = [_iso(h) for h in _horas_disponibles(
        sesion, lavadero, a_bogota(nuevo_inicio).date(), reserva.duracion_min, ahora, reserva.id
    )]
    error.datos.update({"horas_libres": libres, "otra_fecha": not libres})
    return error


# ---------------------------------------------------------------- HU-302: cancelación por el lavadero


@dataclass
class Aviso:
    telegram_id: int
    texto: str


# RF-303, RF-308, BR-300, BR-305, DEC-305, DEC-313, AC-300 f, AC-313, AC-314, AC-325 b.
def cancelar_lavadero(
    sesion: Session, reloj: Reloj, usuario: Usuario, *, lavadero_id: int, reserva_id: int, version_esperada: int
) -> tuple[dict[str, Any], Aviso]:
    reserva = _bloquear_y_leer(
        sesion, usuario, lavadero_id, reserva_id, permisos.ROL_ADMINISTRADOR, version_esperada, con_consultivo=True
    )
    ahora = reloj.ahora()
    motivo = plazos.motivo_lavadero(reserva.estado, reserva.inicio, ahora)
    if motivo == plazos.OTRO_ESTADO:
        raise ErrorDominio(
            409, "estado_no_permite", f"No se puede: la reserva está {reserva.estado}.", {"estado": reserva.estado}
        )
    if motivo == plazos.INICIADA:
        raise ErrorDominio(409, "reserva_iniciada", "La reserva ya empezó.")
    ganchos_pruebas.pausar("cancelar_lavadero")
    _cancelar(sesion, reserva, usuario, CANCELO_LAVADERO, ahora)
    cliente = sesion.get(Usuario, reserva.cliente_id)
    sesion.commit()
    resumen = _resumen(sesion, reserva)
    # DEC-313: el aviso nombra el lavadero, el servicio, la fecha y la hora de la reserva.
    inicio = a_bogota(reserva.inicio)
    texto = (
        f"❌ El lavadero {resumen['lavadero']} canceló su reserva de {resumen['servicio']} "
        f"del {inicio.strftime('%d/%m/%Y')} a las {_hora_12(inicio)}.\n"
        "👉 Si quiere, reserve otra hora desde el menú."
    )
    return resumen, Aviso(cliente.telegram_id, texto)


def _hora_12(instante: datetime) -> str:
    hora = instante.hour % 12 or 12
    return f"{hora}:{instante.minute:02d} {'a. m.' if instante.hour < 12 else 'p. m.'}"


# ---------------------------------------------------------------- HU-303 y HU-305: agenda


def _nombre_responsable(nombre: str, vinculado: int) -> str:
    # BR-311, DEC-307: nombre vigente con "(desvinculado)" si ya no tiene vinculación Activa.
    return nombre if vinculado else f"{nombre} (desvinculado)"


# RF-304, RF-305, BR-300, BR-309, BR-310, BR-311, DEC-306, AC-300 d, e, i, AC-316, AC-317, AC-321.
def agenda(sesion: Session, reloj: Reloj, usuario: Usuario, *, lavadero_id: int, fecha: date | None) -> dict[str, Any]:
    eleccion = permisos.autorizar_consulta(sesion, usuario, lavadero_id, ROLES_AGENDA)
    ahora = reloj.ahora()
    fecha = fecha or a_bogota(ahora).date()  # por defecto hoy (AC-316 b)
    es_admin = eleccion.rol == permisos.ROL_ADMINISTRADOR
    filas = repositorio.agenda(sesion, lavadero_id, fecha)
    cambios: dict[int, list[dict[str, Any]]] = {}
    if es_admin:
        # BR-310: solo el administrador ve el responsable, la fecha y la hora de cada cambio.
        for reserva_id, estado, creado_en, nombre, vinculado in repositorio.cambios_de_estado(
            sesion, lavadero_id, [f[0].id for f in filas]
        ):
            cambios.setdefault(reserva_id, []).append(
                {"estado": estado, "fecha_hora": _iso(creado_en), "responsable": _nombre_responsable(nombre, vinculado)}
            )
    sesion.commit()  # DEC-514
    reservas = []
    for reserva, cliente, telefono, tipo, servicio, puesto in filas:
        item = {
            "id": reserva.id,
            "cliente": cliente,
            "tipo_vehiculo": tipo,
            "servicio": servicio,
            "inicio": _iso(reserva.inicio),
            "fin": _iso(reserva.fin),
            "puesto": puesto,
            "estado": reserva.estado,
            "estado_visible": transiciones.estado_visible(reserva.estado, reserva.fin, ahora),
            "version": reserva.version,
            # BR-307: acciones que el bot puede ofrecer ahora mismo (las valida de nuevo el backend).
            "acciones": _acciones(reserva, ahora, es_admin),
        }
        if es_admin:
            item["telefono"] = telefono  # BR-310: None si no lo dio
            item["cambios"] = cambios.get(reserva.id, [])
        reservas.append(item)
    return {"lavadero_id": lavadero_id, "fecha": fecha.isoformat(), "rol": eleccion.rol, "reservas": reservas}


def _acciones(reserva: Reserva, ahora: datetime, es_admin: bool) -> list[str]:
    acciones = [
        nuevo for nuevo in transiciones.ESTADOS_DE_ATENCION
        if transiciones.motivo_transicion(reserva.estado, nuevo, reserva.inicio, reserva.fin, ahora) is None
    ]
    if es_admin and plazos.motivo_lavadero(reserva.estado, reserva.inicio, ahora) is None:
        acciones.append(transiciones.CANCELADA)  # BR-305
    return acciones


# ---------------------------------------------------------------- HU-304: registro de la atención


def _transicion_no_permitida(reserva: Reserva, motivo: str) -> ErrorDominio:
    mensajes = {
        transiciones.AUN_NO_EMPIEZA: "La reserva aún no empieza.",
        transiciones.YA_TERMINO: "La reserva ya terminó; puede registrar Finalizada o No asistió.",
        transiciones.NO_PERMITIDA: f"No se permite ese cambio. Estado actual: {reserva.estado}.",
    }
    return ErrorDominio(
        409, "transicion_no_permitida", mensajes[motivo], {"estado": reserva.estado, "motivo": motivo}
    )


# RF-306, RF-308, BR-300, BR-306, BR-307, BR-308, BR-311, AC-318 a AC-322, AC-326.
def cambiar_estado(
    sesion: Session, reloj: Reloj, usuario: Usuario, *, lavadero_id: int, reserva_id: int, nuevo_estado: str,
    version_esperada: int,
) -> dict[str, Any]:
    reserva = _bloquear_y_leer(
        sesion, usuario, lavadero_id, reserva_id, ROL_OPERARIO, version_esperada, con_consultivo=False
    )
    ahora = reloj.ahora()
    motivo = transiciones.motivo_transicion(reserva.estado, nuevo_estado, reserva.inicio, reserva.fin, ahora)
    if motivo is not None:
        raise _transicion_no_permitida(reserva, motivo)
    ganchos_pruebas.pausar("transicion")
    _registrar_estado(sesion, reserva, nuevo_estado, usuario, ahora)  # BR-308: el puesto sigue ocupado
    auditoria.registrar(
        sesion, accion="cambio_estado_reserva", ahora=ahora, responsable_id=usuario.id, lavadero_id=lavadero_id,
        entidad="reserva", entidad_id=reserva.id, datos={"estado": nuevo_estado},
    )
    sesion.commit()
    return _resumen(sesion, reserva)


# ---------------------------------------------------------------- HU-306 y HU-406: historiales


def _pagina_historial(filas: list[tuple], total: int, pagina: int, ahora: datetime) -> dict[str, Any]:
    """BR-312: dentro de la página se agrupan por lavadero, conservando el orden en cada grupo."""
    grupos: dict[int, dict[str, Any]] = {}
    for reserva, lavadero, servicio, tipo in filas:
        grupo = grupos.setdefault(reserva.lavadero_id, {"lavadero_id": reserva.lavadero_id, "lavadero": lavadero, "reservas": []})
        grupo["reservas"].append(
            {
                "id": reserva.id,
                "servicio": servicio,
                "tipo_vehiculo": tipo,
                "fecha": a_bogota(reserva.inicio).date().isoformat(),
                "inicio": _iso(reserva.inicio),
                "fin": _iso(reserva.fin),
                "precio": reserva.precio,
                "estado": reserva.estado,
                "estado_visible": transiciones.estado_visible(reserva.estado, reserva.fin, ahora),
                "cancelado_por": reserva.cancelado_por,
            }
        )
    return {
        "pagina": pagina,
        "total": total,
        "hay_mas": pagina * repositorio.TAMANO_PAGINA < total,
        "lavaderos": list(grupos.values()),
    }


def _pagina_valida(pagina: int) -> int:
    if pagina < 1:
        raise ErrorDominio(422, "dato_invalido", "La página debe ser 1 o más.", {"campo": "pagina"})
    return pagina


# RF-307, BR-300, BR-312, DEC-308, DEC-312, AC-321, AC-323, AC-324.
def historial_cliente(sesion: Session, reloj: Reloj, usuario: Usuario, *, pagina: int) -> dict[str, Any]:
    eleccion = permisos.eleccion_vigente(sesion, usuario)
    if eleccion is None or eleccion.rol != ROL_CLIENTE:
        raise permisos.sin_permiso()  # BR-300: solo con el rol cliente elegido
    ahora = reloj.ahora()
    filas, total = repositorio.historial(sesion, usuario.id, ahora, _pagina_valida(pagina))
    sesion.commit()  # DEC-514
    return _pagina_historial(filas, total, pagina, ahora)


# SPEC-005 RF-410, BR-406, BR-414, DEC-428, AC-428, AC-429.
def historial_de_cliente_para_admin(
    sesion: Session, reloj: Reloj, usuario: Usuario, *, lavadero_id: int, cliente_id: int, pagina: int
) -> dict[str, Any]:
    permisos.autorizar(sesion, usuario, lavadero_id, permisos.ROL_ADMINISTRADOR)
    lavadero = _lavadero(sesion, lavadero_id)
    if lavadero.estado != "Activo":
        raise ErrorDominio(
            409, "lavadero_no_activo", "Los reportes están disponibles cuando el lavadero esté Activo."
        )
    # DEC-428: sin ninguna reserva en A (o si no existe), el mismo rechazo, sin nombre ni existencia.
    if not repositorio.tiene_reservas_en_lavadero(sesion, cliente_id, lavadero_id):
        raise permisos.sin_permiso()
    ahora = reloj.ahora()
    filas, total = repositorio.historial(sesion, cliente_id, ahora, _pagina_valida(pagina), lavadero_id)
    cliente = sesion.get(Usuario, cliente_id)
    sesion.commit()
    return {"cliente_id": cliente_id, "cliente": cliente.nombre, **_pagina_historial(filas, total, pagina, ahora)}

