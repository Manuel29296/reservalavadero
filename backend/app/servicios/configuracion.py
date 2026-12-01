"""COMP-004. Configuración del lavadero (SPEC-002): datos y horario (HU-100), puestos (HU-101),
tipos de vehículo, servicios y tarifas (HU-102),
parámetros de reserva (HU-103), activación (HU-104),
consulta del cliente (HU-105),
regla de capacidad frente a reservas futuras (HU-106), consulta del operario (HU-107).

Cada caso de uso abre y confirma su propia transacción y verifica en el backend el usuario,
su lavadero y rol elegidos (RF-110, BR-100) antes de leer o escribir nada. Las escrituras que
afectan la ocupación toman el bloqueo del lavadero y vuelven a llamar a la guardia
(ARQ-001 12C, pasos 1 y 2; decisión H-11). Cada cambio deja fecha, hora y responsable en la
auditoría, en la misma transacción (RF-112, BR-110).
"""

from datetime import datetime, time
from typing import Any

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.errores import ErrorDominio
from app.dominio import configuracion as reglas
from app.dominio import lavadero as datos_lavadero
from app.dominio.configuracion import DIAS_SEMANA, Tramo
from app.dominio.disponibilidad import IntervaloReserva, exceso_de_capacidad, reservas_fuera_de_horario
from app.dominio.normalizacion import normalizar
from app.dominio.reacomodo import movimientos, reacomodar
from app.persistencia import bloqueos
from app.persistencia.modelos import Lavadero, Puesto, Servicio, TipoVehiculo, Usuario
from app.persistencia.repositorios import configuracion as repositorio
from app.persistencia.repositorios import reservas as repositorio_reservas
from app.reloj import Reloj, a_bogota
from app.servicios import auditoria, ganchos_pruebas, permisos

ESTADO_ACTIVO = "Activo"
ACCION_AUDITORIA = "configuracion_cambiada"  # ARQ-001 12A (registro_auditoria.accion)


def _dato_invalido(error: reglas.DatoInvalido) -> ErrorDominio:
    """E2: 422 con el dato que tiene el problema y la regla que no cumple."""
    return ErrorDominio(
        422,
        "dato_invalido",
        error.mensaje,
        {"campo": error.campo, "regla": error.regla, **error.datos},
    )


def _lavadero(sesion: Session, lavadero_id: int) -> Lavadero:
    # populate_existing: después del bloqueo se lee el estado ya confirmado (ARQ-001 12C, paso 3).
    lavadero = sesion.get(Lavadero, lavadero_id, populate_existing=True)
    if lavadero is None:  # la guardia ya lo habría rechazado; DEC-513: error explícito
        raise ErrorDominio(500, "error_interno", "No se pudo completar la operación.")
    return lavadero


# RF-110, BR-100, ARQ-001 12C (pasos 1 y 2), decisión H-11
def _guardia_con_bloqueo(sesion: Session, usuario: Usuario, lavadero_id: int) -> Lavadero:
    """Guardia, bloqueo FOR NO KEY UPDATE del lavadero y guardia otra vez."""
    permisos.autorizar(sesion, usuario, lavadero_id, permisos.ROL_ADMINISTRADOR)
    bloqueos.bloquear_lavadero(sesion, lavadero_id)
    permisos.autorizar(sesion, usuario, lavadero_id, permisos.ROL_ADMINISTRADOR)
    return _lavadero(sesion, lavadero_id)


# RF-112, BR-110
def _auditar(
    sesion: Session, ahora: datetime, usuario: Usuario, lavadero_id: int, datos: dict[str, Any],
    entidad: str = "lavadero", entidad_id: int | None = None,
) -> None:
    auditoria.registrar(
        sesion,
        accion=ACCION_AUDITORIA,
        ahora=ahora,
        responsable_id=usuario.id,
        lavadero_id=lavadero_id,
        entidad=entidad,
        entidad_id=entidad_id if entidad_id is not None else lavadero_id,
        datos=datos,
    )


def _hora(valor: time | None) -> str | None:
    return valor.strftime("%H:%M") if valor is not None else None


