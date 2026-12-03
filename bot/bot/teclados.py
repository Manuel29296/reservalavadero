"""Teclados en línea del bot (guía de estilo, DEC-501).

Máximo 2 botones por fila (3 para horas). Los callback_data son cortos
y llevan solo identificadores; nunca datos personales.
"""

from collections.abc import Sequence

from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from bot import textos

LIMITE_CALLBACK_BYTES = 64  # límite de Telegram para callback_data


def boton(texto: str, accion: str) -> InlineKeyboardButton:
    if len(accion.encode()) > LIMITE_CALLBACK_BYTES:
        raise ValueError(f"callback_data demasiado largo: {accion!r}")
    return InlineKeyboardButton(texto, callback_data=accion)


def en_filas(
    botones: Sequence[InlineKeyboardButton], por_fila: int = 2
) -> list[list[InlineKeyboardButton]]:
    return [list(botones[i : i + por_fila]) for i in range(0, len(botones), por_fila)]


def teclado(
    botones: Sequence[InlineKeyboardButton], por_fila: int = 2, con_menu: bool = True
) -> InlineKeyboardMarkup:
    filas = en_filas(botones, por_fila)
    if con_menu:
        filas.append([boton(textos.BOTON_MENU, "menu")])
    return InlineKeyboardMarkup(filas)


def teclado_confirmacion(prefijo: str) -> InlineKeyboardMarkup:
    """Resumen antes de confirmar: Confirmar, Corregir y Cancelar."""
    return InlineKeyboardMarkup(
        [
            [
                boton(textos.BOTON_CONFIRMAR, f"{prefijo}:si"),
                boton(textos.BOTON_CORREGIR, f"{prefijo}:corregir"),
            ],
            [boton(textos.BOTON_CANCELAR, f"{prefijo}:cancelar")],
        ]
    )


def teclado_reintentar(accion: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [[boton(textos.BOTON_REINTENTAR, accion), boton(textos.BOTON_MENU, "menu")]]
    )


# HU-001, BR-001: aceptar o no el aviso; la versión viaja en el callback.
def teclado_aviso(version: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                boton(textos.BOTON_ACEPTAR_AVISO, f"aviso:si:{int(version)}"),
                boton(textos.BOTON_RECHAZAR_AVISO, "aviso:no"),
            ]
        ]
    )


# DEC-506: opciones del menú que ya tienen handler "op:<codigo>" en el bot. Cada HU agrega
# aquí su código cuando registra el handler (lo verifica tests/test_inicio.py).
OPCIONES_IMPLEMENTADAS: frozenset[str] = frozenset(
    {
        "cambiar_contexto",  # HU-008
        "registrar_lavadero",  # HU-003
        "asociarse_lavadero",  # HU-002
        "generar_codigo",  # HU-004
        "ingresar_codigo",  # HU-005
        "ver_enlace",  # HU-007
        "horario_atencion",  # HU-100
        "puestos",  # HU-101
        "tipos_vehiculo",  # HU-102
        "servicios_tarifas",  # HU-102
        "parametros_reserva",  # HU-103
        "editar_datos_lavadero",  # HU-100, RF-100 (DEC-583)
        "activar_lavadero",  # HU-104
        "ver_servicios_horario",  # HU-105
        "reservar",  # HU-200 y HU-201 (DEC-565)
        "mis_reservas_activas",  # HU-205
        "modificar_cancelar",  # HU-300 y HU-301
        "agenda",  # HU-303 a HU-305
        "cancelar_reserva",  # HU-302
        "historial",  # HU-306
        "reportes",  # HU-402 a HU-406
    }
)


