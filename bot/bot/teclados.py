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
