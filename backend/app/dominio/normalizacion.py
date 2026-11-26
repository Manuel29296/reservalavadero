"""Normalización de textos para detectar duplicados (BR-012, DEC-011, DEC-018, DEC-021; ARQ-001 sección 11).

Regla pura, sin base de datos. Se usa siempre la misma función para calcular las
columnas *_norm, que tienen índice único en la base (ADR-010).
"""

import re
import unicodedata

_TILDE_DE_LA_ENIE = "̃"  # la "ñ" se descompone en "n" + este signo
_ESPACIOS = re.compile(r"\s+")
_ESPACIOS_ALREDEDOR_DE_SIMBOLOS = re.compile(r" ?([#.\-]) ?")


# BR-012: comparación sin mayúsculas, sin tildes, sin espacios repetidos ni de los extremos,
# sin espacios alrededor de "#", "-" y "."; la ñ es distinta de la n; no reconoce abreviaturas.
def normalizar(texto: str) -> str:
    descompuesto = unicodedata.normalize("NFD", texto.lower())
    letras: list[str] = []
    for caracter in descompuesto:
        if unicodedata.combining(caracter):
            # BR-012 (DEC-021): se quitan las tildes, salvo la de la ñ.
            if caracter == _TILDE_DE_LA_ENIE and letras and letras[-1] == "n":
                letras.append(caracter)
            continue
        letras.append(caracter)
    resultado = unicodedata.normalize("NFC", "".join(letras))
    resultado = _ESPACIOS.sub(" ", resultado).strip()
    return _ESPACIOS_ALREDEDOR_DE_SIMBOLOS.sub(r"\1", resultado)
