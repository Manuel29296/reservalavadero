# Verificación acotada de SPEC-004 v1.1

## 1. Resumen
- SPEC revisada: SPEC-004 v1.1 (Candidata), docs/specs/borradores/SPEC-004/SPEC-004_v1.1.md. No se modificó.
- Alcance: solo se comprobó si los hallazgos críticos C1, C2 y C3 del informe SPEC-004_v1.0_revision.md quedaron resueltos. No es una revisión completa. Leí las secciones 2 (DEC-310 y DEC-311), 7 (BR-313 y BR-314), 9 (E6), 10 (CL-311), 11 (criterios de aceptación), 16 (trazabilidad), 17 (historial de cambios) y Verificación.
- Veredicto sobre C1 a C3: los tres quedan resueltos. Desde estos hallazgos no hay impedimento para que el estudiante la apruebe.

## 2. Resultado por hallazgo crítico

| ID | Veredicto | Evidencia |
|---|---|---|
| C1 | Resuelto | AC-305 ahora tiene Dado ("R de Carlos el 9/12/2026 de 10:00 a 11:00 en P1"), Cuando y Entonces. El ejemplo c) dice "resumen de cancelación el 7/12/2026 a las 10:00": a las 10:29 se aplica y a las 10:30 se descarta. Es coherente con el plazo, porque R es del 9/12. El ejemplo e) usa ahora 9/12/2026 10:30, dentro de la reserva, así que Finalizada o No asistió ya serían válidas. El ejemplo b) trae fecha concreta (10/12/2026 14:00). La frase de "Verificación (Verificabilidad)" está corregida y es cierta: revisé los 32 AC y todos tienen las tres partes. |
| C2 | Resuelto | DEC-310 es una decisión del estudiante del 2026-11-25: los formularios de modificar y cancelar se descartan a los 30 minutos y a los 29 todavía continúan. La citan BR-313 (con DEC-310 como origen), E6 y AC-305 c), y la trazabilidad la registra ("DEC-310: BR-313, E6, AC-305 (c)"). "No invención" ya no dice que no hay cifras nuevas y atribuye los 30 minutos a DEC-310. |
| C3 | Resuelto | BR-314 incluye "un cambio de horario o el cierre de un día (SPEC-002 BR-107): nunca queda ... una reserva fuera del horario". CL-311 lo incluye, con origen SPEC-002 BR-107. AC-331 es correcto: el jueves 10/12/2026 (el 7/12 es lunes), de 16:00 a 17:00 contra un cierre a las 16:30. Se acepta una sola operación en cualquiera de los dos órdenes y ninguna reserva queda fuera del horario. Conteo: 32 AC en total, AC-300 a AC-326 (27) dentro del límite y AC-327 a AC-331 (5) como excepción del contexto 3.6. RNF-300, HU-301, BR-314 y CL-311 citan AC-331. |

## 3. Problemas nuevos graves introducidos por la corrección
Ninguno. No revisé los hallazgos menores.

## 4. Texto para el specification-agent
No hace falta corregir nada de C1 a C3.
