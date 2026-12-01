"""COMP-002. Endpoints de configuración del lavadero (SPEC-002; ARQ-001 12B).

HU-100: consulta de la configuración, edición de datos y horario de atención.
HU-101: puestos (crear, desactivar y reactivar).
HU-102: tipos de vehículo, servicios (crear, desactivar y reactivar) y tarifas.
HU-103: parámetros de reserva.
HU-104: activación del lavadero.
Cada ruta nueva se clasifica en app/api/operaciones.py (DEC-548).
"""

from datetime import time
from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict, StrictInt, StrictStr

from app.api.dependencias import RelojActual, SesionBD, UsuarioRegistrado
from app.servicios import configuracion

router = APIRouter(tags=["configuracion"])


class SolicitudDatosLavadero(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nombre: StrictStr | None = None
    direccion: StrictStr | None = None
    ciudad: StrictStr | None = None
    telefono: StrictStr | None = None


class DiaHorario(BaseModel):
    model_config = ConfigDict(extra="forbid")

    dia_semana: StrictInt
    apertura: time
    cierre: time


# RF-109, BR-100, BR-101, AC-101. Rol: administrador (todo), operario y cliente (su parte).
@router.get("/lavaderos/{lavadero_id}/configuracion")
def consultar_configuracion(
    lavadero_id: int, usuario: UsuarioRegistrado, sesion: SesionBD
) -> dict[str, Any]:
    return configuracion.consultar_configuracion(sesion, usuario, lavadero_id=lavadero_id)


# RF-100, BR-109. Rol: administrador. Errores: 422 por campo; 409 "lavadero_duplicado".
@router.patch("/lavaderos/{lavadero_id}")
def editar_datos(
    lavadero_id: int,
    datos: SolicitudDatosLavadero,
    usuario: UsuarioRegistrado,
    sesion: SesionBD,
    reloj: RelojActual,
) -> dict[str, Any]:
    lavadero = configuracion.editar_datos(
        sesion, reloj, usuario, lavadero_id=lavadero_id, cambios=datos.model_dump(exclude_none=True)
    )
    return {
        "id": lavadero.id,
        "nombre": lavadero.nombre,
        "direccion": lavadero.direccion,
        "ciudad": lavadero.ciudad,
        "telefono": lavadero.telefono,
        "estado": lavadero.estado,
    }


# RF-101, RF-111, BR-103, BR-107. Rol: administrador. Entrada: lista de {dia_semana, apertura,
# cierre}; los días ausentes quedan cerrados. Errores: 422; 409 "cambio_rechazado" con cantidad
# y lista; 409 "ultimo_dia".
@router.put("/lavaderos/{lavadero_id}/horario")
def cambiar_horario(
    lavadero_id: int,
    dias: list[DiaHorario],
    usuario: UsuarioRegistrado,
    sesion: SesionBD,
    reloj: RelojActual,
) -> dict[str, Any]:
    horario = configuracion.cambiar_horario(
        sesion,
        reloj,
        usuario,
        lavadero_id=lavadero_id,
        dias=[(d.dia_semana, d.apertura, d.cierre) for d in dias],
    )
    return {"horario": horario}


class SolicitudNombre(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nombre: StrictStr


# RF-102, BR-108. Rol: administrador. Errores: 422 nombre; 409 "nombre_duplicado".
@router.post("/lavaderos/{lavadero_id}/puestos", status_code=201)
def crear_puesto(
    lavadero_id: int, datos: SolicitudNombre, usuario: UsuarioRegistrado, sesion: SesionBD, reloj: RelojActual
) -> dict[str, Any]:
    return configuracion.crear_puesto(sesion, reloj, usuario, lavadero_id=lavadero_id, nombre=datos.nombre)


# RF-102, RF-111, BR-105, BR-107. Rol: administrador. Errores: 404; 409 "ultimo_puesto";
# 409 "cambio_rechazado" con cantidad y lista. ("reserva_en_curso" y la reasignación llegan con
# RF-209 en el Inc 3.)
@router.post("/lavaderos/{lavadero_id}/puestos/{puesto_id}/desactivacion")
def desactivar_puesto(
    lavadero_id: int, puesto_id: int, usuario: UsuarioRegistrado, sesion: SesionBD, reloj: RelojActual
) -> dict[str, Any]:
    return configuracion.desactivar_puesto(sesion, reloj, usuario, lavadero_id=lavadero_id, puesto_id=puesto_id)


# RF-102, AC-118. Rol: administrador. Sin confirmación.
@router.post("/lavaderos/{lavadero_id}/puestos/{puesto_id}/reactivacion")
def reactivar_puesto(
    lavadero_id: int, puesto_id: int, usuario: UsuarioRegistrado, sesion: SesionBD, reloj: RelojActual
) -> dict[str, Any]:
    return configuracion.reactivar_puesto(sesion, reloj, usuario, lavadero_id=lavadero_id, puesto_id=puesto_id)



class SolicitudTarifa(BaseModel):
    """RF-105, RF-106: se reciben tal cual para que la regla de dominio indique el problema
    (cero, negativo, decimal o no numérico, AC-119 b)."""

    model_config = ConfigDict(extra="forbid")

    duracion_min: Any
    precio: Any


# RF-103, BR-108. Rol: administrador. Errores: 422 nombre; 409 "nombre_duplicado".
@router.post("/lavaderos/{lavadero_id}/tipos-vehiculo", status_code=201)
def crear_tipo_vehiculo(
    lavadero_id: int, datos: SolicitudNombre, usuario: UsuarioRegistrado, sesion: SesionBD, reloj: RelojActual
) -> dict[str, Any]:
    return configuracion.crear_tipo_vehiculo(sesion, reloj, usuario, lavadero_id=lavadero_id, nombre=datos.nombre)


# RF-104, BR-108. Rol: administrador. Errores: 422 nombre; 409 "nombre_duplicado".
@router.post("/lavaderos/{lavadero_id}/servicios", status_code=201)
def crear_servicio(
    lavadero_id: int, datos: SolicitudNombre, usuario: UsuarioRegistrado, sesion: SesionBD, reloj: RelojActual
) -> dict[str, Any]:
    return configuracion.crear_servicio(sesion, reloj, usuario, lavadero_id=lavadero_id, nombre=datos.nombre)


# RF-103, BR-105, BR-113. Rol: administrador. Errores: 404; 409 "ultimo_tipo".
@router.post("/lavaderos/{lavadero_id}/tipos-vehiculo/{tipo_id}/desactivacion")
def desactivar_tipo_vehiculo(
    lavadero_id: int, tipo_id: int, usuario: UsuarioRegistrado, sesion: SesionBD, reloj: RelojActual
) -> dict[str, Any]:
    return configuracion.desactivar_elemento_catalogo(
        sesion, reloj, usuario, "tipo_vehiculo", lavadero_id=lavadero_id, elemento_id=tipo_id
    )


@router.post("/lavaderos/{lavadero_id}/tipos-vehiculo/{tipo_id}/reactivacion")
def reactivar_tipo_vehiculo(
    lavadero_id: int, tipo_id: int, usuario: UsuarioRegistrado, sesion: SesionBD, reloj: RelojActual
) -> dict[str, Any]:
    return configuracion.reactivar_elemento_catalogo(
        sesion, reloj, usuario, "tipo_vehiculo", lavadero_id=lavadero_id, elemento_id=tipo_id
    )


# RF-104, BR-105, BR-113. Rol: administrador. Errores: 404; 409 "ultimo_servicio".
@router.post("/lavaderos/{lavadero_id}/servicios/{servicio_id}/desactivacion")
def desactivar_servicio(
    lavadero_id: int, servicio_id: int, usuario: UsuarioRegistrado, sesion: SesionBD, reloj: RelojActual
) -> dict[str, Any]:
    return configuracion.desactivar_elemento_catalogo(
        sesion, reloj, usuario, "servicio", lavadero_id=lavadero_id, elemento_id=servicio_id
    )


@router.post("/lavaderos/{lavadero_id}/servicios/{servicio_id}/reactivacion")
def reactivar_servicio(
    lavadero_id: int, servicio_id: int, usuario: UsuarioRegistrado, sesion: SesionBD, reloj: RelojActual
) -> dict[str, Any]:
    return configuracion.reactivar_elemento_catalogo(
        sesion, reloj, usuario, "servicio", lavadero_id=lavadero_id, elemento_id=servicio_id
    )


# RF-105, RF-106, BR-104, BR-112. Rol: administrador. Entrada: {duracion_min, precio}.
# Errores: 422 (cero, negativo, decimal, no numérico); 404 servicio o tipo de otro lavadero.
@router.put("/lavaderos/{lavadero_id}/tarifas/{servicio_id}/{tipo_id}")
def definir_tarifa(
    lavadero_id: int,
    servicio_id: int,
    tipo_id: int,
    datos: SolicitudTarifa,
    usuario: UsuarioRegistrado,
    sesion: SesionBD,
    reloj: RelojActual,
) -> dict[str, Any]:
    return configuracion.definir_tarifa(
        sesion,
        reloj,
        usuario,
        lavadero_id=lavadero_id,
        servicio_id=servicio_id,
        tipo_vehiculo_id=tipo_id,
        duracion_min=datos.duracion_min,
        precio=datos.precio,
    )



class SolicitudParametros(BaseModel):
    """RF-107, BR-106: cualquiera de los cinco parámetros. Un campo desconocido (por ejemplo,
    "confirmacion_manual") se rechaza con 422 sin cambios (AC-121 h, DEC-107)."""

    model_config = ConfigDict(extra="forbid")

    intervalo_min: Any = None
    anticipacion_h: Any = None
    horizonte_d: Any = None
    plazo_h: Any = None
    max_reservas_activas: Any = None


# RF-107, BR-106. Rol: administrador. Errores: 422 fuera de límite, no entero o campo desconocido.
@router.patch("/lavaderos/{lavadero_id}/parametros")
def cambiar_parametros(
    lavadero_id: int, datos: SolicitudParametros, usuario: UsuarioRegistrado, sesion: SesionBD, reloj: RelojActual
) -> dict[str, Any]:
    parametros = configuracion.cambiar_parametros(
        sesion, reloj, usuario, lavadero_id=lavadero_id, cambios=datos.model_dump(exclude_none=True)
    )
    return {"parametros": parametros}



# RF-108, BR-105. Rol: administrador. Errores: 409 "faltan_condiciones" con la lista de faltantes.
@router.post("/lavaderos/{lavadero_id}/activacion")
def activar_lavadero(
    lavadero_id: int, usuario: UsuarioRegistrado, sesion: SesionBD, reloj: RelojActual
) -> dict[str, Any]:
    return configuracion.activar_lavadero(sesion, reloj, usuario, lavadero_id=lavadero_id)
