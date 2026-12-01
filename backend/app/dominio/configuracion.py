"""Reglas puras de la configuración del lavadero (SPEC-002). Sin base de datos.

Cada problema se informa con el campo, la regla que no cumple y un mensaje (E2 de SPEC-002),
para que el bot lo traduzca a un texto y vuelva a pedir ese dato.
Las reglas que dependen de reservas (BR-103 aplicada a reservas y BR-107) viven en
app/dominio/disponibilidad.py (COMP-005, ARQ-001 12E).
"""

from dataclasses import dataclass
from datetime import time

DIAS_SEMANA = 7  # 0 lunes a 6 domingo (ARQ-001 12A, horario_dia)

# Reglas que no se cumplen (códigos estables que el bot traduce).
REGLA_DIA_INVALIDO = "dia_invalido"
REGLA_DIA_REPETIDO = "dia_repetido"
REGLA_APERTURA_ANTES_DE_CIERRE = "apertura_antes_de_cierre"


class DatoInvalido(Exception):
    """E2: dato inválido, faltante o fuera de los límites. No se cambia nada."""

    def __init__(self, campo: str, regla: str, mensaje: str, **datos: object):
        super().__init__(regla)
        self.campo = campo
        self.regla = regla
        self.mensaje = mensaje
        self.datos = datos


@dataclass(frozen=True)
class Tramo:
    """BR-103: un solo tramo por día, de la apertura al cierre."""

    apertura: time
    cierre: time


# ---------------------------------------------------------------- horario (HU-100)


# RF-101, BR-103, DEC-101, AC-116 a y b
def validar_horario(dias: list[tuple[int, time, time]]) -> dict[int, Tramo]:
    """Recibe (día, apertura, cierre) de los días que atienden. Los días ausentes son cerrados.

    Rechaza un día fuera de 0 a 6, un día repetido (a lo sumo un tramo por día) y un tramo
    con la apertura igual o posterior al cierre (AC-116 b).
    """
    horario: dict[int, Tramo] = {}
    for dia, apertura, cierre in dias:
        if not 0 <= dia < DIAS_SEMANA:
            raise DatoInvalido(
                "dia_semana", REGLA_DIA_INVALIDO, "El día debe ir de 0 (lunes) a 6 (domingo).",
                dia_semana=dia,
            )
        if dia in horario:
            # BR-103: a lo sumo un tramo por día.
            raise DatoInvalido(
                "dia_semana", REGLA_DIA_REPETIDO, "Cada día tiene a lo sumo un tramo.",
                dia_semana=dia,
            )
        if apertura >= cierre:
            # AC-116 b: apertura 17:00 y cierre 8:00, o cierre igual a la apertura.
            raise DatoInvalido(
                "cierre",
                REGLA_APERTURA_ANTES_DE_CIERRE,
                "La hora de cierre debe ser posterior a la de apertura.",
                dia_semana=dia,
            )
        horario[dia] = Tramo(apertura, cierre)
    return horario


# ---------------------------------------------------------------- nombres (HU-101, HU-102)

LARGO_MAXIMO_NOMBRE = 100  # BR-108, DEC-109
REGLA_OBLIGATORIO = "obligatorio"
REGLA_MAXIMO_100 = "maximo_100"


# BR-108: el nombre no puede estar vacío ni tener solo espacios, y tiene máximo 100 caracteres.
# El duplicado (comparado como en DEC-011) lo detecta el índice único de nombre_norm (ADR-010).
def validar_nombre(nombre: str) -> str:
    limpio = nombre.strip()
    if not limpio:
        raise DatoInvalido("nombre", REGLA_OBLIGATORIO, "Falta el nombre.")
    if len(limpio) > LARGO_MAXIMO_NOMBRE:
        raise DatoInvalido(
            "nombre", REGLA_MAXIMO_100, f"El nombre debe tener máximo {LARGO_MAXIMO_NOMBRE} caracteres."
        )
    return limpio


# BR-102, DEC-102: la capacidad real es el número de puestos Activos; un Inactivo no cuenta.
def capacidad(estados_de_puestos: list[str]) -> int:
    return sum(1 for estado in estados_de_puestos if estado == "Activo")



# ---------------------------------------------------------------- duración y tarifa (HU-102)

REGLA_ENTERO_MAYOR_QUE_CERO = "entero_mayor_que_cero"
_MENSAJES_ENTERO = {
    "duracion_min": "La duración debe ser un número entero de minutos mayor que cero.",
    "precio": "La tarifa debe ser un valor entero en pesos mayor que cero.",
}


