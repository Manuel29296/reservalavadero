"""Textos del bot (guía de estilo, DEC-501 y DEC-502).

Todos los textos viven aquí; los handlers no escriben textos sueltos.
Trato de usted, máximo 4 líneas, emojis con significado fijo.
Excepción: los textos literales de una SPEC aprobada (aviso DEC-020) se copian tal cual.
"""

from datetime import datetime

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
    "asociarse_lavadero": "📍 Unirme como cliente a un lavadero",
    "registrar_lavadero": "📍 Registrar mi lavadero",
    "ingresar_codigo": "🔑 Tengo un código de operario",
    "generar_codigo": "👷 Invitar operario",
    "consultar_codigos": "🔑 Ver códigos",
    "anular_codigo": "🔑 Anular código",
    "ver_operarios": "👤 Ver operarios",
    "desvincular_operario": "👤 Desvincular operario",
    "ver_enlace": "📍 Enlace del lavadero",
    # SPEC-002 (Inc 2)
    "editar_datos_lavadero": "✏️ Datos del lavadero",
    "horario_atencion": "🕒 Horario de atención",
    "puestos": "📍 Puestos y capacidad",
    "tipos_vehiculo": "🚗 Tipos de vehículo",
    "servicios_tarifas": "💲 Servicios y tarifas",
    "parametros_reserva": "📅 Parámetros de reserva",
    "activar_lavadero": "✅ Activar lavadero",
    "ver_servicios_horario": "💲 Servicios y horario",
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
    """AC-021 a: el bot indica con qué rol y en qué lavadero trabaja ahora (DEC-575: tono de bienvenida)."""
    eleccion = yo["eleccion"]
    return f"👋 ¡Bienvenido a {eleccion['lavadero_nombre']}! Ingresó como {eleccion['rol']}."


# DEC-572: opciones comunes a todos los roles (BR-019); el menú las agrupa en «Mi cuenta».
OPCIONES_MAS = ("asociarse_lavadero", "registrar_lavadero", "ingresar_codigo")
BOTON_MAS_OPCIONES = "👤 Mi cuenta"  # DEC-584 (antes «➕ Más opciones»)
EXPLICACION_MI_CUENTA = "Acciones de su cuenta, no del rol actual."
# Después de un código no válido: el botón largo de «Mi cuenta» no cabe en la guía (24 caracteres).
BOTON_OTRO_CODIGO = "🔑 Escribir otro código"
# Una línea por opción que explica para qué sirve (guía: máximo 4 líneas con el encabezado).
EXPLICACION_OPCION_MAS = {
    "asociarse_lavadero": "• Unirme como cliente: para reservar en un lavadero de la lista.",
    "registrar_lavadero": "• Registrar mi lavadero: para crear y administrar el suyo.",
    "ingresar_codigo": "• Tengo un código de operario: para trabajar en un lavadero que lo invitó.",
}


def mas_opciones(yo: dict, opciones: list[str]) -> str:
    """DEC-572: encabezado del contexto y qué hace cada opción de «Mi cuenta»."""
    return "\n".join([cabecera(yo), EXPLICACION_MI_CUENTA, *(EXPLICACION_OPCION_MAS[o] for o in opciones)])


# DEC-576: texto que el bot no espera fuera de un flujo.
NO_ENTENDI = "No entendí ese mensaje 🤔. Use los botones del menú."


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


