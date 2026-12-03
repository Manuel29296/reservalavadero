# 02. Especificación técnica y arquitectura (resumen de ARQ-001 v1.2)

Resumen de [ARQ-001 v1.2](../arquitectura/aprobadas/ARQ-001_v1.2.md), aprobada y congelada el 2026-11-25 por Juan Manuel Carmona Villegas, con ADR-001 a ADR-011 aceptados y las preguntas técnicas TQ-001 a TQ-012 respondidas. El documento completo (cerca de 1.000 líneas) tiene el detalle; aquí van las decisiones que explican cómo está construido el sistema. Las decisiones que se tomaron durante la implementación están en [`docs/decisiones-implementacion.md`](../decisiones-implementacion.md) (DEC-5xx).

## Índice

1. [Qué se construyó](#1-qué-se-construyó)
2. [Drivers de arquitectura](#2-drivers-de-arquitectura)
3. [Los tres contenedores](#3-los-tres-contenedores)
4. [Pila tecnológica](#4-pila-tecnológica)
5. [Estructura interna de la API](#5-estructura-interna-de-la-api)
6. [Autenticación entre el bot y la API](#6-autenticación-entre-el-bot-y-la-api)
7. [Permisos y separación por lavadero](#7-permisos-y-separación-por-lavadero)
8. [Concurrencia: la regla crítica sin sobrecupo](#8-concurrencia-la-regla-crítica-sin-sobrecupo)
9. [Zona horaria](#9-zona-horaria)
10. [Recordatorios](#10-recordatorios)
11. [Contrato de la API](#11-contrato-de-la-api)
12. [Decisiones clave (ADR)](#12-decisiones-clave-adr)
13. [Riesgos técnicos y cómo se mitigan](#13-riesgos-técnicos-y-cómo-se-mitigan)
14. [Incrementos y priorización](#14-incrementos-y-priorización)
15. [Cambios posteriores a la ARQ](#15-cambios-posteriores-a-la-arq)

## 1. Qué se construyó

Un **monolito modular** en dos procesos más la base de datos, levantados con `docker compose up` en el computador del estudiante (ADR-001). Telegram es la interfaz; **el bot no decide nada**, solo traduce conversaciones a llamadas HTTP; toda la lógica, la validación, los permisos y la persistencia están en la API (contexto 3.2, DRV-002).

```mermaid
flowchart LR
  U[Persona en Telegram] --> T[Telegram]
  T -- "polling (getUpdates)" --> B["bot (python-telegram-bot)"]
  B -- "HTTP /v1\nX-Clave-Servicio + X-Telegram-Id" --> A["API FastAPI\n6 módulos + programador"]
  A --> D[("PostgreSQL 16")]
  A -- "sendMessage\n(recordatorios y avisos)" --> T
```

## 2. Drivers de arquitectura

Los atributos de calidad que guiaron las alternativas (ARQ-001 secciones 1 a 5):

| Driver | Qué exige | Prioridad |
|---|---|---|
| DRV-001 Integridad ante concurrencia | Nunca hay superposición en un puesto ni más reservas simultáneas que puestos activos, tampoco con solicitudes simultáneas | Crítica |
| DRV-002 Seguridad en el backend | Cada operación verifica usuario, rol y lavadero, aunque la solicitud llegue directo a la API | Crítica |
| DRV-003 Privacidad y separación | Nadie ve datos de un lavadero donde no tiene rol; el operario no ve teléfonos; los rechazos no revelan datos ajenos | Alta |
| DRV-004 Mantenibilidad | Implementable y probable por una persona antes del 3/12/2026, sin capas que la demo no use | Alta |
| DRV-005 Testabilidad | Cada AC con pruebas automáticas, reloj controlable y concurrencia real | Alta |
| DRV-006 Corrección temporal | Todo en America/Bogota, con bordes incluidos y comparación al minuto | Alta |
| DRV-007 Recordatorio oportuno | Nunca antes de M y a más tardar 1 minuto después | Media |
| DRV-008 Trazabilidad | Fecha, hora y responsable de cada cambio | Media |
| DRV-009 Telegram real | Tiempo máximo de 10 s por llamada; sin reintentos de avisos | Media |
| DRV-010 Multi-lavadero | Datos separados por lavadero; sin cifras de carga | Baja |

Restricciones principales: proyecto individual, entrega el 3 de diciembre de 2026, todo arranca con `docker compose up`, la API solo se publica en `127.0.0.1`, ninguna llamada a Telegram dentro de una transacción.

## 3. Los tres contenedores

| Contenedor | Imagen | Responsabilidad |
|---|---|---|
| `db` | `postgres:16-alpine` | Datos. Reglas de unicidad como restricciones, claves foráneas compuestas por lavadero y restricción de exclusión por puesto. No se publica fuera de Docker. |
| `api` | `./backend` (Python 3.12) | FastAPI con módulos de identidad, configuración, reservas, atención, recordatorios y reportes. Al arrancar aplica las migraciones (`alembic upgrade head`) y levanta `uvicorn` con **un solo proceso** (un solo programador de recordatorios). Publicada en `127.0.0.1:8000`. |
| `bot` | `./bot` (Python 3.12) | python-telegram-bot en modo polling con botones en línea. Espera a que la API esté sana (`healthcheck`). |

## 4. Pila tecnológica

Python 3.12 · FastAPI y Pydantic 2 · SQLAlchemy 2 (sesiones síncronas) y Alembic · PostgreSQL 16 con la extensión `btree_gist` y psycopg 3 · python-telegram-bot 21 (polling, botones en línea) · httpx · APScheduler 3 · pytest (con marcas `p1`, `p2`, `p3`) · Docker Compose (ADR-003).

## 5. Estructura interna de la API

Capas pragmáticas por módulo (ADR-002): **router** (HTTP) → **servicio** (caso de uso, transacción, permisos, auditoría) → **repositorio** (consultas), más un núcleo de **reglas puras** en `dominio/` sin base de datos que se prueba con reloj fijo. Los componentes (COMP-001 a COMP-013) y sus archivos están en [03-modelo-de-datos-y-componentes.md](03-modelo-de-datos-y-componentes.md#5-componentes-del-backend).

## 6. Autenticación entre el bot y la API

(ADR-006) El bot es el único cliente de la API y se identifica con una **clave de servicio** (`X-Clave-Servicio`, variable `API_CLAVE_SERVICIO`, distinta del token de Telegram y comparada en tiempo constante). La persona se identifica con `X-Telegram-Id` (numérico), que Telegram entrega en cada actualización. El nombre y el alias viajan solo en el cuerpo JSON. La API no confía en nada que el bot afirme sobre roles: los calcula ella. La API solo escucha en `127.0.0.1`, así que la clave de servicio asume que no está expuesta (riesgo R-005).

## 7. Permisos y separación por lavadero

- **Guardia única** `autorizar()` (COMP-003): cada servicio la llama antes de leer datos de un lavadero y, en las escrituras, otra vez dentro de la transacción después de tomar el bloqueo (decisión H-11). Comprueba: usuario registrado con aviso aceptado, lavadero de la ruta igual al elegido, rol elegido suficiente y vinculación Activa.
- El lavadero va en la ruta (`/v1/lavaderos/{lavadero_id}/...`), así que se puede probar «operación sobre B» con una persona de A.
- Rechazos uniformes (`403 sin_permiso`) que no revelan si el dato existe en otro lavadero (BR-002, BR-003).
- `backend/app/api/operaciones.py` clasifica **todas** las rutas por el rol que exigen y una prueba obliga a que ninguna quede sin clasificar (DEC-548, DEC-564).
- Auditoría en la misma transacción (COMP-012): fecha, hora, responsable, acción y entidad; sin endpoint de consulta (SPEC-001 DEC-019).

## 8. Concurrencia: la regla crítica sin sobrecupo

**Problema (contexto 3.6):** impedir reservas que se superpongan o que excedan los puestos activos en cualquier instante de la duración, también cuando varias personas reservan al mismo tiempo.

**Alternativas comparadas** (ARQ-001 12C, matriz con pesos aprobada por el estudiante):

| Alternativa | Total ponderado |
|---|---|
| A. Bloqueo por lavadero (`FOR NO KEY UPDATE` sobre la fila del lavadero) | **53** (elegida) |
| B. Bloqueo por lavadero y día | 36 |
| C. SERIALIZABLE con reintentos | 31 |
| D. Solo restricción de exclusión | 31 |

**Mecanismo elegido** (ADR-005, ADR-011):

1. Toda escritura que cambia ocupación, puestos, horario, parámetros, estado del lavadero o vinculaciones abre una transacción `READ COMMITTED` y toma `SELECT ... FOR NO KEY UPDATE` sobre la fila del lavadero como primera sentencia.
2. Con el bloqueo tomado vuelve a verificar permisos y lee puestos, horario y reservas: la segunda operación ve lo que dejó la primera.
3. Sobre una reserva existente (cancelar, modificar, transición de estado) toma antes un **bloqueo consultivo** `pg_advisory_xact_lock(reserva_id)`, bloquea la fila de la reserva y compara `version_esperada` con `reserva.version`; si no coincide responde `409 reserva_cambio` con el estado actual (ADR-011).
4. Valida en el orden de BR-209 (SPEC-003) o BR-303 (SPEC-004) con las funciones puras, asigna puesto o reacomoda, escribe, programa o anula recordatorios, audita y confirma. **Ningún mensaje a Telegram sale dentro de la transacción ni con el bloqueo**.
5. **Red de seguridad en la base:** restricción de exclusión por puesto e intervalo, índice único de reservas idénticas y claves foráneas compuestas por lavadero.
6. Orden fijo de bloqueos para evitar interbloqueos: consultivo de la reserva → lavadero → fila de la reserva → recordatorio.

**Cómo se prueba:** pruebas automáticas en `backend/tests/concurrencia/` contra **PostgreSQL real** (nunca SQLite): cada prueba lanza 2 o 3 hilos con sesiones propias que arrancan juntos con `threading.Barrier`, usa un punto de pausa solo para pruebas que fuerza el cruce, afirma la cantidad exacta de operaciones aceptadas y rechazadas y consulta SQL de invariantes (ninguna pareja de reservas se cruza en un puesto, nunca más reservas simultáneas que puestos activos). Cada prueba se repite **10 veces** y hay pruebas de control que, sin el bloqueo, deben fallar. Detalle en [05-plan-y-evidencias-de-pruebas.md](05-plan-y-evidencias-de-pruebas.md).

## 9. Zona horaria

(ADR-007, DEC-202) Los horarios de atención se guardan como hora local por día de la semana; los instantes (inicio, fin, momento del recordatorio, auditoría) se guardan como `timestamptz` en UTC; las reglas convierten con `America/Bogota`. Todo «ahora» sale de un reloj inyectable (COMP-011) que permite fijar la hora en las pruebas. Las comparaciones «al minuto» truncan `ahora` al minuto.

## 10. Recordatorios

(ADR-004, ADR-008, SPEC-005, ARQ-001 12H)

- Se programan **en la misma transacción** de la reserva o de la modificación, con el momento `M = inicio − (plazo vigente + 1 h)`, y se anulan al cancelar o modificar.
- Una tarea periódica (APScheduler, cada 10 segundos y al arrancar) los envía en una **conexión dedicada** a la base, protegida con bloqueo consultivo por reserva, de modo que una cancelación que coincide con el envío espera como máximo 10 segundos (TQ-010).
- Un recordatorio se marca **Enviado antes de enviarlo**: nunca se envía dos veces (decisión H-12); si el envío falla queda «No entregado» y no se reintenta.
- Medida al minuto: con `M = 7:00` cumple a las 7:00 o a las 7:01; desde las 7:02 se considera atrasado (TQ-011, DEC-416). Tras una caída, un recordatorio atrasado se descarta si ya no sirve (DEC-417).
- Los mensajes iniciados por el sistema los envía el backend con el mismo token del bot, después del commit, con un solo intento y 10 segundos como máximo (COMP-010).

## 11. Contrato de la API

Prefijo `/v1`, JSON en UTF-8, errores uniformes `{codigo, mensaje, datos}`. Resumen por módulo (ARQ-001 12B; el detalle de cada ruta con rol, entrada y errores está allí):

| Módulo | Rutas principales |
|---|---|
| Identidad (SPEC-001) | `GET /v1/aviso`, `POST /v1/usuarios`, `GET /v1/yo`, `PUT /v1/yo/perfil`, `PUT /v1/yo/eleccion`, `GET /v1/lavaderos/activos`, `POST /v1/asociaciones`, `POST /v1/lavaderos`, `POST /v1/lavaderos/{id}/codigos`, `POST /v1/codigos/canje`, `GET /v1/lavaderos/{id}/enlace`, operarios |
| Configuración (SPEC-002) | `GET .../configuracion`, `PATCH /v1/lavaderos/{id}`, `PUT .../horario`, puestos, tipos y servicios (crear, `desactivacion`, `reactivacion`), `PUT .../tarifas/{servicio}/{tipo}`, `PATCH .../parametros`, `POST .../activacion` |
| Reservas (SPEC-003) | `GET .../disponibilidad`, `POST .../reservas/resumen`, `POST .../reservas`, `GET /v1/yo/reservas-activas` |
| Gestión y atención (SPEC-004) | `POST .../reservas/{id}/cancelacion`, `.../modificacion`, `.../cancelacion-lavadero`, `.../estado`, `GET .../agenda`, `GET /v1/yo/historial` |
| Reportes (SPEC-005) | `GET .../reportes/{tipo}` (estados, ingresos, servicios, ocupacion, clientes), `GET .../clientes/{id}/historial` |

No existe `DELETE` sobre puestos, servicios ni tipos: se desactivan y se reactivan (405, BR-111, AC-120 b). Los recordatorios no tienen endpoint.

## 12. Decisiones clave (ADR)

| ADR | Decisión | Por qué |
|---|---|---|
| ADR-001 | Monolito modular con tres contenedores; el bot es cliente delgado | Una sola persona, plazo corto, regla crítica resoluble con transacciones locales |
| ADR-002 | Capas pragmáticas con núcleo de reglas puras | Reglas difíciles (franjas, reacomodo, plazos) probables con reloj fijo |
| ADR-003 | Python 3.12, FastAPI, SQLAlchemy 2 síncrono, Alembic, PostgreSQL 16, python-telegram-bot, APScheduler | Preferencia del estudiante y simplicidad |
| ADR-004 | Recordatorios con tabla única y tarea periódica en la API | Sin cola ni servicio extra |
| ADR-005 | Concurrencia con bloqueo por lavadero y restricción de exclusión | Integridad (DRV-001) con la menor complejidad |
| ADR-006 | Clave de servicio y `X-Telegram-Id` entre bot y API | El bot es el único cliente; la API no se expone |
| ADR-007 | Hora local en horarios, `timestamptz` UTC en instantes, reloj inyectable | Bordes al minuto correctos y probables |
| ADR-008 | Mensajes del sistema desde el backend, después del commit y fuera de toda transacción | Telegram lento no retiene bloqueos |
| ADR-009 | Formularios conversacionales en la memoria del bot; la API valida todo de nuevo al confirmar | Simplicidad; nada se guarda sin confirmar |
| ADR-010 | Unicidad e idempotencia en la base (índices únicos, `ON CONFLICT`) | Sin carreras en usuarios, lavaderos, nombres y códigos |
| ADR-011 | Versión esperada en operaciones sobre una reserva | Cancelar y modificar a la vez no pueden quedar aplicadas las dos (AC-325, AC-326) |

Otras decisiones de diseño (sección 11 de la ARQ): opciones de menú entregadas por la API (`GET /v1/yo`) y solo pintadas por el bot; normalización de nombres sin tildes ni espacios sobrantes para detectar duplicados; código de invitación de 8 caracteres y código del lavadero `LAV-XXXXXX` generados con `secrets`; estado «Vencido» derivado (sin tarea programada); reservas en curso fijas para reacomodo y desactivación (DEC-213).

## 13. Riesgos técnicos y cómo se mitigan

| Riesgo | Mitigación |
|---|---|
| R-001 El plazo no alcanza para todos los AC | Priorización P1/P2/P3; P1 de Inc 1 a 5 primero |
| R-002 Pruebas de concurrencia intermitentes | Punto de pausa, 10 repeticiones, prueba de control sin bloqueo, invariantes por SQL |
| R-003 El reacomodo no reproduce algún AC | Pruebas unitarias de los AC de reacomodo escritas primero sobre las funciones puras |
| R-004 El bloqueo por lavadero retiene escrituras | Ninguna llamada a Telegram dentro de transacciones; tiempo máximo de 10 s |
| R-005 Filtración de la clave o del token | `.env` fuera del repositorio; API solo en 127.0.0.1 |
| R-006 Dos programadores si la API tuviera varios procesos | Un proceso fijado en el Dockerfile; bloqueos por reserva como respaldo |
| R-007 Errores de zona horaria o de borde | Todo «ahora» desde COMP-011; pruebas de bordes |
| R-009 Recordatorio Enviado sin entregar si la API cae justo en medio | Se acepta a cambio de no enviar nunca dos veces; queda en el log |

## 14. Incrementos y priorización

Cinco incrementos, uno por SPEC (ARQ-001 12E): Inc 1 identificación y roles; Inc 2 configuración; Inc 3 disponibilidad y reservas; Inc 4 gestión y atención más historial de clientes; Inc 5 recordatorios y reportes. Los AC se priorizan P1 (imprescindibles, 95), P2 y P3 (12F); se implementó la **pasada P1 completa** de los cinco incrementos (EV-012). La matriz [`docs/matriz-trazabilidad.md`](../matriz-trazabilidad.md) cruza HU ↔ RF/BR ↔ código ↔ prueba.

## 15. Cambios posteriores a la ARQ

La ARQ-001 v1.2 está congelada y no se modificó. Los ajustes hechos al probar el bot en Telegram los días 1 y 2 de diciembre son de presentación del bot o usan endpoints que ya existían (DEC-572 a DEC-584, ver [04](04-evidencias-agentes.md#5-pruebas-manuales-en-telegram-y-correcciones-del-1-y-2-de-diciembre-ev-013)). Los dos más relevantes para la arquitectura:

- **Encabezado de contexto y menús de otro rol (DEC-579, DEC-580):** el bot usa una subclase de la clase `Bot` de la librería que, en cada mensaje, consulta `GET /v1/yo` para poner «📍 Lavadero · 👤 Rol» al inicio y quita los botones de los menús de otro contexto. La API no cambia; cuesta una consulta más por mensaje.
- **Elección tras registrar el lavadero (DEC-574):** usa la operación existente `PUT /v1/yo/eleccion`.
