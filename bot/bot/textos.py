"""Textos del bot (guía de estilo, DEC-501 y DEC-502).

Todos los textos viven aquí; los handlers no escriben textos sueltos.
Trato de usted, máximo 4 líneas, emojis con significado fijo.
Excepción: los textos literales de una SPEC aprobada (aviso DEC-020) se copian tal cual.
"""

# Botones comunes (máximo 24 caracteres)
BOTON_MENU = "🏠 Menú"
BOTON_VOLVER = "⬅️ Volver"
BOTON_CANCELAR = "❌ Cancelar"
BOTON_CONFIRMAR = "✅ Confirmar"
BOTON_CORREGIR = "✏️ Corregir"
BOTON_REINTENTAR = "🔁 Reintentar"
BOTON_CAMBIAR_CONTEXTO = "🔄 Cambiar lavadero o rol"

# Errores comunes: qué pasó y qué hacer (ADR-009, guía sección 7)
SERVICIO_NO_DISPONIBLE = (
    "❌ El servicio tardó en responder.\n👉 Intente de nuevo en un momento."
)


def encabezado(lavadero: str, rol: str) -> str:
    """Contexto siempre visible (BR-019, SPEC-001)."""
    return f"📍 {lavadero} · 👤 {rol}"
ERROR_INESPERADO = "❌ No se pudo completar la operación.\n👉 Intente de nuevo en un momento."

# HU-001: aviso de datos y bienvenida (SPEC-001).
# El texto del aviso NO vive aquí: lo entrega la API (GET /v1/aviso) tal cual DEC-020.
BOTON_ACEPTAR_AVISO = "✅ Acepto"
BOTON_RECHAZAR_AVISO = "❌ No acepto"
BIENVENIDA = "✅ Le damos la bienvenida a ReservaLavadero."
# AC-031 a: sin aceptar el aviso no puede usar el servicio.
AVISO_NO_ACEPTADO = (
    "❌ Sin aceptar el aviso de datos no puede usar ReservaLavadero.\n"
    "👉 Envíe /start si desea aceptarlo."
)

# Menú (BR-019): contexto, roles y opciones.
SIN_LAVADERO = "Sin lavadero"
SIN_ROL = "Sin rol"
SIN_ELEGIR = "Sin elegir"
NOMBRES_ROL = {"administrador": "Administrador", "operario": "Operario", "cliente": "Cliente"}
MENU_ELIJA_OPCION = "Elija una opción:"
MENU_ELIJA_CONTEXTO = "⚠️ Elija con qué lavadero y rol quiere trabajar."

# Botones de las opciones que entrega la API (códigos de BR-019; máximo 24 caracteres).
BOTONES_OPCION = {
    "asociarse_lavadero": "📍 Asociarme a lavadero",
    "registrar_lavadero": "📍 Registrar lavadero",
    "ingresar_codigo": "🔑 Ingresar código",
    "generar_codigo": "🔑 Generar código",
    "consultar_codigos": "🔑 Ver códigos",
    "anular_codigo": "🔑 Anular código",
    "ver_operarios": "👤 Ver operarios",
    "desvincular_operario": "👤 Desvincular operario",
    "ver_enlace": "📍 Enlace del lavadero",
    "cambiar_contexto": BOTON_CAMBIAR_CONTEXTO,
}


def cabecera(yo: dict) -> str:
    """Línea de contexto según la elección que devuelve la API (BR-019, DEC-507)."""
    eleccion = yo.get("eleccion")
    if eleccion:
        return encabezado(eleccion["lavadero_nombre"], NOMBRES_ROL[eleccion["rol"]])
    if yo.get("requiere_eleccion"):
        return encabezado(SIN_ELEGIR, SIN_ELEGIR)
    return encabezado(SIN_LAVADERO, SIN_ROL)


def menu(yo: dict, con_opciones: bool = True) -> str:
    """Encabezado con lavadero y rol elegidos (BR-019) y, si hay botones, la indicación del menú."""
    if not yo.get("eleccion") and yo.get("requiere_eleccion"):
        # RF-011: con varias opciones y sin elección se pide elegir, con botones (HU-008).
        return f"{cabecera(yo)}\n{MENU_ELIJA_CONTEXTO}"
    return f"{cabecera(yo)}\n{MENU_ELIJA_OPCION}" if con_opciones else cabecera(yo)


# HU-008 (RF-011): elegir con qué lavadero y rol se trabaja.
ELIJA_CONTEXTO = "Elija con qué lavadero y rol quiere trabajar:"
LARGO_MAXIMO_BOTON_CONTEXTO = 32  # DEC-511


def boton_contexto(lavadero_nombre: str, rol: str) -> str:
    """DEC-511: "Rol · Lavadero", recortado con "…" para que el botón no sea muy largo."""
    texto = f"{NOMBRES_ROL[rol]} · {lavadero_nombre}"
    if len(texto) > LARGO_MAXIMO_BOTON_CONTEXTO:
        texto = texto[: LARGO_MAXIMO_BOTON_CONTEXTO - 1].rstrip() + "…"
    return texto


def contexto_cambiado(yo: dict) -> str:
    """AC-021 a: el bot indica con qué rol y en qué lavadero trabaja ahora."""
    eleccion = yo["eleccion"]
    return f"✅ Ahora trabaja como {eleccion['rol']} en {eleccion['lavadero_nombre']}."


# BR-002: rechazos por permisos (403 de la API). Qué pasó y qué hacer, sin datos ajenos.
SIN_PERMISO = "❌ No tiene permiso para esa operación.\n👉 Vuelva al menú y elija otra opción."
# BR-009, AC-021 b: la operación requiere elegir el rol administrador.
REQUIERE_ROL_ADMINISTRADOR = (
    "❌ No tiene permiso para esa operación.\n"
    "👉 Requiere elegir el rol administrador en «Cambiar lavadero o rol»."
)
ERRORES_API = {
    "sin_permiso": SIN_PERMISO,
    "requiere_rol_administrador": REQUIERE_ROL_ADMINISTRADOR,
}


def error_api(codigo: str | None) -> str:
    """Traduce el código de error de la API a un texto para la persona (guía, sección 7)."""
    return ERRORES_API.get(codigo or "", ERROR_INESPERADO)