def lavadero_registrado_con_pasos(nombre: str) -> str:
    """DEC-574: tras registrar, la persona ya trabaja como administrador; se le dicen los pasos para configurarlo."""
    return (
        f"✅ Lavadero «{nombre}» registrado. Ahora usted lo administra.\n"
        "👉 Configúrelo en este orden: puestos, tipos de vehículo, servicios y tarifas, "
        "y horario de atención.\n"
        "Después toque «Activar lavadero» para abrirlo a los clientes."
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
PISTA_CAMBIAR_CONTEXTO = "👉 Para trabajar con ese lavadero y rol, use «Cambiar lavadero o rol»."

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


# ---------------------------------------------------------------- Fechas y horas (guía, sección 4)
_DIAS = ("lun", "mar", "mié", "jue", "vie", "sáb", "dom")
_MESES = ("ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic")


def fecha_hora(instante_iso: str) -> str:
    """Formato de la guía: "sáb 21 nov 2026, 10:00 a. m.".

    DEC-535: la API entrega el instante ya en hora de Bogotá (ISO 8601 con desfase); el bot
    solo lo muestra, sin convertir zonas ni calcular nada.
    """
    instante = datetime.fromisoformat(instante_iso)
    hora = instante.hour % 12 or 12
    sufijo = "a. m." if instante.hour < 12 else "p. m."
    return (
        f"{_DIAS[instante.weekday()]} {instante.day} {_MESES[instante.month - 1]} {instante.year}, "
        f"{hora}:{instante.minute:02d} {sufijo}"
    )


# ---------------------------------------------------------------- HU-004: generar código de invitación


def resumen_generar_codigo(lavadero_nombre: str) -> str:
    """BR-005, RNF-003: resumen con el nombre del lavadero antes de confirmar la generación."""
    return (
        "🔑 Confirme que quiere generar un código de operario:\n"
        f"Lavadero: {lavadero_nombre}\n"
        "Vence 24 horas después de generado y sirve una sola vez."
    )


def codigo_generado(codigo: str, vence_en_iso: str) -> str:
    """AC-012 a, RF-007: el código con su vencimiento, para compartirlo.
    DEC-546: va en un mensaje propio, sin botones, que nunca se edita."""
    return (
        f"✅ Código de operario: {codigo}\n"
        "Este código sirve para agregar a un empleado (operario) a su lavadero. Envíeselo; "
        "él debe abrir este bot, tocar 👤 Mi cuenta → Tengo un código de operario y escribirlo.\n"
        f"Vence en 24 horas (el {fecha_hora(vence_en_iso)}) y sirve una sola vez."
    )


GENERACION_CANCELADA = "❌ Operación cancelada. No se generó ningún código."

# ---------------------------------------------------------------- HU-005: ingresar código de invitación
PEDIR_CODIGO_INVITACION = (
    "🔑 Escriba el código de invitación que le dio el administrador. Ej.: ABCD2345"
)


def vinculado_como_operario(lavadero_nombre: str) -> str:
    """AC-013: el usuario queda como operario de ese lavadero."""
    return f"✅ Ahora es operario de {lavadero_nombre}."


ERRORES_API.update(
    {
        # BR-010, E5: inexistente, usado, anulado o vencido (guía, sección 7).
        "codigo_no_valido": (
            "❌ Ese código no es válido: no existe, ya se usó, se anuló o venció.\n"
            "👉 Revíselo o pídale uno nuevo al administrador del lavadero."
        ),
        # BR-009, E6: ya tiene un rol de trabajo en ese lavadero; no se usa el código (DEC-543).
        "ya_tiene_rol": (
            "❌ Usted ya tiene un rol de trabajo en ese lavadero.\n"
            "👉 No necesita un código para ese lavadero; elíjalo en «Cambiar lavadero o rol»."
        ),
    }
)


# ---------------------------------------------------------------- DEC-546: menú aparte del resultado
# Si no se pudo traer el menú después de un resultado que se guarda, solo se ofrece 🏠 Menú.
VOLVER_AL_MENU = "👉 Cuando quiera, vuelva al menú."


# ---------------------------------------------------------------- HU-007: enlace del lavadero


def enlace_lavadero(lavadero_nombre: str, codigo_publico: str, enlace: str | None) -> str:
    """AC-032, RF-017: enlace y código del lavadero para compartir con los clientes.
    DEC-546: va en un mensaje propio, sin botones, que nunca se edita."""
    lineas = [f"📍 Enlace de {lavadero_nombre} para sus clientes:"]
    if enlace:
        lineas.append(enlace)
    lineas.append(f"Código: {codigo_publico}")
    lineas.append("👉 Compártalo para que sus clientes se asocien.")
    return "\n".join(lineas)


# ================================================================ Inc 2: configuración (SPEC-002)

# DEC-555: los listados de configuración (horario de la semana, puestos, catálogo, reservas en
# conflicto) muestran un dato por línea y pueden pasar de 4 líneas; los demás mensajes siguen la
# guía (sección 4).
DIAS_LARGOS = ("Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo")


def hora(hhmm: str) -> str:
    """"16:30" -> "4:30 p. m." (guía, sección 4). La API entrega la hora como HH:MM."""
    horas, minutos = (int(parte) for parte in hhmm.split(":")[:2])
    sufijo = "a. m." if horas < 12 else "p. m."
    return f"{horas % 12 or 12}:{minutos:02d} {sufijo}"


def hora_en_punto(horas: int) -> str:
    """Botón de una hora en punto: 8 -> "8 a. m."."""
    return f"{horas % 12 or 12} {'a. m.' if horas < 12 else 'p. m.'}"


def lineas_horario(dias: dict[int, list[str]]) -> list[str]:
    """BR-103: un tramo por día; los días sin tramo son cerrados."""
    lineas = []
    for dia, nombre in enumerate(_DIAS):
        tramo = dias.get(dia)
        lineas.append(f"{nombre}: {hora(tramo[0])} a {hora(tramo[1])}" if tramo else f"{nombre}: cerrado")
    return lineas


def cambio_rechazado(datos: dict) -> str:
    """RF-111, BR-107, AC-109, AC-117 b y c, AC-128: cantidad y lista (fecha y hora) de las reservas
    que habría que cancelar o mover. DEC-535: las horas llegan ya en hora de Bogotá."""
    cantidad = int(datos.get("cantidad", 0))
    una = cantidad == 1
    palabra = "reserva" if una else "reservas"
    if datos.get("motivo") == "capacidad":
        # BR-107 a: la cantidad es el mínimo a cancelar o mover; la lista, las reservas en conflicto.
        que_paso = (
            "❌ No se puede: quedarían más reservas que puestos activos.\n"
            f"Habría que cancelar o mover {cantidad} {palabra} de estas:"
        )
        que_hacer = f"👉 Cancele o mueva {cantidad} {palabra} y vuelva a intentarlo."
    else:
        # BR-107 b: la cantidad es el número de reservas que quedarían fuera del horario.
        verbo = "quedaría" if una else "quedarían"
        que_paso = f"❌ No se puede: {cantidad} {palabra} {verbo} fuera del horario:"
        que_hacer = f"👉 Cancele o mueva {'esa reserva' if una else 'esas reservas'} y vuelva a intentarlo."
    lineas = [f"• {fecha_hora(r['inicio'])}" for r in datos.get("reservas", [])]
    return "\n".join([que_paso, *lineas, que_hacer])


# ---------------------------------------------------------------- HU-100: horario de atención
BOTON_GUARDAR_HORARIO = "✅ Guardar horario"
BOTON_ATIENDE = "Atiende"
BOTON_CERRADO = "Cerrado"


BOTON_COPIAR_LUNES_VIERNES = "Copiar a lunes–viernes"  # DEC-579
BOTON_COPIAR_SEMANA = "Copiar a toda la semana"  # DEC-579


def semana_horario(dias: dict[int, list[str]], copiar_desde: int | None = None) -> str:
    """copiar_desde: día recién configurado; se ofrece copiar su horario a otros días (DEC-579)."""
    cierre = "👉 Elija un día para cambiarlo."
    if copiar_desde is not None:
        cierre = f"👉 ¿Copiar el horario del {DIAS_LARGOS[copiar_desde].lower()} a otros días? O elija un día."
    return "\n".join(["🕒 Horario de atención:", *lineas_horario(dias), cierre])


def pregunta_dia(dia: int) -> str:
    return f"🕒 {DIAS_LARGOS[dia]}: ¿el lavadero atiende ese día?"


def pregunta_hora(dia: int, apertura: str | None = None) -> str:
    """Sin apertura pregunta la hora de apertura; con ella, la de cierre."""
    if apertura is None:
        return f"🕒 {DIAS_LARGOS[dia]}: elija la hora de apertura."
    return f"🕒 {DIAS_LARGOS[dia]}: abre a las {hora(apertura)}. Elija la hora de cierre."


def pregunta_minutos(dia: int, que: str) -> str:
    """que: "apertura" o "cierre"."""
    return f"🕒 {DIAS_LARGOS[dia]}: elija la hora exacta de {que}."


def resumen_horario(dias: dict[int, list[str]]) -> str:
    """BR-111, guía sección 6: el cambio de horario pide confirmación con el resumen."""
    return "\n".join(["🕒 Confirme el nuevo horario:", *lineas_horario(dias)])


HORARIO_GUARDADO = "✅ Horario guardado."
HORARIO_CANCELADO = "❌ Operación cancelada. El horario no cambió."


def error_horario(regla: str | None, dia: int | None) -> str:
    """AC-116 b: se indica el día y la regla; se vuelve a la semana para corregirlo."""
    if regla == "apertura_antes_de_cierre" and dia is not None:
        return (
            f"❌ {DIAS_LARGOS[dia]}: la hora de cierre debe ser posterior a la de apertura.\n"
            "👉 Pulse «Corregir» y cambie ese día."
        )
    return ERROR_INESPERADO


ERRORES_API.update(
    {
        # BR-105, DEC-113, AC-126 d
        "ultimo_dia": (
            "❌ Un lavadero activo debe atender al menos un día.\n"
            "👉 Deje al menos un día con horario."
        ),
    }
)


# ---------------------------------------------------------------- formularios de texto de configuración
LARGO_MAXIMO_BOTON_ELEMENTO = 24  # guía, sección 2


def recortar(texto: str) -> str:
    """Botones con nombres: máximo 24 caracteres, recortados con "…" (guía, sección 2)."""
    if len(texto) > LARGO_MAXIMO_BOTON_ELEMENTO:
        texto = texto[: LARGO_MAXIMO_BOTON_ELEMENTO - 1].rstrip() + "…"
    return texto


def boton_elemento(accion: str, nombre: str) -> str:
    """ "Desactivar Puesto 1", recortado con "…"."""
    return recortar(f"{accion} {nombre}")


def error_nombre(regla: str | None) -> str:
    """BR-108: nombre vacío o de más de 100 caracteres (qué pasó y qué hacer)."""
    if regla == "maximo_100":
        return "❌ El nombre debe tener máximo 100 caracteres.\n👉 Escriba un nombre más corto."
    return "❌ Falta el nombre.\n👉 Escriba el nombre de nuevo."


ESTADOS_ELEMENTO = {"Activo": "activo", "Inactivo": "inactivo"}

# ---------------------------------------------------------------- HU-101: puestos
BOTON_AGREGAR_PUESTO = "📍 Agregar puesto"
PEDIR_NOMBRE_PUESTO = "📍 Escriba el nombre del puesto. Ej.: Puesto 1"


def lista_puestos(puestos: list[dict], capacidad: int) -> str:
    """RF-102, BR-102, AC-118: puestos con su estado y la capacidad real (puestos activos)."""
    lineas = [f"📍 Puestos (capacidad: {capacidad}):"]
    lineas += [f"{p['nombre']}: {ESTADOS_ELEMENTO[p['estado']]}" for p in puestos] or ["Todavía no hay puestos."]
    return "\n".join(lineas)


def resumen_desactivar_puesto(nombre: str, capacidad: int) -> str:
    """BR-111: desactivar un puesto pide confirmación con el resumen."""
    return f"⚠️ Confirme que quiere desactivar el puesto «{nombre}».\nLa capacidad baja de {capacidad} a {capacidad - 1}."


def puesto_agregado(nombre: str) -> str:
    return f"✅ Puesto «{nombre}» agregado."


def puesto_desactivado(nombre: str, reasignadas: int = 0) -> str:
    """HU-206, RF-209: si había reservas futuras, se dice cuántas pasaron a otros puestos."""
    texto = f"✅ Puesto «{nombre}» desactivado."
    if reasignadas:
        palabra = "reserva pasó" if reasignadas == 1 else "reservas pasaron"
        texto += f"\n{reasignadas} {palabra} a otros puestos."
    return texto


def reserva_en_curso(datos: dict) -> str:
    """HU-206, BR-206, AC-233: no se desactiva con una reserva en curso; se dice a qué hora termina."""
    return (
        f"❌ El puesto tiene una reserva en curso que termina a las {hora_de(datos.get('fin'))}\n"
        "👉 Intente de nuevo cuando termine."
    )


def puesto_reactivado(nombre: str) -> str:
    return f"✅ Puesto «{nombre}» reactivado."


DESACTIVACION_CANCELADA = "❌ Operación cancelada. No se desactivó nada."

# DEC-582: desactivar o reactivar tipos de vehículo y servicios (RF-103, RF-104, BR-113).
_ARTICULOS_CATALOGO = {"tipo": ("el tipo de vehículo", "Tipo de vehículo"), "servicio": ("el servicio", "Servicio")}


def resumen_desactivar_catalogo(que: str, nombre: str) -> str:
    """BR-111, BR-113: confirmación; las reservas futuras que ya existen se mantienen."""
    return (
        f"⚠️ Confirme que quiere desactivar {_ARTICULOS_CATALOGO[que][0]} «{nombre}».\n"
        "Las reservas que ya existen se mantienen; no se ofrecerá para reservas nuevas."
    )


def catalogo_desactivado(que: str, nombre: str) -> str:
    return f"✅ {_ARTICULOS_CATALOGO[que][1]} «{nombre}» desactivado."


def catalogo_reactivado(que: str, nombre: str) -> str:
    return f"✅ {_ARTICULOS_CATALOGO[que][1]} «{nombre}» reactivado."


ERRORES_API.update(
    {
        # BR-105, DEC-113, AC-126 b y c
        "ultimo_tipo": (
            "❌ Un lavadero activo necesita al menos un tipo de vehículo con servicios ofrecidos.\n"
            "👉 Agregue o reactive otro tipo antes de desactivar este."
        ),
        "ultimo_servicio": (
            "❌ Un lavadero activo necesita al menos un servicio ofrecido.\n"
            "👉 Agregue o reactive otro servicio antes de desactivar este."
        ),
    }
)


def rechazo_de_la_api(codigo: str | None, mensaje: str | None) -> str:
    """DEC-582: si el bot no tiene texto propio para el código, muestra el motivo que devuelve la API."""
    if codigo in ERRORES_API or not mensaje:
        return error_api(codigo)
    return f"❌ No se pudo hacer el cambio: {mensaje}"


# ---------------------------------------------------------------- DEC-583: datos del lavadero (RF-100)
def datos_del_lavadero(lavadero: dict, resultado: str | None = None) -> str:
    lineas = [f"{NOMBRES_CAMPO_LAVADERO[c]}: {lavadero[c]}" for c in NOMBRES_CAMPO_LAVADERO]
    return "\n".join([*([resultado] if resultado else []), "✏️ Datos del lavadero:", *lineas])


def pedir_dato_lavadero(campo: str, actual: str) -> str:
    return f"✏️ Cambiar {NOMBRES_CAMPO_LAVADERO[campo].lower()} (hoy: {actual}).\n{PREGUNTAS_LAVADERO[campo]}"


def resumen_dato_lavadero(campo: str, antes: str, nuevo: str) -> str:
    return (
        "✏️ Confirme el cambio:\n"
        f"{NOMBRES_CAMPO_LAVADERO[campo]}: {antes} → {nuevo}"
    )


DATO_CANCELADO = "❌ Operación cancelada. No se cambió ningún dato."


def dato_lavadero_guardado(campo: str) -> str:
    return f"✅ {NOMBRES_CAMPO_LAVADERO[campo]} guardado."

ERRORES_API.update(
    {
        # BR-108, AC-115
        "nombre_duplicado": "❌ Ya existe uno con ese nombre en su lavadero.\n👉 Escriba otro nombre.",
        # BR-105, DEC-113, AC-126 a
        "ultimo_puesto": (
            "❌ Un lavadero activo necesita al menos un puesto activo.\n"
            "👉 Agregue o reactive otro puesto antes de desactivar este."
        ),
        "puesto_no_encontrado": "❌ Ese puesto ya no está en su lavadero.\n👉 Vuelva al menú y ábralo de nuevo.",
    }
)


# ---------------------------------------------------------------- HU-102: tipos, servicios y tarifas
BOTON_AGREGAR_TIPO = "🚗 Agregar tipo"
BOTON_AGREGAR_SERVICIO = "💲 Agregar servicio"
BOTON_DEFINIR_TARIFA = "💲 Definir tarifa"
PEDIR_NOMBRE_TIPO = "🚗 Escriba el nombre del tipo de vehículo. Ej.: Automóvil"
PEDIR_NOMBRE_SERVICIO = "💲 Escriba el nombre del servicio. Ej.: Lavado básico"
ELIJA_SERVICIO_TARIFA = "💲 Elija el servicio al que le va a definir la tarifa:"
FALTA_CATALOGO_PARA_TARIFA = (
    "⚠️ Para definir una tarifa primero agregue un servicio y un tipo de vehículo.\n"
    "👉 Use «Agregar servicio» y «Tipos de vehículo»."
)


def precio(pesos: int) -> str:
    """Guía, sección 4: 30000 -> "$ 30.000"."""
    return "$ " + f"{int(pesos):,}".replace(",", ".")


def lista_tipos(tipos: list[dict]) -> str:
    lineas = ["🚗 Tipos de vehículo:"]
    lineas += [f"{t['nombre']}: {ESTADOS_ELEMENTO[t['estado']]}" for t in tipos] or ["Todavía no hay tipos de vehículo."]
    return "\n".join(lineas)


def lista_servicios(config: dict) -> str:
    """RF-104 a RF-106: cada servicio con sus combinaciones (duración y tarifa) por tipo de vehículo."""
    tipos = {t["id"]: t["nombre"] for t in config["tipos_vehiculo"]}
    lineas = ["💲 Servicios y tarifas:"]
    for s in config["servicios"]:
        lineas.append(f"{s['nombre']} ({ESTADOS_ELEMENTO[s['estado']]}):")
        tarifas = [t for t in config["tarifas"] if t["servicio_id"] == s["id"]]
        lineas += [
            f"  {tipos[t['tipo_vehiculo_id']]}: {t['duracion_min']} min, {precio(t['precio'])}" for t in tarifas
        ] or ["  sin tarifas"]
    if not config["servicios"]:
        lineas.append("Todavía no hay servicios.")
    return "\n".join(lineas)


def tipo_agregado(nombre: str) -> str:
    return f"✅ Tipo de vehículo «{nombre}» agregado."


def servicio_agregado(nombre: str) -> str:
    return f"✅ Servicio «{nombre}» agregado."


def elija_tipo_tarifa(servicio: str) -> str:
    return f"💲 {servicio}: elija el tipo de vehículo."


def pedir_duracion(servicio: str, tipo: str) -> str:
    return f"🕒 {servicio} para {tipo}: escriba la duración en minutos. Ej.: 45"


def pedir_precio(servicio: str, tipo: str) -> str:
    return f"💲 {servicio} para {tipo}: escriba la tarifa en pesos, sin puntos. Ej.: 30000"


def error_numero(campo: str | None) -> str:
    """AC-119 b, CL-104: cero, negativo, con decimales o no numérico."""
    if campo == "duracion_min":
        return "❌ La duración debe ser un número entero de minutos mayor que cero.\n👉 Escríbala de nuevo."
    return "❌ La tarifa debe ser un valor entero en pesos mayor que cero, sin puntos.\n👉 Escríbala de nuevo."


def tarifa_guardada(datos: dict) -> str:
    """AC-119 a: la combinación queda ofrecida, sin pedir confirmación (DEC-106)."""
    return (
        f"✅ Tarifa guardada: {datos['servicio']} para {datos['tipo_vehiculo']}, "
        f"{datos['duracion_min']} min, {precio(datos['precio'])}."
    )


ERRORES_API.update(
    {
        "servicio_no_encontrado": "❌ Ese servicio ya no está en su lavadero.\n👉 Vuelva al menú y ábralo de nuevo.",
        "tipo_vehiculo_no_encontrado": (
            "❌ Ese tipo de vehículo ya no está en su lavadero.\n👉 Vuelva al menú y ábralo de nuevo."
        ),
    }
)


# ---------------------------------------------------------------- HU-103: parámetros de reserva
# BR-106: solo estos cinco; la confirmación de reservas es siempre automática (AC-121 h).
PARAMETROS = ("intervalo_min", "anticipacion_h", "horizonte_d", "plazo_h", "max_reservas_activas")
BOTONES_PARAMETRO = {
    "intervalo_min": "Intervalo",
    "anticipacion_h": "Anticipación",
    "horizonte_d": "Horizonte",
    "plazo_h": "Plazo",
    "max_reservas_activas": "Máximo por cliente",
}
_LINEAS_PARAMETRO = {
    "intervalo_min": "Intervalo entre franjas: {} min",
    "anticipacion_h": "Anticipación mínima: {} h",
    "horizonte_d": "Horizonte máximo: {} días",
    "plazo_h": "Plazo para modificar o cancelar: {} h antes",
    "max_reservas_activas": "Máximo de reservas activas por cliente: {}",
}
PREGUNTAS_PARAMETRO = {
    "anticipacion_h": "📅 Escriba la anticipación mínima en horas enteras, de 0 a 24. Ej.: 1",
    "horizonte_d": "📅 Escriba el horizonte máximo en días enteros, de 1 a 90. Ej.: 30",
    "plazo_h": "📅 Escriba el plazo para modificar o cancelar en horas enteras, de 0 a 48. Ej.: 2",
    "max_reservas_activas": "📅 Escriba el máximo de reservas activas por cliente, de 1 a 10. Ej.: 3",
}
ELIJA_INTERVALO = "📅 Elija el intervalo entre franjas:"
PARAMETRO_GUARDADO = "✅ Parámetro guardado."


def lista_parametros(parametros: dict) -> str:
    """RF-107: los cinco parámetros con su valor actual."""
    lineas = ["📅 Parámetros de reserva:"]
    lineas += [_LINEAS_PARAMETRO[nombre].format(parametros[nombre]) for nombre in PARAMETROS]
    return "\n".join(lineas)


def error_parametro(regla: str | None) -> str:
    """AC-121 b a g: valor fuera de los límites o no entero (qué pasó y qué hacer)."""
    if regla == "no_entero":
        return "❌ El valor debe ser un número entero, sin decimales.\n👉 Escríbalo de nuevo."
    return "❌ Ese valor está fuera de los límites permitidos.\n👉 Escriba un valor dentro del rango."


# ---------------------------------------------------------------- HU-104: activar el lavadero
_FALTANTES = {
    "puesto_activo": "al menos un puesto activo",
    "dia_atencion": "al menos un día de atención",
    "tipo_vehiculo_activo": "al menos un tipo de vehículo activo",
    "servicio_activo": "al menos un servicio activo",
    "combinacion_ofrecida": "duración y tarifa de un servicio activo para un tipo de vehículo activo",
}


def faltan_condiciones(faltantes: list[str]) -> str:
    """RF-108, BR-105, AC-113: indica lo que falta para activar (qué pasó y qué hacer)."""
    lineas = ["❌ Todavía no se puede activar el lavadero. Falta:"]
    lineas += [f"• {_FALTANTES.get(f, f)}" for f in faltantes]
    lineas.append("👉 Complete lo que falta y vuelva a intentarlo.")
    return "\n".join(lineas)


def resumen_activacion(config: dict) -> str:
    """RF-108, BR-111, guía sección 6: resumen antes de confirmar la activación."""
    dias = sum(1 for d in config["horario"] if d["atiende"])
    return "\n".join(
        [
            f"📍 Confirme que quiere activar «{config['lavadero']['nombre']}»:",
            f"Puestos activos: {config['capacidad']}",
            f"Días de atención: {dias}",
            f"Servicios ofrecidos: {len(config['ofertas'])}",
            "Al activarlo, los clientes podrán encontrarlo y reservar.",
        ]
    )


def lavadero_activado(nombre: str) -> str:
    """AC-114: queda Activo y aparece en la lista de lavaderos para clientes."""
    return f"✅ Lavadero «{nombre}» activo: ya aparece para los clientes."


ACTIVACION_CANCELADA = "❌ Operación cancelada. El lavadero sigue en configuración."


# ---------------------------------------------------------------- HU-105: servicios y horario (consulta)


def servicios_y_horario(config: dict) -> str:
    """RF-109, AC-106: servicios ofrecidos con su duración y tarifa por tipo de vehículo (solo las
    combinaciones que entrega la API, BR-104) y los días y el horario de atención. Si la API no
    entrega el precio (consulta del operario, DEC-109), solo se muestra la duración."""
    lineas = [f"💲 Servicios de {config['lavadero']['nombre']}:"]
    servicio_actual = None
    for oferta in config["ofertas"]:
        if oferta["servicio"] != servicio_actual:
            servicio_actual = oferta["servicio"]
            lineas.append(f"{servicio_actual}:")
        detalle = f"{oferta['duracion_min']} min"
        if "precio" in oferta:
            detalle += f", {precio(oferta['precio'])}"
        lineas.append(f"  {oferta['tipo_vehiculo']}: {detalle}")
    if not config["ofertas"]:
        lineas.append("Todavía no hay servicios ofrecidos.")
    dias = {d["dia_semana"]: [d["apertura"], d["cierre"]] for d in config["horario"] if d["atiende"]}
    lineas += ["🕒 Horario de atención:", *lineas_horario(dias)]
    if "puestos" in config:
        # HU-107, RF-109: el operario ve también los puestos activos (DEC-109).
        nombres = ", ".join(p["nombre"] for p in config["puestos"]) or "ninguno"
        lineas.append(f"Puestos activos: {nombres}")
    return "\n".join(lineas)


# ---------------------------------------------------------------- SPEC-003 (Inc 3): reservar
BOTONES_OPCION["reservar"] = "📅 Reservar"  # HU-200, RF-211
BOTON_MAS_FECHAS = "📅 Más fechas"
BOTON_OTRA_FECHA = "📅 Otra fecha"
ELIJA_TIPO_VEHICULO = "🚗 ¿Qué vehículo va a lavar?"
SIN_OFERTAS = "⚠️ Este lavadero todavía no tiene servicios para reservar.\n👉 Vuelva más tarde."
ELIJA_FECHA = "📅 Elija la fecha:"
# DEC-577: ninguna fecha tiene horas disponibles (por ejemplo, todo ocupado o ya pasó el cierre).
SIN_FECHAS = "⚠️ No hay fechas con horas disponibles por ahora.\n👉 Intente más tarde o elija otro servicio."
RESERVA_CANCELADA = "❌ Operación cancelada. No se creó ninguna reserva."
SIN_HORAS = "⚠️ No quedan horas disponibles ese día.\n👉 Elija otra fecha."

ERRORES_API.update(
    {
        # BR-201, AC-201 b y c: servicio, tipo o combinación que ya no se ofrece.
        "no_ofrecido": "❌ El servicio ya no está disponible.\n👉 Vuelva al menú y elija otro servicio.",
    }
)


def fecha_corta(fecha_iso: str) -> str:
    """Botón de una fecha: "2026-12-07" -> "lun 7 dic" (guía, sección 4)."""
    fecha = datetime.fromisoformat(fecha_iso)
    return f"{_DIAS[fecha.weekday()]} {fecha.day} {_MESES[fecha.month - 1]}"


def fecha_larga(fecha_iso: str) -> str:
    """"2026-12-07" o "2026-12-07T09:00:00-05:00" -> "lun 7 dic 2026" (guía, sección 4)."""
    fecha = datetime.fromisoformat(fecha_iso)
    return f"{fecha_corta(fecha_iso)} {fecha.year}"


def hora_de(instante_iso: str) -> str:
    """DEC-535: la API entrega la hora ya en Bogotá; "2026-12-07T16:00:00-05:00" -> "4:00 p. m."."""
    return hora(datetime.fromisoformat(instante_iso).strftime("%H:%M"))


def elija_servicio(tipo: str, ofertas: list[dict]) -> str:
    """BR-201: servicios ofrecidos para ese tipo de vehículo, con duración y precio vigentes."""
    lineas = [f"💲 Servicios para {tipo}:"]
    lineas += [f"{o['servicio']}: {o['duracion_min']} min, {precio(o['precio'])}" for o in ofertas]
    return "\n".join(lineas)


def horas_disponibles(disponibilidad: dict) -> str:
    """RF-200, BR-210: horas de inicio de esa fecha (sin retener cupo)."""
    return (
        f"🕒 Horas disponibles el {fecha_larga(disponibilidad['fecha'])}:\n"
        f"{disponibilidad['servicio']} · {disponibilidad['tipo_vehiculo']} · {disponibilidad['duracion_min']} min"
    )


# HU-201: resumen antes de confirmar (guía, sección 6) y confirmación (RF-207, DEC-546).


def _lineas_reserva(d: dict) -> list[str]:
    """DEC-208, RF-202: un dato por línea; el puesto nunca se muestra (BR-204)."""
    return [
        f"Lavadero: {d['lavadero']}",
        f"Servicio: {d['servicio']}",
        f"Vehículo: {d['tipo_vehiculo']}",
        f"Fecha: {fecha_larga(d['inicio'])}",
        f"Hora: {hora_de(d['inicio'])} a {hora_de(d['fin'])}",
        f"Duración: {d['duracion_min']} min",
        f"Precio: {precio(d['precio'])}",
    ]


def resumen_reserva(d: dict) -> str:
    return "\n".join(["📅 Revise su reserva:", *_lineas_reserva(d)])


def reserva_confirmada(d: dict) -> str:
    """BR-212, RF-207: mensaje de confirmación con el resumen; se envía como mensaje nuevo (DEC-546)."""
    return "\n".join(["✅ Reserva confirmada:", *_lineas_reserva(d), f"Estado: {d['estado']}"])


def error_reserva(codigo: str | None, datos: dict) -> str:
    """BR-201, BR-202, BR-207, AC-230: motivo del rechazo y qué hacer (guía, sección 7)."""
    if codigo == "franja_invalida":
        return (
            f"❌ No es una hora de inicio válida; las franjas son cada {datos.get('intervalo_min')} minutos "
            f"desde las {hora(datos.get('apertura', '00:00'))}\n👉 Elija una de las horas disponibles."
        )
    if codigo == "fuera_de_horario":
        return (
            f"❌ El servicio terminaría después del cierre ({hora(datos.get('cierre', '00:00'))}).\n"
            "👉 Elija una hora más temprano."
        )
    if codigo == "dia_cerrado":
        return "❌ El lavadero no atiende ese día.\n👉 Elija otra fecha."
    if codigo == "anticipacion":
        horas = datos.get("anticipacion_h")
        return (
            f"❌ No cumple la anticipación mínima de {horas} {'hora' if horas == 1 else 'horas'}.\n"
            "👉 Elija una hora más tarde."
        )
    if codigo == "horizonte":
        return f"❌ Supera el horizonte de {datos.get('horizonte_d')} días.\n👉 Elija una fecha más cercana."
    if codigo == "maximo_alcanzado":
        return maximo_alcanzado(datos.get("maximo"))
    return error_api(codigo)


# HU-202, RF-205, DEC-218, AC-218: cupo agotado al confirmar, con las horas libres actualizadas de esa
# fecha y servicio (sin repetir tipo ni servicio) o la invitación a otra fecha.
CUPO_AGOTADO_HORAS = "❌ Ya no hay cupo a esa hora: otra persona la reservó primero.\n👉 Elija otra hora de ese día:"
CUPO_AGOTADO_OTRA_FECHA = "❌ Ya no hay cupo a esa hora y no quedan horas ese día.\n👉 Elija otra fecha."


# HU-204, RF-206, BR-208, BR-209. "ya tienes esa reserva" es texto literal de la SPEC (RF-206,
# DEC-210): se muestra tal cual (guía, sección 9; DEC-570).
YA_TIENES_ESA_RESERVA = "❌ Ya tienes esa reserva.\n👉 No se creó otra reserva igual."


def maximo_alcanzado(maximo: int | None) -> str:
    """BR-208, AC-214: se indica el máximo del lavadero."""
    palabra = "reserva activa" if maximo == 1 else "reservas activas"
    return (
        f"❌ Ya tiene el máximo de {maximo} {palabra} en este lavadero.\n"
        "👉 Podrá reservar de nuevo cuando alguna de ellas empiece."
    )


ERRORES_API["ya_tienes_esa_reserva"] = YA_TIENES_ESA_RESERVA


# ---------------------------------------------------------------- HU-205: Mis reservas activas
BOTONES_OPCION["mis_reservas_activas"] = "🗓️ Mis reservas"  # HU-205, RF-208, RF-211
SIN_RESERVAS_ACTIVAS = "📅 No tiene reservas activas.\n👉 Use 📅 Reservar para pedir una cita."


def mis_reservas_activas(lavaderos: list[dict]) -> str:
    """BR-213, DEC-211: por lavadero, de la más próxima a la más lejana; un dato por línea.
    El puesto nunca se muestra (BR-204)."""
    if not lavaderos:
        return SIN_RESERVAS_ACTIVAS
    lineas = ["🗓️ Mis reservas activas:"]
    for grupo in lavaderos:
        lineas += ["", f"🏪 {grupo['lavadero']}"]
        for r in grupo["reservas"]:
            lineas += [
                f"• {fecha_larga(r['inicio'])}, {hora_de(r['inicio'])} a {hora_de(r['fin'])}",
                f"  {r['servicio']} · {r['tipo_vehiculo']} · {precio(r['precio'])}",
                f"  Estado: {r['estado']}",
            ]
    return "\n".join(lineas)


# ---------------------------------------------------------------- SPEC-004 (Inc 4): gestión del cliente
BOTONES_OPCION["modificar_cancelar"] = "✏️ Cambiar o cancelar"  # HU-300, HU-301, RF-309
BOTON_CAMBIAR_HORA = "✏️ Cambiar hora"
BOTON_CANCELAR_RESERVA = "❌ Cancelar reserva"
ELIJA_RESERVA = "📅 Elija la reserva que quiere cambiar o cancelar:"
SIN_RESERVAS_EN_LAVADERO = "📅 No tiene reservas activas en este lavadero.\n👉 Use 📅 Reservar para pedir una cita."
RESERVA_YA_NO_ACTIVA = "⚠️ Esa reserva ya no está activa.\n👉 Vuelva al menú y ábrala de nuevo."
GESTION_SIN_CAMBIOS = "❌ Operación cancelada. La reserva no cambió."


def boton_reserva(r: dict) -> str:
    """Botón de una reserva: "mié 9 dic, 10:00 a. m. · Lavado básico" (máximo 64 caracteres)."""
    return f"{fecha_corta(r['inicio'])}, {hora_de(r['inicio'])} · {r['servicio']}"[:60]


def lineas_reserva_gestion(r: dict, lavadero: str) -> list[str]:
    """DEC-211: un dato por línea; el puesto nunca se muestra al cliente (SPEC-003 BR-204)."""
    return [
        f"Lavadero: {lavadero}",
        f"Servicio: {r['servicio']}",
        f"Vehículo: {r['tipo_vehiculo']}",
        f"Fecha: {fecha_larga(r['inicio'])}",
        f"Hora: {hora_de(r['inicio'])} a {hora_de(r['fin'])}",
        f"Precio: {precio(r['precio'])}",
    ]


def detalle_reserva(r: dict, lavadero: str) -> str:
    return "\n".join(["📅 Su reserva:", *lineas_reserva_gestion(r, lavadero), f"Estado: {r['estado']}"])


def resumen_cancelar(r: dict, lavadero: str) -> str:
    """BR-313: resumen antes de confirmar la cancelación."""
    return "\n".join(["⚠️ Confirme que quiere cancelar esta reserva:", *lineas_reserva_gestion(r, lavadero)])


def reserva_cancelada(d: dict) -> str:
    """RF-310: el resultado con el resumen en la misma respuesta."""
    return "\n".join(["✅ Reserva cancelada:", *lineas_reserva_gestion(d, d["lavadero"]), f"Estado: {d['estado']}"])


def error_gestion(codigo: str | None, datos: dict) -> str:
    """SPEC-004 BR-301, BR-302, RF-302: motivo del rechazo y qué hacer (guía, sección 7)."""
    if codigo == "fuera_de_plazo":
        plazo = datos.get("plazo_h")
        return (
            f"❌ Ya pasó el plazo de {plazo} {'hora' if plazo == 1 else 'horas'} para cambiar o cancelar: "
            f"la hora límite era {fecha_hora(datos['hora_limite'])}\n"
            f"👉 Comuníquese con el lavadero al {datos.get('telefono')}."
        )
    if codigo == "reserva_iniciada":
        if datos.get("telefono"):
            return f"❌ La reserva ya empezó.\n👉 Comuníquese con el lavadero al {datos['telefono']}."
        return "❌ La reserva ya empezó; ya no se puede cancelar.\n👉 Vuelva al menú."
    if codigo in ("estado_no_permite", "reserva_cambio", "transicion_no_permitida"):
        return f"❌ No se puede: la reserva está {datos.get('estado')}.\n👉 Vuelva a abrirla desde el menú."
    if codigo == "solo_cancelar":
        return "❌ El servicio ya no está disponible; solo puede cancelar la reserva.\n👉 Use ❌ Cancelar reserva."
    return error_reserva(codigo, datos)


# HU-301: resumen con la hora anterior y la nueva (BR-313, AC-306) y resultado (RF-310).
def _de_a(inicio_iso: str, fin_iso: str) -> str:
    return f"{fecha_larga(inicio_iso)}, {hora_de(inicio_iso)} a {hora_de(fin_iso)}"


def resumen_modificar(r: dict, lavadero: str, nuevo_inicio: str, nuevo_fin: str) -> str:
    return "\n".join(
        [
            "⚠️ Confirme el cambio de su reserva:",
            f"Lavadero: {lavadero}",
            f"Servicio: {r['servicio']}",
            f"Vehículo: {r['tipo_vehiculo']}",
            f"Antes: {_de_a(r['inicio'], r['fin'])}",
            f"Ahora: {_de_a(nuevo_inicio, nuevo_fin)}",
            f"Duración: {r['duracion_min']} min",
            f"Precio: {precio(r['precio'])}",
        ]
    )


def reserva_cambiada(d: dict) -> str:
    return "\n".join(
        [
            "✅ Reserva cambiada:",
            f"Antes: {_de_a(d['anterior']['inicio'], d['anterior']['fin'])}",
            *lineas_reserva_gestion(d, d["lavadero"]),
            f"Estado: {d['estado']}",
        ]
    )


def horas_para_cambiar(fecha_iso: str) -> str:
    return f"🕒 Horas disponibles el {fecha_larga(fecha_iso)} para su reserva:"


# ---------------------------------------------------------------- SPEC-004 (Inc 4): agenda y atención
BOTONES_OPCION["agenda"] = "📋 Agenda"  # HU-303, HU-304, HU-305, RF-309
BOTONES_OPCION["cancelar_reserva"] = "❌ Cancelar reserva"  # HU-302, RF-309
BOTON_DIA_ANTERIOR = "◀️ Día anterior"
BOTON_DIA_SIGUIENTE = "Día siguiente ▶️"
BOTONES_ESTADO = {"En atención": "🚿 En atención", "Finalizada": "✅ Finalizada", "No asistió": "🚫 No asistió",
                  "Cancelada": "❌ Cancelar reserva"}
AGENDA_SIN_CAMBIOS = "❌ Operación cancelada. La reserva no cambió."
RESERVA_NO_EN_AGENDA = "⚠️ Esa reserva ya no está en la agenda.\n👉 Vuelva a abrir la agenda."


def _lineas_agenda(r: dict) -> list[str]:
    """BR-309: cliente, vehículo, servicio, hora, puesto y estado; BR-310: teléfono y cambios solo si
    la API los entrega (administrador)."""
    lineas = [
        f"• {hora_de(r['inicio'])} a {hora_de(r['fin'])} · {r['puesto']} · {r['cliente']}",
        f"  {r['tipo_vehiculo']} · {r['servicio']} · {r['estado_visible']}",
    ]
    if r.get("telefono"):
        lineas.append(f"  Tel. {r['telefono']}")
    for c in r.get("cambios", []):
        lineas.append(f"  {c['estado']}, {fecha_numerica(c['fecha_hora'])} {hora_de(c['fecha_hora'])}, {c['responsable']}")
    return lineas


def fecha_numerica(instante_iso: str) -> str:
    """"2026-12-09T09:00:00-05:00" -> "9/12/2026"."""
    fecha = datetime.fromisoformat(instante_iso)
    return f"{fecha.day}/{fecha.month}/{fecha.year}"


def agenda(d: dict) -> str:
    """RF-304, RF-305: agenda de la fecha, por hora de inicio y luego por puesto (lo ordena la API)."""
    if not d["reservas"]:
        return f"📋 Agenda del {fecha_larga(d['fecha'])}:\nNo hay reservas ese día."
    lineas = [f"📋 Agenda del {fecha_larga(d['fecha'])}:"]
    for r in d["reservas"]:
        lineas += _lineas_agenda(r)
    return "\n".join(lineas)


def boton_agenda(r: dict) -> str:
    return f"{hora_de(r['inicio'])} · {r['cliente']}"[:60]


def detalle_agenda(r: dict) -> str:
    return "\n".join(["📋 Reserva:", *_lineas_agenda(r)])


def confirmar_estado(estado: str) -> str:
    """BR-313: pasar a Finalizada o a No asistió pide confirmación."""
    return f"⚠️ Confirme que quiere pasar esta reserva a {estado}."


def estado_registrado(d: dict) -> str:
    return f"✅ Estado registrado: {d['estado']}.\n{d['servicio']} · {fecha_larga(d['inicio'])}, {hora_de(d['inicio'])}"


RESUMEN_CANCELAR_LAVADERO = "⚠️ Confirme que quiere cancelar esta reserva. Se avisará al cliente."


def cancelada_por_lavadero(d: dict) -> str:
    aviso = "Se avisó al cliente." if d.get("aviso_entregado") else "No se pudo avisar al cliente."
    return f"✅ Reserva cancelada: {d['servicio']} · {fecha_larga(d['inicio'])}, {hora_de(d['inicio'])}\n{aviso}"


# ---------------------------------------------------------------- HU-306 y HU-406: historiales
BOTONES_OPCION["historial"] = "🧾 Historial"  # HU-306, RF-307
BOTON_PAGINA_ANTERIOR = "◀️ Anteriores"
BOTON_PAGINA_SIGUIENTE = "Más ▶️"
SIN_HISTORIAL = "🧾 Todavía no tiene reservas pasadas ni canceladas."
_CANCELO = {"cliente": "canceló el cliente", "lavadero": "canceló el lavadero"}


def historial(d: dict, titulo: str = "🧾 Su historial") -> str:
    """BR-312: por lavadero, de la más reciente a la más antigua; quién canceló si aplica."""
    lineas = [f"{titulo} (página {d['pagina']}):"]
    for grupo in d["lavaderos"]:
        lineas += ["", f"🏪 {grupo['lavadero']}"]
        for r in grupo["reservas"]:
            estado = r["estado_visible"]
            if r.get("cancelado_por"):
                estado += f", {_CANCELO.get(r['cancelado_por'], r['cancelado_por'])}"
            lineas += [
                f"• {fecha_larga(r['inicio'])}, {hora_de(r['inicio'])} a {hora_de(r['fin'])}",
                f"  {r['servicio']} · {r['tipo_vehiculo']} · {precio(r['precio'])}",
                f"  {estado}",
            ]
    return "\n".join(lineas)


# ---------------------------------------------------------------- SPEC-005 (Inc 5): reportes
BOTONES_OPCION["reportes"] = "📊 Reportes"  # HU-402 a HU-406, RF-408
TIPOS_REPORTE = {"estados": "📊 Estados", "ingresos": "💲 Ingresos", "servicios": "🧽 Servicios",
                 "ocupacion": "📈 Ocupación", "clientes": "👥 Clientes"}
MENU_REPORTES = (
    "📊 Reportes de su lavadero (mes actual con los botones).\n"
    "Para otro rango escriba el comando con dos fechas, máximo 31 días:\n"
    "/estados · /ingresos · /servicios · /ocupacion · /clientes\n"
    "👉 Ejemplo: /estados 01/12/2026 15/12/2026"
)


def sin_historial_cliente(nombre: str) -> str:
    """SPEC-005 BR-414, AC-428 c."""
    return f"🧾 {nombre} no tiene reservas pasadas ni canceladas en el lavadero."


ERRORES_API.update(
    {
        "lavadero_no_activo": "❌ Los reportes están disponibles cuando el lavadero esté Activo.\n👉 Active el lavadero primero.",
        "tipo_reporte_invalido": "❌ Ese reporte no existe.\n👉 Use 📊 Reportes en el menú.",
    }
)


def rango_invalido(motivo: str) -> str:
    """BR-407, AC-414: el motivo del rechazo."""
    return f"❌ Rango no válido: {motivo}.\n👉 Ejemplo: /estados 01/12/2026 15/12/2026"