def horario_como_lista(horario: dict[int, Tramo]) -> list[dict[str, Any]]:
    """Los 7 días, de lunes (0) a domingo (6); un día sin tramo es cerrado (BR-103)."""
    return [
        {
            "dia_semana": dia,
            "atiende": dia in horario,
            "apertura": _hora(horario[dia].apertura) if dia in horario else None,
            "cierre": _hora(horario[dia].cierre) if dia in horario else None,
        }
        for dia in range(DIAS_SEMANA)
    ]


# RF-111, BR-107: rechazo con la cantidad y la lista (fecha y hora) de las reservas afectadas.
def _cambio_rechazado(motivo: str, cantidad: int, reservas: list[IntervaloReserva]) -> ErrorDominio:
    return ErrorDominio(
        409,
        "cambio_rechazado",
        "El cambio dejaría reservas futuras sin puesto o fuera del horario.",
        {
            "motivo": motivo,
            "cantidad": cantidad,
            # DEC-535: la API entrega las horas ya en hora de Bogotá; el bot solo las formatea.
            "reservas": [{"inicio": a_bogota(r.inicio).isoformat()} for r in reservas],
        },
    )


# ---------------------------------------------------------------- consulta (RF-109)


ROL_CLIENTE = "cliente"
ROL_OPERARIO = "operario"
# RF-109, BR-100: roles que pueden consultar la configuración (cada uno ve solo su parte).
ROLES_CONSULTA = (permisos.ROL_ADMINISTRADOR, ROL_OPERARIO, ROL_CLIENTE)


# RF-109, RF-110, BR-100, BR-101, BR-016, DEC-109, AC-101, AC-106, AC-123
def consultar_configuracion(sesion: Session, usuario: Usuario, *, lavadero_id: int) -> dict[str, Any]:
    eleccion = permisos.autorizar_consulta(sesion, usuario, lavadero_id, ROLES_CONSULTA)
    lavadero = _lavadero(sesion, lavadero_id)
    if eleccion.rol == ROL_CLIENTE:
        resultado = _consulta_cliente(sesion, lavadero)
    elif eleccion.rol == ROL_OPERARIO:
        resultado = _consulta_operario(sesion, lavadero)
    else:
        resultado = _consulta_administrador(sesion, lavadero)
    sesion.commit()  # DEC-514: la guardia pudo fijar la elección automática (DEC-505).
    return {"rol": eleccion.rol, **resultado}


def _consulta_administrador(sesion: Session, lavadero: Lavadero) -> dict[str, Any]:
    """RF-109: el administrador consulta toda la configuración de su lavadero.
    BR-101: todo se lee filtrando por el lavadero autorizado."""
    lavadero_id = lavadero.id
    puestos = repositorio.elementos_del_lavadero(sesion, Puesto, lavadero_id)
    return {
        "lavadero": {
            "id": lavadero.id,
            "nombre": lavadero.nombre,
            "direccion": lavadero.direccion,
            "ciudad": lavadero.ciudad,
            "telefono": lavadero.telefono,
            "estado": lavadero.estado,
        },
        "horario": horario_como_lista(repositorio.horario_del_lavadero(sesion, lavadero_id)),
        # RF-102, BR-102: puestos con su estado y la capacidad real (puestos Activos).
        "puestos": [_elemento(p) for p in puestos],
        "capacidad": reglas.capacidad([p.estado for p in puestos]),
        # RF-103 a RF-106, BR-104: catálogo completo con la marca de qué combinaciones se ofrecen.
        **_catalogo(sesion, lavadero_id),
        "parametros": _parametros(lavadero),  # RF-107
        "faltantes_activacion": _faltantes(sesion, lavadero_id),  # RF-108, BR-105
    }


def _consulta_operario(sesion: Session, lavadero: Lavadero) -> dict[str, Any]:
    """RF-109, DEC-109, AC-123: el operario consulta servicios, duraciones, horario y puestos
    activos de su lavadero, sin tarifas y sin poder modificarlos (AC-100)."""
    ofertas = [
        {clave: valor for clave, valor in oferta.items() if clave != "precio"}
        for oferta in _catalogo(sesion, lavadero.id)["ofertas"]
    ]
    puestos = repositorio.elementos_del_lavadero(sesion, Puesto, lavadero.id)
    return {
        "lavadero": {"id": lavadero.id, "nombre": lavadero.nombre, "estado": lavadero.estado},
        "horario": horario_como_lista(repositorio.horario_del_lavadero(sesion, lavadero.id)),
        "ofertas": ofertas,
        "puestos": [{"id": p.id, "nombre": p.nombre} for p in puestos if p.estado == ESTADO_ACTIVO],
    }