def _entero(valor: object) -> int | None:
    """Entero exacto: un int (no bool) o un texto de solo dígitos (con signo menos opcional).
    Decimales ("1,5", 45.5) y textos no numéricos no son enteros (CL-104)."""
    if isinstance(valor, bool):
        return None
    if isinstance(valor, int):
        return valor
    if isinstance(valor, str):
        texto = valor.strip()
        cuerpo = texto[1:] if texto.startswith("-") else texto
        if cuerpo.isascii() and cuerpo.isdigit():
            return int(texto)
    return None


# RF-105, RF-106, BR-104, DEC-103, DEC-104, AC-119 b, CL-104
def validar_entero_positivo(campo: str, valor: object) -> int:
    numero = _entero(valor)
    if numero is None or numero <= 0:
        raise DatoInvalido(campo, REGLA_ENTERO_MAYOR_QUE_CERO, _MENSAJES_ENTERO[campo])
    return numero


# BR-104, RF-106, AC-119 c: la combinación se ofrece solo si tiene duración y tarifa definidas
# y el servicio y el tipo de vehículo están Activos.
def combinacion_ofrecida(servicio_estado: str, tipo_estado: str, tiene_tarifa: bool) -> bool:
    return tiene_tarifa and servicio_estado == "Activo" and tipo_estado == "Activo"



# ---------------------------------------------------------------- parámetros de reserva (HU-103)

REGLA_NO_ENTERO = "no_entero"
REGLA_FUERA_DE_LIMITE = "fuera_de_limite"
INTERVALOS_PERMITIDOS = (15, 30, 60)  # BR-106, DEC-107

# BR-106, DEC-108: (mínimo, máximo, valor inicial) de cada parámetro entero.
LIMITES_PARAMETROS: dict[str, tuple[int, int, int]] = {
    "anticipacion_h": (0, 24, 1),
    "horizonte_d": (1, 90, 30),
    "plazo_h": (0, 48, 2),
    "max_reservas_activas": (1, 10, 3),
}
PARAMETROS = ("intervalo_min", *LIMITES_PARAMETROS)  # los cinco de BR-106, en este orden


# RF-107, BR-106, DEC-111, AC-121 b a g, CL-104: enteros dentro de sus límites; el intervalo
# solo puede ser 15, 30 o 60. "1,5" o 2.5 no son enteros.
def validar_parametro(nombre: str, valor: object) -> int:
    numero = _entero(valor)
    if numero is None:
        raise DatoInvalido(nombre, REGLA_NO_ENTERO, "El valor debe ser un número entero.")
    if nombre == "intervalo_min":
        if numero not in INTERVALOS_PERMITIDOS:
            raise DatoInvalido(
                nombre, REGLA_FUERA_DE_LIMITE, "El intervalo debe ser de 15, 30 o 60 minutos.",
                permitidos=list(INTERVALOS_PERMITIDOS),
            )
        return numero
    minimo, maximo, _ = LIMITES_PARAMETROS[nombre]
    if not minimo <= numero <= maximo:
        raise DatoInvalido(
            nombre, REGLA_FUERA_DE_LIMITE, f"El valor debe estar entre {minimo} y {maximo}.",
            minimo=minimo, maximo=maximo,
        )
    return numero



# ---------------------------------------------------------------- activación (HU-104)

FALTA_PUESTO = "puesto_activo"
FALTA_DIA = "dia_atencion"
FALTA_TIPO = "tipo_vehiculo_activo"
FALTA_SERVICIO = "servicio_activo"
FALTA_COMBINACION = "combinacion_ofrecida"


# RF-108, BR-105, DEC-100, AC-113, AC-127, CL-102: lo que falta para activar. Solo cuentan los
# elementos Activos, aunque existan Inactivos. La combinación (duración y tarifa para un servicio
# y un tipo Activos) solo se pide cuando ya hay servicio y tipo Activos, para no repetir lo mismo.
def faltantes_activacion(
    puestos_activos: int, dias_atencion: int, tipos_activos: int, servicios_activos: int, combinaciones_ofrecidas: int
) -> list[str]:
    faltantes = []
    if puestos_activos == 0:
        faltantes.append(FALTA_PUESTO)
    if dias_atencion == 0:
        faltantes.append(FALTA_DIA)
    if tipos_activos == 0:
        faltantes.append(FALTA_TIPO)
    if servicios_activos == 0:
        faltantes.append(FALTA_SERVICIO)
    if tipos_activos and servicios_activos and combinaciones_ofrecidas == 0:
        faltantes.append(FALTA_COMBINACION)
    return faltantes
