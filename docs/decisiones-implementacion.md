# Registro de decisiones de implementación — ReservaLavadero

Decisiones del estudiante tomadas durante la implementación, después de cerrar las SPEC (nota del 2026-11-25 en `docs/specs/registro.md`) y de aprobar ARQ-001 v1.2. No reabren ninguna SPEC ni la arquitectura. Serie DEC-500 en adelante, para no chocar con las series DEC-0xx a DEC-4xx de las SPEC.

| ID | Fecha | Decisión | Origen | Decide |
|---|---|---|---|---|
| DEC-500 | 2026-11-26 | Orden de trabajo del Inc 1: Fase A (base técnica de ARQ-001 12D y 12E) y luego HU-001, HU-008, HU-003, HU-002, HU-004, HU-005, HU-006, HU-007. | Propuesta de plan del Inc 1 | Juan Manuel Carmona Villegas |
| DEC-501 | 2026-11-26 | Se aprueba la guía de estilo de los mensajes del bot (`docs/guia-estilo-bot.md`) para todos los incrementos. | Propuesta de plan del Inc 1 | Juan Manuel Carmona Villegas |
| DEC-502 | 2026-11-26 | El bot trata al usuario de "usted". Excepción: textos literales aprobados en una SPEC (aviso DEC-020 de SPEC-001) se muestran tal cual, con "tú", por ser texto literal de una SPEC aprobada y cerrada. | Propuesta de plan del Inc 1; excepción señalada por Claude Code al guardar la guía | Juan Manuel Carmona Villegas (excepción confirmada el 2026-11-26, al pedir HU-001) |
| DEC-503 | 2026-11-26 | HU-006 se implementa antes de HU-007, solo con los endpoints y la guardia de permisos necesarios para AC-016, AC-017 y AC-084; sus pruebas P2 (AC-008, AC-018, AC-019, AC-020) quedan para la pasada de P2. | Dependencia detectada: AC-084 y parte de AC-016 y AC-017 prueban "ver operarios" y "desvincular" (HU-006) | Juan Manuel Carmona Villegas |
| DEC-504 | 2026-11-26 | AC-031 b queda parcial en HU-001: sus 3 pruebas (registrar lavadero, canje de código, asociación) quedan desactivadas y se activan al implementar HU-003, HU-005 y HU-002. Se anota como pendiente en la matriz. | Duda 1 del implementador en HU-001 | Juan Manuel Carmona Villegas |
| DEC-505 | 2026-11-26 | Se resuelve en HU-008: si el usuario tiene exactamente un lavadero y un rol, la API lo toma como elegido automáticamente; nunca sale un menú vacío. | Duda 2 del implementador en HU-001 (RF-011) | Juan Manuel Carmona Villegas |
| DEC-506 | 2026-11-26 | No se muestran botones "todavía no disponible": el menú muestra solo las opciones ya implementadas, cumpliendo la guía de estilo. | Duda 3 del implementador en HU-001 | Juan Manuel Carmona Villegas |
| DEC-507 | 2026-11-26 | Se aprueban los encabezados "📍 Sin lavadero · 👤 Sin rol" (persona sin rol) y "📍 Sin elegir · 👤 Sin elegir" (elección pendiente). | Duda 4 del implementador en HU-001 | Juan Manuel Carmona Villegas |
| DEC-508 | 2026-11-26 | No se aplica el descarte de 30 minutos al botón "✅ Acepto" del aviso: no es un formulario. | Duda 5 del implementador en HU-001 | Juan Manuel Carmona Villegas |
| DEC-509 | 2026-11-26 | Se acepta `backend/app/dominio/opciones_menu.py` (fuera de la lista de 12D), siguiendo ADR-002. | Duda 6 del implementador en HU-001 | Juan Manuel Carmona Villegas |