def _consulta_cliente(sesion: Session, lavadero: Lavadero) -> dict[str, Any]:
    """RF-109, DEC-109, AC-106: el cliente ve servicios, tipos, tarifas y duraciones (solo de las
    combinaciones ofrecidas, BR-104) y los días y el horario de atención, solo de lavaderos Activos."""
    if lavadero.estado != ESTADO_ACTIVO:
        # BR-016 de SPEC-001, AC-107: un lavadero En configuración no está disponible para clientes.
        raise ErrorDominio(409, "lavadero_no_disponible", "Ese lavadero no está disponible por ahora.")
    return {
        "lavadero": {"id": lavadero.id, "nombre": lavadero.nombre, "estado": lavadero.estado},
        "horario": horario_como_lista(repositorio.horario_del_lavadero(sesion, lavadero.id)),
        "ofertas": _catalogo(sesion, lavadero.id)["ofertas"],
    }


# ---------------------------------------------------------------- datos del lavadero (RF-100)


# RF-100, RF-110, RF-112, BR-109, BR-110. Sin confirmación (DEC-106).
def editar_datos(
    sesion: Session, reloj: Reloj, usuario: Usuario, *, lavadero_id: int, cambios: dict[str, str]
) -> Lavadero:
    permisos.autorizar(sesion, usuario, lavadero_id, permisos.ROL_ADMINISTRADOR)
    if not cambios:
        raise ErrorDominio(
            422, "dato_invalido", "Envíe al menos un dato para cambiar.", {"campo": None}
        )
    # BR-109 (BR-012 de SPEC-001): se rechaza indicando el primer dato con problema.
    errores = datos_lavadero.validar_datos(cambios)
    if errores:
        error = errores[0]
        raise ErrorDominio(
            422, "dato_invalido", error.mensaje, {"campo": error.campo, "regla": error.regla}
        )
    lavadero = _lavadero(sesion, lavadero_id)
    try:
        # BR-109: el índice único de nombre, dirección y ciudad normalizados detecta el duplicado;
        # el propio lavadero no cuenta como otro (se actualiza su misma fila). Los cambios se hacen
        # dentro del savepoint, para que un duplicado no deje la transacción inutilizable.
        with sesion.begin_nested():
            for campo, valor in cambios.items():
                if campo == "telefono":
                    lavadero.telefono = valor
                    continue
                limpio = datos_lavadero.limpiar(valor)
                setattr(lavadero, campo, limpio)
                setattr(lavadero, f"{campo}_norm", normalizar(limpio))
            sesion.flush()
    except IntegrityError:
        raise ErrorDominio(
            409,
            "lavadero_duplicado",
            "Ya existe un lavadero registrado con ese nombre, dirección y ciudad.",
        ) from None
    # RF-112, BR-110: sin el valor del teléfono (ARQ-001 12A).
    _auditar(sesion, reloj.ahora(), usuario, lavadero_id, {"cambio": "datos", "campos": sorted(cambios)})
    sesion.commit()
    return lavadero


# ---------------------------------------------------------------- horario (RF-101)


