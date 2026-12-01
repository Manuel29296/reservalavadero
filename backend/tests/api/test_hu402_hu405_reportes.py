"""HU-402 a HU-405 (SPEC-005 v1.4): reportes del administrador.

Datos de SPEC-005 sección 11: ahora martes 15/12/2026 12:00; R9 30/11 Finalizada (Carlos); R1 1/12
Finalizada (Carlos); R2 2/12 Moto Finalizada 15000 (Diana); R3 3/12 11:00 Polichado No asistió
(Diana); R4 4/12 Cancelada por el cliente (Carlos); R5 4/12 Polichado Cancelada por el lavadero
(Gloria); R6 14/12 Confirmada sin registro (Carlos); R7 15/12 11:30 En atención (Felipe); R8 18/12
Polichado Confirmada (Hernán); en B una Finalizada de Carlos el 2/12 (20000).
AC P1: AC-400, AC-412, AC-415, AC-416, AC-417, AC-425, AC-426, AC-429 (reporte de clientes).
Lógica P2 con prueba mínima: AC-413, AC-414, AC-418, AC-424, AC-427.
"""

import pytest

from app.dominio.opciones_menu import opciones_menu
from app.persistencia.modelos import Lavadero, Puesto, Servicio, Tarifa, TipoVehiculo
from tests.api.escenario_spec004 import bogota, dar, elegir, escenario4, tg  # noqa: F401
from tests.fabricas import crear_cliente, crear_lavadero, crear_servicio, crear_tarifa, crear_usuario, crear_vinculacion

pytestmark = pytest.mark.p1


@pytest.fixture
def datos(sesion, escenario4, reloj):
    e = escenario4
    la, ahora = e["la"], reloj.ahora()
    e["a"]["lavadero"].direccion = "Calle 10 # 5-20"
    moto = TipoVehiculo(lavadero_id=la, nombre="Moto", nombre_norm="moto", estado="Activo")
    sesion.add(moto)
    sesion.flush()
    crear_tarifa(sesion, la, e["a"]["servicio"].id, moto.id, 60, 15000)
    polichado = crear_servicio(sesion, la, "Polichado")
    crear_tarifa(sesion, la, polichado.id, e["a"]["tipo"].id, 60, 80000)
    e["carlos"].telefono = "3001234567"
    e["gloria"] = crear_cliente(sesion, ahora, 700040101, la, "Gloria Díaz")
    e["felipe"] = crear_cliente(sesion, ahora, 700040102, la, "Felipe Gil")
    e["felipe"].telefono = "3109876543"
    e["hernan"] = crear_cliente(sesion, ahora, 700040103, la, "Hernán Ruiz")
    from tests.fabricas import crear_reserva

    def con_moto(cliente, inicio, estado):
        return crear_reserva(sesion, ahora, lavadero_id=la, cliente_id=e[cliente].id, servicio_id=e["a"]["servicio"].id,
                             tipo_vehiculo_id=moto.id, puesto_id=e["a"]["puestos"][0].id, inicio=inicio, precio=15000,
                             estado=estado)

    dar(sesion, e, "carlos", bogota(11, 30, 9), estado="Finalizada")  # R9
    dar(sesion, e, "carlos", bogota(12, 1, 9), estado="Finalizada")  # R1
    con_moto("diana", bogota(12, 2, 10), "Finalizada")  # R2
    dar(sesion, e, "diana", bogota(12, 3, 11), estado="No asistió", servicio=polichado, precio=80000)  # R3
    dar(sesion, e, "carlos", bogota(12, 4, 9), estado="Cancelada")  # R4 (cliente)
    r5 = dar(sesion, e, "gloria", bogota(12, 4, 10), estado="Cancelada", servicio=polichado, precio=80000)
    r5.cancelado_por = "lavadero"
    dar(sesion, e, "carlos", bogota(12, 14, 9))  # R6
    dar(sesion, e, "felipe", bogota(12, 15, 11, 30), estado="En atención")  # R7
    dar(sesion, e, "hernan", bogota(12, 18, 9), servicio=polichado, precio=80000)  # R8
    dar(sesion, e, "carlos", bogota(12, 2, 9), lavadero="b", estado="Finalizada", precio=20000)
    sesion.flush()
    e["polichado"] = polichado
    reloj.fijar(bogota(12, 15, 12))
    return e


def _reporte(cliente, e, tipo, rango=None, quien="ana", lavadero="la"):
    return cliente.get(
        f"/v1/lavaderos/{e[lavadero]}/reportes/{tipo}", params={"rango": rango} if rango else None, headers=tg(e[quien])
    )


def _lineas(respuesta) -> list[str]:
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()["texto"].splitlines()


