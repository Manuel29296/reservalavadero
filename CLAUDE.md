# ReservaLavadero — Reglas para Claude Code

Proyecto final de Ingeniería de Software 3 (Universidad de Caldas). Estudiante: Juan Manuel Carmona Villegas. Entrega: 3 de diciembre de 2026.

## Siempre
- Responde en español de Colombia, claro y sin tecnicismos innecesarios.
- El contexto del producto está en `RESERVALAVADERO_CONTEXTO.md`. Léelo antes de especificar, diseñar o programar.
- Metodología SDD: **nada se programa sin SPEC aprobada** en `docs/specs/aprobadas/` y sin arquitectura aprobada en `docs/arquitectura/aprobadas/`. Si alguien pide código sin respaldo, dilo y propón primero la SPEC.
- La IA propone y el estudiante decide. No marques nada como aprobado si el estudiante no lo dijo.
- Ahorra tokens: no leas carpetas completas sin necesidad; lee solo los archivos que la tarea requiere.

## Equipo de agentes (`.claude/agents/`)
| Fase SDD | Agente | Cuándo usarlo |
|---|---|---|
| Especificación funcional | `specification-agent` | Crear, iterar, aprobar o cambiar una SPEC |
| Revisión de la SPEC | `user-story-reviewer` | Revisar HU y criterios de aceptación (INVEST, Gherkin) antes de aprobar |
| Especificación técnica | `architecture-agent` | Arquitectura, modelo de datos, contrato de API (ARQ-001) |
| Desarrollo | `implementador` | Implementar UNA historia de usuario aprobada |
| Pruebas | `qa-tester` | Escribir y ejecutar pruebas desde los criterios de aceptación |
| Trazabilidad | `revisor-trazabilidad` | Una sola vez al final de cada incremento (DEC-545): verificar HU ↔ RF/BR ↔ código ↔ prueba y actualizar la matriz. Hallazgos bajos y observaciones menores de QA solo se anotan |
| Documentación | `documentador` | Manual de uso, documentación técnica, README |

Comandos: `/spec`, `/arquitectura`, `/implementar HU-XXX`, `/evidencia`, `/estado`.

## Convenciones
- IDs con tres dígitos: SPEC-001, HU-001, RF-001, RNF-001, BR-001, AC-001, CL-001, OPEN-Q-001, DEC-001, ARQ-001, ADR-001, TQ-001, EV-001.
- Cada commit cita su ID: `feat(HU-007): crear reserva validando capacidad`.
- En el código, las funciones que implementan una regla llevan un comentario con su ID (`# BR-004`). Cada prueba lleva en su nombre o docstring el AC que verifica (`test_ac_012_...`).
- Uso de agentes: el hook `.claude/hooks/registrar_agente.py` registra automáticamente cada uso en `docs/agentes/registro-uso.md`. Las evidencias formales (EV-XXX) se crean con `/evidencia`, incluyendo la validación del estudiante.

## Estructura
```
RESERVALAVADERO_CONTEXTO.md   contexto para los agentes
docs/specs/                   SPEC (borradores/, aprobadas/, registro.md)
docs/arquitectura/            ARQ-001 (borradores/, aprobadas/)
docs/agentes/                 registro-uso.md y evidencias/EV-XXX.md
docs/pruebas/                 plan de pruebas y evidencias
docs/matriz-trazabilidad.md
docs/plan-incrementos.md
backend/                      API (lógica, permisos, persistencia)
bot/                          bot de Telegram (solo cliente del backend)
```

## Seguridad
- Nunca subas `.env` ni tokens. El token del bot va solo en `.env`.
- Usa datos ficticios en pruebas y demos.