# BR-019 y DEC-506: la API decide qué opciones corresponden al rol elegido (el bot no las
# decide); el bot pinta solo las que ya están implementadas, para no ofrecer una opción
# que luego no pueda atender (guía de estilo, sección 3).
def teclado_menu(
    opciones: Sequence[str], implementadas: frozenset[str] | None = None
) -> InlineKeyboardMarkup | None:
    disponibles = OPCIONES_IMPLEMENTADAS if implementadas is None else implementadas
    validas = [c for c in opciones if c in disponibles and c in textos.BOTONES_OPCION]
    # DEC-572: las opciones comunes a todos los roles van dentro de «➕ Más opciones»; solo cuando la
    # persona no tiene ninguna otra (sin rol) se muestran directamente.
    principales = [c for c in validas if c not in textos.OPCIONES_MAS]
    comunes = [c for c in validas if c in textos.OPCIONES_MAS]
    if not principales:
        botones = [boton(textos.BOTONES_OPCION[c], f"op:{c}") for c in comunes]
        return InlineKeyboardMarkup([[b] for b in botones]) if botones else None
    botones = [boton(textos.BOTONES_OPCION[c], f"op:{c}") for c in principales]
    if comunes:
        botones.append(boton(textos.BOTON_MAS_OPCIONES, "op:mas_opciones"))
    return InlineKeyboardMarkup(en_filas(botones))


def opciones_mas(opciones: Sequence[str], implementadas: frozenset[str] | None = None) -> list[str]:
    """Opciones de «➕ Más opciones» que la API ofrece y el bot ya sabe atender (DEC-572)."""
    disponibles = OPCIONES_IMPLEMENTADAS if implementadas is None else implementadas
    return [c for c in textos.OPCIONES_MAS if c in opciones and c in disponibles]


# DEC-572: pantalla de «➕ Más opciones»: un botón por opción (llevan texto largo) y ⬅️ Volver al menú.
def teclado_mas_opciones(opciones: Sequence[str]) -> InlineKeyboardMarkup:
    filas = [[boton(textos.BOTONES_OPCION[c], f"op:{c}")] for c in opciones]
    filas.append([boton(textos.BOTON_VOLVER, "menu")])
    return InlineKeyboardMarkup(filas)


# HU-008, RF-011: un botón por cada lavadero y rol propio que entrega la API (el bot no los decide).
# Un botón por fila, porque llevan el nombre del lavadero (DEC-511).
def teclado_contextos(roles: Sequence[dict], con_menu: bool = True) -> InlineKeyboardMarkup:
    filas = [
        [
            boton(
                textos.boton_contexto(r["lavadero_nombre"], r["rol"]),
                f"ctx:{int(r['lavadero_id'])}:{r['rol']}",
            )
        ]
        for r in roles
    ]
    if con_menu:
        filas.append([boton(textos.BOTON_MENU, "menu")])
    return InlineKeyboardMarkup(filas)


def teclado_menu_solo() -> InlineKeyboardMarkup:
    """Fin de un flujo con error: solo el botón 🏠 Menú (guía, sección 2)."""
    return InlineKeyboardMarkup([[boton(textos.BOTON_MENU, "menu")]])


# HU-003: botones de cada pregunta del formulario (guía, sección 2): Volver y Cancelar.
def teclado_formulario(prefijo: str, con_volver: bool = True) -> InlineKeyboardMarkup:
    botones = [boton(textos.BOTON_CANCELAR, f"{prefijo}:cancelar")]
    if con_volver:
        botones.insert(0, boton(textos.BOTON_VOLVER, f"{prefijo}:volver"))
    return InlineKeyboardMarkup([botones])


# HU-003, BR-005: elegir qué dato corregir desde el resumen.
def teclado_corregir_lavadero(campos: Sequence[str]) -> InlineKeyboardMarkup:
    botones = [
        boton(textos.NOMBRES_CAMPO_LAVADERO[campo], f"lav:campo:{indice}")
        for indice, campo in enumerate(campos)
    ]
    filas = en_filas(botones)
    filas.append([boton(textos.BOTON_CANCELAR, "lav:cancelar")])
    return InlineKeyboardMarkup(filas)


