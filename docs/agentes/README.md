# Agentes de IA de ReservaLavadero

Los agentes viven en `.claude/agents/` y se ejecutan con Claude Code.

| Agente | Origen | Fase SDD | Qué hace |
|---|---|---|---|
| specification-agent | Adaptado del Specification Agent del proyecto 1 (Pharma Express) | Especificación funcional | Convierte una necesidad en una SPEC versionada de 17 secciones con HU, RF, BR, CL y AC |
| user-story-reviewer | Adaptado del revisor de historias del proyecto 1 | Especificación funcional | Revisa HU y AC (INVEST, Gherkin, regla crítica) antes de aprobar una SPEC |
| architecture-agent | Adaptado del Architecture Agent del proyecto 1 | Especificación técnica | Genera ARQ-001: drivers, alternativas, ADR, componentes, modelo de datos, API y estrategia de concurrencia |
| implementador | Nuevo | Desarrollo | Implementa una HU aprobada siguiendo ARQ-001 |
| qa-tester | Nuevo | Pruebas | Convierte los AC en pruebas automáticas y las ejecuta |
| revisor-trazabilidad | Nuevo | Pruebas y calidad | Verifica HU ↔ RF/BR ↔ código ↔ AC ↔ prueba y actualiza la matriz |
| documentador | Nuevo | Documentación | Manual de usuario, documentación técnica y README |

## Cambios frente al proyecto 1
- El contexto pasó de `PHARMA_EXPRESS_AGENTES.md` a `RESERVALAVADERO_CONTEXTO.md`.
- Se eliminaron las reglas propias de Pharma Express (EPS, prevalidación, medicamentos) y se agregó la regla crítica de disponibilidad (duración + capacidad + concurrencia).
- El Architecture Agent ahora también entrega modelo de datos, contrato de API y estrategia de concurrencia.
- Se agregaron agentes para desarrollo, pruebas, trazabilidad y documentación, para cubrir todo el ciclo SDD.
- Se agregó un registro automático de uso (`registro-uso.md`) mediante un hook de Claude Code.

## Evidencias
- Registro automático: `registro-uso.md`.
- Evidencias formales con validación del estudiante: `evidencias/`.
