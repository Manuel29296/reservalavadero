"""Opciones del menú según el lavadero y rol elegidos (BR-019, SPEC-001). Regla pura, sin base de datos.

Las opciones se identifican con códigos estables; el bot solo los pinta (ARQ-001, sección 11).
Las opciones de SPEC-002 a SPEC-005 se agregan aquí en sus incrementos.
"""

ASOCIARSE_LAVADERO = "asociarse_lavadero"
REGISTRAR_LAVADERO = "registrar_lavadero"
INGRESAR_CODIGO = "ingresar_codigo"
GENERAR_CODIGO = "generar_codigo"
CONSULTAR_CODIGOS = "consultar_codigos"
ANULAR_CODIGO = "anular_codigo"
VER_OPERARIOS = "ver_operarios"
DESVINCULAR_OPERARIO = "desvincular_operario"
VER_ENLACE = "ver_enlace"
CAMBIAR_CONTEXTO = "cambiar_contexto"
# SPEC-002, BR-100: opciones de configuración, solo para el administrador con su lavadero elegido.
EDITAR_DATOS_LAVADERO = "editar_datos_lavadero"  # HU-100, RF-100
HORARIO_ATENCION = "horario_atencion"  # HU-100, RF-101
PUESTOS = "puestos"  # HU-101, RF-102
TIPOS_VEHICULO = "tipos_vehiculo"  # HU-102, RF-103
SERVICIOS_TARIFAS = "servicios_tarifas"  # HU-102, RF-104 a RF-106
PARAMETROS_RESERVA = "parametros_reserva"  # HU-103, RF-107
# SPEC-002, RF-109: consulta de servicios y horario del lavadero elegido.
VER_SERVICIOS_HORARIO = "ver_servicios_horario"  # HU-105 (cliente) y HU-107 (operario)
ACTIVAR_LAVADERO = "activar_lavadero"  # HU-104, RF-108: solo con el lavadero En configuración
# SPEC-003, RF-211: reservar, solo con el lavadero y el rol cliente elegidos.
RESERVAR = "reservar"  # HU-200, HU-201
MIS_RESERVAS_ACTIVAS = "mis_reservas_activas"  # HU-205, RF-208
# SPEC-004, RF-309: modificar y cancelar (cliente), historial (cliente), agenda (operario y
# administrador) y cancelar reservas (administrador). Ningún rol tiene "mover reservas".
MODIFICAR_CANCELAR = "modificar_cancelar"  # HU-300, HU-301
HISTORIAL = "historial"  # HU-306
AGENDA = "agenda"  # HU-303, HU-304, HU-305
CANCELAR_RESERVA = "cancelar_reserva"  # HU-302
# SPEC-005 RF-408, DEC-413: "Reportes" solo para el administrador (lista los cinco comandos).
REPORTES = "reportes"  # HU-402 a HU-406

# BR-019: opciones comunes a persona sin rol, cliente y operario.
_COMUNES = (ASOCIARSE_LAVADERO, REGISTRAR_LAVADERO, INGRESAR_CODIGO)

_POR_ROL: dict[str, tuple[str, ...]] = {
    "cliente": (RESERVAR, MIS_RESERVAS_ACTIVAS, MODIFICAR_CANCELAR, HISTORIAL, VER_SERVICIOS_HORARIO, *_COMUNES),
    "operario": (AGENDA, VER_SERVICIOS_HORARIO, *_COMUNES),
    "administrador": (
        AGENDA,
        CANCELAR_RESERVA,
        REPORTES,
        GENERAR_CODIGO,
        CONSULTAR_CODIGOS,
        ANULAR_CODIGO,
        VER_OPERARIOS,
        DESVINCULAR_OPERARIO,
        VER_ENLACE,
        EDITAR_DATOS_LAVADERO,
        HORARIO_ATENCION,
        PUESTOS,
        TIPOS_VEHICULO,
        SERVICIOS_TARIFAS,
        PARAMETROS_RESERVA,
        *_COMUNES,
    ),
}


# BR-019: opciones según el rol elegido; ninguna consulta el registro de trazabilidad.
def opciones_menu(
    rol_elegido: str | None, cantidad_roles: int, lavadero_estado: str | None = None
) -> list[str]:
    """Devuelve las opciones para el rol elegido.

    - Sin ningún rol (persona sin rol): asociarse, registrar lavadero e ingresar código.
    - Con rol elegido: las de ese rol.
    - Con más de una opción de lavadero y rol: además, cambiar de lavadero o rol.
    """
    if cantidad_roles == 0:
        return list(_COMUNES)
    opciones = list(_POR_ROL[rol_elegido]) if rol_elegido else []
    if rol_elegido == "administrador" and lavadero_estado == "En configuración":
        # RF-108, DEC-506: activar solo se ofrece mientras el lavadero está En configuración.
        opciones.insert(opciones.index(PARAMETROS_RESERVA) + 1, ACTIVAR_LAVADERO)
    if cantidad_roles > 1:
        opciones.append(CAMBIAR_CONTEXTO)
    return opciones
