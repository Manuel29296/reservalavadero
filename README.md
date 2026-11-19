# ReservaLavadero

Aplicativo para administrar reservas de lavado de vehículos con Telegram como interfaz principal.
Proyecto final de Ingeniería de Software 3 — Universidad de Caldas — Juan Manuel Carmona Villegas.

Metodología: **Spec-Driven Development (SDD)** con un equipo de agentes de IA en Claude Code.

## Estado
En especificación. Ver `docs/plan-incrementos.md`.

## Cómo está organizado
| Carpeta o archivo | Contenido |
|---|---|
| `RESERVALAVADERO_CONTEXTO.md` | Contexto del producto que leen todos los agentes |
| `CLAUDE.md` | Reglas del proyecto para Claude Code |
| `.claude/agents/` | Los 7 agentes de IA (ver `docs/agentes/README.md`) |
| `.claude/commands/` | Comandos `/spec`, `/arquitectura`, `/implementar`, `/evidencia`, `/estado` |
| `docs/specs/` | Especificaciones funcionales (SPEC) |
| `docs/arquitectura/` | Especificación técnica y arquitectura (ARQ-001) |
| `docs/agentes/` | Evidencias del uso de los agentes |
| `docs/pruebas/` | Plan y evidencias de pruebas |
| `backend/` | API: lógica de negocio, permisos y persistencia |
| `bot/` | Bot de Telegram |

## Ejecución
Se documentará cuando la arquitectura esté aprobada.
