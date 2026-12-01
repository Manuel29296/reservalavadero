"""Regla pura BR-019 (SPEC-001): opciones del menú según el rol elegido. Apoya AC-002."""

import pytest

from app.dominio.opciones_menu import opciones_menu

COMUNES = ["asociarse_lavadero", "registrar_lavadero", "ingresar_codigo"]
ADMINISTRADOR = [
    "agenda",
    "cancelar_reserva",
    "reportes",
    "generar_codigo",
    "consultar_codigos",
    "anular_codigo",
    "ver_operarios",
    "desvincular_operario",
    "ver_enlace",
    # SPEC-002, BR-100: configuración (HU-100 a HU-104)
    "editar_datos_lavadero",
    "horario_atencion",
    "puestos",
    "tipos_vehiculo",
    "servicios_tarifas",
    "parametros_reserva",
    *COMUNES,
]


@pytest.mark.p1
@pytest.mark.parametrize(
    ("rol", "cantidad", "esperadas"),
    [
        pytest.param(None, 0, COMUNES, id="sin-rol"),
        pytest.param("cliente", 1, ["reservar", "mis_reservas_activas", "modificar_cancelar", "historial", "ver_servicios_horario", *COMUNES], id="cliente"),  # RF-211
        pytest.param("operario", 1, ["agenda", "ver_servicios_horario", *COMUNES], id="operario"),
        pytest.param("administrador", 1, ADMINISTRADOR, id="administrador"),
        pytest.param(
            "cliente", 2, ["reservar", "mis_reservas_activas", "modificar_cancelar", "historial", "ver_servicios_horario", *COMUNES, "cambiar_contexto"], id="cliente-varias-opciones"
        ),
        pytest.param(
            "administrador", 3, [*ADMINISTRADOR, "cambiar_contexto"], id="admin-varias-opciones"
        ),
        pytest.param(None, 2, ["cambiar_contexto"], id="varias-opciones-sin-eleccion"),
    ],
)
def test_br_019_opciones_segun_rol_elegido(rol, cantidad, esperadas):
    assert opciones_menu(rol, cantidad) == esperadas


@pytest.mark.p1
def test_br_019_operario_no_ve_opciones_de_administrador():
    opciones = opciones_menu("operario", 1)
    assert not set(opciones) & {"generar_codigo", "ver_operarios", "ver_enlace", "anular_codigo"}


@pytest.mark.p1
def test_br_019_ningun_rol_consulta_la_trazabilidad():
    for rol, cantidad in [(None, 0), ("cliente", 2), ("operario", 2), ("administrador", 2)]:
        assert not any("auditoria" in o or "trazabilidad" in o for o in opciones_menu(rol, cantidad))



@pytest.mark.p1
def test_rf_108_activar_solo_para_el_administrador_con_el_lavadero_en_configuracion():
    """SPEC-002, RF-108, DEC-506: la opción desaparece cuando el lavadero ya está Activo."""
    en_configuracion = opciones_menu("administrador", 1, "En configuración")
    assert en_configuracion.index("activar_lavadero") == en_configuracion.index("parametros_reserva") + 1
    assert "activar_lavadero" not in opciones_menu("administrador", 1, "Activo")
    assert "activar_lavadero" not in opciones_menu("operario", 1, "En configuración")
