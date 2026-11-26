"""HU-002 (SPEC-001 v1.4): asociarse como cliente a lavaderos Activos.

AC P1 verificados en la API: AC-006 a, b y c, y AC-026 a, b y c.
Los mensajes que ve la persona se prueban en bot/tests/test_lavadero.py.
Datos ficticios; ids de Telegram de la serie 7000020xx.
"""

import pytest
from sqlalchemy import func, select

from app.persistencia.modelos import AsociacionCliente, Vinculacion
from tests.fabricas import crear_asociacion, crear_lavadero, crear_usuario, crear_vinculacion

pytestmark = pytest.mark.p1

OPCIONES_SOLO_ADMINISTRADOR = {
    "generar_codigo",
    "consultar_codigos",
    "anular_codigo",
    "ver_operarios",
    "desvincular_operario",
    "ver_enlace",
}


def _tg(telegram_id: int) -> dict[str, str]:
    return {"X-Telegram-Id": str(telegram_id)}


def _asociaciones(sesion, usuario_id: int, lavadero_id: int | None = None) -> int:
    condiciones = [AsociacionCliente.usuario_id == usuario_id]
    if lavadero_id is not None:
        condiciones.append(AsociacionCliente.lavadero_id == lavadero_id)
    return sesion.scalar(select(func.count()).select_from(AsociacionCliente).where(*condiciones))


# ---------------------------------------------------------------- AC-006


@pytest.mark.parametrize("entrada", ["enlace", "codigo", "lista"])
def test_ac_006_a_usuario_registrado_queda_cliente_de_a_sin_permisos_de_trabajo(
    cliente, sesion, reloj, entrada
):
    ahora = reloj.ahora()
    a = crear_lavadero(sesion, ahora, nombre="Lavadero El Sol", estado="Activo")
    carlos = crear_usuario(sesion, ahora, 700002001, nombre="Carlos Mejía")
    cuerpo = {
        # El enlace https://t.me/<bot>?start=LAV-XXXXXX llega al bot como /start LAV-XXXXXX.
        "enlace": {"codigo_publico": a.codigo_publico},
        # Código escrito a mano: se acepta en minúsculas y con espacios en los extremos (DEC-521).
        "codigo": {"codigo_publico": f"  {a.codigo_publico.lower()} "},
        "lista": {"lavadero_id": a.id},
    }[entrada]

    respuesta = cliente.post("/v1/asociaciones", headers=_tg(700002001), json=cuerpo)

    assert respuesta.status_code == 201
    cuerpo_respuesta = respuesta.json()
    assert cuerpo_respuesta["ya_asociado"] is False
    assert cuerpo_respuesta["lavadero"] == {"id": a.id, "nombre": "Lavadero El Sol"}
    assert _asociaciones(sesion, carlos.id, a.id) == 1
    # RF-004: no obtiene permisos de administrador ni de operario.
    assert sesion.scalar(
        select(func.count()).select_from(Vinculacion).where(Vinculacion.usuario_id == carlos.id)
    ) == 0
    yo = cuerpo_respuesta["yo"]
    assert yo["roles"] == [{"lavadero_id": a.id, "lavadero_nombre": "Lavadero El Sol", "rol": "cliente"}]
    assert yo["eleccion"]["rol"] == "cliente"  # DEC-505: su única opción queda elegida
    assert not OPCIONES_SOLO_ADMINISTRADOR & set(yo["opciones"])


def test_ac_006_b_cliente_ya_asociado_sigue_con_una_sola_asociacion_y_se_le_informa(
    cliente, sesion, reloj
):
    ahora = reloj.ahora()
    a = crear_lavadero(sesion, ahora, nombre="Lavadero El Sol", estado="Activo")
    carlos = crear_usuario(sesion, ahora, 700002002, nombre="Carlos Mejía")
    crear_asociacion(sesion, ahora, carlos.id, a.id)

    respuesta = cliente.post(
        "/v1/asociaciones", headers=_tg(700002002), json={"codigo_publico": a.codigo_publico}
    )

    assert respuesta.status_code == 200
    assert respuesta.json()["ya_asociado"] is True
    assert _asociaciones(sesion, carlos.id, a.id) == 1


