# Entregables de ReservaLavadero

Proyecto final de Ingeniería de Software 3, Universidad de Caldas. Estudiante: Juan Manuel Carmona Villegas. Entrega: 3 de diciembre de 2026. Metodología: Spec-Driven Development (SDD) con un equipo de agentes de IA en Claude Code.

ReservaLavadero es un aplicativo para administrar reservas de lavado de vehículos con **Telegram** como interfaz: el cliente reserva sin cruces ni sobrecupo, el operario atiende desde su agenda y el administrador configura su lavadero y consulta reportes.

## Índice de entregables

| # | Documento | Contenido |
|---|---|---|
| 01 | [Especificación funcional](01-especificacion-funcional.md) | Consolidado de SPEC-001 a SPEC-005: actores, roles, módulos, 37 historias de usuario, requisitos, reglas de negocio y 158 criterios de aceptación |
| 02 | [Especificación técnica y arquitectura](02-especificacion-tecnica-arquitectura.md) | Resumen de ARQ-001 v1.2: tres contenedores, API, bot, PostgreSQL, autenticación, concurrencia, recordatorios, ADR |
| 03 | [Modelo de datos y componentes](03-modelo-de-datos-y-componentes.md) | Tablas con campos y relaciones (diagrama Mermaid) y componentes del backend y del bot |
| 04 | [Evidencias del uso de agentes](04-evidencias-agentes.md) | EV-001 a EV-013, con la validación del estudiante y las pruebas manuales del 1 y 2 de diciembre |
| 05 | [Plan y evidencias de pruebas](05-plan-y-evidencias-de-pruebas.md) | Plan, resultados (352 pruebas del bot; 994 del backend con 3 omitidas) y pruebas funcionales manuales con capturas |
| 06 | [Manual de uso](06-manual-de-uso.md) | Cliente, operario, administrador y «Mi cuenta», con los botones reales del bot |
| 07 | [Documentación técnica](07-documentacion-tecnica.md) | Requisitos, instalación con Docker, variables de entorno, datos de demo, pruebas y estructura de carpetas |

## Documentos de respaldo

| Tema | Dónde |
|---|---|
| Contexto del producto | [`RESERVALAVADERO_CONTEXTO.md`](../../RESERVALAVADERO_CONTEXTO.md) |
| SPEC aprobadas | [`docs/specs/aprobadas/`](../specs/aprobadas/) |
| Arquitectura aprobada | [`docs/arquitectura/aprobadas/ARQ-001_v1.2.md`](../arquitectura/aprobadas/ARQ-001_v1.2.md) |
| Decisiones de implementación (DEC-5xx) | [`docs/decisiones-implementacion.md`](../decisiones-implementacion.md) |
| Matriz de trazabilidad HU ↔ RF/BR ↔ código ↔ prueba | [`docs/matriz-trazabilidad.md`](../matriz-trazabilidad.md) |
| Plan de incrementos y progreso | [`docs/plan-incrementos.md`](../plan-incrementos.md), [`docs/progreso.md`](../progreso.md) |
| Informes de QA y capturas | [`docs/pruebas/evidencias/`](../pruebas/evidencias/) |
| Revisiones de trazabilidad | [`docs/revisiones/`](../revisiones/) |
| Evidencias y registro de agentes | [`docs/agentes/evidencias/`](../agentes/evidencias/README.md), [`docs/agentes/registro-uso.md`](../agentes/registro-uso.md) |
| Mejoras futuras | [`docs/mejoras-futuras.md`](../mejoras-futuras.md) |
| Guía de estilo del bot | [`docs/guia-estilo-bot.md`](../guia-estilo-bot.md) |

## Cómo se generaron estos documentos

Los documentos 01 y 03 se **generaron leyendo** las SPEC aprobadas y el código (`backend/app/persistencia/modelos.py`), para que coincidan con ellos; el resto se redactó a partir de ARQ-001, las evidencias EV, los informes de QA y el código. Cualquier diferencia entre un resumen y su fuente se resuelve a favor de la fuente (SPEC, ARQ-001 y código).

## Pendientes para el estudiante

- Confirmar viendo cada captura la columna «Resultado obtenido» de la tabla manual del documento 05.
- Revisar y, si está de acuerdo, agregar a git las capturas de `docs/pruebas/evidencias/capturas/` (están sin versionar) para que los enlaces funcionen en GitHub; antes, comprobar que no muestren datos reales.
- Revisar el texto de «Validación del estudiante» de EV-013 y del apartado 5 del documento 04, redactado a partir de sus instrucciones y de las decisiones DEC-572 a DEC-584.
