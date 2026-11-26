"""Prueba básica del esqueleto del bot (Fase A, guía de estilo DEC-501). No verifica un AC."""

import pytest

from bot import perfil, teclados, textos


def test_botones_comunes_cumplen_la_guia():
    botones = [
        textos.BOTON_MENU,
        textos.BOTON_VOLVER,
        textos.BOTON_CANCELAR,
        textos.BOTON_CONFIRMAR,
        textos.BOTON_CORREGIR,
        textos.BOTON_REINTENTAR,
        textos.BOTON_CAMBIAR_CONTEXTO,
    ]
    assert all(len(b) <= 24 for b in botones)


def test_teclado_maximo_dos_por_fila_y_termina_en_menu():
    botones = [teclados.boton(f"Opción {i}", f"op:{i}") for i in range(5)]
    marcado = teclados.teclado(botones)
    filas = marcado.inline_keyboard
    assert all(len(f) <= 2 for f in filas)
    assert filas[-1][0].text == textos.BOTON_MENU


def test_callback_data_largo_se_rechaza():
    with pytest.raises(ValueError):
        teclados.boton("x", "a" * 65)


def test_encabezado_muestra_lavadero_y_rol():
    assert textos.encabezado("Lavadero El Sol", "Administrador") == (
        "📍 Lavadero El Sol · 👤 Administrador"
    )


def test_perfil_se_envia_la_primera_vez_y_cuando_cambia():
    perfil.olvidar_todo()
    assert perfil.necesita_actualizar(1, "Ana", None)
    perfil.marcar_enviado(1, "Ana", None)
    assert not perfil.necesita_actualizar(1, "Ana", None)
    assert perfil.necesita_actualizar(1, "Ana María", None)
    perfil.olvidar_todo()
    assert perfil.necesita_actualizar(1, "Ana", None)