# RF-101, RF-110, RF-111, RF-112, BR-103, BR-105, BR-107 b, BR-110, DEC-113, DEC-114
def cambiar_horario(
    sesion: Session,
    reloj: Reloj,
    usuario: Usuario,
    *,
    lavadero_id: int,
    dias: list[tuple[int, time, time]],
) -> list[dict[str, Any]]:
    """Guarda el horario confirmado por el administrador (la confirmación la pide el bot con el
    resumen, BR-111). Los días ausentes quedan cerrados."""
    permisos.autorizar(sesion, usuario, lavadero_id, permisos.ROL_ADMINISTRADOR)
    try:
        horario = reglas.validar_horario(dias)
    except reglas.DatoInvalido as error:
        raise _dato_invalido(error) from None

    # ARQ-001 12C, paso 9: cambiar el horario toma el mismo bloqueo que crear o modificar reservas.
    lavadero = _guardia_con_bloqueo(sesion, usuario, lavadero_id)
    if lavadero.estado == ESTADO_ACTIVO and not horario:
        # BR-105, DEC-113: con el lavadero Activo no se cierra el último día de atención.
        raise ErrorDominio(
            409, "ultimo_dia", "Un lavadero Activo debe atender al menos un día de la semana."
        )
    ahora = reloj.ahora()
    # RF-111, BR-107 b, DEC-114: se rechaza aunque haya puestos libres.
    fuera = reservas_fuera_de_horario(
        repositorio.reservas_futuras_activas(sesion, lavadero_id, ahora), horario
    )
    if fuera:
        raise _cambio_rechazado("horario", len(fuera), fuera)

    repositorio.reemplazar_horario(sesion, lavadero_id, horario)
    lista = horario_como_lista(horario)
    _auditar(
        sesion, ahora, usuario, lavadero_id,
        {"cambio": "horario", "dias": [d for d in lista if d["atiende"]]},
    )
    sesion.commit()
    return lista


# ---------------------------------------------------------------- puestos, tipos y servicios

ESTADO_INACTIVO = "Inactivo"


def _elemento(elemento: Any) -> dict[str, Any]:
    return {"id": elemento.id, "nombre": elemento.nombre, "estado": elemento.estado}


def _no_encontrado(entidad: str) -> ErrorDominio:
    # Como DEC-547: no existe o es de otro lavadero; no se dice cuál de los dos (BR-101, BR-003).
    return ErrorDominio(404, f"{entidad}_no_encontrado", "Ese elemento no está en su lavadero.")


# RF-102 a RF-104, RF-110, RF-112, BR-108, BR-110, CL-103. Sin confirmación (BR-111).
def _crear_elemento(
    sesion: Session, reloj: Reloj, usuario: Usuario, modelo: Any, entidad: str, *, lavadero_id: int, nombre: str
) -> Any:
    permisos.autorizar(sesion, usuario, lavadero_id, permisos.ROL_ADMINISTRADOR)
    try:
        nombre = reglas.validar_nombre(nombre)
    except reglas.DatoInvalido as error:
        raise _dato_invalido(error) from None
    ahora = reloj.ahora()
    elemento_id = repositorio.insertar_elemento_si_no_existe(
        sesion, modelo, lavadero_id=lavadero_id, nombre=nombre, nombre_norm=normalizar(nombre), ahora=ahora
    )
    if elemento_id is None:
        # BR-108: dentro del lavadero no hay dos con el mismo nombre (comparados como en DEC-011).
        raise ErrorDominio(409, "nombre_duplicado", "Ya existe uno con ese nombre en su lavadero.")
    _auditar(
        sesion, ahora, usuario, lavadero_id, {"cambio": f"{entidad}_creado", "nombre": nombre},
        entidad=entidad, entidad_id=elemento_id,
    )
    sesion.commit()
    return repositorio.buscar_elemento(sesion, modelo, lavadero_id, elemento_id)


def _cambiar_estado(
    sesion: Session,
    reloj: Reloj,
    usuario: Usuario,
    modelo: Any,
    entidad: str,
    *,
    lavadero_id: int,
    elemento_id: int,
    estado: str,
    validar: Any = None,
) -> Any:
    """Desactiva o reactiva (BR-111: no se eliminan). La confirmación de la desactivación la pide
    el bot con el resumen antes de llamar. validar(lavadero, elemento) aplica las reglas propias
    de cada elemento antes de escribir (BR-105, BR-107)."""
    # ARQ-001 12C, paso 1: desactivar y reactivar toman el bloqueo del lavadero.
    lavadero = _guardia_con_bloqueo(sesion, usuario, lavadero_id)
    elemento = repositorio.buscar_elemento(sesion, modelo, lavadero_id, elemento_id)
    if elemento is None:
        raise _no_encontrado(entidad)
    if elemento.estado == estado:
        return elemento  # DEC-557: ya estaba así (por ejemplo, doble clic); sin cambios ni auditoría.
    if validar is not None:
        validar(lavadero, elemento)
    elemento.estado = estado
    accion = "desactivado" if estado == ESTADO_INACTIVO else "reactivado"
    _auditar(
        sesion, reloj.ahora(), usuario, lavadero_id, {"cambio": f"{entidad}_{accion}", "nombre": elemento.nombre},
        entidad=entidad, entidad_id=elemento.id,
    )
    sesion.commit()
    return elemento


