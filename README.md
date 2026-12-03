# ReservaLavadero

Aplicativo para administrar reservas de lavado de vehículos con Telegram como interfaz principal.
Proyecto final de Ingeniería de Software 3 — Universidad de Caldas — Juan Manuel Carmona Villegas.

Metodología: **Spec-Driven Development (SDD)** con un equipo de agentes de IA en Claude Code.

## Estado
Implementación de los Incrementos 1 a 5 (pasada P1) terminada y probada. Ver `docs/plan-incrementos.md` y `docs/progreso.md`.

## Entregables
Los documentos de la entrega (especificación funcional, arquitectura, modelo de datos, evidencias de agentes, pruebas, manual de uso y documentación técnica) están en [`docs/entrega/`](docs/entrega/README.md).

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
| `docs/entrega/` | Entregables de la entrega final (índice en `docs/entrega/README.md`) |
| `backend/` | API: lógica de negocio, permisos y persistencia |
| `bot/` | Bot de Telegram |

## Ejecución
Con Docker y un archivo `.env` (solo nombres de variables en `.env.example`): `docker compose up -d --build`. Instalación, variables, datos de demo y pruebas en [`docs/entrega/07-documentacion-tecnica.md`](docs/entrega/07-documentacion-tecnica.md).