# HU-003, RF-006: después de un rechazo por duplicado se puede corregir o cancelar.
def teclado_corregir_o_cancelar(prefijo: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                boton(textos.BOTON_CORREGIR, f"{prefijo}:corregir"),
                boton(textos.BOTON_CANCELAR, f"{prefijo}:cancelar"),
            ]
        ]
    )


# HU-002, RF-004, BR-016: lista de lavaderos Activos que entrega la API (uno por fila, DEC-511),
# la opción de escribir el código del lavadero y 🏠 Menú.
def teclado_lavaderos_activos(lavaderos: Sequence[dict]) -> InlineKeyboardMarkup:
    filas = [
        [boton(textos.boton_lavadero(lav["nombre"]), f"asoc:{int(lav['id'])}")]
        for lav in lavaderos
    ]
    filas.append([boton(textos.BOTON_ESCRIBIR_CODIGO, "asoc:codigo")])
    filas.append([boton(textos.BOTON_MENU, "menu")])
    return InlineKeyboardMarkup(filas)


# DEC-533: callback de 🔁 Reintentar para una asociación que no llegó a la API.
# Lista: "asoc:<id>"; código o enlace: "asocr:<código>" si cabe en 64 bytes; si no, la lista.
def accion_reintentar_asociacion(cuerpo: dict) -> str:
    if cuerpo.get("lavadero_id") is not None:
        return f"asoc:{int(cuerpo['lavadero_id'])}"
    accion = f"asocr:{cuerpo.get('codigo_publico', '')}"
    if len(accion.encode()) <= LIMITE_CALLBACK_BYTES:
        return accion
    return "op:asociarse_lavadero"


# HU-004, BR-005: confirmar o cancelar la generación. El lavadero viaja en el callback y la
# API vuelve a verificar los permisos al confirmar (contexto 3.2). DEC-540: sin "Corregir",
# porque la generación no tiene datos que corregir.
def teclado_confirmar_generacion(lavadero_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                boton(textos.BOTON_CONFIRMAR, f"cod:si:{int(lavadero_id)}"),
                boton(textos.BOTON_CANCELAR, "cod:no"),
            ]
        ]
    )


# HU-005: después de un código no válido se puede escribir otro o volver al menú.
def teclado_reintentar_codigo() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                boton(textos.BOTON_OTRO_CODIGO, "op:ingresar_codigo"),
                boton(textos.BOTON_MENU, "menu"),
            ]
        ]
    )


# ================================================================ Inc 2: configuración (SPEC-002)

HORAS_DEL_DIA = range(5, 24)  # DEC-556: botones de 5 a. m. a 11 p. m.
MINUTOS = (0, 15, 30, 45)


# HU-100, RF-101: un botón por día (dos por fila), Guardar y Cancelar.
def teclado_semana_horario(copiar_desde: int | None = None) -> InlineKeyboardMarkup:
    """copiar_desde: día recién configurado; agrega los botones para copiar su horario (DEC-579)."""
    dias = [boton(nombre, f"hor:d:{dia}") for dia, nombre in enumerate(textos.DIAS_LARGOS)]
    filas = en_filas(dias)
    if copiar_desde is not None:
        filas.append([boton(textos.BOTON_COPIAR_LUNES_VIERNES, f"hor:cp:{copiar_desde}:5")])
        filas.append([boton(textos.BOTON_COPIAR_SEMANA, f"hor:cp:{copiar_desde}:7")])
    filas.append(
        [boton(textos.BOTON_GUARDAR_HORARIO, "hor:guardar"), boton(textos.BOTON_CANCELAR, "hor:cancelar")]
    )
    return InlineKeyboardMarkup(filas)


def teclado_dia_horario(dia: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [boton(textos.BOTON_ATIENDE, f"hor:a:{dia}"), boton(textos.BOTON_CERRADO, f"hor:c:{dia}")],
            [boton(textos.BOTON_VOLVER, "hor:sem"), boton(textos.BOTON_CANCELAR, "hor:cancelar")],
        ]
    )