def _capacidad(sesion: Session, lavadero_id: int) -> int:
    return reglas.capacidad([p.estado for p in repositorio.elementos_del_lavadero(sesion, Puesto, lavadero_id)])


# RF-102, BR-108
def crear_puesto(sesion: Session, reloj: Reloj, usuario: Usuario, *, lavadero_id: int, nombre: str) -> dict[str, Any]:
    puesto = _crear_elemento(sesion, reloj, usuario, Puesto, "puesto", lavadero_id=lavadero_id, nombre=nombre)
    return {**_elemento(puesto), "capacidad": _capacidad(sesion, lavadero_id)}


# RF-102, RF-111, BR-102, BR-105, BR-107 a, DEC-113. Con confirmación en el bot (BR-111).
def desactivar_puesto(
    sesion: Session, reloj: Reloj, usuario: Usuario, *, lavadero_id: int, puesto_id: int
) -> dict[str, Any]:
    reasignadas: dict[int, int] = {}

    def validar(lavadero: Lavadero, puesto: Puesto) -> None:
        ahora = reloj.ahora()
        # HU-206, BR-206, DEC-213, AC-233, CL-208: con una reserva en curso (inicio <= ahora < fin) no
        # se desactiva; se informa a qué hora termina.
        en_curso = repositorio_reservas.en_curso_en_puesto(sesion, lavadero_id, puesto.id, ahora)
        if en_curso is not None:
            fin = a_bogota(en_curso.fin)
            raise ErrorDominio(
                409, "reserva_en_curso",
                f"El puesto tiene una reserva en curso que termina a las {fin.strftime('%H:%M')}.",
                {"fin": fin.isoformat()},
            )
        activos_despues = _capacidad(sesion, lavadero_id) - 1
        if lavadero.estado == ESTADO_ACTIVO and activos_despues == 0:
            # BR-105, DEC-113: con el lavadero Activo no se desactiva el último puesto activo.
            raise ErrorDominio(409, "ultimo_puesto", "Un lavadero Activo necesita al menos un puesto activo.")
        # HU-106, RF-111, BR-107 a, DEC-115: ninguna reserva futura activa puede quedar sin puesto.
        # Se lee con el bloqueo del lavadero tomado (ARQ-001 12C, pasos 1, 3 y 9).
        reservas = repositorio.reservas_futuras_activas(sesion, lavadero_id, ahora)
        cantidad, conflicto = exceso_de_capacidad(reservas, activos_despues)
        if cantidad:
            raise _cambio_rechazado("capacidad", cantidad, conflicto)
        # HU-206, RF-209, BR-206, DEC-214, AC-227, AC-231: las reservas futuras del puesto pasan a los
        # puestos que quedan, reacomodando otras del mismo día si hace falta (BR-205), todo o nada.
        restantes = [p for p in repositorio_reservas.puestos_activos(sesion, lavadero_id) if p != puesto.id]
        for fecha in repositorio_reservas.fechas_con_reservas_en_puesto(sesion, lavadero_id, puesto.id, ahora):
            ocupacion = repositorio_reservas.ocupacion_del_dia(sesion, lavadero_id, fecha, ahora)
            plan = reacomodar(ocupacion, restantes)
            if plan is None:
                # Solo pasa si en algún instante habría más simultáneas que puestos (incluidas las en curso).
                intervalos = [IntervaloReserva(o.reserva_id, o.inicio, o.fin) for o in ocupacion]
                cantidad, conflicto = exceso_de_capacidad(intervalos, len(restantes))
                raise _cambio_rechazado("capacidad", max(cantidad, 1), conflicto)
            reasignadas.update(movimientos(plan, ocupacion))
        ganchos_pruebas.pausar("desactivar_puesto")  # AC-234: solo en pruebas de concurrencia
        # ADR-011, BR-204: el cambio de puesto no sube la versión ni se avisa al cliente.
        repositorio_reservas.mover(sesion, reasignadas, ahora)

    puesto = _cambiar_estado(
        sesion, reloj, usuario, Puesto, "puesto",
        lavadero_id=lavadero_id, elemento_id=puesto_id, estado=ESTADO_INACTIVO, validar=validar,
    )
    return {**_elemento(puesto), "capacidad": _capacidad(sesion, lavadero_id), "reasignadas": len(reasignadas)}


