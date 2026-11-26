"""COMP-003. Identidad: aviso de datos, registro y reconocimiento del usuario (HU-001, SPEC-001).

Cada caso de uso abre y confirma su propia transacción; la auditoría va en la
misma transacción que la acción (COMP-012).
"""

from dataclasses import dataclass
from typing import Any

from sqlalchemy.orm import Session

from app.api.errores import ErrorDominio
from app.dominio.opciones_menu import opciones_menu
from app.persistencia.modelos import Usuario
from app.persistencia.repositorios import identidad as repositorio
from app.reloj import Reloj
from app.servicios import auditoria

# DEC-020: texto literal del aviso de tratamiento de datos, versión 1. No se edita:
# cambiarlo exige una versión nueva del aviso (guía de estilo, sección 9).
AVISO_VERSION = 1
AVISO_TEXTO = (
    "Para usar ReservaLavadero guardamos tu identificador, nombre y usuario de Telegram, "
    "y tu teléfono si decides darlo, solo para gestionar tus reservas y la operación de "
    "los lavaderos que uses. No compartimos tus datos con terceros. Al continuar aceptas "
    "este tratamiento conforme a la Ley 1581 de 2012."
)


@dataclass(frozen=True)
class ResultadoRegistro:
    usuario: Usuario
    creado: bool


def _validar_nombre(nombre: str) -> None:
    if not nombre.strip():
        raise ErrorDominio(
            422, "dato_invalido", "Falta el nombre de Telegram.", {"campo": "nombre"}
        )


# RF-001, RF-002, RF-003, RF-013, BR-001, BR-006, AC-003
def registrar_usuario(
    sesion: Session,
    reloj: Reloj,
    *,
    telegram_id: int,
    acepta: bool,
    version: int,
    nombre: str,
    alias: str | None,
) -> ResultadoRegistro:
    # BR-001: sin aceptar el aviso vigente no se crea el usuario ni se guarda nada.
    if acepta is not True:
        raise ErrorDominio(
            422,
            "dato_invalido",
            "Debe aceptar el aviso de tratamiento de datos para registrarse.",
            {"campo": "acepta"},
        )
    if version != AVISO_VERSION:
        raise ErrorDominio(
            422,
            "dato_invalido",
            f"La versión vigente del aviso es {AVISO_VERSION}.",
            {"campo": "version"},
        )
    _validar_nombre(nombre)

    ahora = reloj.ahora()
    # AC-003: si llegan dos aceptaciones al mismo tiempo, la base deja pasar solo una inserción.
    nuevo_id = repositorio.insertar_usuario_si_no_existe(
        sesion,
        telegram_id=telegram_id,
        nombre=nombre,
        alias=alias,
        aviso_version=AVISO_VERSION,
        ahora=ahora,
    )
    if nuevo_id is None:
        # RF-002: la cuenta ya está registrada; no se crea otro usuario.
        usuario = repositorio.buscar_usuario_por_telegram(sesion, telegram_id)
        assert usuario is not None
        # RF-003: se actualizan nombre y alias con lo que entrega Telegram.
        usuario.nombre = nombre
        usuario.alias = alias
        sesion.commit()
        return ResultadoRegistro(usuario, creado=False)

    # BR-006, RF-013: registro de usuario y aceptación del aviso con su versión.
    auditoria.registrar(
        sesion,
        accion="usuario_registrado",
        ahora=ahora,
        responsable_id=nuevo_id,
        entidad="usuario",
        entidad_id=nuevo_id,
    )
    auditoria.registrar(
        sesion,
        accion="aviso_aceptado",
        ahora=ahora,
        responsable_id=nuevo_id,
        entidad="usuario",
        entidad_id=nuevo_id,
        datos={"version": AVISO_VERSION},
    )
    sesion.commit()
    usuario = sesion.get(Usuario, nuevo_id)
    assert usuario is not None
    return ResultadoRegistro(usuario, creado=True)


# RF-003: el nombre y el alias se actualizan cuando cambian en Telegram (TQ-012).
def actualizar_perfil(sesion: Session, usuario: Usuario, *, nombre: str, alias: str | None) -> None:
    _validar_nombre(nombre)
    usuario.nombre = nombre
    usuario.alias = alias
    sesion.commit()


# RF-002, BR-019: datos del usuario, su elección y las opciones de menú.
def consultar_yo(sesion: Session, usuario: Usuario) -> dict[str, Any]:
    roles = repositorio.roles_del_usuario(sesion, usuario.id)
    # La elección guardada solo vale si sigue entre sus vinculaciones Activas y asociaciones.
    eleccion = next(
        (
            r
            for r in roles
            if r.lavadero_id == usuario.lavadero_elegido_id and r.rol == usuario.rol_elegido
        ),
        None,
    )
    return {
        "id": usuario.id,
        "nombre": usuario.nombre,
        "alias": usuario.alias,
        "eleccion": (
            {
                "lavadero_id": eleccion.lavadero_id,
                "lavadero_nombre": eleccion.lavadero_nombre,
                "rol": eleccion.rol,
            }
            if eleccion
            else None
        ),
        "requiere_eleccion": eleccion is None and len(roles) > 0,
        "roles": [
            {"lavadero_id": r.lavadero_id, "lavadero_nombre": r.lavadero_nombre, "rol": r.rol}
            for r in roles
        ],
        "opciones": opciones_menu(eleccion.rol if eleccion else None, len(roles)),
    }