def teclado_horas(dia: int, accion: str) -> InlineKeyboardMarkup:
    """Horas en punto, tres por fila (guía, sección 2). accion: "ah" apertura o "ch" cierre."""
    filas = en_filas(
        [boton(textos.hora_en_punto(h), f"hor:{accion}:{dia}:{h}") for h in HORAS_DEL_DIA], por_fila=3
    )
    filas.append([boton(textos.BOTON_VOLVER, f"hor:d:{dia}"), boton(textos.BOTON_CANCELAR, "hor:cancelar")])
    return InlineKeyboardMarkup(filas)


def teclado_minutos(dia: int, horas: int, accion: str) -> InlineKeyboardMarkup:
    """accion: "am" apertura o "cm" cierre."""
    botones = [
        boton(textos.hora(f"{horas:02d}:{m:02d}"), f"hor:{accion}:{dia}:{horas}:{m}") for m in MINUTOS
    ]
    filas = en_filas(botones, por_fila=3)
    filas.append([boton(textos.BOTON_VOLVER, f"hor:d:{dia}"), boton(textos.BOTON_CANCELAR, "hor:cancelar")])
    return InlineKeyboardMarkup(filas)



# HU-101, RF-102: un botón por puesto (desactivar o reactivar, según su estado), agregar y 🏠 Menú.
def teclado_puestos(lavadero_id: int, puestos: Sequence[dict]) -> InlineKeyboardMarkup:
    filas = []
    for p in puestos:
        if p["estado"] == "Activo":
            filas.append([boton(textos.boton_elemento("Desactivar", p["nombre"]), f"pue:des:{lavadero_id}:{p['id']}")])
        else:
            filas.append([boton(textos.boton_elemento("Reactivar", p["nombre"]), f"pue:rea:{lavadero_id}:{p['id']}")])
    filas.append([boton(textos.BOTON_AGREGAR_PUESTO, f"cfg:t:puesto:{lavadero_id}"), boton(textos.BOTON_MENU, "menu")])
    return InlineKeyboardMarkup(filas)


# BR-111: confirmar o cancelar la desactivación (sin "Corregir": no hay datos que corregir, DEC-540).
def teclado_confirmar_desactivacion(prefijo: str, lavadero_id: int, elemento_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                boton(textos.BOTON_CONFIRMAR, f"{prefijo}:si:{lavadero_id}:{elemento_id}"),
                boton(textos.BOTON_CANCELAR, f"{prefijo}:no"),
            ]
        ]
    )



def _botones_estado(prefijo: str, lavadero_id: int, elementos: Sequence[dict]) -> list[list[InlineKeyboardButton]]:
    """DEC-582: un botón por elemento, «Desactivar X» si está Activo o «Reactivar X» si está Inactivo."""
    filas = []
    for e in elementos:
        accion, codigo = ("Desactivar", "des") if e["estado"] == "Activo" else ("Reactivar", "rea")
        filas.append([boton(textos.boton_elemento(accion, e["nombre"]), f"{prefijo}:{codigo}:{lavadero_id}:{e['id']}")])
    return filas


# HU-102, RF-103: agregar tipo, desactivar o reactivar cada tipo (DEC-582) y 🏠 Menú.
def teclado_tipos(lavadero_id: int, tipos: Sequence[dict] = ()) -> InlineKeyboardMarkup:
    filas = _botones_estado("tip", lavadero_id, tipos)
    filas.append([boton(textos.BOTON_AGREGAR_TIPO, f"cfg:t:tipo:{lavadero_id}"), boton(textos.BOTON_MENU, "menu")])
    return InlineKeyboardMarkup(filas)