# RF-102, BR-102, AC-118: se reactiva sin confirmación.
def reactivar_puesto(
    sesion: Session, reloj: Reloj, usuario: Usuario, *, lavadero_id: int, puesto_id: int
) -> dict[str, Any]:
    puesto = _cambiar_estado(
        sesion, reloj, usuario, Puesto, "puesto", lavadero_id=lavadero_id, elemento_id=puesto_id, estado=ESTADO_ACTIVO
    )
    return {**_elemento(puesto), "capacidad": _capacidad(sesion, lavadero_id)}



# ---------------------------------------------------------------- tipos, servicios y tarifas (HU-102)


def _catalogo(sesion: Session, lavadero_id: int, cambio: tuple[str, int, str] | None = None) -> dict[str, Any]:
    """Servicios, tipos, tarifas y combinaciones ofrecidas (BR-104).

    cambio = (entidad, id, estado) simula un cambio de estado sin escribirlo, para saber si después
    de desactivar quedaría alguna combinación ofrecida (BR-105, DEC-113)."""
    servicios = repositorio.elementos_del_lavadero(sesion, Servicio, lavadero_id)
    tipos = repositorio.elementos_del_lavadero(sesion, TipoVehiculo, lavadero_id)
    estado_servicio = {s.id: s.estado for s in servicios}
    estado_tipo = {t.id: t.estado for t in tipos}
    if cambio is not None:
        entidad, elemento_id, estado = cambio
        (estado_servicio if entidad == "servicio" else estado_tipo)[elemento_id] = estado
    nombre_servicio = {s.id: s.nombre for s in servicios}
    nombre_tipo = {t.id: t.nombre for t in tipos}
    tarifas, ofertas = [], []
    for t in repositorio.tarifas_del_lavadero(sesion, lavadero_id):
        ofrecida = reglas.combinacion_ofrecida(
            estado_servicio[t.servicio_id], estado_tipo[t.tipo_vehiculo_id], tiene_tarifa=True
        )
        tarifas.append(
            {
                "servicio_id": t.servicio_id,
                "tipo_vehiculo_id": t.tipo_vehiculo_id,
                "duracion_min": t.duracion_min,
                "precio": t.precio,
                "ofrecida": ofrecida,
            }
        )
        if ofrecida:
            ofertas.append(
                {
                    "servicio_id": t.servicio_id,
                    "servicio": nombre_servicio[t.servicio_id],
                    "tipo_vehiculo_id": t.tipo_vehiculo_id,
                    "tipo_vehiculo": nombre_tipo[t.tipo_vehiculo_id],
                    "duracion_min": t.duracion_min,
                    "precio": t.precio,
                }
            )
    return {
        "servicios": [_elemento(s) for s in servicios],
        "tipos_vehiculo": [_elemento(t) for t in tipos],
        "tarifas": tarifas,
        "ofertas": ofertas,
    }


# RF-103, BR-108
def crear_tipo_vehiculo(
    sesion: Session, reloj: Reloj, usuario: Usuario, *, lavadero_id: int, nombre: str
) -> dict[str, Any]:
    tipo = _crear_elemento(sesion, reloj, usuario, TipoVehiculo, "tipo_vehiculo", lavadero_id=lavadero_id, nombre=nombre)
    return _elemento(tipo)


# RF-104, BR-108
def crear_servicio(sesion: Session, reloj: Reloj, usuario: Usuario, *, lavadero_id: int, nombre: str) -> dict[str, Any]:
    servicio = _crear_elemento(sesion, reloj, usuario, Servicio, "servicio", lavadero_id=lavadero_id, nombre=nombre)
    return _elemento(servicio)


