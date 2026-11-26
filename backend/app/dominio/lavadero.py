"""Datos del lavadero (BR-012, DEC-006, DEC-012, DEC-021, DEC-022). Regla pura, sin base de datos.

Cada problema se informa con el campo y la regla que no cumple (RF-006), para que el bot
lo traduzca a un texto y vuelva a pedir ese dato.
"""

import re
from dataclasses import dataclass

CAMPOS = ("nombre", "direccion", "ciudad", "telefono")
LARGO_MAXIMO = 100  # BR-012: nombre, dirección y ciudad (DEC-021, DEC-022)
_TELEFONO = re.compile(r"[0-9]{10}")

NOMBRES_CAMPO = {
    "nombre": "el nombre",
    "direccion": "la dirección",
    "ciudad": "la ciudad",
    "telefono": "el teléfono",
}

# Reglas que no se cumplen (códigos estables que el bot traduce).
REGLA_OBLIGATORIO = "obligatorio"
REGLA_MAXIMO_100 = "maximo_100"
REGLA_TELEFONO_10_DIGITOS = "telefono_10_digitos"


@dataclass(frozen=True)
class ErrorCampo:
    campo: str
    regla: str
    mensaje: str


def limpiar(valor: str) -> str:
    """Quita los espacios de los extremos. Así se guarda el dato (DEC-519)."""
    return valor.strip()


# BR-012, RF-006
def validar_campo(campo: str, valor: str) -> ErrorCampo | None:
    if campo not in CAMPOS:
        raise ValueError(f"Campo desconocido: {campo}")
    nombre = NOMBRES_CAMPO[campo]
    # BR-012: un valor vacío o con solo espacios cuenta como faltante.
    if not valor.strip():
        return ErrorCampo(campo, REGLA_OBLIGATORIO, f"Falta {nombre}.")
    if campo == "telefono":
        # BR-012 (DEC-012): solo dígitos, exactamente 10. No se quitan espacios ni guiones.
        if not _TELEFONO.fullmatch(valor):
            return ErrorCampo(
                campo,
                REGLA_TELEFONO_10_DIGITOS,
                "El teléfono debe tener solo dígitos, exactamente 10.",
            )
        return None
    # BR-012 (DEC-021, DEC-022): máximo 100 caracteres.
    if len(limpiar(valor)) > LARGO_MAXIMO:
        return ErrorCampo(
            campo,
            REGLA_MAXIMO_100,
            f"{nombre[0].upper()}{nombre[1:]} debe tener máximo {LARGO_MAXIMO} caracteres.",
        )
    return None


def validar_datos(datos: dict[str, str | None]) -> list[ErrorCampo]:
    """Valida los campos presentes (validación paso a paso). Un campo ausente no se valida."""
    errores = []
    for campo in CAMPOS:
        valor = datos.get(campo)
        if valor is None:
            continue
        error = validar_campo(campo, valor)
        if error:
            errores.append(error)
    return errores