# HU-102, RF-104, RF-105: agregar servicio, definir tarifa y 🏠 Menú.
def teclado_servicios(lavadero_id: int, servicios: Sequence[dict] = ()) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                boton(textos.BOTON_AGREGAR_SERVICIO, f"cfg:t:servicio:{lavadero_id}"),
                boton(textos.BOTON_DEFINIR_TARIFA, f"tar:s:{lavadero_id}"),
            ],
            *_botones_estado("ser", lavadero_id, servicios),  # DEC-582
            [boton(textos.BOTON_MENU, "menu")],
        ]
    )


# DEC-583: datos del lavadero; un botón por dato que se puede cambiar y 🏠 Menú.
def teclado_datos_lavadero(lavadero_id: int) -> InlineKeyboardMarkup:
    botones = [
        boton(f"✏️ {textos.NOMBRES_CAMPO_LAVADERO[c]}", f"cfg:t:dato:{lavadero_id}:{c}")
        for c in textos.NOMBRES_CAMPO_LAVADERO
    ]
    return InlineKeyboardMarkup([*en_filas(botones), [boton(textos.BOTON_MENU, "menu")]])


def teclado_confirmar_dato(lavadero_id: int, campo: str) -> InlineKeyboardMarkup:
    """Resumen del cambio: Confirmar, Corregir (vuelve a pedir el mismo dato) y Cancelar."""
    return InlineKeyboardMarkup(
        [
            [
                boton(textos.BOTON_CONFIRMAR, "dat:si"),
                boton(textos.BOTON_CORREGIR, f"cfg:t:dato:{lavadero_id}:{campo}"),
            ],
            [boton(textos.BOTON_CANCELAR, "dat:no")],
        ]
    )


def teclado_corregir_dato(lavadero_id: int, campo: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                boton(textos.BOTON_CORREGIR, f"cfg:t:dato:{lavadero_id}:{campo}"),
                boton(textos.BOTON_CANCELAR, "dat:no"),
            ]
        ]
    )


def _uno_por_fila(elementos: Sequence[dict], accion) -> list[list[InlineKeyboardButton]]:
    """Botones con nombres: uno por fila (DEC-511), recortados a 24 caracteres."""
    return [[boton(textos.recortar(e["nombre"]), accion(e))] for e in elementos]


# HU-102, RF-105: elegir el servicio y luego el tipo de la combinación.
def teclado_elegir_servicio(lavadero_id: int, servicios: Sequence[dict]) -> InlineKeyboardMarkup:
    filas = _uno_por_fila(servicios, lambda s: f"tar:t:{lavadero_id}:{s['id']}")
    filas.append([boton(textos.BOTON_VOLVER, "op:servicios_tarifas"), boton(textos.BOTON_MENU, "menu")])
    return InlineKeyboardMarkup(filas)


def teclado_elegir_tipo(lavadero_id: int, servicio_id: int, tipos: Sequence[dict]) -> InlineKeyboardMarkup:
    filas = _uno_por_fila(tipos, lambda t: f"cfg:t:dur:{lavadero_id}:{servicio_id}:{t['id']}")
    filas.append([boton(textos.BOTON_VOLVER, f"tar:s:{lavadero_id}"), boton(textos.BOTON_MENU, "menu")])
    return InlineKeyboardMarkup(filas)



# HU-103, AC-121 h: un botón por cada uno de los cinco parámetros de BR-106, y 🏠 Menú.
def teclado_parametros(lavadero_id: int) -> InlineKeyboardMarkup:
    botones = [
        boton(
            textos.BOTONES_PARAMETRO[nombre],
            f"par:i:{lavadero_id}" if nombre == "intervalo_min" else f"cfg:t:par:{lavadero_id}:{nombre}",
        )
        for nombre in textos.PARAMETROS
    ]
    return teclado(botones)


