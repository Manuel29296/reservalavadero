"""HU-003 (SPEC-001 v1.4): registrar un lavadero. AC P1 verificados en la API: AC-007 a, b y c.

El resumen y la confirmación (BR-005) los muestra el bot: bot/tests/test_lavadero.py.
Datos ficticios; ids de Telegram de la serie 7000030xx.
"""

import pytest
from sqlalchemy import func, select

from app.persistencia.modelos import Lavadero, RegistroAuditoria, Vinculacion
from tests.fabricas import crear_lavadero, crear_usuario, crear_vinculacion

pytestmark = pytest.mark.p1

DATOS_EL_SOL = {
    "nombre": "Lavadero El Sol",
    "direccion": "Calle 10 # 5-20",
    "ciudad": "Manizales",
    "telefono": "3001234567",
}


def _tg(telegram_id: int) -> dict[str, str]:
    return {"X-Telegram-Id": str(telegram_id)}


def _contar(sesion, modelo, *condiciones) -> int:
    return sesion.scalar(select(func.count()).select_from(modelo).where(*condiciones))


def _vinculaciones(sesion, usuario_id: int) -> list[tuple[int, str, str]]:
    filas = sesion.execute(
        select(Vinculacion.lavadero_id, Vinculacion.rol, Vinculacion.estado).where(
            Vinculacion.usuario_id == usuario_id
        )
    ).all()
    return sorted(tuple(f) for f in filas)


# ---------------------------------------------------------------- AC-007


def test_ac_007_a_usuario_sin_rol_registra_lavadero_en_configuracion_como_unico_administrador(
    cliente, sesion, reloj
):
    ahora = reloj.ahora()
    laura = crear_usuario(sesion, ahora, 700003001, nombre="Laura Gómez")

    respuesta = cliente.post("/v1/lavaderos", headers=_tg(700003001), json=DATOS_EL_SOL)

    assert respuesta.status_code == 201
    cuerpo = respuesta.json()
    assert cuerpo["estado"] == "En configuración"
    assert {k: cuerpo[k] for k in DATOS_EL_SOL} == DATOS_EL_SOL
    lavadero = sesion.get(Lavadero, cuerpo["id"])
    assert lavadero.estado == "En configuración"  # RF-016
    # BR-008: exactamente un administrador, el usuario que lo registró.
    administradores = sesion.execute(
        select(Vinculacion.usuario_id, Vinculacion.estado).where(
            Vinculacion.lavadero_id == lavadero.id, Vinculacion.rol == "administrador"
        )
    ).all()
    assert [tuple(a) for a in administradores] == [(laura.id, "Activa")]
    assert _contar(sesion, Vinculacion, Vinculacion.lavadero_id == lavadero.id) == 1
    # BR-006, RF-013: fecha, hora y responsable.
    registro = sesion.scalars(
        select(RegistroAuditoria).where(
            RegistroAuditoria.accion == "lavadero_registrado",
            RegistroAuditoria.lavadero_id == lavadero.id,
        )
    ).one()
    assert registro.responsable_id == laura.id
    assert registro.creado_en == ahora
    assert "telefono" not in (registro.datos or {})  # la auditoría no guarda teléfonos


def test_ac_007_a_el_menu_queda_como_administrador_del_lavadero_nuevo(cliente, sesion, reloj):
    """DEC-505: el usuario sin rol tiene ahora una sola opción, que queda elegida."""
    crear_usuario(sesion, reloj.ahora(), 700003002, nombre="Laura Gómez")
    cliente.post("/v1/lavaderos", headers=_tg(700003002), json=DATOS_EL_SOL)

    yo = cliente.get("/v1/yo", headers=_tg(700003002)).json()

    assert yo["eleccion"]["rol"] == "administrador"
    assert yo["eleccion"]["lavadero_nombre"] == "Lavadero El Sol"


def test_ac_007_b_validar_los_cuatro_datos_no_crea_el_lavadero(cliente, sesion, reloj):
    """Mientras el bot pide la confirmación, el lavadero todavía no existe (BR-005)."""
    crear_usuario(sesion, reloj.ahora(), 700003003)
    lavaderos_antes = _contar(sesion, Lavadero)
    auditoria_antes = _contar(sesion, RegistroAuditoria)

    for campo, valor in DATOS_EL_SOL.items():
        respuesta = cliente.post(
            "/v1/lavaderos/validacion", headers=_tg(700003003), json={campo: valor}
        )
        assert respuesta.status_code == 200
        assert respuesta.json() == {"errores": []}

    assert _contar(sesion, Lavadero) == lavaderos_antes
    assert _contar(sesion, RegistroAuditoria) == auditoria_antes