_MODELO_CATALOGO = {"servicio": Servicio, "tipo_vehiculo": TipoVehiculo}
_ULTIMO = {
    "servicio": ("ultimo_servicio", "Un lavadero Activo necesita al menos un servicio ofrecido."),
    "tipo_vehiculo": ("ultimo_tipo", "Un lavadero Activo necesita al menos un tipo de vehículo ofrecido."),
}


# RF-103, RF-104, BR-105, BR-111, BR-113, DEC-110, DEC-113, DEC-554. Con confirmación en el bot.
# Se permite aunque haya reservas futuras: esas reservas se mantienen (BR-113).
def desactivar_elemento_catalogo(
    sesion: Session, reloj: Reloj, usuario: Usuario, entidad: str, *, lavadero_id: int, elemento_id: int
) -> dict[str, Any]:
    def validar(lavadero: Lavadero, elemento: Any) -> None:
        if lavadero.estado != ESTADO_ACTIVO:
            return
        despues = _catalogo(sesion, lavadero_id, cambio=(entidad, elemento.id, ESTADO_INACTIVO))
        if not despues["ofertas"]:
            # BR-105, DEC-113: no se desactiva el último servicio o tipo con combinación definida.
            codigo, mensaje = _ULTIMO[entidad]
            raise ErrorDominio(409, codigo, mensaje)

    elemento = _cambiar_estado(
        sesion, reloj, usuario, _MODELO_CATALOGO[entidad], entidad,
        lavadero_id=lavadero_id, elemento_id=elemento_id, estado=ESTADO_INACTIVO, validar=validar,
    )
    return _elemento(elemento)


# RF-103, RF-104: se reactiva sin confirmación (BR-111).
def reactivar_elemento_catalogo(
    sesion: Session, reloj: Reloj, usuario: Usuario, entidad: str, *, lavadero_id: int, elemento_id: int
) -> dict[str, Any]:
    elemento = _cambiar_estado(
        sesion, reloj, usuario, _MODELO_CATALOGO[entidad], entidad,
        lavadero_id=lavadero_id, elemento_id=elemento_id, estado=ESTADO_ACTIVO,
    )
    return _elemento(elemento)


# RF-105, RF-106, RF-110, RF-112, BR-104, BR-110, BR-112, AC-119. Sin confirmación (DEC-106).
# BR-112: solo afecta reservas nuevas; las reservas guardan su propia duración y precio (Inc 3).
def definir_tarifa(
    sesion: Session,
    reloj: Reloj,
    usuario: Usuario,
    *,
    lavadero_id: int,
    servicio_id: int,
    tipo_vehiculo_id: int,
    duracion_min: object,
    precio: object,
) -> dict[str, Any]:
    permisos.autorizar(sesion, usuario, lavadero_id, permisos.ROL_ADMINISTRADOR)
    try:
        duracion = reglas.validar_entero_positivo("duracion_min", duracion_min)
        pesos = reglas.validar_entero_positivo("precio", precio)
    except reglas.DatoInvalido as error:
        raise _dato_invalido(error) from None
    servicio = repositorio.buscar_elemento(sesion, Servicio, lavadero_id, servicio_id)
    if servicio is None:
        raise _no_encontrado("servicio")
    tipo = repositorio.buscar_elemento(sesion, TipoVehiculo, lavadero_id, tipo_vehiculo_id)
    if tipo is None:
        raise _no_encontrado("tipo_vehiculo")
    repositorio.guardar_tarifa(
        sesion,
        lavadero_id=lavadero_id,
        servicio_id=servicio_id,
        tipo_vehiculo_id=tipo_vehiculo_id,
        duracion_min=duracion,
        precio=pesos,
    )
    _auditar(
        sesion, reloj.ahora(), usuario, lavadero_id,
        {"cambio": "tarifa", "servicio_id": servicio_id, "tipo_vehiculo_id": tipo_vehiculo_id,
         "duracion_min": duracion, "precio": pesos},
        entidad="servicio", entidad_id=servicio_id,
    )
    sesion.commit()
    return {
        "servicio_id": servicio_id,
        "servicio": servicio.nombre,
        "tipo_vehiculo_id": tipo_vehiculo_id,
        "tipo_vehiculo": tipo.nombre,
        "duracion_min": duracion,
        "precio": pesos,
        "ofrecida": reglas.combinacion_ofrecida(servicio.estado, tipo.estado, tiene_tarifa=True),
    }