def test_ac_006_c_operario_de_a_queda_cliente_de_a_y_su_vinculacion_sigue_activa(
    cliente, sesion, reloj
):
    ahora = reloj.ahora()
    a = crear_lavadero(sesion, ahora, nombre="Lavadero El Sol", estado="Activo")
    beto = crear_usuario(sesion, ahora, 700002003, nombre="Beto Pérez")
    vinculacion = crear_vinculacion(sesion, ahora, beto.id, a.id, "operario")

    respuesta = cliente.post(
        "/v1/asociaciones", headers=_tg(700002003), json={"codigo_publico": a.codigo_publico}
    )

    assert respuesta.status_code == 201
    assert _asociaciones(sesion, beto.id, a.id) == 1
    sesion.refresh(vinculacion)
    assert (vinculacion.rol, vinculacion.estado) == ("operario", "Activa")
    roles = {(r["lavadero_id"], r["rol"]) for r in respuesta.json()["yo"]["roles"]}
    assert roles == {(a.id, "operario"), (a.id, "cliente")}


def test_ac_006_asociarse_a_otro_lavadero_conserva_las_asociaciones_anteriores(
    cliente, sesion, reloj
):
    """RF-004, DEC-013 (A6): queda como cliente de ambos."""
    ahora = reloj.ahora()
    a = crear_lavadero(sesion, ahora, nombre="Lavadero El Sol", direccion="Calle 1 # 1-01")
    c = crear_lavadero(sesion, ahora, nombre="Lavadero Estrella", direccion="Calle 3 # 3-03")
    carlos = crear_usuario(sesion, ahora, 700002004)
    crear_asociacion(sesion, ahora, carlos.id, a.id)

    respuesta = cliente.post("/v1/asociaciones", headers=_tg(700002004), json={"lavadero_id": c.id})

    assert respuesta.status_code == 201
    assert _asociaciones(sesion, carlos.id) == 2


# ---------------------------------------------------------------- AC-026


def test_ac_026_a_la_lista_muestra_lavaderos_activos_y_no_los_en_configuracion(
    cliente, sesion, reloj
):
    ahora = reloj.ahora()
    a = crear_lavadero(sesion, ahora, nombre="Lavadero El Sol", direccion="Calle 1 # 1-01")
    b = crear_lavadero(
        sesion, ahora, nombre="Lavadero Bahía", direccion="Calle 2 # 2-02", estado="En configuración"
    )
    crear_usuario(sesion, ahora, 700002005)

    respuesta = cliente.get("/v1/lavaderos/activos", headers=_tg(700002005))

    assert respuesta.status_code == 200
    ids = [lav["id"] for lav in respuesta.json()]
    assert a.id in ids
    assert b.id not in ids
    assert {"id": a.id, "nombre": "Lavadero El Sol"} in respuesta.json()


@pytest.mark.parametrize("entrada", ["enlace", "lista"])
def test_ac_026_b_lavadero_en_configuracion_no_asocia_e_informa_no_disponible(
    cliente, sesion, reloj, entrada
):
    ahora = reloj.ahora()
    b = crear_lavadero(sesion, ahora, nombre="Lavadero Bahía", estado="En configuración")
    carlos = crear_usuario(sesion, ahora, 700002006)
    cuerpo = {"codigo_publico": b.codigo_publico} if entrada == "enlace" else {"lavadero_id": b.id}

    respuesta = cliente.post("/v1/asociaciones", headers=_tg(700002006), json=cuerpo)

    assert respuesta.status_code == 409
    assert respuesta.json()["codigo"] == "lavadero_no_disponible"
    assert "Bahía" not in respuesta.json()["mensaje"]
    assert _asociaciones(sesion, carlos.id) == 0


