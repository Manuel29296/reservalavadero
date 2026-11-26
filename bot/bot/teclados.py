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
    }
)


# BR-019 y DEC-506: la API decide qué opciones corresponden al rol elegido (el bot no las
# decide); el bot pinta solo las que ya están implementadas, para no ofrecer una opción
# que luego no pueda atender (guía de estilo, sección 3).
def teclado_menu(
    opciones: Sequence[str], implementadas: frozenset[str] | None = None
) -> InlineKeyboardMarkup | None:
    disponibles = OPCIONES_IMPLEMENTADAS if implementadas is None else implementadas
    botones = [
        boton(textos.BOTONES_OPCION[codigo], f"op:{codigo}")
        for codigo in opciones
        if codigo in disponibles and codigo in textos.BOTONES_OPCION
    ]
    return InlineKeyboardMarkup(en_filas(botones)) if botones else None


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
