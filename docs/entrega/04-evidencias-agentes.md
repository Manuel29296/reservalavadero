# 04. Evidencias del uso de agentes de IA

Metodología: Spec-Driven Development (SDD) con un equipo de agentes de IA en Claude Code. Principio del proyecto: **la IA propone y el estudiante decide y valida**. Este documento indexa las evidencias formales (EV-001 a EV-013). Cada evidencia completa está en [`docs/agentes/evidencias/`](../agentes/evidencias/README.md) y el registro automático de cada uso de un agente está en [`docs/agentes/registro-uso.md`](../agentes/registro-uso.md).

## Índice

1. [Resumen de evidencias](#1-resumen-de-evidencias)
2. [Fase de especificación funcional (EV-001 a EV-010)](#2-fase-de-especificación-funcional-ev-001-a-ev-010)
3. [Fase de especificación técnica (EV-011)](#3-fase-de-especificación-técnica-ev-011)
4. [Fase de desarrollo, pruebas y trazabilidad (EV-012)](#4-fase-de-desarrollo-pruebas-y-trazabilidad-ev-012)
5. [Pruebas manuales en Telegram y correcciones del 1 y 2 de diciembre (EV-013)](#5-pruebas-manuales-en-telegram-y-correcciones-del-1-y-2-de-diciembre-ev-013)
6. [Los agentes del equipo](#6-los-agentes-del-equipo)

## 1. Resumen de evidencias

| ID | Fecha | Agente(s) | Fase SDD | Tarea |
|---|---|---|---|---|
| [EV-001](../agentes/evidencias/EV-001.md) | 2026-11-18 | specification-agent | Especificación funcional | Generación de la SPEC-001 (identidad y roles) |
| [EV-002](../agentes/evidencias/EV-002.md) | 2026-11-20 | specification-agent y user-story-reviewer | Especificación funcional | Revisión humana de la primera versión de la SPEC-001 |
| [EV-003](../agentes/evidencias/EV-003.md) | 2026-11-20 | specification-agent | Especificación funcional | Compactación de la SPEC-001 con la regla 12 |
| [EV-004](../agentes/evidencias/EV-004.md) | 2026-11-20 | specification-agent | Especificación funcional | De la v1.3 a la v1.4 aprobada de la SPEC-001 |
| [EV-005](../agentes/evidencias/EV-005.md) | 2026-11-20 | specification-agent y user-story-reviewer | Especificación funcional | Generación y revisión de la SPEC-002 |
| [EV-006](../agentes/evidencias/EV-006.md) | 2026-11-20 | Ninguno (revisión del estudiante con IA externa) | Especificación funcional | Revisión cruzada de SPEC-001 v1.4 y SPEC-002 v1.1 |
| [EV-007](../agentes/evidencias/EV-007.md) | 2026-11-20 | specification-agent y user-story-reviewer | Especificación funcional | SPEC-003 (disponibilidad y reservas) |
| [EV-008](../agentes/evidencias/EV-008.md) | 2026-11-25 | specification-agent y user-story-reviewer | Especificación funcional | SPEC-004 (gestión y atención de reservas) |
| [EV-009](../agentes/evidencias/EV-009.md) | 2026-11-25 | specification-agent y user-story-reviewer | Especificación funcional | SPEC-005 (notificaciones y reportes) |
| [EV-010](../agentes/evidencias/EV-010.md) | 2026-11-25 | specification-agent y user-story-reviewer | Especificación funcional | Historial de clientes para el administrador (SPEC-004 v1.3, SPEC-005 v1.4) |
| [EV-011](../agentes/evidencias/EV-011.md) | 2026-11-25 | architecture-agent y revisor-trazabilidad | Especificación técnica | ARQ-001 v1.0 a v1.2 aprobada |
| [EV-012](../agentes/evidencias/EV-012.md) | 2026-12-01 | implementador, qa-tester y revisor-trazabilidad | Desarrollo, pruebas y trazabilidad | Implementación de los Incrementos 1 a 5 (pasada P1) |
| [EV-013](../agentes/evidencias/EV-013.md) | 2026-12-02 | Claude Code (sesiones de corrección) | Desarrollo y validación | Pruebas manuales en Telegram del 1 y 2 de diciembre y las correcciones que salieron de ellas |

## 2. Fase de especificación funcional (EV-001 a EV-010)

Para cada evidencia: agente, tarea, contexto dado, resultado y validación del estudiante (resumidos; el detalle y los enlaces a cada versión están en el archivo de la evidencia).

### EV-001. SPEC-001 con el specification-agent
- **Agente:** specification-agent (adaptado del proyecto 1). **Fecha:** 2026-11-18.
- **Tarea:** crear la SPEC-001: identificación por Telegram, registro de lavadero con administrador y operarios, y verificación de rol y lavadero en cada operación.
- **Contexto dado:** comando `/spec`; leer primero `RESERVALAVADERO_CONTEXTO.md` y el registro de SPEC; formato de 17 secciones, sin decisiones técnicas, IDs de tres dígitos, una propuesta por cada OPEN-Q y nada marcado como aprobado.
- **Resultado:** borrador SPEC-001 v0.1 con historias, requisitos, reglas, criterios y preguntas abiertas.
- **Validación del estudiante:** cambió las respuestas 6 (el teléfono del lavadero es obligatorio, DEC-006; la ciudad se agregó en DEC-018) y 7 (un solo administrador por lavadero, DEC-007).

### EV-002. Revisión humana de la primera versión de la SPEC-001
- **Agentes:** specification-agent y user-story-reviewer. **Fecha:** 2026-11-20.
- **Tarea:** iterar la SPEC-001 hasta una versión aprobada, con revisión del user-story-reviewer.
- **Contexto dado:** respuestas del estudiante a las preguntas abiertas e informe de revisión de la v1.0.
- **Resultado:** versiones v0.1, v0.2, v1.0 (con informe de revisión) y v1.2 aprobada de esa línea.
- **Validación del estudiante:** leyó la v1.0 completa y el informe; **rechazó** el límite de intentos fallidos al ingresar el código de operario (el código es aleatorio de 8 caracteres y vence en 24 horas) y redactó él mismo el aviso de tratamiento de datos (DEC-020).

### EV-003. Detección de sobreespecificación y compactación con la regla 12
- **Agente:** specification-agent. **Fecha:** 2026-11-20.
- **Tarea:** compactar la SPEC-001 v1.2 aplicando la regla 12 (máximo 8 HU, 15 BR y 30 AC) sin cambiar decisiones aprobadas.
- **Contexto dado:** SPEC-001 v1.2, tabla de correspondencia v1.2 → v1.3 obligatoria, no aprobar.
- **Resultado:** de 12 a 8 HU, de 22 a 13 BR y de 78 a 28 AC.
- **Validación del estudiante:** juzgó que 78 criterios eran demasiados para una SPEC y fijó la regla 12, que quedó escrita en las instrucciones del agente para todas las SPEC siguientes.

### EV-004. De la v1.3 a la v1.4 aprobada de la SPEC-001
- **Agente:** specification-agent. **Fecha:** 2026-11-20.
- **Tarea:** aplicar las correcciones del estudiante a la v1.3 y aprobarla como v1.4.
- **Contexto dado:** la v1.3 compactada y una lista de correcciones del estudiante.
- **Resultado:** SPEC-001 v1.4 (8 HU, 13 BR y 35 AC: 30 sin concurrencia y 5 de concurrencia), aprobada y congelada el 2026-11-19.
- **Validación del estudiante:** corrigió **6 puntos** al agente, entre ellos dejar la concurrencia como AC independientes (es el riesgo más crítico del enunciado) y separar el caso límite de 100 caracteres.

### EV-005. Generación y revisión de la SPEC-002
- **Agentes:** specification-agent y user-story-reviewer. **Fecha:** 2026-11-20.
- **Tarea:** crear la SPEC-002 (datos, horarios, puestos, tipos, servicios, tarifas, parámetros y activación), revisarla y aprobarla.
- **Contexto dado:** contexto del producto, registro de SPEC y SPEC-001 aprobada; el revisor solo con hallazgos importantes y máximo 5 preguntas.
- **Resultado:** v0.1 con OPEN-Q-100 a OPEN-Q-109, v0.2 con DEC-100 a DEC-109, v1.0 Candidata y v1.1 aprobada.
- **Validación del estudiante:** **no aceptó** la recomendación en las preguntas 7, 8 y 9. Por ejemplo, pidió confirmación solo en lo que afecta reservas o deja el lavadero visible a clientes (activar, desactivar puesto, servicio o tipo, cambiar horario) y no en reactivar ni en cambiar duración o tarifa (DEC-106).

### EV-006. Revisión cruzada de SPEC-001 y SPEC-002 con IA externa
- **Agente:** ninguno de `.claude/agents/` (revisión del estudiante apoyada por un asistente externo; anexo en `docs/agentes/evidencias/anexos/`). **Fecha:** 2026-11-20.
- **Tarea:** buscar ambigüedades, vacíos y contradicciones entre las dos SPEC antes de seguir.
- **Resultado:** lista de hallazgos; no se modificó ninguna SPEC aprobada.
- **Validación del estudiante:** decidió que el sistema asigna un **puesto concreto** al crear la reserva y reasigna al desactivar un puesto, que cualquier puesto atiende cualquier tipo de vehículo y que toda hora se maneja en **America/Bogota**. Esas decisiones llegaron a la SPEC-003 como D1, D2 y D3.

### EV-007. SPEC-003 (disponibilidad y reservas)
- **Agentes:** specification-agent y user-story-reviewer. **Fecha:** 2026-11-20.
- **Tarea:** crear el núcleo del sistema: horas disponibles, reserva con confirmación automática, "Mis reservas activas", capacidad, concurrencia y reasignación al desactivar un puesto.
- **Contexto dado:** alcance, fuera de alcance (SPEC-004), decisiones D1 a D3 y límites de forma (máximo 8 HU y 15 BR, IDs desde 200).
- **Resultado:** preguntas OPEN-Q-200 a OPEN-Q-209, v1.0 (revisión con 5 críticos C1 a C5), v1.1, verificación y v1.2 aprobada.
- **Validación del estudiante:** leyó preguntas, respuestas y ambos informes del revisor; aprobó la v1.2.

### EV-008. SPEC-004 (gestión y atención de reservas)
- **Agentes:** specification-agent y user-story-reviewer. **Fecha:** 2026-11-25.
- **Tarea:** modificar y cancelar con plazo, estados de la reserva y quién los cambia, agenda del operario e historial.
- **Contexto dado:** mismo flujo de la SPEC-003 (primero proponer decisiones y preguntar en un solo bloque); cobertura de AC-027 pendiente de SPEC-001.
- **Resultado:** OPEN-Q-300 a OPEN-Q-309 con DEC-300 a DEC-309; v1.0 (3 críticos y 14 menores), v1.1 y aprobación.
- **Validación del estudiante:** aceptó la mayoría de las propuestas con cambios (por ejemplo, el teléfono del lavadero se muestra en el rechazo por plazo) y revisó el informe completo antes de aprobar.

### EV-009. SPEC-005 (notificaciones y reportes)
- **Agentes:** specification-agent y user-story-reviewer. **Fecha:** 2026-11-25.
- **Tarea:** crear una SPEC corta que fusiona las antiguas SPEC-005 y SPEC-006: un recordatorio al cliente y reportes del administrador.
- **Contexto dado:** petición textual del estudiante con tres decisiones previas.
- **Resultado:** detección de la contradicción entre "recordatorio 3 h antes" y el plazo configurable de SPEC-002; v1.0 (5 HU, 13 BR, 23 AC), 1 hallazgo bloqueante, verificación corta y aprobación.
- **Validación del estudiante:** fusionó SPEC-005 y SPEC-006 y decidió cómo resolver el bloqueante del recordatorio.

### EV-010. Historial de clientes para el administrador
- **Agentes:** specification-agent y user-story-reviewer. **Fecha:** 2026-11-25.
- **Tarea:** cambiar SPEC-004 y SPEC-005 (ya aprobadas) para que el administrador consulte la lista de clientes y el historial de cada uno.
- **Contexto dado:** el estudiante revisó las cinco SPEC contra el enunciado con Claude en claude.ai y vio que faltaba el "historial del cliente" del módulo 8.
- **Resultado:** SPEC-005 v1.4 (HU-405, DEC-422 a DEC-426) y SPEC-004 v1.3; 1 bloqueante (aviso de datos de la Ley 1581, OPEN-Q-414).
- **Validación del estudiante:** detectó el vacío él mismo, leyó los informes de verificación y resolvió el bloqueante antes de aprobar.

## 3. Fase de especificación técnica (EV-011)

### EV-011. ARQ-001 con el architecture-agent
- **Agentes:** architecture-agent y revisor-trazabilidad. **Fecha:** 2026-11-25.
- **Tarea:** diseñar la arquitectura a partir de las cinco SPEC: componentes, modelo de datos, concurrencia sin sobrecupo y cómo se prueba, zona horaria y recordatorios, contrato de la API y prioridades P1/P2/P3.
- **Contexto dado:** comando `/arquitectura` con la propuesta técnica (Python 3.12, FastAPI, SQLAlchemy y Alembic, PostgreSQL, python-telegram-bot en polling, APScheduler, pytest, Docker Compose).
- **Resultado:** v1.0 (3 contenedores, bloqueo por lavadero más restricción de exclusión, ADR-001 a ADR-010), revisión con 15 hallazgos (2 altos, 5 medios, 8 bajos), v1.1 y **v1.2 aprobada con ADR-001 a ADR-011**; resumen en [02-especificacion-tecnica-arquitectura.md](02-especificacion-tecnica-arquitectura.md).
- **Validación del estudiante:** comprobó que los **dos hallazgos altos eran reales** (el recordatorio se descartaba al subir el plazo, AC-403 b; una cancelación y una modificación simultáneas podían quedar aplicadas las dos, AC-325 b y c), respondió las 12 preguntas técnicas (TQ-001 a TQ-012) y aprobó textualmente la v1.2 el 2026-11-25.

## 4. Fase de desarrollo, pruebas y trazabilidad (EV-012)

### EV-012. Implementación de los Incrementos 1 a 5 (pasada P1)
- **Agentes:** implementador, qa-tester y revisor-trazabilidad. **Fecha:** 2026-12-01. **Herramienta:** Claude Code, Sonnet 5.5.
- **Tarea:** implementar las HU de SPEC-001 a SPEC-005 solo con los AC P1 (ARQ-001 12F), escribir y ejecutar las pruebas de cada AC, hacer **una sola** revisión de trazabilidad de los Inc 3 a 5 (DEC-545) y cerrar con la corrección de hallazgos y el script de demo.
- **Contexto dado:** cada pedido citó la SPEC y ARQ-001 v1.2 y pidió trabajar una HU o un incremento a la vez. Registros USO-030 a USO-048.
- **Resultado:** commits por HU (por ejemplo HU-100 `2d50312` a HU-107 `75ac42a`; HU-200 `6e24c6d` a HU-203 `7248964`; Inc 4 `0f4d49b`; Inc 5 `21583f0`); 994 pruebas del backend (3 omitidas por DEC-550) y 286 del bot en ese momento; concurrencia con 10 repeticiones contra PostgreSQL real; revisión sin hallazgos críticos ni altos y 2 medios corregidos en `697bffd`; script de demo `a63983e`.
- **Validación del estudiante:** revisó los hallazgos del revisor y los resultados de las pruebas; mandó corregir los dos medios (quitar la bandera `bloqueo_activo` para que el código real no pueda perder el bloqueo de concurrencia, y dejar la matriz al día) y aceptó el script de demo.

## 5. Pruebas manuales en Telegram y correcciones del 1 y 2 de diciembre (EV-013)

**Esta es la validación crítica del estudiante.** Después de implementar los incrementos, el estudiante probó el bot a mano en Telegram con los tres roles (cliente, operario y administrador) los días 1 y 2 de diciembre de 2026. Cada hallazgo se pidió a Claude Code como una instrucción puntual, se registró como decisión de implementación (DEC) en [`docs/decisiones-implementacion.md`](../decisiones-implementacion.md), se probó con pruebas automáticas del bot y se publicó con un commit. Las capturas de esas pruebas están en `docs/pruebas/evidencias/capturas/` (ver [05](05-plan-y-evidencias-de-pruebas.md)).

- **Agente:** Claude Code (Sonnet 5.5), con la guía de estilo del bot (`docs/guia-estilo-bot.md`). No se tocaron las SPEC, la ARQ ni la API: todas las correcciones son de presentación o usan endpoints que ya existían, y lo que habría exigido cambiar la API se detenía y se consultaba.
- **Contexto dado:** instrucciones del estudiante tras cada prueba manual, con reglas críticas repetidas en cada una (no tocar la base de datos de la demo, no correr la semilla, correr solo las pruebas del bot, reiniciar solo el contenedor del bot).

| # | Qué se pidió corregir tras probar en Telegram | Corrección | DEC | Commit |
|---|---|---|---|---|
| 1 | Menús mezclados: todas las opciones juntas sin importar el rol | **Menús por rol**: cada rol ve solo lo suyo; las opciones comunes pasan a un submenú | DEC-572 | `ca660f6` |
| 2 | «Unirme como cliente» ofrecía lavaderos donde la persona ya tenía rol | Se omiten esos lavaderos de la lista (la API no cambia) | DEC-573 | `ca660f6` |
| 3 | Al registrar un lavadero la persona no quedaba trabajando en él | Tras registrarlo elige ese lavadero como administrador y ve los pasos para configurarlo | DEC-574 | `ca660f6` |
| 4 | Mensaje seco al elegir lavadero y rol | Bienvenida: «¡Bienvenido a X! Ingresó como cliente.» | DEC-575 | `ca660f6` |
| 5 | Un texto fuera de un flujo no recibía respuesta | **Texto no esperado**: «No entendí ese mensaje 🤔. Use los botones del menú.» más el menú del rol | DEC-576 | `ca660f6` |
| 6 | «Elija la fecha» mostraba días sin horas libres | Solo se ofrecen fechas con horas disponibles | DEC-577 | `ca660f6` |
| 7 | «Generar código» no se entendía; el código de operario no explicaba cómo usarlo | Botón **«👷 Invitar operario»** y mensaje que explica para qué sirve, cómo lo usa la persona invitada y que vence en 24 horas | DEC-572, DEC-578 | `ca660f6` |
| 8 | Respuestas sueltas sin saber en qué lavadero y rol se estaba (p. ej. «No tiene reservas activas», historial, agenda, reportes) | **Encabezado de contexto** «📍 Lavadero · 👤 Rol» en todo mensaje | DEC-579 | `5a7989f` |
| 9 | Al cambiar de rol se podían tocar menús del rol anterior | Se quitan los botones de los menús de otro lavadero o rol | DEC-580 | `5a7989f` |
| 10 | Configurar el horario día por día era lento | **«Copiar a lunes–viernes» y «Copiar a toda la semana»** después de configurar un día (nada se guarda hasta «Guardar horario») | DEC-581 | `5a7989f` |
| 11 | No se podían desactivar tipos ni servicios desde el bot (la API sí lo permitía) | Botones **Desactivar y Reactivar** para cada tipo y servicio, con confirmación al desactivar y motivo si la API rechaza | DEC-582 | `157bf37` |
| 12 | No se podían ver ni cambiar los datos del lavadero | **«✏️ Datos del lavadero»**: ver y editar nombre, dirección, ciudad y teléfono con resumen y confirmación | DEC-583 | `157bf37` |
| 13 | «➕ Más opciones» no decía qué había dentro | Pasa a **«👤 Mi cuenta»** con la explicación «Acciones de su cuenta, no del rol actual» | DEC-584 | `5c403f0` |

- **Resultado obtenido:** 13 correcciones publicadas; el bot pasó de 286 a **352 pruebas automáticas** que pasan; el bot se reconstruyó y reinició después de cada corrección sin tocar la base de datos de la demo.
- **Validación del estudiante:** decidió cada cambio y su alcance (por ejemplo, ubicó «Datos del lavadero» en el menú del administrador y pidió confirmación aunque RF-100 dice «sin pedir confirmación», anotado en DEC-583), y verificó en Telegram el resultado de cada corrección.
- **Preguntas y mejoras anotadas, no implementadas:** la tolerancia de llegada anticipada (pasar a «En atención» hasta 30 min antes si el puesto está libre) quedó en [`docs/mejoras-futuras.md`](../mejoras-futuras.md) porque reabriría la SPEC-004 (BR-307, AC-318).

## 6. Los agentes del equipo

| Fase SDD | Agente | Para qué se usó |
|---|---|---|
| Especificación funcional | `specification-agent` | Crear, iterar y aprobar las SPEC-001 a SPEC-005 |
| Revisión de la SPEC | `user-story-reviewer` | Revisar historias y criterios (INVEST, Dado/Cuando/Entonces) antes de aprobar |
| Especificación técnica | `architecture-agent` | ARQ-001 (arquitectura, modelo de datos, contrato de API, ADR) |
| Desarrollo | `implementador` | Implementar una historia de usuario aprobada |
| Pruebas | `qa-tester` | Convertir los AC en pruebas automáticas y ejecutarlas |
| Trazabilidad | `revisor-trazabilidad` | Una sola vez por incremento (DEC-545): HU ↔ RF/BR ↔ código ↔ prueba |
| Documentación | `documentador` | Manual, documentación técnica y README |
