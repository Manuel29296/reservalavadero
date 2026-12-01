"""COMP-003. Elección de trabajo y guardia única de permisos (HU-008, SPEC-001; ARQ-001 sección 11).

- eleccion_vigente: lavadero y rol con que trabaja el usuario (RF-011, DEC-505).
- autorizar: la llaman los servicios antes de leer datos de un lavadero y, en las
  escrituras, otra vez después de tomar el bloqueo del lavadero (decisión H-11).
  No hace commit: deja la decisión de confirmar a quien la llama.
"""

from sqlalchemy.orm import Session

from app.api.errores import ErrorDominio
from app.persistencia.modelos import Usuario
from app.persistencia.repositorios import identidad as repositorio
from app.persistencia.repositorios.identidad import RolEnLavadero

ROL_ADMINISTRADOR = "administrador"

# BR-002: el rechazo no incluye datos de otros lavaderos ni de otros usuarios.
MENSAJE_SIN_PERMISO = "No tiene permiso para esa operación."
MENSAJE_REQUIERE_ADMINISTRADOR = (
    "No tiene permiso para esa operación. Requiere elegir el rol administrador."
)


def sin_permiso() -> ErrorDominio:
    """BR-002: mismo código 403 exista o no el lavadero, para no revelar datos (BR-003)."""
    return ErrorDominio(403, "sin_permiso", MENSAJE_SIN_PERMISO)


# RF-011, BR-009, DEC-505
def eleccion_vigente(
    sesion: Session, usuario: Usuario, roles: list[RolEnLavadero] | None = None
) -> RolEnLavadero | None:
    """Devuelve el lavadero y rol elegidos si siguen siendo propios.

    - La elección guardada solo vale si sigue entre sus vinculaciones Activas y asociaciones.
    - DEC-505, DEC-514: si no hay elección válida y el usuario tiene exactamente una opción, esa queda
      elegida y se guarda (solo flush; quien llama confirma la transacción).
    - Con varias opciones y sin elección válida devuelve None: el usuario debe elegir.
    """
    if roles is None:
        roles = repositorio.roles_del_usuario(sesion, usuario.id)
    guardada = next(
        (
            r
            for r in roles
            if r.lavadero_id == usuario.lavadero_elegido_id and r.rol == usuario.rol_elegido
        ),
        None,
    )
    if guardada is not None:
        return guardada
    if len(roles) == 1:
        # DEC-505, RF-011: "si tiene una sola opción, esa queda elegida".
        unica = roles[0]
        usuario.lavadero_elegido_id = unica.lavadero_id
        usuario.rol_elegido = unica.rol
        sesion.flush()
        return unica
    return None


# RF-010, RF-011, BR-002, BR-009, BR-018, RNF-001, CL-013
def autorizar(
    sesion: Session, usuario: Usuario, lavadero_id: int, rol_requerido: str
) -> RolEnLavadero:
    """Guardia única: el usuario debe tener elegidos ese lavadero y ese rol, y seguir teniéndolo.

    El usuario ya llega registrado (dependencia UsuarioRegistrado: si no, 403 aviso_requerido).
    La verificación del estado del lavadero se agrega cuando una operación lo exija (Inc 2 y 3).
    """
    roles = repositorio.roles_del_usuario(sesion, usuario.id)
    eleccion = eleccion_vigente(sesion, usuario, roles)
    if (
        eleccion is not None
        and eleccion.lavadero_id == lavadero_id
        and eleccion.rol == rol_requerido
    ):
        return eleccion
    # BR-009, BR-002, DEC-515: tiene el rol administrador en ese lavadero, pero no lo tiene elegido.
    tiene_el_rol = any(r.lavadero_id == lavadero_id and r.rol == rol_requerido for r in roles)
    if tiene_el_rol and rol_requerido == ROL_ADMINISTRADOR:
        raise ErrorDominio(403, "requiere_rol_administrador", MENSAJE_REQUIERE_ADMINISTRADOR)
    raise sin_permiso()


# RF-109, RF-110, BR-100, BR-101 (SPEC-002): consultas que admiten más de un rol (por ejemplo la
# configuración, que la ven el administrador, el operario y el cliente, cada uno con su parte).
def autorizar_consulta(
    sesion: Session, usuario: Usuario, lavadero_id: int, roles_permitidos: tuple[str, ...]
) -> RolEnLavadero:
    """El usuario debe tener elegido ese lavadero con uno de los roles permitidos.
    Devuelve la elección, para que el servicio entregue solo la parte de ese rol."""
    eleccion = eleccion_vigente(sesion, usuario)
    if (
        eleccion is not None
        and eleccion.lavadero_id == lavadero_id
        and eleccion.rol in roles_permitidos
    ):
        return eleccion
    raise sin_permiso()  # BR-002: mismo rechazo exista o no el lavadero (BR-003).
