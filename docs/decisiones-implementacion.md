# Registro de decisiones de implementación — ReservaLavadero

Decisiones del estudiante tomadas durante la implementación, después de cerrar las SPEC (nota del 2026-11-25 en `docs/specs/registro.md`) y de aprobar ARQ-001 v1.2. No reabren ninguna SPEC ni la arquitectura. Serie DEC-500 en adelante, para no chocar con las series DEC-0xx a DEC-4xx de las SPEC.

| ID | Fecha | Decisión | Origen | Decide |
|---|---|---|---|---|
| DEC-500 | 2026-11-26 | Orden de trabajo del Inc 1: Fase A (base técnica de ARQ-001 12D y 12E) y luego HU-001, HU-008, HU-003, HU-002, HU-004, HU-005, HU-006, HU-007. | Propuesta de plan del Inc 1 | Juan Manuel Carmona Villegas |
| DEC-501 | 2026-11-26 | Se aprueba la guía de estilo de los mensajes del bot (`docs/guia-estilo-bot.md`) para todos los incrementos. | Propuesta de plan del Inc 1 | Juan Manuel Carmona Villegas |
| DEC-502 | 2026-11-26 | El bot trata al usuario de "usted". Excepción: textos literales aprobados en una SPEC (aviso DEC-020 de SPEC-001) se muestran tal cual. | Propuesta de plan del Inc 1; excepción señalada por Claude Code al guardar la guía | Juan Manuel Carmona Villegas (excepción pendiente de confirmar) |
| DEC-503 | 2026-11-26 | HU-006 se implementa antes de HU-007, solo con los endpoints y la guardia de permisos necesarios para AC-016, AC-017 y AC-084; sus pruebas P2 (AC-008, AC-018, AC-019, AC-020) quedan para la pasada de P2. | Dependencia detectada: AC-084 y parte de AC-016 y AC-017 prueban "ver operarios" y "desvincular" (HU-006) | Juan Manuel Carmona Villegas |
