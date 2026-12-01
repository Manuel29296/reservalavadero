"""Ganchos solo para las pruebas de concurrencia (ARQ-001 12C, "Prueba automática bajo concurrencia").

- pausa: función que las pruebas asignan para dormir unos milisegundos después de leer la
  capacidad y antes de escribir, y así forzar el cruce entre dos operaciones simultáneas.
- bloqueo_activo: bandera que la prueba de control pone en False para quitar el bloqueo del
  lavadero al crear reservas y comprobar que entonces aparece el problema (o que la restricción
  de exclusión lo detiene). En la aplicación siempre vale True y pausa siempre es None.
"""

from collections.abc import Callable

bloqueo_activo: bool = True
pausa: Callable[[str], None] | None = None


def pausar(punto: str) -> None:
    if pausa is not None:
        pausa(punto)


# ARQ-001 12C, AC-410 [conexion-dedicada]: las pruebas guardan el pid de la conexión de la tarea.
pids_tarea: list[int] | None = None


def registrar_pid(sesion) -> None:
    if pids_tarea is not None:
        from sqlalchemy import text

        pids_tarea.append(sesion.execute(text("SELECT pg_backend_pid()")).scalar_one())
