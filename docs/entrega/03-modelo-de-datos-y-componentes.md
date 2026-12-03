# 03. Modelo de datos y componentes

Resume el modelo de datos real de la base (PostgreSQL 16, creado con las migraciones Alembic `0001` a `0007`) y los componentes del backend y del bot. Fuentes: `backend/app/persistencia/modelos.py`, `backend/alembic/versions/`, [ARQ-001 v1.2](../arquitectura/aprobadas/ARQ-001_v1.2.md) (secciones 8, 12A y 12D) y el código. Los campos de la tabla de cada entidad se generaron leyendo `modelos.py`, para que coincidan con el código.

## Índice

1. [Resumen del modelo de datos](#1-resumen-del-modelo-de-datos)
2. [Diagrama entidad-relación (Mermaid)](#2-diagrama-entidad-relación-mermaid)
3. [Tablas, campos y relaciones](#3-tablas-campos-y-relaciones)
   - [usuario](#tabla-usuario)
   - [lavadero](#tabla-lavadero)
   - [vinculacion](#tabla-vinculacion)
   - [asociacion_cliente](#tabla-asociacion_cliente)
   - [codigo_invitacion](#tabla-codigo_invitacion)
   - [registro_auditoria](#tabla-registro_auditoria)
   - [horario_dia](#tabla-horario_dia)
   - [puesto](#tabla-puesto)
   - [tipo_vehiculo](#tabla-tipo_vehiculo)
   - [servicio](#tabla-servicio)
   - [tarifa](#tabla-tarifa)
   - [reserva](#tabla-reserva)
   - [cambio_estado_reserva](#tabla-cambio_estado_reserva)
   - [recordatorio](#tabla-recordatorio)
4. [Restricciones que protegen la regla crítica](#4-restricciones-que-protegen-la-regla-crítica)
5. [Componentes del backend](#5-componentes-del-backend)
6. [Componentes del bot](#6-componentes-del-bot)
7. [Cómo se conectan](#7-cómo-se-conectan)

## 1. Resumen del modelo de datos

La base tiene **14 tablas del dominio** definidas en `modelos.py` y la tabla de control `alembic_version` que crea Alembic para registrar la migración aplicada: **15 tablas en total** en la base de datos. Todas las tablas de un lavadero llevan `lavadero_id`, y las claves foráneas compuestas (`id`, `lavadero_id`) impiden mezclar datos de dos lavaderos (BR-002, BR-003 de SPEC-001; ARQ-001 12A). Los instantes se guardan como `timestamptz` en UTC y se muestran en hora de Bogotá (ADR-007, DEC-202).

| Tabla | Módulo | Para qué sirve |
|---|---|---|
| [`usuario`](#tabla-usuario) | Identidad | Tabla de plataforma (RF-001, RF-003, RF-011, BR-001). |
| [`lavadero`](#tabla-lavadero) | Identidad / Configuración | RF-005, RF-006, RF-016, RF-017. Fila objeto del bloqueo FOR NO KEY UPDATE (ADR-005). |
| [`vinculacion`](#tabla-vinculacion) | Identidad | Rol de trabajo de un usuario en un lavadero (RF-005, RF-008, RF-009, BR-008, BR-009). |
| [`asociacion_cliente`](#tabla-asociacion_cliente) | Identidad | Cliente asociado a un lavadero (RF-004, BR-009, BR-016). |
| [`codigo_invitacion`](#tabla-codigo_invitacion) | Identidad | Código de invitación de operarios (RF-007, RF-008, RF-018, RF-019, BR-010). |
| [`registro_auditoria`](#tabla-registro_auditoria) | Auditoría (transversal) | RF-013, BR-006. Sin endpoint de consulta; se revisa con SQL (DEC-019). |
| [`horario_dia`](#tabla-horario_dia) | Configuración | RF-101, BR-103 (SPEC-002). Un tramo por día; un día sin fila es día cerrado. |
| [`puesto`](#tabla-puesto) | Configuración | RF-102, BR-102, BR-108 (SPEC-002). La capacidad real es el número de puestos Activos. El orden de creación es el orden de id (BR-204 de SPEC-003). |
| [`tipo_vehiculo`](#tabla-tipo_vehiculo) | Configuración | RF-103, BR-108, BR-111, BR-113 (SPEC-002). Columnas como puesto, sin creado_en (ARQ-001 12A). |
| [`servicio`](#tabla-servicio) | Configuración | RF-104, BR-108, BR-111, BR-113 (SPEC-002). Igual que tipo_vehiculo (ARQ-001 12A). |
| [`tarifa`](#tabla-tarifa) | Configuración | Combinación servicio y tipo de vehículo con duración y precio (RF-105, RF-106, BR-104). Las FK compuestas impiden mezclar lavaderos (ARQ-001 12A). |
| [`reserva`](#tabla-reserva) | Reservas y atención | RF-203, RF-204 (SPEC-003); ARQ-001 12A. Guarda la duración y el precio vigentes al crearla (BR-112 de SPEC-002, BR-211). La restricción de exclusión por puesto e intervalo (ADR-005) y el índice único parcial de |
| [`cambio_estado_reserva`](#tabla-cambio_estado_reserva) | Reservas y atención | Historial de estados de la reserva (ARQ-001 12A). En el Inc 3 solo la fila de creación (estado_anterior nulo, Confirmada, responsable = el cliente, RF-210). |
| [`recordatorio`](#tabla-recordatorio) | Recordatorios | RF-400 a RF-402, BR-400 a BR-404, BR-413 (SPEC-005); ARQ-001 12A y 12H. Hereda el lavadero de la reserva. A lo sumo uno Programado por reserva (índice único parcial de la migración 0007). |
| `alembic_version` | Infraestructura | Guarda la versión de migración aplicada (la crea Alembic; no es del dominio). |

## 2. Diagrama entidad-relación (Mermaid)

```mermaid
erDiagram
  USUARIO ||--o{ VINCULACION : "tiene"
  USUARIO ||--o{ ASOCIACION_CLIENTE : "tiene"
  USUARIO ||--o{ RESERVA : "es cliente de"
  LAVADERO ||--o{ VINCULACION : "tiene"
  LAVADERO ||--o{ ASOCIACION_CLIENTE : "tiene"
  LAVADERO ||--o{ CODIGO_INVITACION : "genera"
  LAVADERO ||--o{ HORARIO_DIA : "define"
  LAVADERO ||--o{ PUESTO : "tiene"
  LAVADERO ||--o{ TIPO_VEHICULO : "define"
  LAVADERO ||--o{ SERVICIO : "ofrece"
  LAVADERO ||--o{ TARIFA : "define"
  LAVADERO ||--o{ RESERVA : "recibe"
  SERVICIO ||--o{ TARIFA : "tiene"
  TIPO_VEHICULO ||--o{ TARIFA : "tiene"
  SERVICIO ||--o{ RESERVA : "se reserva"
  TIPO_VEHICULO ||--o{ RESERVA : "se reserva"
  PUESTO ||--o{ RESERVA : "ocupa"
  RESERVA ||--o{ CAMBIO_ESTADO_RESERVA : "registra"
  RESERVA ||--o{ RECORDATORIO : "tiene"
  CODIGO_INVITACION |o--o| VINCULACION : "origina"
  LAVADERO ||--o{ REGISTRO_AUDITORIA : "registra"
  USUARIO {
    bigint id PK
    bigint telegram_id UK
    text nombre
    text alias
    text telefono
    int aviso_version
    timestamptz aviso_aceptado_en
    bigint lavadero_elegido_id FK
    text rol_elegido
    timestamptz creado_en
  }
  LAVADERO {
    bigint id PK
    text nombre
    text direccion
    text ciudad
    text telefono
    text nombre_norm
    text direccion_norm
    text ciudad_norm
    text estado
    text codigo_publico UK
    int intervalo_min
    int anticipacion_h
    int horizonte_d
    int plazo_h
    int max_reservas_activas
    timestamptz creado_en
  }
  VINCULACION {
    bigint id PK
    bigint usuario_id FK
    bigint lavadero_id FK
    text rol
    text estado
    bigint codigo_id FK
    timestamptz creado_en
    timestamptz desvinculado_en
    bigint desvinculado_por FK
  }
  ASOCIACION_CLIENTE {
    bigint id PK
    bigint usuario_id FK
    bigint lavadero_id FK
    timestamptz creado_en
  }
  CODIGO_INVITACION {
    bigint id PK
    bigint lavadero_id FK
    text codigo UK
    text estado
    bigint generado_por FK
    timestamptz generado_en
    timestamptz vence_en
    bigint usado_por FK
    timestamptz usado_en
    bigint anulado_por FK
    timestamptz anulado_en
  }
  REGISTRO_AUDITORIA {
    bigint id PK
    bigint lavadero_id FK
    bigint responsable_id FK
    text accion
    text entidad
    bigint entidad_id
    jsonb datos
    timestamptz creado_en
  }
  HORARIO_DIA {
    bigint id PK
    bigint lavadero_id FK
    int dia_semana
    time apertura
    time cierre
  }
  PUESTO {
    bigint id PK
    bigint lavadero_id FK
    text nombre
    text nombre_norm
    text estado
    timestamptz creado_en
  }
  TIPO_VEHICULO {
    bigint id PK
    bigint lavadero_id FK
    text nombre
    text nombre_norm
    text estado
  }
  SERVICIO {
    bigint id PK
    bigint lavadero_id FK
    text nombre
    text nombre_norm
    text estado
  }
  TARIFA {
    bigint id PK
    bigint lavadero_id FK
    bigint servicio_id
    bigint tipo_vehiculo_id
    int duracion_min
    int precio
  }
  RESERVA {
    bigint id PK
    bigint lavadero_id FK
    bigint cliente_id FK
    bigint servicio_id
    bigint tipo_vehiculo_id
    bigint puesto_id
    timestamptz inicio
    timestamptz fin
    date fecha_local
    int duracion_min
    int precio
    text estado
    text cancelado_por
    int version
    timestamptz creado_en
    timestamptz actualizado_en
  }
  CAMBIO_ESTADO_RESERVA {
    bigint id PK
    bigint reserva_id
    bigint lavadero_id
    text estado_anterior
    text estado_nuevo
    bigint responsable_id FK
    timestamptz creado_en
  }
  RECORDATORIO {
    bigint id PK
    bigint reserva_id
    bigint lavadero_id
    timestamptz momento_m
    text estado
    timestamptz creado_en
    timestamptz procesado_en
    text detalle
  }
```

Notación: `PK` clave primaria, `UK` valor único, `FK` clave foránea. Las claves foráneas compuestas (por ejemplo `reserva` hacia `puesto` por `puesto_id` y `lavadero_id`) se listan en la sección 3.

## 3. Tablas, campos y relaciones

### Tabla `usuario`
<a id="tabla-usuario"></a>

Tabla de plataforma (RF-001, RF-003, RF-011, BR-001).

| Campo | Tipo | Obligatorio | Clave / relación |
|---|---|---|---|
| `id` | bigint | sí | PK |
| `telegram_id` | bigint | sí | UK |
| `nombre` | text | sí |  |
| `alias` | text | no |  |
| `telefono` | text | no |  |
| `aviso_version` | int | sí |  |
| `aviso_aceptado_en` | timestamptz | sí |  |
| `lavadero_elegido_id` | bigint | no | FK → `lavadero.id` |
| `rol_elegido` | text | no |  |
| `creado_en` | timestamptz | sí |  |

Validaciones (CHECK): `telefono_formato`, `aviso_version_valida`, `rol_elegido_valido`, `eleccion_completa`.

### Tabla `lavadero`
<a id="tabla-lavadero"></a>

RF-005, RF-006, RF-016, RF-017. Fila objeto del bloqueo FOR NO KEY UPDATE (ADR-005).

| Campo | Tipo | Obligatorio | Clave / relación |
|---|---|---|---|
| `id` | bigint | sí | PK |
| `nombre` | text | sí |  |
| `direccion` | text | sí |  |
| `ciudad` | text | sí |  |
| `telefono` | text | sí |  |
| `nombre_norm` | text | sí |  |
| `direccion_norm` | text | sí |  |
| `ciudad_norm` | text | sí |  |
| `estado` | text | sí |  |
| `codigo_publico` | text | sí | UK |
| `intervalo_min` | int | sí |  |
| `anticipacion_h` | int | sí |  |
| `horizonte_d` | int | sí |  |
| `plazo_h` | int | sí |  |
| `max_reservas_activas` | int | sí |  |
| `creado_en` | timestamptz | sí |  |

Restricciones de relación y unicidad: Único `uq_lavadero_identidad`.

Validaciones (CHECK): `intervalo_valido`, `anticipacion_valida`, `horizonte_valido`, `plazo_valido`, `max_reservas_valido`, `nombre_longitud`, `direccion_longitud`, `ciudad_longitud`, `telefono_formato`, `estado_valido`, `codigo_publico_formato`.

### Tabla `vinculacion`
<a id="tabla-vinculacion"></a>

Rol de trabajo de un usuario en un lavadero (RF-005, RF-008, RF-009, BR-008, BR-009).

| Campo | Tipo | Obligatorio | Clave / relación |
|---|---|---|---|
| `id` | bigint | sí | PK |
| `usuario_id` | bigint | sí | FK → `usuario.id` |
| `lavadero_id` | bigint | sí | FK → `lavadero.id` |
| `rol` | text | sí |  |
| `estado` | text | sí |  |
| `codigo_id` | bigint | no | FK → `codigo_invitacion.id` |
| `creado_en` | timestamptz | sí |  |
| `desvinculado_en` | timestamptz | no |  |
| `desvinculado_por` | bigint | no | FK → `usuario.id` |

Validaciones (CHECK): `rol_valido`, `estado_valido`, `administrador_siempre_activo`.

### Tabla `asociacion_cliente`
<a id="tabla-asociacion_cliente"></a>

Cliente asociado a un lavadero (RF-004, BR-009, BR-016).

| Campo | Tipo | Obligatorio | Clave / relación |
|---|---|---|---|
| `id` | bigint | sí | PK |
| `usuario_id` | bigint | sí | FK → `usuario.id` |
| `lavadero_id` | bigint | sí | FK → `lavadero.id` |
| `creado_en` | timestamptz | sí |  |

Restricciones de relación y unicidad: Único `uq_asociacion_cliente`.

### Tabla `codigo_invitacion`
<a id="tabla-codigo_invitacion"></a>

Código de invitación de operarios (RF-007, RF-008, RF-018, RF-019, BR-010).

| Campo | Tipo | Obligatorio | Clave / relación |
|---|---|---|---|
| `id` | bigint | sí | PK |
| `lavadero_id` | bigint | sí | FK → `lavadero.id` |
| `codigo` | text | sí | UK |
| `estado` | text | sí |  |
| `generado_por` | bigint | sí | FK → `usuario.id` |
| `generado_en` | timestamptz | sí |  |
| `vence_en` | timestamptz | sí |  |
| `usado_por` | bigint | no | FK → `usuario.id` |
| `usado_en` | timestamptz | no |  |
| `anulado_por` | bigint | no | FK → `usuario.id` |
| `anulado_en` | timestamptz | no |  |

Validaciones (CHECK): `codigo_formato`, `estado_valido`, `vence_en_24_horas`, `coherencia_estado`.

### Tabla `registro_auditoria`
<a id="tabla-registro_auditoria"></a>

RF-013, BR-006. Sin endpoint de consulta; se revisa con SQL (DEC-019).

| Campo | Tipo | Obligatorio | Clave / relación |
|---|---|---|---|
| `id` | bigint | sí | PK |
| `lavadero_id` | bigint | no | FK → `lavadero.id` |
| `responsable_id` | bigint | no | FK → `usuario.id` |
| `accion` | text | sí |  |
| `entidad` | text | no |  |
| `entidad_id` | bigint | no |  |
| `datos` | jsonb | no |  |
| `creado_en` | timestamptz | sí |  |

### Tabla `horario_dia`
<a id="tabla-horario_dia"></a>

RF-101, BR-103 (SPEC-002). Un tramo por día; un día sin fila es día cerrado.

| Campo | Tipo | Obligatorio | Clave / relación |
|---|---|---|---|
| `id` | bigint | sí | PK |
| `lavadero_id` | bigint | sí | FK → `lavadero.id` |
| `dia_semana` | int | sí |  |
| `apertura` | time | sí |  |
| `cierre` | time | sí |  |

Restricciones de relación y unicidad: Único `uq_horario_dia`.

Validaciones (CHECK): `dia_semana_valido`, `apertura_antes_de_cierre`.

### Tabla `puesto`
<a id="tabla-puesto"></a>

RF-102, BR-102, BR-108 (SPEC-002). La capacidad real es el número de puestos Activos. El orden de creación es el orden de id (BR-204 de SPEC-003).

| Campo | Tipo | Obligatorio | Clave / relación |
|---|---|---|---|
| `id` | bigint | sí | PK |
| `lavadero_id` | bigint | sí | FK → `lavadero.id` |
| `nombre` | text | sí |  |
| `nombre_norm` | text | sí |  |
| `estado` | text | sí |  |
| `creado_en` | timestamptz | sí |  |

Restricciones de relación y unicidad: Único `uq_puesto_nombre`; Único `uq_puesto_id_lavadero`.

Validaciones (CHECK): `nombre_longitud`, `estado_valido`.

### Tabla `tipo_vehiculo`
<a id="tabla-tipo_vehiculo"></a>

RF-103, BR-108, BR-111, BR-113 (SPEC-002). Columnas como puesto, sin creado_en (ARQ-001 12A).

| Campo | Tipo | Obligatorio | Clave / relación |
|---|---|---|---|
| `id` | bigint | sí | PK |
| `lavadero_id` | bigint | sí | FK → `lavadero.id` |
| `nombre` | text | sí |  |
| `nombre_norm` | text | sí |  |
| `estado` | text | sí |  |

Restricciones de relación y unicidad: Único `uq_tipo_vehiculo_nombre`; Único `uq_tipo_vehiculo_id_lavadero`.

Validaciones (CHECK): `nombre_longitud`, `estado_valido`.

### Tabla `servicio`
<a id="tabla-servicio"></a>

RF-104, BR-108, BR-111, BR-113 (SPEC-002). Igual que tipo_vehiculo (ARQ-001 12A).

| Campo | Tipo | Obligatorio | Clave / relación |
|---|---|---|---|
| `id` | bigint | sí | PK |
| `lavadero_id` | bigint | sí | FK → `lavadero.id` |
| `nombre` | text | sí |  |
| `nombre_norm` | text | sí |  |
| `estado` | text | sí |  |

Restricciones de relación y unicidad: Único `uq_servicio_nombre`; Único `uq_servicio_id_lavadero`.

Validaciones (CHECK): `nombre_longitud`, `estado_valido`.

### Tabla `tarifa`
<a id="tabla-tarifa"></a>

Combinación servicio y tipo de vehículo con duración y precio (RF-105, RF-106, BR-104). Las FK compuestas impiden mezclar lavaderos (ARQ-001 12A).

| Campo | Tipo | Obligatorio | Clave / relación |
|---|---|---|---|
| `id` | bigint | sí | PK |
| `lavadero_id` | bigint | sí | FK → `lavadero.id` |
| `servicio_id` | bigint | sí |  |
| `tipo_vehiculo_id` | bigint | sí |  |
| `duracion_min` | int | sí |  |
| `precio` | int | sí |  |

Restricciones de relación y unicidad: FK compuesta (servicio_id, lavadero_id) → `servicio`; FK compuesta (tipo_vehiculo_id, lavadero_id) → `tipo_vehiculo`; Único `uq_tarifa_combinacion`.

Validaciones (CHECK): `duracion_positiva`, `precio_positivo`.

### Tabla `reserva`
<a id="tabla-reserva"></a>

RF-203, RF-204 (SPEC-003); ARQ-001 12A. Guarda la duración y el precio vigentes al crearla (BR-112 de SPEC-002, BR-211). La restricción de exclusión por puesto e intervalo (ADR-005) y el índice único parcial de solicitudes idénticas (ADR-010) viven en la migración 0006.

| Campo | Tipo | Obligatorio | Clave / relación |
|---|---|---|---|
| `id` | bigint | sí | PK |
| `lavadero_id` | bigint | sí | FK → `lavadero.id` |
| `cliente_id` | bigint | sí | FK → `usuario.id` |
| `servicio_id` | bigint | sí |  |
| `tipo_vehiculo_id` | bigint | sí |  |
| `puesto_id` | bigint | sí |  |
| `inicio` | timestamptz | sí |  |
| `fin` | timestamptz | sí |  |
| `fecha_local` | date | sí |  |
| `duracion_min` | int | sí |  |
| `precio` | int | sí |  |
| `estado` | text | sí |  |
| `cancelado_por` | text | no |  |
| `version` | int | sí |  |
| `creado_en` | timestamptz | sí |  |
| `actualizado_en` | timestamptz | sí |  |

Restricciones de relación y unicidad: FK compuesta (servicio_id, lavadero_id) → `servicio`; FK compuesta (tipo_vehiculo_id, lavadero_id) → `tipo_vehiculo`; FK compuesta (puesto_id, lavadero_id) → `puesto`; Único `uq_reserva_id_lavadero`.

Validaciones (CHECK): `estado_valido`.

### Tabla `cambio_estado_reserva`
<a id="tabla-cambio_estado_reserva"></a>

Historial de estados de la reserva (ARQ-001 12A). En el Inc 3 solo la fila de creación (estado_anterior nulo, Confirmada, responsable = el cliente, RF-210).

| Campo | Tipo | Obligatorio | Clave / relación |
|---|---|---|---|
| `id` | bigint | sí | PK |
| `reserva_id` | bigint | sí |  |
| `lavadero_id` | bigint | sí |  |
| `estado_anterior` | text | no |  |
| `estado_nuevo` | text | sí |  |
| `responsable_id` | bigint | sí | FK → `usuario.id` |
| `creado_en` | timestamptz | sí |  |

Restricciones de relación y unicidad: FK compuesta (reserva_id, lavadero_id) → `reserva`.

### Tabla `recordatorio`
<a id="tabla-recordatorio"></a>

RF-400 a RF-402, BR-400 a BR-404, BR-413 (SPEC-005); ARQ-001 12A y 12H. Hereda el lavadero de la reserva. A lo sumo uno Programado por reserva (índice único parcial de la migración 0007).

| Campo | Tipo | Obligatorio | Clave / relación |
|---|---|---|---|
| `id` | bigint | sí | PK |
| `reserva_id` | bigint | sí |  |
| `lavadero_id` | bigint | sí |  |
| `momento_m` | timestamptz | sí |  |
| `estado` | text | sí |  |
| `creado_en` | timestamptz | sí |  |
| `procesado_en` | timestamptz | no |  |
| `detalle` | text | no |  |

Restricciones de relación y unicidad: FK compuesta (reserva_id, lavadero_id) → `reserva`.

Validaciones (CHECK): `estado_valido`.

## 4. Restricciones que protegen la regla crítica

- **Exclusión por puesto** (migración `0006`): `EXCLUDE USING gist (puesto_id WITH =, tstzrange(inicio, fin, '[)') WITH &&)` sobre las reservas no canceladas (`WHERE estado <> "Cancelada"`, diferida al commit). Es la red de seguridad: dos reservas no pueden cruzarse en el mismo puesto (ADR-005, SPEC-003 BR-203). Necesita la extensión `btree_gist`.
- **Índice único parcial `uq_reserva_identica`**: una sola reserva Confirmada idéntica por cliente (mismo lavadero, servicio, tipo de vehículo e inicio): evita la solicitud repetida (ADR-010, SPEC-003 BR-209).
- **Un solo recordatorio Programado por reserva** (migración `0007`, índice único parcial) e índice `ix_recordatorio_pendientes` para la tarea periódica (ADR-004).
- **Un solo administrador por lavadero** y **un solo rol de trabajo Activo por usuario y lavadero** (`uq_vinculacion_administrador`, `uq_vinculacion_activa`) (índices únicos parciales de la migración `0001`; SPEC-001 BR-008, BR-009).
- **Bloqueo por lavadero** (`SELECT ... FOR NO KEY UPDATE` sobre la fila de `lavadero`) en toda operación que cambia ocupación, horario, puestos o vinculaciones, más el bloqueo consultivo `pg_advisory_xact_lock(reserva_id)` al cancelar o modificar (ADR-005, ARQ-001 12C).
- Unicidad e idempotencia en la base y no en el código: `telegram_id`, `codigo_publico`, nombre/dirección/ciudad normalizados del lavadero, nombres de puesto, servicio y tipo por lavadero (ADR-010; BR-012 de SPEC-001, BR-108 de SPEC-002).

## 5. Componentes del backend

El backend es un monolito modular FastAPI (ADR-001) con capas pragmáticas: router (HTTP), servicio (caso de uso, transacción, permisos, auditoría), repositorio (consultas) y un núcleo de **reglas puras** en `dominio/` que no toca la base y se prueba con reloj fijo (ADR-002). Numeración COMP según ARQ-001 sección 8.

| Componente | Archivos | Responsabilidad | SPEC / ADR |
|---|---|---|---|
| COMP-002 API HTTP | `backend/app/main.py`, `api/*.py` | Routers `/v1` por módulo, verificación de la clave de servicio y del `X-Telegram-Id`, traducción de errores de dominio a JSON `{codigo, mensaje, datos}`; `operaciones.py` clasifica cada ruta por el rol que exige. | ADR-006, ARQ-001 12B |
| COMP-003 Identidad y permisos | `servicios/identidad.py`, `servicios/permisos.py`, `dominio/lavadero.py`, `dominio/normalizacion.py`, `dominio/opciones_menu.py` | Aviso y registro, lavaderos y duplicados, códigos de invitación, vinculaciones, elección de lavadero y rol, **guardia única `autorizar()`** y opciones de menú por rol. | SPEC-001; ADR-006, ADR-010 |
| COMP-004 Configuración | `servicios/configuracion.py`, `dominio/configuracion.py` | Datos del lavadero, horario, puestos, tipos, servicios, tarifas, parámetros y activación; rechazo si el cambio deja reservas fuera de horario o sin puesto (RF-111). | SPEC-002 |
| COMP-005 Disponibilidad y reservas | `servicios/reservas.py`, `dominio/disponibilidad.py`, `dominio/reacomodo.py`, `dominio/plazos.py`, `dominio/transiciones.py` | Motor de franjas, capacidad real, asignación de puesto y reacomodo (funciones puras) y creación de reservas con bloqueo por lavadero. | SPEC-003; ADR-005, ARQ-001 12C |
| COMP-006 Gestión y atención | `servicios/atencion.py`, `api/atencion.py` | Cancelar, modificar, estados En atención / Finalizada / No asistió, agendas e historial, con versión esperada. | SPEC-004; ADR-011 |
| COMP-007 Recordatorios | `servicios/recordatorios.py`, `programador.py` | Programa, anula y envía el recordatorio (tarea periódica APScheduler cada 10 s con conexión dedicada y bloqueo consultivo). | SPEC-005; ADR-004 |
| COMP-008 Reportes | `servicios/reportes.py`, `dominio/reportes.py`, `api/reportes.py` | Reportes de estados, ingresos, servicios, ocupación y clientes; historial de un cliente para el administrador. | SPEC-005 |
| COMP-009 Persistencia | `persistencia/modelos.py`, `sesion.py`, `bloqueos.py`, `repositorios/*.py`, `alembic/` | Modelos SQLAlchemy, sesión por solicitud, bloqueos de la base y migraciones. | ADR-003, ADR-005 |
| COMP-010 Notificador de Telegram | `integraciones/telegram.py` | Envía mensajes iniciados por el sistema (recordatorios, avisos) después del commit, un intento y 10 segundos como máximo. | ADR-008 |
| COMP-011 Reloj | `reloj.py` | «Ahora» en UTC, conversión a America/Bogota y reloj fijo para pruebas. | ADR-007 |
| COMP-012 Auditoría | `servicios/auditoria.py` | Registra fecha, hora, responsable, acción y entidad en la misma transacción. | BR-006, BR-110 |
| COMP-013 Semilla de demo | `scripts/semilla_demo.py` | Carga datos ficticios repetibles para la demostración. | ARQ-001 12G |

## 6. Componentes del bot

El bot (COMP-001) usa python-telegram-bot en modo polling con botones en línea. **No decide permisos ni reglas**: traduce conversaciones a llamadas HTTP a la API y respuestas a mensajes (ADR-001, ADR-006). Los formularios viven en la memoria del bot (ADR-009) y la API los valida de nuevo al confirmar.

| Módulo | Archivo | Responsabilidad |
|---|---|---|
| Arranque | `bot/bot/main.py` | Crea la aplicación, registra los manejadores y arranca el polling. |
| Cliente de la API | `bot/bot/api_cliente.py` | Llamadas HTTP con `X-Clave-Servicio` y `X-Telegram-Id`, máximo 20 s (ADR-006). |
| Encabezado y menús de otro contexto | `bot/bot/contexto_bot.py` | Pone «📍 Lavadero · 👤 Rol» al inicio de cada mensaje y quita los botones de los menús de otro lavadero o rol (DEC-579, DEC-580). |
| Textos y teclados | `bot/bot/textos.py`, `teclados.py` | Mensajes y botones según la guía de estilo (`docs/guia-estilo-bot.md`). |
| Perfil | `bot/bot/perfil.py` | Seguimiento de nombre y alias enviados a la API (TQ-012). |
| Inicio y elección de contexto | `handlers/inicio.py` | `/start`, aviso de datos, menú por rol, «Mi cuenta» y elección de lavadero y rol (HU-001, HU-008). |
| Lavadero y códigos | `handlers/lavadero.py` | Registrar lavadero, unirse como cliente, invitar operario, código de operario y enlace (HU-002 a HU-007). |
| Configuración | `handlers/configuracion.py` | Horario, puestos, tipos, servicios y tarifas, parámetros, activación, datos del lavadero y consulta de servicios (HU-100 a HU-107). |
| Reservar | `handlers/reservas.py` | Tipo, servicio, fecha, hora, resumen y confirmación; mis reservas (HU-200 a HU-205). |
| Gestión del cliente | `handlers/gestion.py` | Cancelar, cambiar fecha y hora e historial (HU-300, HU-301, HU-306). |
| Agenda y atención | `handlers/agenda.py` | Agenda del operario y del administrador, estados de atención y cancelación por el administrador (HU-302 a HU-305). |
| Reportes | `handlers/reportes.py` | Reportes y historial de clientes del administrador (HU-402 a HU-406). |

## 7. Cómo se conectan

```mermaid
flowchart LR
  T[Telegram] -- polling --> B[bot]
  B -- "HTTP /v1 + clave de servicio + X-Telegram-Id" --> A[API FastAPI]
  A -- SQLAlchemy --> D[(PostgreSQL 16)]
  A -- "sendMessage (recordatorios y avisos)" --> T
  P[Programador APScheduler] -. dentro de la API .- A
```

Más detalle de decisiones, concurrencia y recordatorios en [02-especificacion-tecnica-arquitectura.md](02-especificacion-tecnica-arquitectura.md).