def test_ac_412_estados_con_el_mes_actual(cliente, datos):
    lineas = _lineas(_reporte(cliente, datos, "estados"))
    assert lineas == [
        "📊 Reservas por estado", "Rango: 01/12/2026 a 31/12/2026",
        "Confirmada: 1", "Confirmada sin atención registrada: 1", "En atención: 1", "Finalizada: 2", "No asistió: 1",
        "Cancelada por el cliente: 1", "Cancelada por el lavadero: 1", "Total Canceladas: 2",
    ]
    assert not any(n in "\n".join(lineas) for n in ("Carlos", "3001234567"))


def test_ac_413_rango_explicito_con_bordes(cliente, datos):
    lineas = _lineas(_reporte(cliente, datos, "estados", "30/11/2026 01/12/2026"))
    assert "Finalizada: 2" in lineas and "Confirmada: 0" in lineas


@pytest.mark.parametrize(
    ("rango", "motivo"),
    [
        ("31/12/2026 01/12/2026", "la fecha inicial es posterior a la final"),
        ("32/12/2026 31/12/2026", "fecha mal escrita; use DD/MM/AAAA"),
        ("01/12/2026", "se requieren dos fechas, inicial y final"),
        ("01/12/2026 01/01/2027", "el rango máximo es de 31 días"),
    ],
)
def test_ac_414_ac_424_rango_invalido(cliente, datos, rango, motivo):
    respuesta = _reporte(cliente, datos, "estados", rango)
    assert (respuesta.status_code, respuesta.json()["datos"]["motivo"]) == (422, motivo)


@pytest.mark.parametrize("tipo", ["estados", "ingresos", "servicios"])
def test_ac_414_d_sin_reservas_en_el_rango(cliente, datos, tipo):
    assert _lineas(_reporte(cliente, datos, tipo, "05/01/2027 06/01/2027"))[0] == "No hay reservas en el rango."


def test_ac_415_valor_de_servicios_finalizados(cliente, sesion, datos):
    tarifa = sesion.query(Tarifa).filter_by(lavadero_id=datos["la"], servicio_id=datos["a"]["servicio"].id,
                                            tipo_vehiculo_id=datos["a"]["tipo"].id).one()
    tarifa.precio = 35000
    sesion.flush()
    assert _lineas(_reporte(cliente, datos, "ingresos")) == [
        "💲 Valor de servicios finalizados (informativo)", "Rango: 01/12/2026 a 31/12/2026", "$ 45.000"
    ]


def test_ac_416_servicios_mas_pedidos(cliente, sesion, datos):
    sesion.get(Servicio, datos["polichado"].id).estado = "Inactivo"
    sesion.flush()
    assert _lineas(_reporte(cliente, datos, "servicios"))[2:] == ["Lavado básico: 4", "Polichado: 2"]
    assert _lineas(_reporte(cliente, datos, "servicios", "02/12/2026 03/12/2026"))[2:] == ["Lavado básico: 1", "Polichado: 1"]


def test_ac_417_ocupacion_por_dia(cliente, datos):
    assert _lineas(_reporte(cliente, datos, "ocupacion", "03/12/2026 05/12/2026"))[2:] == [
        "03/12/2026: 6 %", "04/12/2026: 0 %", "05/12/2026: cerrado"
    ]


def test_ac_418_configuracion_vigente_al_consultar(cliente, sesion, datos):
    sesion.get(Puesto, datos["a"]["puestos"][1].id).estado = "Inactivo"
    sesion.flush()
    assert _lineas(_reporte(cliente, datos, "ocupacion", "01/12/2026 01/12/2026"))[2:] == ["01/12/2026: 11 %"]


def test_ac_424_a_31_lineas(cliente, datos):
    assert len(_lineas(_reporte(cliente, datos, "ocupacion", "01/12/2026 31/12/2026"))) == 2 + 31


def test_ac_426_lista_de_clientes(cliente, datos):
    respuesta = _reporte(cliente, datos, "clientes")
    lineas = _lineas(respuesta)
    assert lineas[:2] == ["👥 Clientes", "Rango: 01/12/2026 a 31/12/2026"]
    assert lineas[2:] == [
        "1) Carlos Mejía, 3001234567: Finalizadas 1, No asistió 0, canceladas por el cliente 1, valor $ 30.000",
        "2) Diana López, sin teléfono: Finalizadas 1, No asistió 1, canceladas por el cliente 0, valor $ 15.000",
        "3) Felipe Gil, 3109876543: Finalizadas 0, No asistió 0, canceladas por el cliente 0, valor $ 0",
        "4) Hernán Ruiz, sin teléfono: Finalizadas 0, No asistió 0, canceladas por el cliente 0, valor $ 0",
    ]
    assert [c["nombre"] for c in respuesta.json()["clientes"]][:2] == ["Carlos Mejía", "Diana López"]
    assert respuesta.json()["hay_mas"] is False