def test_ac_026_c_enlace_inexistente_no_asocia_e_informa_no_valido_sin_otros_lavaderos(
    cliente, sesion, reloj
):
    ahora = reloj.ahora()
    crear_lavadero(sesion, ahora, nombre="Lavadero El Sol", estado="Activo")
    carlos = crear_usuario(sesion, ahora, 700002007)

    respuesta = cliente.post(
        "/v1/asociaciones", headers=_tg(700002007), json={"codigo_publico": "LAV-NOEXISTE"}
    )

    assert respuesta.status_code == 409
    cuerpo = respuesta.json()
    assert cuerpo["codigo"] == "codigo_lavadero_invalido"
    assert cuerpo["datos"] == {}
    assert "El Sol" not in cuerpo["mensaje"]
    assert _asociaciones(sesion, carlos.id) == 0


@pytest.mark.parametrize(
    "cuerpo",
    [{}, {"codigo_publico": "LAV-ABC234", "lavadero_id": 1}],
    ids=["ninguno", "ambos"],
)
def test_ac_006_la_solicitud_lleva_el_codigo_o_el_lavadero_de_la_lista(cliente, sesion, reloj, cuerpo):
    crear_usuario(sesion, reloj.ahora(), 700002008)
    respuesta = cliente.post("/v1/asociaciones", headers=_tg(700002008), json=cuerpo)
    assert respuesta.status_code == 422


# ---------------------------------------------------------------- QA: permisos y separación (RNF-001)


def test_ac_006_a_cliente_asociado_es_rechazado_por_la_guardia_de_administrador_y_de_operario(
    cliente, sesion, reloj
):
    """QA. AC-006 a, RNF-001, BR-002: después de asociarse, la guardia del backend no le
    autoriza ninguna operación de administrador ni de operario en ese lavadero."""
    from app.api.errores import ErrorDominio
    from app.servicios import permisos

    ahora = reloj.ahora()
    a = crear_lavadero(sesion, ahora, nombre="Lavadero El Sol", estado="Activo")
    carlos = crear_usuario(sesion, ahora, 700002101, nombre="Carlos Mejía")
    respuesta = cliente.post(
        "/v1/asociaciones", headers=_tg(700002101), json={"codigo_publico": a.codigo_publico}
    )
    assert respuesta.status_code == 201
    sesion.refresh(carlos)

    for rol in ("administrador", "operario"):
        with pytest.raises(ErrorDominio) as rechazo:
            permisos.autorizar(sesion, carlos, a.id, rol)
        assert (rechazo.value.estado_http, rechazo.value.codigo) == (403, "sin_permiso")


def test_ac_006_c_asociarse_no_cambia_la_eleccion_de_operario(cliente, sesion, reloj):
    """QA. AC-006 c, DEC-013, DEC-524: Beto sigue trabajando como operario de A tras asociarse."""
    ahora = reloj.ahora()
    a = crear_lavadero(sesion, ahora, nombre="Lavadero El Sol", estado="Activo")
    beto = crear_usuario(sesion, ahora, 700002102, nombre="Beto Pérez")
    crear_vinculacion(sesion, ahora, beto.id, a.id, "operario")
    beto.lavadero_elegido_id, beto.rol_elegido = a.id, "operario"
    sesion.flush()

    respuesta = cliente.post(
        "/v1/asociaciones", headers=_tg(700002102), json={"codigo_publico": a.codigo_publico}
    )

    assert respuesta.status_code == 201
    eleccion = respuesta.json()["yo"]["eleccion"]
    assert (eleccion["lavadero_id"], eleccion["rol"]) == (a.id, "operario")


def test_ac_026_a_la_lista_solo_entrega_id_y_nombre_de_lavaderos_activos(cliente, sesion, reloj):
    """QA. AC-026 a, BR-002, BR-016: la lista no expone código público, teléfono ni dirección,
    y el administrador de un lavadero En configuración tampoco lo ve en ella."""
    ahora = reloj.ahora()
    a = crear_lavadero(sesion, ahora, nombre="Lavadero El Sol", direccion="Calle 1 # 1-01")
    b = crear_lavadero(
        sesion, ahora, nombre="Lavadero Bahía", direccion="Calle 2 # 2-02", estado="En configuración"
    )
    bruno = crear_usuario(sesion, ahora, 700002103, nombre="Bruno Toro")
    crear_vinculacion(sesion, ahora, bruno.id, b.id, "administrador")

    respuesta = cliente.get("/v1/lavaderos/activos", headers=_tg(700002103))

    assert respuesta.status_code == 200
    lista = respuesta.json()
    assert all(set(lav) == {"id", "nombre"} for lav in lista)
    assert {"id": a.id, "nombre": "Lavadero El Sol"} in lista
    assert b.id not in [lav["id"] for lav in lista]
    assert a.codigo_publico not in respuesta.text and b.codigo_publico not in respuesta.text


