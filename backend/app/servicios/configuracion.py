"""COMP-004. Configuración del lavadero (SPEC-002): datos y horario (HU-100).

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
from app.dominio.disponibilidad import IntervaloReserva, reservas_fuera_de_horario
from app.dominio.normalizacion import normalizar
from app.persistencia import bloqueos
from app.persistencia.modelos import Lavadero, Usuario
from app.persistencia.repositorios import configuracion as repositorio
from app.reloj import Reloj, a_bogota
from app.servicios import auditoria, permisos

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


# RF-109, RF-110, BR-100, BR-101, AC-101
def consultar_configuracion(sesion: Session, usuario: Usuario, *, lavadero_id: int) -> dict[str, Any]:
    eleccion = permisos.autorizar_consulta(
        sesion, usuario, lavadero_id, (permisos.ROL_ADMINISTRADOR,)
    )
    lavadero = _lavadero(sesion, lavadero_id)
    # BR-101: todo se lee filtrando por el lavadero autorizado.
    resultado: dict[str, Any] = {
        "rol": eleccion.rol,
        "lavadero": {
            "id": lavadero.id,
            "nombre": lavadero.nombre,
            "direccion": lavadero.direccion,
            "ciudad": lavadero.ciudad,
            "telefono": lavadero.telefono,
            "estado": lavadero.estado,
        },
        "horario": horario_como_lista(repositorio.horario_del_lavadero(sesion, lavadero_id)),
    }
    sesion.commit()  # DEC-514: la guardia pudo fijar la elección automática (DEC-505).
    return resultado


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