# BR-106: el intervalo entre franjas se elige entre 15, 30 o 60 minutos.
def teclado_intervalo(lavadero_id: int) -> InlineKeyboardMarkup:
    botones = [boton(f"{minutos} min", f"par:iv:{lavadero_id}:{minutos}") for minutos in (15, 30, 60)]
    return InlineKeyboardMarkup(
        [botones, [boton(textos.BOTON_VOLVER, "op:parametros_reserva"), boton(textos.BOTON_MENU, "menu")]]
    )



# HU-104, BR-111: confirmar o cancelar la activación (sin "Corregir", DEC-540).
def teclado_confirmar_activacion(lavadero_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [[boton(textos.BOTON_CONFIRMAR, f"act:si:{lavadero_id}"), boton(textos.BOTON_CANCELAR, "act:no")]]
    )


# ---------------------------------------------------------------- SPEC-003 (Inc 3): reservar
# Cada botón lleva lo elegido hasta ese paso (lavadero, tipo, servicio, fecha u hora), así el
# formulario no guarda estado en el bot (como DEC-540) y la API valida todo al confirmar.


def _volver_cancelar(volver: str) -> list:
    return [boton(textos.BOTON_VOLVER, volver), boton(textos.BOTON_CANCELAR, "res:no")]


# HU-200, BR-201: tipos de vehículo con alguna combinación ofrecida.
def teclado_tipos_reserva(lavadero_id: int, tipos: Sequence[dict]) -> InlineKeyboardMarkup:
    botones = [boton(textos.recortar(t["nombre"]), f"res:t:{lavadero_id}:{t['id']}") for t in tipos]
    return InlineKeyboardMarkup([*en_filas(botones), [boton(textos.BOTON_CANCELAR, "res:no")]])


# HU-200, BR-201: servicios ofrecidos para el tipo elegido.
def teclado_servicios_reserva(lavadero_id: int, tipo_id: int, ofertas: Sequence[dict]) -> InlineKeyboardMarkup:
    botones = [
        boton(textos.recortar(o["servicio"]), f"res:s:{lavadero_id}:{tipo_id}:{o['servicio_id']}") for o in ofertas
    ]
    return InlineKeyboardMarkup([*en_filas(botones), _volver_cancelar("op:reservar")])


# HU-200: fechas de atención (6 por página) y "Más fechas".
def teclado_fechas_reserva(
    lavadero_id: int, tipo_id: int, servicio_id: int, fechas: Sequence[str], pagina: int, hay_mas: bool
) -> InlineKeyboardMarkup:
    base = f"{lavadero_id}:{tipo_id}:{servicio_id}"
    botones = [boton(textos.fecha_corta(f), f"res:f:{base}:{f.replace('-', '')}") for f in fechas]
    filas = en_filas(botones)
    if hay_mas:
        filas.append([boton(textos.BOTON_MAS_FECHAS, f"res:p:{base}:{pagina + 1}")])
    filas.append(_volver_cancelar(f"res:t:{lavadero_id}:{tipo_id}"))
    return InlineKeyboardMarkup(filas)


def _hora_compacta(instante_iso: str) -> str:
    """"2026-12-07T09:00:00-05:00" -> "202612070900" (hora de Bogotá que entregó la API)."""
    return instante_iso[:16].replace("-", "").replace("T", "").replace(":", "")


# HU-200, RF-200: horas disponibles, 3 por fila (guía, sección 2).
def teclado_horas_reserva(lavadero_id: int, tipo_id: int, servicio_id: int, horas: Sequence[str]) -> InlineKeyboardMarkup:
    base = f"{lavadero_id}:{tipo_id}:{servicio_id}"
    botones = [boton(textos.hora_de(h), f"res:h:{base}:{_hora_compacta(h)}") for h in horas]
    filas = en_filas(botones, por_fila=3)
    filas.append(_volver_cancelar(f"res:s:{base}"))
    return InlineKeyboardMarkup(filas)