# ---------------------------------------------------------------- parámetros de reserva (HU-103)


def _parametros(lavadero: Lavadero) -> dict[str, int]:
    """BR-106: los cinco parámetros configurables. La confirmación de reservas es siempre
    automática y no es un parámetro (DEC-107)."""
    return {nombre: getattr(lavadero, nombre) for nombre in reglas.PARAMETROS}


# RF-107, RF-110, RF-112, BR-106, BR-110, DEC-111, AC-121. Sin confirmación (AC-121 i).
# Solo valen para operaciones nuevas: las reservas ya creadas no se tocan (CL-108).
def cambiar_parametros(
    sesion: Session, reloj: Reloj, usuario: Usuario, *, lavadero_id: int, cambios: dict[str, object]
) -> dict[str, int]:
    permisos.autorizar(sesion, usuario, lavadero_id, permisos.ROL_ADMINISTRADOR)
    if not cambios:
        raise ErrorDominio(422, "dato_invalido", "Envíe al menos un parámetro.", {"campo": None})
    try:
        nuevos = {nombre: reglas.validar_parametro(nombre, valor) for nombre, valor in cambios.items()}
    except reglas.DatoInvalido as error:
        raise _dato_invalido(error) from None
    # ARQ-001 12C, paso 1: cambiar parámetros toma el bloqueo del lavadero.
    lavadero = _guardia_con_bloqueo(sesion, usuario, lavadero_id)
    for nombre, valor in nuevos.items():
        setattr(lavadero, nombre, valor)
    _auditar(sesion, reloj.ahora(), usuario, lavadero_id, {"cambio": "parametros", **nuevos})
    sesion.commit()
    return _parametros(lavadero)



# ---------------------------------------------------------------- activación (HU-104)


def _faltantes(sesion: Session, lavadero_id: int) -> list[str]:
    catalogo = _catalogo(sesion, lavadero_id)
    return reglas.faltantes_activacion(
        puestos_activos=_capacidad(sesion, lavadero_id),
        dias_atencion=len(repositorio.horario_del_lavadero(sesion, lavadero_id)),
        tipos_activos=sum(1 for t in catalogo["tipos_vehiculo"] if t["estado"] == ESTADO_ACTIVO),
        servicios_activos=sum(1 for s in catalogo["servicios"] if s["estado"] == ESTADO_ACTIVO),
        combinaciones_ofrecidas=len(catalogo["ofertas"]),
    )


# RF-108, RF-110, RF-112, BR-105, BR-110, DEC-100, AC-113, AC-114. La confirmación explícita la
# pide el bot con el resumen antes de llamar (BR-111).
def activar_lavadero(sesion: Session, reloj: Reloj, usuario: Usuario, *, lavadero_id: int) -> dict[str, Any]:
    # ARQ-001 12C, paso 1: activar el lavadero toma el bloqueo del lavadero.
    lavadero = _guardia_con_bloqueo(sesion, usuario, lavadero_id)
    if lavadero.estado == ESTADO_ACTIVO:
        # DEC-561: ya estaba Activo (por ejemplo, doble clic): sin cambios ni auditoría.
        return {"id": lavadero.id, "nombre": lavadero.nombre, "estado": lavadero.estado}
    faltantes = _faltantes(sesion, lavadero_id)
    if faltantes:
        # E4, CL-102: se rechaza indicando qué falta; sigue En configuración.
        raise ErrorDominio(
            409, "faltan_condiciones", "Al lavadero le falta configuración para activarse.", {"faltantes": faltantes}
        )
    # SPEC-001 DEC-009: de En configuración a Activo; desde ahora aparece para los clientes (BR-016).
    lavadero.estado = ESTADO_ACTIVO
    _auditar(sesion, reloj.ahora(), usuario, lavadero_id, {"cambio": "activacion"})
    sesion.commit()
    return {"id": lavadero.id, "nombre": lavadero.nombre, "estado": lavadero.estado}
