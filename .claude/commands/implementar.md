---
description: Ciclo SDD completo para una historia de usuario (implementar, probar, trazar)
argument-hint: HU-XXX
---
Ejecuta el ciclo de desarrollo guiado por especificación para $ARGUMENTS:

1. Verifica que $ARGUMENTS está en una SPEC de docs/specs/aprobadas/ y que existe ARQ-001 aprobada. Si no, detente y explícame qué falta.
2. Usa el subagente `implementador` para implementar $ARGUMENTS.
3. Si el implementador reporta dudas sobre la SPEC, detente y muéstramelas antes de seguir.
4. Usa el subagente `qa-tester` para escribir y ejecutar las pruebas de los AC de $ARGUMENTS.
5. Si hay pruebas fallando por defectos, vuelve a llamar al `implementador` con los defectos (máximo 2 vueltas). Si siguen fallando, detente y muéstrame el problema.
6. No uses el `revisor-trazabilidad` aquí: corre una sola vez al final de cada incremento (DEC-545). Las observaciones menores de QA solo se anotan, no se corrigen.
7. Al final dame un resumen corto: archivos cambiados, AC que pasan, huecos, y el mensaje de commit sugerido. Recuérdame revisar el código y luego usar `/evidencia` para dejar la evidencia con mi validación.

No hagas commit: yo reviso y hago el commit.
