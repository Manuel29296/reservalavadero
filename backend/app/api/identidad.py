"""COMP-002. Endpoints de identidad del Inc 1 (ARQ-001 12B): aviso, registro y perfil (HU-001),
elección de lavadero y rol (HU-008), registro de lavadero (HU-003), asociación de clientes (HU-002),
generación de códigos de invitación (HU-004), canje de códigos (HU-005), ver y desvincular
operarios (HU-006) y enlace del lavadero (HU-007).

Cada ruta nueva se clasifica en app/api/operaciones.py (DEC-548)."""

from typing import Any, Literal

from fastapi import APIRouter, Response
from pydantic import BaseModel, StrictBool, StrictInt, StrictStr

from app.api.dependencias import RelojActual, SesionBD, TelegramId, UsuarioRegistrado
from app.api.errores import ErrorDominio
from app.reloj import a_bogota
from app.servicios import identidad

router = APIRouter(tags=["identidad"])


class SolicitudRegistro(BaseModel):
    acepta: StrictBool
    version: StrictInt
    nombre: str
    alias: str | None = None


class SolicitudPerfil(BaseModel):
    nombre: str
    alias: str | None = None


class SolicitudEleccion(BaseModel):
    lavadero_id: StrictInt
    rol: Literal["administrador", "operario", "cliente"]


class SolicitudLavadero(BaseModel):
    nombre: StrictStr
    direccion: StrictStr
    ciudad: StrictStr
    telefono: StrictStr


class SolicitudValidacionLavadero(BaseModel):
    nombre: StrictStr | None = None
    direccion: StrictStr | None = None
    ciudad: StrictStr | None = None
    telefono: StrictStr | None = None


class SolicitudAsociacion(BaseModel):
    codigo_publico: StrictStr | None = None
    lavadero_id: StrictInt | None = None


class SolicitudCanje(BaseModel):
    codigo: StrictStr


# RF-001, AC-001 c: texto literal del aviso de DEC-020 con su versión. No guarda nada (AC-001 d).
@router.get("/aviso")
def obtener_aviso(_telegram_id: TelegramId) -> dict[str, Any]:
    return {"version": identidad.AVISO_VERSION, "texto": identidad.AVISO_TEXTO}


# RF-001, RF-002, RF-003, RF-013. Idempotente: si la cuenta ya existe responde 200 (AC-003).
@router.post("/usuarios", status_code=201)
def registrar_usuario(
    datos: SolicitudRegistro,
    telegram_id: TelegramId,
    sesion: SesionBD,
    reloj: RelojActual,
    respuesta: Response,
) -> dict[str, Any]:
    resultado = identidad.registrar_usuario(
        sesion,
        reloj,
        telegram_id=telegram_id,
        acepta=datos.acepta,
        version=datos.version,
        nombre=datos.nombre,
        alias=datos.alias,
    )
    if not resultado.creado:
        respuesta.status_code = 200
    return identidad.consultar_yo(sesion, resultado.usuario)


# RF-003, AC-002 b: el bot envía nombre y alias cuando cambian en Telegram (TQ-012).
@router.put("/yo/perfil")
def actualizar_perfil(
    datos: SolicitudPerfil, usuario: UsuarioRegistrado, sesion: SesionBD
) -> dict[str, Any]:
    identidad.actualizar_perfil(sesion, usuario, nombre=datos.nombre, alias=datos.alias)
    return identidad.consultar_yo(sesion, usuario)


# RF-002, BR-019, AC-002 a: elección, roles propios y opciones de menú.
@router.get("/yo")
def consultar_yo(usuario: UsuarioRegistrado, sesion: SesionBD) -> dict[str, Any]:
    return identidad.consultar_yo(sesion, usuario)


# ---------------------------------------------------------------- HU-003: registrar lavadero


# RF-006, BR-012: validación paso a paso; no guarda nada. Errores por campo con su regla.
@router.post("/lavaderos/validacion")
def validar_lavadero(datos: SolicitudValidacionLavadero, _usuario: UsuarioRegistrado) -> dict[str, Any]:
    return {"errores": identidad.validar_datos_lavadero(datos.model_dump())}


# RF-005, RF-006, RF-013, RF-016, BR-008, BR-018, AC-007. Rol: registrado (sin guardia de elección).
@router.post("/lavaderos", status_code=201)
def registrar_lavadero(
    datos: SolicitudLavadero, usuario: UsuarioRegistrado, sesion: SesionBD, reloj: RelojActual
) -> dict[str, Any]:
    lavadero = identidad.registrar_lavadero(
        sesion,
        reloj,
        usuario,
        nombre=datos.nombre,
        direccion=datos.direccion,
        ciudad=datos.ciudad,
        telefono=datos.telefono,
    )
    # DEC-523: no se entrega el código público; consultarlo es RF-017 (HU-007).
    return {
        "id": lavadero.id,
        "nombre": lavadero.nombre,
        "direccion": lavadero.direccion,
        "ciudad": lavadero.ciudad,
        "telefono": lavadero.telefono,
        "estado": lavadero.estado,
    }


# ---------------------------------------------------------------- HU-002: asociación de clientes


# RF-004, BR-016, AC-026 a: solo lavaderos Activos (id y nombre).
@router.get("/lavaderos/activos")
def lavaderos_activos(_usuario: UsuarioRegistrado, sesion: SesionBD) -> list[dict[str, Any]]:
    return identidad.listar_lavaderos_activos(sesion)