def test_ac_007_c_administrador_de_a_registra_b_y_conserva_su_rol_en_a(cliente, sesion, reloj):
    ahora = reloj.ahora()
    ana = crear_usuario(sesion, ahora, 700003004, nombre="Ana Ríos")
    lavadero_a = crear_lavadero(sesion, ahora, nombre="Lavadero Andes", direccion="Calle 1 # 1-01")
    crear_vinculacion(sesion, ahora, ana.id, lavadero_a.id, "administrador")
    # BR-018: registrar no depende de la elección; Ana trabaja como administradora de A.
    ana.lavadero_elegido_id, ana.rol_elegido = lavadero_a.id, "administrador"
    sesion.flush()

    respuesta = cliente.post(
        "/v1/lavaderos",
        headers=_tg(700003004),
        json={**DATOS_EL_SOL, "nombre": "Lavadero Bahía", "direccion": "Carrera 23 # 45-10"},
    )

    assert respuesta.status_code == 201
    lavadero_b = sesion.get(Lavadero, respuesta.json()["id"])
    assert lavadero_b.estado == "En configuración"
    assert _vinculaciones(sesion, ana.id) == sorted(
        [(lavadero_a.id, "administrador", "Activa"), (lavadero_b.id, "administrador", "Activa")]
    )


# ---------------------------------------------------------------- Mínimo de BR-012 que usa AC-007 (DEC-520)


def test_ac_007_datos_invalidos_al_confirmar_se_rechazan_con_campo_y_regla_sin_crear_nada(
    cliente, sesion, reloj
):
    """El backend valida de nuevo al confirmar (ADR-009); el detalle por caso es AC-011 (P2)."""
    crear_usuario(sesion, reloj.ahora(), 700003005)
    lavaderos_antes = _contar(sesion, Lavadero)

    respuesta = cliente.post(
        "/v1/lavaderos", headers=_tg(700003005), json={**DATOS_EL_SOL, "telefono": "300 123 4567"}
    )

    assert respuesta.status_code == 422
    assert respuesta.json()["datos"] == {"campo": "telefono", "regla": "telefono_10_digitos"}
    assert _contar(sesion, Lavadero) == lavaderos_antes


def test_ac_007_duplicado_se_rechaza_sin_datos_del_otro_lavadero(cliente, sesion, reloj):
    """RF-006, E3: mismo nombre, dirección y ciudad normalizados. El detalle es AC-010 (P2)."""
    ahora = reloj.ahora()
    crear_lavadero(sesion, ahora, nombre="Lavadero Cumbre", direccion="Calle 30 # 2-15")
    crear_usuario(sesion, ahora, 700003006)
    lavaderos_antes = _contar(sesion, Lavadero)
    vinculaciones_antes = _contar(sesion, Vinculacion)

    respuesta = cliente.post(
        "/v1/lavaderos",
        headers=_tg(700003006),
        json={**DATOS_EL_SOL, "nombre": " LAVADERO  CUMBRE ", "direccion": "calle 30#2 - 15"},
    )

    assert respuesta.status_code == 409
    assert respuesta.json()["codigo"] == "lavadero_duplicado"
    assert respuesta.json()["datos"] == {}
    assert "Cumbre" not in respuesta.json()["mensaje"]
    assert _contar(sesion, Lavadero) == lavaderos_antes
    assert _contar(sesion, Vinculacion) == vinculaciones_antes


def test_ac_007_si_el_codigo_publico_aleatorio_ya_existe_se_genera_otro(
    cliente, sesion, reloj, monkeypatch
):
    """ARQ-001 sección 11: el código "LAV-XXXXXX" es único; un choque no impide el registro."""
    from app.servicios import identidad

    existente = crear_lavadero(sesion, reloj.ahora(), nombre="Lavadero Cumbre")
    crear_usuario(sesion, reloj.ahora(), 700003007)
    codigos = iter([existente.codigo_publico, "LAV-ZZZ222"])
    monkeypatch.setattr(identidad, "_codigo_publico", lambda: next(codigos))

    respuesta = cliente.post("/v1/lavaderos", headers=_tg(700003007), json=DATOS_EL_SOL)

    assert respuesta.status_code == 201
    assert sesion.get(Lavadero, respuesta.json()["id"]).codigo_publico == "LAV-ZZZ222"