def test_ac_026_b_el_administrador_de_b_en_configuracion_tampoco_se_asocia_como_cliente(
    cliente, sesion, reloj
):
    """QA. AC-026 b, BR-016: el estado En configuración impide toda asociación, también la de
    su propio administrador (BR-018 no lo exceptúa); su vinculación sigue igual."""
    ahora = reloj.ahora()
    b = crear_lavadero(sesion, ahora, nombre="Lavadero Bahía", estado="En configuración")
    bruno = crear_usuario(sesion, ahora, 700002104, nombre="Bruno Toro")
    vinculacion = crear_vinculacion(sesion, ahora, bruno.id, b.id, "administrador")

    respuesta = cliente.post(
        "/v1/asociaciones", headers=_tg(700002104), json={"codigo_publico": b.codigo_publico}
    )

    assert respuesta.status_code == 409
    assert respuesta.json()["codigo"] == "lavadero_no_disponible"
    assert _asociaciones(sesion, bruno.id) == 0
    sesion.refresh(vinculacion)
    assert (vinculacion.rol, vinculacion.estado) == ("administrador", "Activa")


def test_ac_026_c_lavadero_de_la_lista_que_no_existe_no_asocia_ni_revela_datos(cliente, sesion, reloj):
    """QA. AC-026 c, DEC-522: un id inexistente (botón viejo) responde igual que uno no disponible."""
    ahora = reloj.ahora()
    a = crear_lavadero(sesion, ahora, nombre="Lavadero El Sol", estado="Activo")
    carlos = crear_usuario(sesion, ahora, 700002105)

    respuesta = cliente.post(
        "/v1/asociaciones", headers=_tg(700002105), json={"lavadero_id": a.id + 100000}
    )

    assert respuesta.status_code == 409
    assert respuesta.json() == {
        "codigo": "lavadero_no_disponible",
        "mensaje": "El lavadero no está disponible.",
        "datos": {},
    }
    assert _asociaciones(sesion, carlos.id) == 0


@pytest.mark.parametrize("codigo", ["LAV-ZZZZZZ", "lav-noexiste", "", "   "])
def test_ac_026_c_codigos_que_no_corresponden_a_ningun_lavadero_no_asocian(
    cliente, sesion, reloj, codigo
):
    """QA. AC-026 c, CL-021: cualquier código que no corresponde a un lavadero se rechaza
    como no válido y la respuesta no incluye datos de los lavaderos existentes."""
    ahora = reloj.ahora()
    a = crear_lavadero(sesion, ahora, nombre="Lavadero El Sol", estado="Activo")
    carlos = crear_usuario(sesion, ahora, 700002106)

    respuesta = cliente.post(
        "/v1/asociaciones", headers=_tg(700002106), json={"codigo_publico": codigo}
    )

    assert respuesta.status_code == 409
    assert respuesta.json()["codigo"] == "codigo_lavadero_invalido"
    assert "El Sol" not in respuesta.text and a.codigo_publico not in respuesta.text
    assert _asociaciones(sesion, carlos.id) == 0


def test_ac_031_b_persona_sin_registrar_no_recibe_la_lista_de_lavaderos(cliente, sesion, reloj):
    """QA. AC-031 b, BR-001: la lista para asociarse también exige haber aceptado el aviso."""
    crear_lavadero(sesion, reloj.ahora(), nombre="Lavadero El Sol", estado="Activo")

    respuesta = cliente.get("/v1/lavaderos/activos", headers=_tg(700002199))

    assert respuesta.status_code == 403
    assert respuesta.json()["codigo"] == "aviso_requerido"
    assert "El Sol" not in respuesta.text