def test_ac_427_tope_de_20_y_sin_clientes(cliente, sesion, datos, reloj):
    ahora = reloj.ahora()
    f = crear_lavadero(sesion, ahora, nombre="Lavadero F", direccion="Calle 99 # 1-01")
    fabio = crear_usuario(sesion, ahora, 700040150, nombre="Fabio Ríos")
    crear_vinculacion(sesion, ahora, fabio.id, f.id, "administrador")
    elegir(sesion, fabio, f.id, "administrador")
    from tests.fabricas import crear_puesto, crear_reserva, crear_tipo_vehiculo

    tipo, serv = crear_tipo_vehiculo(sesion, f.id, "Automóvil"), crear_servicio(sesion, f.id, "Lavado básico")
    crear_tarifa(sesion, f.id, serv.id, tipo.id, 60, 30000)
    puestos = [crear_puesto(sesion, ahora, f.id, f"P{i}") for i in range(3)]
    for i in range(1, 22):
        c = crear_cliente(sesion, ahora, 700040150 + i, f.id, f"Cliente{i:02d}")
        crear_reserva(sesion, ahora, lavadero_id=f.id, cliente_id=c.id, servicio_id=serv.id, tipo_vehiculo_id=tipo.id,
                      puesto_id=puestos[i % 3].id, inicio=bogota(12, 1 + i // 3, 9), estado="Finalizada")
    datos["fabio"], datos["lf"] = fabio, f.id

    respuesta = _reporte(cliente, datos, "clientes", quien="fabio", lavadero="lf")
    lineas = _lineas(respuesta)
    assert lineas[2].startswith("1) Cliente01") and lineas[21].startswith("20) Cliente20")
    assert lineas[-1] == "Hay más clientes que no se muestran (máximo 20)."
    vacio = _lineas(_reporte(cliente, datos, "clientes", "05/01/2027 06/01/2027", quien="fabio", lavadero="lf"))
    assert vacio == ["👥 No hay clientes con reservas no Canceladas entre el 05/01/2027 y el 06/01/2027."]


@pytest.mark.parametrize("quien", ["beto", "carlos", "bruno"])
@pytest.mark.parametrize("tipo", ["estados", "clientes"])
def test_ac_400_ac_429_otros_no_reciben_reportes(cliente, datos, quien, tipo):
    respuesta = _reporte(cliente, datos, tipo, quien=quien)
    assert (respuesta.status_code, respuesta.json()["datos"]) == (403, {})
    assert "Carlos" not in respuesta.text


@pytest.mark.parametrize("tipo", ["estados", "clientes"])
def test_ac_400_e_ac_429_e_persona_sin_rol_no_recibe_reportes(cliente, sesion, datos, reloj, tipo):
    """AC-400 e y AC-429 e: una persona sin rol se rechaza con 403 y sin datos (datos ficticios)."""
    datos["sin_rol"] = crear_usuario(sesion, reloj.ahora(), 700040199, nombre="Persona Sin Rol")
    respuesta = _reporte(cliente, datos, tipo, quien="sin_rol")
    assert (respuesta.status_code, respuesta.json()["datos"]) == (403, {})
    assert "Carlos" not in respuesta.text


def test_ac_400_c_ana_con_rol_cliente(cliente, sesion, datos, reloj):
    from tests.fabricas import crear_asociacion

    crear_asociacion(sesion, reloj.ahora(), datos["ana"].id, datos["la"])
    elegir(sesion, datos["ana"], datos["la"], "cliente")
    assert _reporte(cliente, datos, "estados").json()["codigo"] == "requiere_rol_administrador"


def test_ac_400_f_reportes_solo_en_el_menu_del_administrador():
    assert "reportes" in opciones_menu("administrador", 1)
    assert "reportes" not in opciones_menu("cliente", 1) and "reportes" not in opciones_menu("operario", 1)


@pytest.mark.parametrize("tipo", ["estados", "ingresos", "servicios", "ocupacion", "clientes"])
def test_ac_425_lavadero_no_activo(cliente, sesion, datos, tipo):
    sesion.get(Lavadero, datos["la"]).estado = "En configuración"
    sesion.flush()
    respuesta = _reporte(cliente, datos, tipo)
    assert (respuesta.status_code, respuesta.json()["codigo"]) == (409, "lavadero_no_activo")
    assert respuesta.json()["mensaje"] == "Los reportes están disponibles cuando el lavadero esté Activo."


def test_tipo_de_reporte_invalido_despues_de_la_guardia(cliente, datos):
    assert _reporte(cliente, datos, "ventas").status_code == 404
    assert _reporte(cliente, datos, "ventas", quien="beto").status_code == 403