# RF-004, RF-016, BR-009, BR-016, BR-018, AC-006, AC-026 b y c. Idempotente: 200 si ya existía.
@router.post("/asociaciones", status_code=201)
def asociarse(
    datos: SolicitudAsociacion,
    usuario: UsuarioRegistrado,
    sesion: SesionBD,
    reloj: RelojActual,
    respuesta: Response,
) -> dict[str, Any]:
    if (datos.codigo_publico is None) == (datos.lavadero_id is None):
        raise ErrorDominio(
            422,
            "dato_invalido",
            "Envíe el código del lavadero o el lavadero elegido de la lista, no ambos.",
            {"campo": "codigo_publico"},
        )
    resultado = identidad.asociar_cliente(
        sesion,
        reloj,
        usuario,
        codigo_publico=datos.codigo_publico,
        lavadero_id=datos.lavadero_id,
    )
    if resultado.ya_asociado:
        respuesta.status_code = 200
    return {
        "ya_asociado": resultado.ya_asociado,
        "lavadero": {"id": resultado.lavadero.id, "nombre": resultado.lavadero.nombre},
        "yo": identidad.consultar_yo(sesion, usuario),
    }


# RF-011, BR-009, BR-018, AC-021 a: elegir lavadero y rol entre los propios. 403 si no es propia.
@router.put("/yo/eleccion")
def elegir_contexto(
    datos: SolicitudEleccion, usuario: UsuarioRegistrado, sesion: SesionBD
) -> dict[str, Any]:
    identidad.elegir_contexto(sesion, usuario, lavadero_id=datos.lavadero_id, rol=datos.rol)
    return identidad.consultar_yo(sesion, usuario)


# ---------------------------------------------------------------- HU-004: generar código


# RF-007, RF-013, BR-010, BR-018, AC-012, AC-021 b y c. Rol: administrador (guardia autorizar()).
# DEC-535: generado_en y vence_en van en hora de Bogotá (ISO 8601 con desfase); el bot solo los formatea.
@router.post("/lavaderos/{lavadero_id}/codigos", status_code=201)
def generar_codigo(
    lavadero_id: int, usuario: UsuarioRegistrado, sesion: SesionBD, reloj: RelojActual
) -> dict[str, Any]:
    codigo = identidad.generar_codigo(sesion, reloj, usuario, lavadero_id=lavadero_id)
    return {
        "id": codigo.id,
        "codigo": codigo.codigo,
        "estado": codigo.estado,
        "lavadero_id": codigo.lavadero_id,
        "generado_en": a_bogota(codigo.generado_en).isoformat(),
        "vence_en": a_bogota(codigo.vence_en).isoformat(),
    }


# ---------------------------------------------------------------- HU-005: ingresar código


# RF-008, RF-013, BR-008, BR-009, BR-010, BR-018, RNF-004, AC-013. Rol: registrado.
# Errores: 409 "codigo_no_valido" y 409 "ya_tiene_rol" (ARQ-001 12B).
@router.post("/codigos/canje", status_code=201)
def canjear_codigo(
    datos: SolicitudCanje, usuario: UsuarioRegistrado, sesion: SesionBD, reloj: RelojActual
) -> dict[str, Any]:
    resultado = identidad.canjear_codigo(sesion, reloj, usuario, codigo=datos.codigo)
    return {
        "vinculacion": {
            "id": resultado.vinculacion.id,
            "rol": resultado.vinculacion.rol,
            "estado": resultado.vinculacion.estado,
        },
        "lavadero": {"id": resultado.lavadero.id, "nombre": resultado.lavadero.nombre},
        "yo": identidad.consultar_yo(sesion, usuario),
    }


# ---------------------------------------------------------------- HU-006: operarios del lavadero


# RF-012, RF-010, BR-002, BR-003, BR-018, AC-016 d, AC-017, AC-084. Rol: administrador.
@router.get("/lavaderos/{lavadero_id}/operarios")
def ver_operarios(lavadero_id: int, usuario: UsuarioRegistrado, sesion: SesionBD) -> dict[str, Any]:
    return {"operarios": identidad.listar_operarios(sesion, usuario, lavadero_id=lavadero_id)}


# RF-009, RF-013, BR-006, BR-008, BR-018, AC-016 c, AC-017. Rol: administrador.
# Toma el bloqueo del lavadero (H-11). Errores: 409 "no_se_puede_desvincular_administrador",
# 409 "vinculacion_no_activa" y 404 "vinculacion_no_encontrada" (DEC-547).
@router.post("/lavaderos/{lavadero_id}/operarios/{vinculacion_id}/desvinculacion")
def desvincular_operario(
    lavadero_id: int,
    vinculacion_id: int,
    usuario: UsuarioRegistrado,
    sesion: SesionBD,
    reloj: RelojActual,
) -> dict[str, Any]:
    resultado = identidad.desvincular_operario(
        sesion, reloj, usuario, lavadero_id=lavadero_id, vinculacion_id=vinculacion_id
    )
    return {
        "vinculacion_id": resultado.vinculacion.id,
        "nombre": resultado.nombre,
        "estado": resultado.vinculacion.estado,
    }


# ---------------------------------------------------------------- HU-007: enlace del lavadero


# RF-017, BR-018, AC-032, AC-016 f, AC-017 a. Rol: administrador. Salida: código público y enlace.
@router.get("/lavaderos/{lavadero_id}/enlace")
def ver_enlace(lavadero_id: int, usuario: UsuarioRegistrado, sesion: SesionBD) -> dict[str, Any]:
    return identidad.consultar_enlace(sesion, usuario, lavadero_id=lavadero_id)