# HU-201, guía sección 6: Confirmar, Corregir (vuelve a las horas de esa fecha) y Cancelar.
def teclado_confirmar_reserva(lavadero_id: int, tipo_id: int, servicio_id: int, compacta: str) -> InlineKeyboardMarkup:
    base = f"{lavadero_id}:{tipo_id}:{servicio_id}"
    return InlineKeyboardMarkup(
        [
            [
                boton(textos.BOTON_CONFIRMAR, f"res:si:{base}:{compacta}"),
                boton(textos.BOTON_CORREGIR, f"res:f:{base}:{compacta[:8]}"),
            ],
            [boton(textos.BOTON_CANCELAR, "res:no")],
        ]
    )


# AC-230: tras un rechazo por la hora, elegir otra fecha o volver al menú.
def teclado_otra_fecha(lavadero_id: int, tipo_id: int, servicio_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [[boton(textos.BOTON_OTRA_FECHA, f"res:s:{lavadero_id}:{tipo_id}:{servicio_id}"), boton(textos.BOTON_MENU, "menu")]]
    )


# HU-202, AC-218 a: horas libres actualizadas (mismo tipo y servicio), otra fecha o menú.
def teclado_horas_libres(lavadero_id: int, tipo_id: int, servicio_id: int, horas: Sequence[str]) -> InlineKeyboardMarkup:
    base = f"{lavadero_id}:{tipo_id}:{servicio_id}"
    botones = [boton(textos.hora_de(h), f"res:h:{base}:{_hora_compacta(h)}") for h in horas]
    filas = en_filas(botones, por_fila=3)
    filas.append([boton(textos.BOTON_OTRA_FECHA, f"res:s:{base}"), boton(textos.BOTON_MENU, "menu")])
    return InlineKeyboardMarkup(filas)


# ---------------------------------------------------------------- SPEC-004 (Inc 4)


def teclado_si_no(si: str, no: str) -> InlineKeyboardMarkup:
    """BR-313: Confirmar o Cancelar (sin Corregir)."""
    return InlineKeyboardMarkup([[boton(textos.BOTON_CONFIRMAR, si), boton(textos.BOTON_CANCELAR, no)]])


def teclado_reservas_gestion(reservas: Sequence[dict]) -> InlineKeyboardMarkup:
    """HU-300, HU-301: una reserva por fila (llevan fecha, hora y servicio)."""
    filas = [[boton(textos.boton_reserva(r), f"ge:r:{int(r['id'])}")] for r in reservas]
    filas.append([boton(textos.BOTON_MENU, "menu")])
    return InlineKeyboardMarkup(filas)


def teclado_acciones_reserva(reserva_id: int) -> InlineKeyboardMarkup:
    """RF-309: cambiar la hora o cancelar; no existe la opción de mover a otro lavadero, servicio o tipo."""
    return teclado(
        [boton(textos.BOTON_CAMBIAR_HORA, f"ge:m:{int(reserva_id)}"),
         boton(textos.BOTON_CANCELAR_RESERVA, f"ge:c:{int(reserva_id)}")]
    )


def teclado_fechas_modificar(reserva_id: int, fechas: Sequence[str], pagina: int, hay_mas: bool) -> InlineKeyboardMarkup:
    """HU-301: fechas en que el lavadero atiende, 6 por página."""
    botones = [boton(textos.fecha_corta(f), f"ge:mf:{int(reserva_id)}:{f.replace('-', '')}") for f in fechas]
    filas = en_filas(botones)
    if hay_mas:
        filas.append([boton(textos.BOTON_MAS_FECHAS, f"ge:mp:{int(reserva_id)}:{pagina + 1}")])
    filas.append([boton(textos.BOTON_VOLVER, f"ge:r:{int(reserva_id)}"), boton(textos.BOTON_CANCELAR, "ge:no")])
    return InlineKeyboardMarkup(filas)


