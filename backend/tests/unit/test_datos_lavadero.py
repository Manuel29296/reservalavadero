"""Pruebas unitarias de las reglas puras de HU-003: normalización y datos del lavadero (BR-012).

Son la lógica nueva mínima que usa AC-007. Las pruebas de aceptación de duplicados y
validación (AC-010, AC-011, AC-083, AC-085) son P2 y P3 y las escribe el qa-tester.
"""

import pytest

from app.dominio import lavadero
from app.dominio.normalizacion import normalizar


@pytest.mark.parametrize(
    ("a", "b"),
    [
        ("Lavadero El Sol", "  lavadero  el sól "),
        ("Calle 10 # 5-20", "CALLE 10#5 - 20"),
        ("Manizales", "manizales"),
        ("Calle 10 . Sur", "calle 10.sur"),
        ("Ácido Éxito Índigo Óvalo Último", "acido exito indigo ovalo ultimo"),
    ],
)
def test_br_012_normalizar_iguala_mayusculas_tildes_y_espacios(a, b):
    assert normalizar(a) == normalizar(b)


@pytest.mark.parametrize(
    ("a", "b"),
    [
        ("Lavadero La Peña", "Lavadero La Pena"),  # la ñ es distinta de la n
        ("Cl. 10 # 5-20", "Calle 10 # 5-20"),  # no se reconocen abreviaturas
        ("Calle 10 5-20", "Calle 10 # 5-20"),  # omitir un símbolo es diferencia
    ],
)
def test_br_012_normalizar_conserva_las_diferencias_aceptadas(a, b):
    assert normalizar(a) != normalizar(b)


def test_br_012_normalizar_conserva_la_enie_en_mayuscula_y_minuscula():
    assert normalizar("PEÑA") == normalizar("peña") == "peña"


def test_br_012_datos_validos_no_tienen_errores():
    datos = {
        "nombre": "Lavadero El Sol",
        "direccion": "Calle 10 # 5-20",
        "ciudad": "Manizales",
        "telefono": "3001234567",
    }
    assert lavadero.validar_datos(datos) == []


@pytest.mark.parametrize(
    ("campo", "valor", "regla"),
    [
        ("nombre", "", lavadero.REGLA_OBLIGATORIO),
        ("direccion", "   ", lavadero.REGLA_OBLIGATORIO),
        ("ciudad", "x" * 101, lavadero.REGLA_MAXIMO_100),
        ("telefono", "300 123 4567", lavadero.REGLA_TELEFONO_10_DIGITOS),
        ("telefono", "+573001234567", lavadero.REGLA_TELEFONO_10_DIGITOS),
        ("telefono", "300123456", lavadero.REGLA_TELEFONO_10_DIGITOS),
    ],
)
def test_br_012_cada_error_indica_campo_y_regla(campo, valor, regla):
    error = lavadero.validar_campo(campo, valor)
    assert error is not None
    assert (error.campo, error.regla) == (campo, regla)


def test_br_012_cien_caracteres_se_aceptan():
    assert lavadero.validar_campo("nombre", "x" * 100) is None


def test_br_012_validacion_paso_a_paso_ignora_campos_ausentes():
    assert lavadero.validar_datos({"nombre": "Lavadero El Sol"}) == []
