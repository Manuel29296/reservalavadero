# Plan de trabajo e incrementos — ReservaLavadero

Entrega: miércoles 3 de diciembre de 2026. Solo días hábiles (fines de semana no disponibles).

| Día | Fase SDD | Tarea | Salida verificable |
|---|---|---|---|
| Mié 18 nov | Preparación | Repositorio, agentes, bot de Telegram | Repo en GitHub, `/agents` muestra 7 agentes, token en `.env` |
| Jue 19 nov | Especificación funcional | SPEC-001, SPEC-002, SPEC-003 con el specification-agent | Borradores con preguntas respondidas |
| Vie 20 nov | Especificación funcional | Revisión con user-story-reviewer; SPEC-004 | SPEC-001 a 003 aprobadas y congeladas |
| Lun 23 nov | Especificación técnica | ARQ-001 con el architecture-agent; SPEC-005 y 006 | ARQ-001 aprobada (modelo de datos, API, concurrencia) |
| Mar 24 nov | Inc 1 | HU de SPEC-001 (identificación, roles, lavadero) | `/start` funciona, roles verificados en backend |
| Mié 25 – Jue 26 nov | Inc 2 | HU de SPEC-002 (configuración) | Admin configura horarios, puestos, servicios y tarifas |
| Vie 27 nov | Inc 3 (núcleo) | HU de SPEC-003 (disponibilidad y reservas) | Prueba de concurrencia pasando |
| Lun 30 nov | Inc 4 | HU de SPEC-004 (modificar, cancelar, estados, agenda, historial) | Flujo completo cliente–operario |
| Mar 1 dic | Inc 5 y pruebas | SPEC-005 (recordatorios), SPEC-006 (reportes mínimos), plan de pruebas | Matriz de trazabilidad completa |
| Mié 2 dic | Documentación y demo | Manual, doc técnica, evidencias, ensayo de demo | Todo listo para entregar |
| Mié 3 dic | Entrega | Sustentación | — |

Recortes si falta tiempo (en este orden): Mini App (no se hace), reportes solo como comandos con totales, recordatorios solo de 1 momento.

## Guion de la demo
1. Admin configura el lavadero (2 puestos, servicios, tarifas).
2. Cliente reserva una franja.
3. Un segundo cliente reserva la misma franja (cabe) y un tercero es rechazado por capacidad.
4. Cliente cancela; la franja vuelve a estar disponible.
5. Operario ve su agenda y cambia estados hasta finalizar.
6. Llega un recordatorio.
7. Admin consulta reportes.