# ---------------------------------------------------------------- QA: BR-018, CL-030, DEC-519, AC-031 b


@pytest.mark.parametrize("rol", ["operario", "cliente"])
def test_ac_007_c_operario_o_cliente_de_a_registra_b_y_sus_roles_en_a_no_cambian(
    cliente, sesion, reloj, rol
):
    """QA. AC-007 c, CL-030, BR-018: registrar no depende del rol elegido; quien trabaja como
    operario o cliente de A queda como administrador solo de B y conserva lo que tenía en A."""
    from app.persistencia.modelos import AsociacionCliente
    from tests.fabricas import crear_asociacion

    ahora = reloj.ahora()
    beto = crear_usuario(sesion, ahora, 700003101, nombre="Beto Pérez")
    a = crear_lavadero(sesion, ahora, nombre="Lavadero Andes", direccion="Calle 1 # 1-01")
    if rol == "operario":
        crear_vinculacion(sesion, ahora, beto.id, a.id, "operario")
    else:
        crear_asociacion(sesion, ahora, beto.id, a.id)
    beto.lavadero_elegido_id, beto.rol_elegido = a.id, rol
    sesion.flush()
    antes = _vinculaciones(sesion, beto.id)

    respuesta = cliente.post(
        "/v1/lavaderos",
        headers=_tg(700003101),
        json={**DATOS_EL_SOL, "nombre": "Lavadero Bahía", "direccion": "Carrera 23 # 45-10"},
    )

    assert respuesta.status_code == 201
    b_id = respuesta.json()["id"]
    assert _vinculaciones(sesion, beto.id) == sorted([*antes, (b_id, "administrador", "Activa")])
    if rol == "cliente":
        assert _contar(sesion, AsociacionCliente, AsociacionCliente.usuario_id == beto.id) == 1
    # DEC-524: su elección sigue en A con el mismo rol.
    sesion.refresh(beto)
    assert (beto.lavadero_elegido_id, beto.rol_elegido) == (a.id, rol)
    # RNF-001: no obtiene rol de administrador en A.
    assert (a.id, "administrador", "Activa") not in _vinculaciones(sesion, beto.id)


def test_ac_007_a_los_datos_se_guardan_sin_espacios_en_los_extremos(cliente, sesion, reloj):
    """QA. AC-007 a, DEC-519: nombre, dirección y ciudad se guardan sin espacios en los extremos."""
    crear_usuario(sesion, reloj.ahora(), 700003102)

    respuesta = cliente.post(
        "/v1/lavaderos",
        headers=_tg(700003102),
        json={
            **DATOS_EL_SOL,
            "nombre": "  Lavadero El Sol ",
            "direccion": " Calle 10 # 5-20  ",
            "ciudad": "  Manizales",
        },
    )

    assert respuesta.status_code == 201
    lavadero = sesion.get(Lavadero, respuesta.json()["id"])
    assert (lavadero.nombre, lavadero.direccion, lavadero.ciudad) == (
        "Lavadero El Sol",
        "Calle 10 # 5-20",
        "Manizales",
    )


def test_ac_007_a_la_respuesta_del_registro_no_incluye_el_codigo_publico(cliente, sesion, reloj):
    """QA. AC-007 a, DEC-523: el código público no se entrega al registrar (es RF-017, HU-007)."""
    crear_usuario(sesion, reloj.ahora(), 700003103)

    respuesta = cliente.post("/v1/lavaderos", headers=_tg(700003103), json=DATOS_EL_SOL)

    assert respuesta.status_code == 201
    lavadero = sesion.get(Lavadero, respuesta.json()["id"])
    assert "codigo_publico" not in respuesta.json()
    assert lavadero.codigo_publico not in respuesta.text


def test_ac_031_b_persona_sin_registrar_no_puede_validar_datos_del_lavadero(cliente, sesion):
    """QA. AC-031 b, BR-001: el primer paso del formulario ya exige el aviso y no guarda nada."""
    auditoria_antes = _contar(sesion, RegistroAuditoria)

    respuesta = cliente.post(
        "/v1/lavaderos/validacion", headers=_tg(700003199), json={"nombre": "Lavadero El Sol"}
    )

    assert respuesta.status_code == 403
    assert respuesta.json()["codigo"] == "aviso_requerido"
    assert _contar(sesion, RegistroAuditoria) == auditoria_antes