def teclado_horas_modificar(reserva_id: int, horas: Sequence[str]) -> InlineKeyboardMarkup:
    """HU-301: horas disponibles sin contar la propia reserva, 3 por fila."""
    botones = [boton(textos.hora_de(h), f"ge:mh:{int(reserva_id)}:{_hora_compacta(h)}") for h in horas]
    filas = en_filas(botones, por_fila=3)
    filas.append([boton(textos.BOTON_OTRA_FECHA, f"ge:m:{int(reserva_id)}"), boton(textos.BOTON_CANCELAR, "ge:no")])
    return InlineKeyboardMarkup(filas)


# HU-303 a HU-305: agenda de una fecha; un botón por reserva y navegación entre días.
def teclado_agenda(lavadero_id: int, fecha: str, reservas: Sequence[dict], anterior: str, siguiente: str) -> InlineKeyboardMarkup:
    compacta = fecha.replace("-", "")
    filas = [[boton(textos.boton_agenda(r), f"ag:r:{int(lavadero_id)}:{int(r['id'])}:{compacta}")] for r in reservas]
    filas.append([boton(textos.BOTON_DIA_ANTERIOR, f"ag:d:{int(lavadero_id)}:{anterior.replace('-', '')}"),
                  boton(textos.BOTON_DIA_SIGUIENTE, f"ag:d:{int(lavadero_id)}:{siguiente.replace('-', '')}")])
    filas.append([boton(textos.BOTON_MENU, "menu")])
    return InlineKeyboardMarkup(filas)


_CODIGO_ESTADO = {"En atención": "A", "Finalizada": "F", "No asistió": "N"}


# HU-304, HU-302: solo las acciones que la API dice que se permiten ahora (BR-307, BR-305).
def teclado_acciones_agenda(lavadero_id: int, r: dict, fecha: str) -> InlineKeyboardMarkup:
    base = f"{int(lavadero_id)}:{int(r['id'])}:{int(r['version'])}"
    botones = []
    for accion in r["acciones"]:
        if accion == "En atención":
            botones.append(boton(textos.BOTONES_ESTADO[accion], f"ag:e:{base}:A"))  # sin confirmación
        elif accion == "Cancelada":
            botones.append(boton(textos.BOTONES_ESTADO[accion], f"ag:c:{base}"))
        else:
            botones.append(boton(textos.BOTONES_ESTADO[accion], f"ag:q:{base}:{_CODIGO_ESTADO[accion]}"))
    filas = en_filas(botones)
    filas.append([boton(textos.BOTON_VOLVER, f"ag:d:{int(lavadero_id)}:{fecha.replace('-', '')}"),
                  boton(textos.BOTON_MENU, "menu")])
    return InlineKeyboardMarkup(filas)


# HU-306 y HU-406: páginas de 10 (BR-312).
def teclado_paginas(prefijo: str, pagina: int, hay_mas: bool) -> InlineKeyboardMarkup:
    fila = []
    if pagina > 1:
        fila.append(boton(textos.BOTON_PAGINA_ANTERIOR, f"{prefijo}:{pagina - 1}"))
    if hay_mas:
        fila.append(boton(textos.BOTON_PAGINA_SIGUIENTE, f"{prefijo}:{pagina + 1}"))
    filas = [fila] if fila else []
    filas.append([boton(textos.BOTON_MENU, "menu")])
    return InlineKeyboardMarkup(filas)


# HU-402 a HU-405: un botón por reporte (mes actual).
def teclado_reportes() -> InlineKeyboardMarkup:
    return teclado([boton(nombre, f"rp:{tipo}") for tipo, nombre in textos.TIPOS_REPORTE.items()])


# HU-405 y HU-406: un cliente por fila para abrir su historial en el lavadero.
def teclado_clientes(lavadero_id: int, clientes: Sequence[dict]) -> InlineKeyboardMarkup:
    filas = [[boton(c["nombre"][:60], f"hc:{int(lavadero_id)}:{int(c['id'])}:1")] for c in clientes]
    filas.append([boton(textos.BOTON_MENU, "menu")])
    return InlineKeyboardMarkup(filas)
