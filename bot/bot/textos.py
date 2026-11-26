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


def menu(yo: dict, con_opciones: bool = True) -> str:
    """Encabezado con lavadero y rol elegidos (BR-019) y, si hay botones, la indicación del menú."""
    eleccion = yo.get("eleccion")
    if eleccion:
        cabeza = encabezado(eleccion["lavadero_nombre"], NOMBRES_ROL[eleccion["rol"]])
    elif yo.get("requiere_eleccion"):
        return f"{encabezado(SIN_ELEGIR, SIN_ELEGIR)}\n{MENU_ELIJA_CONTEXTO}"
    else:
        cabeza = encabezado(SIN_LAVADERO, SIN_ROL)
    return f"{cabeza}\n{MENU_ELIJA_OPCION}" if con_opciones else cabeza
