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


# ---------------------------------------------------------------- HU-003: registrar lavadero
# Formulario con un dato por mensaje, siempre con ejemplo (guía, sección 2). BR-012 lo valida la API.
NOMBRES_CAMPO_LAVADERO = {
    "nombre": "Nombre",
    "direccion": "Dirección",
    "ciudad": "Ciudad",
    "telefono": "Teléfono",
}
PREGUNTAS_LAVADERO = {
    "nombre": "Escriba el nombre del lavadero. Ej.: Lavadero El Sol",
    "direccion": "Escriba la dirección. Ej.: Calle 10 # 5-20",
    "ciudad": "Escriba la ciudad. Ej.: Manizales",
    "telefono": "Escriba el teléfono de contacto (10 dígitos). Ej.: 3001234567",
}
_ARTICULO_CAMPO = {"nombre": "el", "direccion": "la", "ciudad": "la", "telefono": "el"}


def pregunta_lavadero(campo: str, paso: int, total: int) -> str:
    """Encabezado del formulario con el avance y la pregunta con su ejemplo."""
    return f"📍 Registrar lavadero ({paso} de {total})\n{PREGUNTAS_LAVADERO[campo]}"


def error_dato_lavadero(campo: str, regla: str | None) -> str:
    """RF-006: indica el dato con problema y la regla que no cumple (qué pasó y qué hacer)."""
    nombre = f"{_ARTICULO_CAMPO[campo]} {NOMBRES_CAMPO_LAVADERO[campo].lower()}"
    if regla == "maximo_100":
        que_paso = f"❌ {nombre[0].upper()}{nombre[1:]} debe tener máximo 100 caracteres."
    elif regla == "telefono_10_digitos":
        que_paso = "❌ El teléfono debe tener solo dígitos, exactamente 10."
    else:  # obligatorio
        que_paso = f"❌ Falta {nombre}."
    return f"{que_paso}\n👉 Escriba el dato de nuevo."


def resumen_lavadero(datos: dict[str, str]) -> str:
    """BR-005, AC-007 b: resumen con los cuatro datos, uno por línea, antes de confirmar."""
    lineas = [f"{NOMBRES_CAMPO_LAVADERO[c]}: {datos[c]}" for c in NOMBRES_CAMPO_LAVADERO]
    return "📍 Confirme el registro del lavadero:\n" + "\n".join(lineas)


ELIJA_DATO_A_CORREGIR = "✏️ ¿Qué dato quiere corregir?"
REGISTRO_CANCELADO = "❌ Registro cancelado. No se guardó ningún dato."
OPERACION_CANCELADA = "❌ Operación cancelada."


def lavadero_registrado(nombre: str) -> str:
    """AC-007 a: el lavadero queda En configuración y la persona es su administradora."""
    # DEC-530: queda claro que el LAVADERO queda en configuración y que la persona lo administra.
    # Una sola línea: con la pista y el menú el mensaje no pasa de 4 líneas.
    return (
        f"✅ Lavadero «{nombre}» registrado: el lavadero queda en configuración "
        "y usted lo administra."
    )


# ---------------------------------------------------------------- HU-002: asociarse a un lavadero
ELIJA_LAVADERO = "📍 Elija el lavadero al que quiere asociarse:"
SIN_LAVADEROS_ACTIVOS = (
    "⚠️ Todavía no hay lavaderos disponibles.\n"
    "👉 Si tiene el código de un lavadero, pulse «🔑 Escribir código»."  # DEC-529
)
BOTON_ESCRIBIR_CODIGO = "🔑 Escribir código"
PEDIR_CODIGO_LAVADERO = "🔑 Escriba el código del lavadero. Ej.: LAV-AB23CD"
LARGO_MAXIMO_BOTON_LAVADERO = 32  # DEC-511


def boton_lavadero(nombre: str) -> str:
    """DEC-511: los botones con el nombre de un lavadero se recortan con "…"."""
    if len(nombre) > LARGO_MAXIMO_BOTON_LAVADERO:
        return nombre[: LARGO_MAXIMO_BOTON_LAVADERO - 1].rstrip() + "…"
    return nombre


def asociado(nombre: str, ya_asociado: bool) -> str:
    """AC-006 a y b: resultado de la asociación como cliente."""
    if ya_asociado:
        return f"✅ Ya está asociado a {nombre}."
    return f"✅ Ahora es cliente de {nombre}."


# DEC-013, RF-011: se conserva la elección; se indica cómo trabajar con el lavadero nuevo.
PISTA_CAMBIAR_CONTEXTO = "👉 Para trabajar con él, use «Cambiar lavadero o rol»."

# Rechazos 409 de HU-002 y HU-003 (guía, sección 7): qué pasó y qué hacer, sin datos ajenos.
ERRORES_API.update(
    {
        # RF-006, E3: sin datos del otro lavadero.
        # DEC-531 (AC-079): texto neutro; si fue una doble confirmación propia, el lavadero
        # ya aparece en «Cambiar lavadero o rol».
        "lavadero_duplicado": (
            "❌ Ya existe un lavadero con ese nombre, dirección y ciudad.\n"
            "👉 Si lo registró usted, está en «Cambiar lavadero o rol»; si no, corrija los datos."
        ),
        # BR-016, AC-026 b
        "lavadero_no_disponible": (
            "❌ Ese lavadero no está disponible por ahora.\n"
            "👉 Elija otro lavadero o intente más tarde."
        ),
        # RF-004, AC-026 c: no válido, sin mostrar otros lavaderos.
        "codigo_lavadero_invalido": (
            "❌ El enlace o código del lavadero no es válido.\n"
            "👉 Revíselo o pídale uno nuevo al lavadero."
        ),
    }
)

# DEC-528: cuando el menú sigue a un resultado (❌ y 👉), la indicación de elegir va sin ⚠️
# para no pasar de dos emojis en el cuerpo (guía, sección 5; DEC-518).
MENU_ELIJA_CONTEXTO_TRAS_RESULTADO = "Elija con qué lavadero y rol quiere trabajar."

# DEC-532: botón viejo de un formulario que ya terminó (qué pasó y qué hacer).
FORMULARIO_TERMINADO = "⚠️ Ese formulario ya terminó.\n👉 Vuelva al menú para empezar de nuevo."
