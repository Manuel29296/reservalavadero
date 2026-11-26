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
