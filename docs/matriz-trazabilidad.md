# Matriz de trazabilidad — ReservaLavadero

La actualiza el agente `revisor-trazabilidad` al cerrar cada HU.

Diseño de referencia: ARQ-001 v1.2 (`docs/arquitectura/aprobadas/ARQ-001_v1.2.md`, aprobada el 2026-11-25). La columna Diseño indica el incremento de la sección 12E; la columna Prioridad AC toma la prioridad de cada AC de la sección 12F (P1 imprescindible, P2 importante, P3 caso límite secundario).

| HU | RF | BR | Diseño | Código | AC | Prioridad AC (ARQ-001 v1.2, 12F) | Pruebas | Estado |
|---|---|---|---|---|---|---|---|---|
| HU-001 | RF-001, RF-002, RF-003, RF-013, RF-014 | BR-001, BR-006, BR-019 | ARQ-001 v1.2, Inc 1 | backend/app/api/identidad.py; backend/app/servicios/identidad.py; backend/app/persistencia/repositorios/identidad.py; backend/app/dominio/opciones_menu.py; backend/app/api/dependencias.py; backend/app/servicios/auditoria.py; bot/bot/handlers/inicio.py; bot/bot/teclados.py; bot/bot/textos.py; bot/bot/perfil.py (detalle abajo) | AC-001, AC-002, AC-003, AC-031, AC-038 | P1: AC-001, AC-002, AC-003, AC-031; P2: AC-038 | backend/tests/api/test_hu001_identificacion.py; backend/tests/concurrencia/test_ac_003_aceptacion_aviso.py; backend/tests/unit/test_opciones_menu.py; bot/tests/test_inicio.py. Backend 32 pasan, 3 omitidas; bot 25 pasan (docs/pruebas/evidencias/20261126-HU-001.md); siguen pasando en la suite de HU-008 (backend 62/5 omitidas, bot 45) y en la de HU-003/HU-002 (backend 120/3 omitidas, bot 98; docs/pruebas/evidencias/20261126-HU-003-HU-002.md) | Parcial: AC-001, AC-002 y AC-003 cubiertos; AC-031 a cubierto; AC-031 b cubierto en registrar lavadero (HU-003) y enlace del lavadero (HU-002); solo queda PENDIENTE el caso de ingresar código (DEC-504: omitido hasta HU-005, backend/tests/api/test_hu001_identificacion.py:345); AC-038 (P2) sin implementar; RF-014 sin implementar (no hay formulario en esta pasada, DEC-508). Hallazgos media 2, media 3 y baja 4 de la revisión 20261126 resueltos (ver detalle) |
| HU-002 | RF-004, RF-016 | BR-009, BR-016, BR-018; RNF-004 | ARQ-001 v1.2, Inc 1 | backend/app/servicios/identidad.py; backend/app/api/identidad.py; backend/app/persistencia/repositorios/identidad.py; bot/bot/handlers/inicio.py; bot/bot/handlers/lavadero.py; bot/bot/textos.py; bot/bot/teclados.py; bot/bot/main.py (detalle abajo) | AC-006, AC-026, AC-082 | P1: AC-006, AC-026; P2: AC-082 | backend/tests/api/test_hu002_asociacion.py (22 pasan); backend/tests/concurrencia/test_ac_079_081_082_lavadero_y_asociacion.py:250 (AC-082, marca p2); backend/tests/api/test_hu001_identificacion.py:318 (AC-031 b); bot/tests/test_lavadero.py; bot/tests/test_inicio.py:310. Suite: backend 120 pasan, 3 omitidas; bot 98 pasan (docs/pruebas/evidencias/20261126-HU-003-HU-002.md) | Cubierta: AC-006 a, b, c y AC-026 a, b, c (P1) cubiertos; AC-082 (P2) cubierto por adelantado. Falta prueba del administrador de un lavadero Activo que se asocia como cliente (BR-018, viñeta asociarse; hallazgo baja) |
| HU-003 | RF-005, RF-006, RF-013, RF-014, RF-016 | BR-005, BR-006, BR-008, BR-012; RNF-003, RNF-004 | ARQ-001 v1.2, Inc 1 | backend/app/dominio/lavadero.py; backend/app/dominio/normalizacion.py; backend/app/servicios/identidad.py; backend/app/api/identidad.py; backend/app/persistencia/repositorios/identidad.py; bot/bot/handlers/lavadero.py; bot/bot/handlers/inicio.py; bot/bot/textos.py; bot/bot/teclados.py; bot/bot/main.py (detalle abajo) | AC-007, AC-008, AC-010, AC-011, AC-059, AC-079, AC-081, AC-083, AC-085 | P1: AC-007; P2: AC-008, AC-010, AC-011, AC-079, AC-081; P3: AC-059, AC-083, AC-085 | backend/tests/api/test_hu003_registrar_lavadero.py (12 pasan); backend/tests/unit/test_datos_lavadero.py (18 pasan); backend/tests/concurrencia/test_ac_079_081_082_lavadero_y_asociacion.py:139, :170, :209 (AC-079, AC-081, marca p2); backend/tests/api/test_hu001_identificacion.py:292 (AC-031 b); bot/tests/test_lavadero.py (53 pasan en total con HU-002) | Parcial: AC-007 (P1) cubierto; AC-079 y AC-081 (P2) cubiertos por adelantado; AC-008 a, AC-010 y AC-011 (P2) con código pero sin pruebas de aceptación por ejemplo (solo unitarias y una de API por rechazo, DEC-520); AC-083 y AC-085 (P3) con código y solo pruebas unitarias; AC-059 (P3) y el descarte a los 30 minutos de RF-014/BR-005 sin implementar (DEC-527) |
| HU-004 | RF-007, RF-013, RF-015, RF-018, RF-019 | BR-005, BR-006, BR-010 | ARQ-001 v1.2, Inc 1 | pendiente | AC-008, AC-012, AC-029, AC-033, AC-041, AC-048 | P1: AC-012; P2: AC-008, AC-029, AC-033, AC-041, AC-048 | pendiente | Especificada (SPEC-001 v1.4 aprobada) |
| HU-005 | RF-008, RF-014 | BR-008, BR-009, BR-010 | ARQ-001 v1.2, Inc 1 | pendiente | AC-008, AC-013, AC-015, AC-029, AC-080 | P1: AC-013; P2: AC-008, AC-015, AC-029, AC-080 | pendiente | Especificada (SPEC-001 v1.4 aprobada) |
| HU-006 | RF-009, RF-012 | BR-005, BR-008, BR-015 (agenda del operario: HU-303 de SPEC-004) | ARQ-001 v1.2, Inc 1 (AC-027 en Inc 4) | pendiente | AC-008, AC-018, AC-019, AC-020, AC-027 | P2: AC-008, AC-018, AC-019, AC-020; AC-027: cubierto por AC de SPEC-004 (AC-316 ejemplo a, AC-322 ejemplo b) | pendiente | Especificada (SPEC-001 v1.4 aprobada) |
| HU-007 | RF-010, RF-017 | BR-002, BR-003, BR-018 | ARQ-001 v1.2, Inc 1 | pendiente | AC-016, AC-017, AC-018, AC-032, AC-084 | P1: AC-016, AC-017, AC-032, AC-084; P2: AC-018 | pendiente | Especificada (SPEC-001 v1.4 aprobada) |
| HU-008 | RF-011 (y RF-010 en la guardia) | BR-009 (y BR-002, BR-018 en la guardia); RNF-001; CL-013 | ARQ-001 v1.2, Inc 1 | backend/app/servicios/permisos.py; backend/app/servicios/identidad.py; backend/app/api/identidad.py; backend/app/persistencia/repositorios/identidad.py; backend/app/dominio/opciones_menu.py; bot/bot/handlers/inicio.py; bot/bot/teclados.py; bot/bot/textos.py (detalle abajo) | AC-021 | P1: AC-021 | backend/tests/api/test_hu008_eleccion.py (30 pasan, 2 omitidas); bot/tests/test_eleccion.py (20 pasan). Suite: backend 62 pasan, 5 omitidas; bot 45 pasan (docs/pruebas/evidencias/20261126-HU-008.md + prueba de DEC-517) | Parcial: AC-021 a cubierto de punta a punta; AC-021 b y c cubiertos sobre la guardia `autorizar()` con una operación de prueba (DEC-512); PENDIENTE: 2 pruebas de punta a punta con generar código omitidas hasta HU-004 (test_hu008_eleccion.py:304, :317) |
| Transversal SPEC-001 (sin HU) | RF-013 (RNF-005) | BR-006 | ARQ-001 v1.2, Inc 1 | pendiente | AC-023 | P2: AC-023 | pendiente | Especificada (SPEC-001 v1.4 aprobada) |
| HU-100 | RF-100, RF-101 | BR-103, BR-109, BR-114 | ARQ-001 v1.2, Inc 2 | pendiente | AC-102, AC-103, AC-104, AC-116, AC-117, AC-124, AC-128 | P1: AC-116, AC-117, AC-128; P2: AC-102, AC-103, AC-104; P3: AC-124 | pendiente | Especificada (SPEC-002 v1.1 aprobada) |
| HU-101 | RF-102 | BR-102, BR-111 | ARQ-001 v1.2, Inc 2 | pendiente | AC-111, AC-118, AC-122, AC-126 | P1: AC-118; P2: AC-111, AC-122, AC-126 | pendiente | Especificada (SPEC-002 v1.1 aprobada) |
| HU-102 | RF-103, RF-104, RF-105, RF-106 | BR-104, BR-108, BR-111, BR-112, BR-113 | ARQ-001 v1.2, Inc 2 | pendiente | AC-111, AC-115, AC-119, AC-120, AC-125, AC-126 | P1: AC-119; P2: AC-111, AC-115, AC-120, AC-125, AC-126 | pendiente | Especificada (SPEC-002 v1.1 aprobada) |
| HU-103 | RF-107 | BR-106 | ARQ-001 v1.2, Inc 2 | pendiente | AC-121 | P1: AC-121 | pendiente | Especificada (SPEC-002 v1.1 aprobada) |
| HU-104 | RF-108 | BR-105 | ARQ-001 v1.2, Inc 2 | pendiente | AC-105, AC-112, AC-113, AC-114, AC-127 | P1: AC-113, AC-114; P2: AC-105, AC-112, AC-127 | pendiente | Especificada (SPEC-002 v1.1 aprobada) |
| HU-105 | RF-109 | BR-101 | ARQ-001 v1.2, Inc 2 | pendiente | AC-101, AC-106, AC-107 | P1: AC-101, AC-106; P2: AC-107 | pendiente | Especificada (SPEC-002 v1.1 aprobada) |
| HU-106 | RF-111 | BR-107 | ARQ-001 v1.2, Inc 2 (pruebas con reservas en Inc 3) | pendiente | AC-109, AC-110, AC-117, AC-128 | P1: AC-109, AC-110, AC-117, AC-128 | pendiente | Especificada (SPEC-002 v1.1 aprobada) |
| HU-107 | RF-109 | BR-100 | ARQ-001 v1.2, Inc 2 | pendiente | AC-100, AC-123 | P1: AC-100; P2: AC-123 | pendiente | Especificada (SPEC-002 v1.1 aprobada) |
| Transversal SPEC-002 (sin HU) | RF-110, RF-112 | BR-110 | ARQ-001 v1.2, Inc 2 | pendiente | AC-100, AC-108 | P1: AC-100; P2: AC-108 | pendiente | Especificada (SPEC-002 v1.1 aprobada) |
| HU-200 | RF-200, RF-201, RF-211 | BR-200, BR-201, BR-202, BR-203, BR-207, BR-214 | ARQ-001 v1.2, Inc 3 | pendiente | AC-200 a AC-206, AC-229, AC-230 | P1: AC-200, AC-201, AC-202, AC-203, AC-204, AC-205, AC-206, AC-229, AC-230 | pendiente | Especificada (SPEC-003 v1.2 aprobada) |
| HU-201 | RF-202, RF-203, RF-204, RF-207, RF-210 | BR-204, BR-205, BR-211, BR-212 | ARQ-001 v1.2, Inc 3 | pendiente | AC-207 a AC-213, AC-230, AC-232 | P1: AC-207, AC-208, AC-209, AC-210, AC-211, AC-213, AC-230; P2: AC-212; P3: AC-232 | pendiente | Especificada (SPEC-003 v1.2 aprobada) |
| HU-202 | RF-205 | BR-210 | ARQ-001 v1.2, Inc 3 | pendiente | AC-218, AC-220 | P1: AC-218, AC-220 | pendiente | Especificada (SPEC-003 v1.2 aprobada) |
| HU-203 | RF-204 | BR-203, BR-205, BR-210 | ARQ-001 v1.2, Inc 3 | pendiente | AC-206, AC-208 a AC-210, AC-220, AC-221, AC-224 | P1: AC-206, AC-208, AC-209, AC-210, AC-220, AC-221, AC-224 | pendiente | Especificada (SPEC-003 v1.2 aprobada) |
| HU-204 | RF-206 | BR-208, BR-209 | ARQ-001 v1.2, Inc 3 | pendiente | AC-214, AC-216, AC-222, AC-223 | P1: AC-214, AC-216, AC-222, AC-223 | pendiente | Especificada (SPEC-003 v1.2 aprobada) |
| HU-205 | RF-208, RF-211 | BR-213 | ARQ-001 v1.2, Inc 3 | pendiente | AC-225, AC-226 | P1: AC-225; P2: AC-226 | pendiente | Especificada (SPEC-003 v1.2 aprobada) |
| HU-206 | RF-209 | BR-206 | ARQ-001 v1.2, Inc 3 | pendiente | AC-227, AC-228, AC-231, AC-233, AC-234 | P1: AC-227, AC-228, AC-231, AC-233, AC-234 | pendiente | Especificada (SPEC-003 v1.2 aprobada) |
| HU-300 | RF-300, RF-302, RF-308, RF-310 | BR-300, BR-301, BR-304, BR-313 | ARQ-001 v1.2, Inc 4 | pendiente | AC-300 a AC-305, AC-313, AC-325 | P1: AC-300, AC-301, AC-302, AC-303, AC-313, AC-325; P2: AC-304, AC-305 | pendiente | Especificada (SPEC-004 v1.3 aprobada) |
| HU-301 | RF-301, RF-302, RF-310 | BR-301, BR-302, BR-303, BR-313, BR-314 | ARQ-001 v1.2, Inc 4 | pendiente | AC-303, AC-305 a AC-312, AC-327 a AC-331 | P1: AC-303, AC-306, AC-308, AC-309, AC-312, AC-327, AC-328, AC-329, AC-330, AC-331; P2: AC-305, AC-307, AC-310, AC-311 | pendiente | Especificada (SPEC-004 v1.3 aprobada) |
| HU-302 | RF-303 | BR-304, BR-305 | ARQ-001 v1.2, Inc 4 | pendiente | AC-300, AC-305, AC-313 a AC-315, AC-325 | P1: AC-300, AC-313, AC-314, AC-325; P2: AC-305, AC-315 | pendiente | Especificada (SPEC-004 v1.3 aprobada) |
| HU-303 | RF-304, RF-309 | BR-309 | ARQ-001 v1.2, Inc 4 | pendiente | AC-300, AC-316 (SPEC-001 AC-027 a) | P1: AC-300, AC-316 | pendiente | Especificada (SPEC-004 v1.3 aprobada) |
| HU-304 | RF-306 | BR-306, BR-307, BR-308, BR-311 | ARQ-001 v1.2, Inc 4 | pendiente | AC-318 a AC-322 (AC-322 = SPEC-001 AC-027 b), AC-326 | P1: AC-318, AC-319, AC-320, AC-321, AC-326; P2: AC-322 | pendiente | Especificada (SPEC-004 v1.3 aprobada) |
| HU-305 | RF-305 | BR-310 | ARQ-001 v1.2, Inc 4 | pendiente | AC-300 (i), AC-317, AC-322 | P1: AC-300, AC-317; P2: AC-322 | pendiente | Especificada (SPEC-004 v1.3 aprobada) |
| HU-306 | RF-307 | BR-312 | ARQ-001 v1.2, Inc 4 | pendiente | AC-321, AC-323, AC-324 | P1: AC-321; P2: AC-323, AC-324 | pendiente | Especificada (SPEC-004 v1.3 aprobada) |
| HU-400 | RF-400, RF-401 | BR-400, BR-401, BR-403, BR-404, BR-405, BR-413 | ARQ-001 v1.2, Inc 5 | pendiente | AC-401 a AC-404, AC-408, AC-423 | P1: AC-401, AC-402, AC-423; P2: AC-403, AC-404, AC-408 | pendiente | Especificada (SPEC-005 v1.4 aprobada) |
| HU-401 | RF-402 | BR-402 | ARQ-001 v1.2, Inc 5 | pendiente | AC-405 a AC-407, AC-409 a AC-411 | P1: AC-405, AC-406, AC-410, AC-411; P2: AC-407, AC-409 | pendiente | Especificada (SPEC-005 v1.4 aprobada) |
| HU-402 | RF-403, RF-407, RF-408 | BR-406, BR-407, BR-408, BR-412 | ARQ-001 v1.2, Inc 5 | pendiente | AC-400, AC-412 a AC-414, AC-421, AC-422, AC-424, AC-425 | P1: AC-400, AC-412, AC-425; P2: AC-413, AC-414, AC-422, AC-424; P3: AC-421 | pendiente | Especificada (SPEC-005 v1.4 aprobada) |
| HU-403 | RF-404, RF-405, RF-407, RF-408 | BR-406, BR-407, BR-409, BR-410, BR-412 | ARQ-001 v1.2, Inc 5 | pendiente | AC-400, AC-414, AC-415, AC-416, AC-422, AC-425 | P1: AC-400, AC-415, AC-416, AC-425; P2: AC-414, AC-422 | pendiente | Especificada (SPEC-005 v1.4 aprobada) |
| HU-404 | RF-406, RF-407, RF-408 | BR-406, BR-407, BR-411, BR-412 | ARQ-001 v1.2, Inc 5 | pendiente | AC-400, AC-414, AC-417 a AC-420, AC-422, AC-424, AC-425 | P1: AC-400, AC-417, AC-425; P2: AC-414, AC-418, AC-422, AC-424; P3: AC-419, AC-420 | pendiente | Especificada (SPEC-005 v1.4 aprobada) |
| HU-405 | RF-407, RF-408, RF-409 | BR-405, BR-406, BR-407, BR-412, BR-414 | ARQ-001 v1.2, Inc 5 | pendiente | AC-400 f, AC-422, AC-424 d, AC-425, AC-426, AC-427, AC-429 a a e | P1: AC-400, AC-425, AC-426, AC-429; P2: AC-422, AC-424, AC-427 | pendiente | Especificada (SPEC-005 v1.4 aprobada) |
| HU-406 | RF-408, RF-410 | BR-405, BR-406, BR-412, BR-414 (Historial; SPEC-004 BR-312) | ARQ-001 v1.2, Inc 4 (AC-428) e Inc 5 (AC-425, AC-429 completos) | pendiente | AC-422, AC-425, AC-428, AC-429 a a g (SPEC-004 AC-300 g) | P1: AC-425, AC-428, AC-429; P2: AC-422 | pendiente (incluir prueba adicional del caso Gloria: historial por solicitud directa de un cliente con solo reservas Canceladas) | Especificada (SPEC-005 v1.4 aprobada) |

Elementos de SPEC-002 v1.1 sin HU asignada en su sección 16; se rastrean como transversales para no reabrir la SPEC aprobada.

AC-023 de SPEC-001 v1.4 no está asignado a ninguna HU en la sección 16 de esa SPEC (sí aparece en la trazabilidad de RF-013, BR-006 y RNF-005); se rastrea como transversal por la misma razón.

Un AC puede aparecer en varias filas (por ejemplo AC-008, AC-300, AC-400, AC-422, AC-425); su prioridad es la misma en todas y en el resumen se cuenta una sola vez.

## Resumen de prioridades por SPEC (verificado contra ARQ-001 v1.2, sección 12F)

| SPEC | P1 | P2 | P3 | Cubierto por otra SPEC | Total AC |
|---|---|---|---|---|---|
| SPEC-001 v1.4 | 14 | 17 | 3 | 1 (AC-027, por AC-316 y AC-322 de SPEC-004) | 35 |
| SPEC-002 v1.1 | 13 | 15 | 1 | 0 | 29 |
| SPEC-003 v1.2 | 29 | 2 | 1 | 0 | 32 |
| SPEC-004 v1.3 | 23 | 9 | 0 | 0 | 32 |
| SPEC-005 v1.4 | 16 | 11 | 3 | 0 | 30 |
| Total | 95 | 54 | 8 | 1 | 158 |

Verificación: 95 + 54 + 8 + 1 = 158, igual a la sección 12F de ARQ-001 v1.2. Los 158 AC aparecen en la tabla de arriba (cada uno en al menos una fila).

Código y pruebas: pendientes para los 158 AC, salvo HU-001 (ver detalle abajo: AC-001, AC-002 y AC-003 cubiertos; AC-031 parcial, solo falta el caso de canje de HU-005), HU-008 (AC-021 a cubierto; b y c cubiertos sobre la guardia, punta a punta pendiente hasta HU-004), HU-003 (AC-007 cubierto; AC-079 y AC-081 adelantados) y HU-002 (AC-006 y AC-026 cubiertos; AC-082 adelantado). Orden de trabajo según 12E: primero los AC P1 de Inc 1 a Inc 5, luego los P2 en el mismo orden y los P3 solo si sobra tiempo.

## Detalle HU-001 (revisión del 2026-11-26, pasada P1)

Alcance: AC P1 (AC-001, AC-002, AC-003, AC-031). AC-038 (P2) fuera de esta pasada. Decisiones aplicadas: DEC-502, DEC-504, DEC-505, DEC-506, DEC-507, DEC-508, DEC-509.

### Requisitos y reglas → código

| ID | Código (ruta:línea) | Estado |
|---|---|---|
| RF-001 | backend/app/servicios/identidad.py:19-27 (aviso v1, texto DEC-020), :43-112 (registro solo si acepta); backend/app/api/identidad.py:26-29 (GET /v1/aviso), :32-52 (POST /v1/usuarios); bot/bot/handlers/inicio.py:35-42 (muestra aviso literal), :101-131 (acepta y da bienvenida) | Cubierto |
| RF-002 | backend/app/servicios/identidad.py:92-99 (no crea otro usuario), :132-158 (consultar_yo); backend/app/api/identidad.py:71-73; bot/bot/handlers/inicio.py:79-97 | Cubierto (elección automática con una sola opción: implementada en HU-008, DEC-505/DEC-514; backend/app/servicios/permisos.py:53-59) |
| RF-003 | backend/app/servicios/identidad.py:85-87, :115-120; backend/app/api/identidad.py:55-61 (PUT /v1/yo/perfil); bot/bot/handlers/inicio.py:45-58; bot/bot/perfil.py:12-17 | Parcial: identificador, nombre y alias cubiertos; teléfono opcional sin implementar (AC-038, P2; solo existe la columna y su restricción en backend/app/persistencia/modelos.py:72, :80) |
| RF-013 | backend/app/servicios/identidad.py:91-108 (usuario_registrado y aviso_aceptado con versión); backend/app/servicios/auditoria.py:15-39 | Cubierto para lo que toca a HU-001 |
| RF-014 | Sin código en HU-001 (no hay formulario; DEC-508 excluye el botón del aviso) | Sin implementar en esta pasada (llega con el formulario de teléfono de AC-038) |
| BR-001 | backend/app/servicios/identidad.py:54-69; backend/app/api/dependencias.py:69-74 (403 aviso_requerido); backend/app/persistencia/modelos.py:69 (telegram_id único); bot/bot/handlers/inicio.py:134-139 | Parcial: identidad y aviso cubiertos; viñeta del teléfono pendiente (AC-038) |
| BR-006 | backend/app/servicios/identidad.py:91-108; backend/app/servicios/auditoria.py:15 | Cubierto para HU-001 |
| BR-019 | backend/app/dominio/opciones_menu.py:18-49; bot/bot/teclados.py:68-86; bot/bot/textos.py:62-71 | Cubierto en la API; el bot pinta solo opciones implementadas (DEC-506) |
| RNF-002 | backend/app/servicios/identidad.py:54-61; backend/app/api/dependencias.py:69-74; bot/bot/handlers/inicio.py:134-139 | Cubierto para HU-001 |
| RNF-004 | backend/app/persistencia/repositorios/identidad.py:26-50 (insert ... on conflict do nothing); backend/app/persistencia/modelos.py:69 | Cubierto (AC-003) |
| RNF-005 | backend/app/dominio/opciones_menu.py:36 (ninguna opción de trazabilidad) | Cubierto para HU-001 |

### AC → pruebas

| AC | Ejemplo | Pruebas (ruta:línea) | Estado |
|---|---|---|---|
| AC-001 | a | backend/tests/api/test_hu001_identificacion.py:59; bot/tests/test_inicio.py:163, :183, :343, :383 | Cubierto |
| AC-001 | b | backend/tests/api/test_hu001_identificacion.py:80, :104 | Cubierto |
| AC-001 | c | backend/tests/api/test_hu001_identificacion.py:132; bot/tests/test_inicio.py:141 | Cubierto |
| AC-001 | d | backend/tests/api/test_hu001_identificacion.py:139; bot/tests/test_inicio.py:152 | Cubierto |
| AC-002 | a | backend/tests/api/test_hu001_identificacion.py:172; backend/tests/unit/test_opciones_menu.py:34, :39, :45; bot/tests/test_inicio.py:196, :215 | Cubierto (opciones exactas verificadas en la API; en el bot hoy no se pintan botones por DEC-506) |
| AC-002 | b | backend/tests/api/test_hu001_identificacion.py:201; bot/tests/test_inicio.py:254, :276 | Cubierto |
| AC-003 | único | backend/tests/concurrencia/test_ac_003_aceptacion_aviso.py:75, :110 | Cubierto |
| AC-031 | a | backend/tests/api/test_hu001_identificacion.py:223, :247; bot/tests/test_inicio.py:293, :330, :383 | Cubierto |
| AC-031 | b (consultar menú, perfil, /start con enlace, botón viejo) | backend/tests/api/test_hu001_identificacion.py:272; bot/tests/test_inicio.py:304, :313 | Cubierto |
| AC-031 | b (registrar lavadero; activado en HU-003) | backend/tests/api/test_hu001_identificacion.py:292; backend/tests/api/test_hu003_registrar_lavadero.py:263; bot/tests/test_lavadero.py:270, :501 | Cubierto (revisión del 2026-11-26, HU-003) |
| AC-031 | b (entrar con el enlace del lavadero A Activo; activado en HU-002) | backend/tests/api/test_hu001_identificacion.py:318; backend/tests/api/test_hu002_asociacion.py:319; bot/tests/test_inicio.py:310; bot/tests/test_lavadero.py:488 | Cubierto (revisión del 2026-11-26, HU-002) |
| AC-031 | b (ingresar un código Pendiente del lavadero A) | backend/tests/api/test_hu001_identificacion.py:338-353 (omitido; skip en :345) | PENDIENTE (DEC-504): se activa con HU-005 |
| AC-038 | a, b, c | Sin código ni pruebas | Sin implementar (P2, fuera de esta pasada) |

Nota: las referencias de línea de backend/app/servicios/identidad.py, backend/app/api/identidad.py y bot/bot/handlers/inicio.py en las filas RF-001, RF-003, RF-013, BR-001, BR-006 y RNF-002 son de la revisión del 2026-11-26 (antes de HU-008); las funciones siguen existiendo con el mismo nombre. Ubicación vigente: aviso :20-28, registrar_usuario :55-121, actualizar_perfil :124-129, consultar_yo :132-158 (servicio); GET /v1/aviso :33-35, POST /v1/usuarios :39-58, PUT /v1/yo/perfil :62-67 (API); _mostrar_aviso :36-43, _asegurar_perfil :46-59, aceptar_aviso :112-142, rechazar_aviso :145-150 (bot); obtener_usuario_registrado backend/app/api/dependencias.py:70-75.

### Hallazgos de la revisión 20261126 resueltos en HU-008 (revisión del 2026-11-26, HU-008)

| Hallazgo | Resolución | Evidencia | Estado |
|---|---|---|---|
| Media 2: elección pendiente sin salida (RF-011) | DEC-505 y DEC-514: con una sola opción la API la elige y la guarda; con varias, el bot muestra los botones de lavadero y rol. DEC-517: botón viejo sin roles muestra el menú | backend/app/servicios/permisos.py:51-60; backend/app/servicios/identidad.py:135-152; bot/bot/handlers/inicio.py:62-69, :173-177; pruebas backend/tests/api/test_hu008_eleccion.py:336, :370, :499, :513, :522; bot/tests/test_eleccion.py:142, :279 | Resuelto |
| Media 3: skip de AC-031 b sin condición | Skip por caso con su HU en el motivo (DEC-504) | backend/tests/api/test_hu001_identificacion.py:285, :298, :306, :314 | Resuelto (sigue siendo skip incondicional: hay que quitarlo a mano al cerrar HU-005; los casos de HU-003 y HU-002 ya se activaron, test_hu001_identificacion.py:292, :318) |
| Baja 4: assert en código de producción | DEC-513: `_usuario_existente` lanza ErrorDominio(500, "error_interno") | backend/app/servicios/identidad.py:37-44, :94, :120 | Resuelto (sin prueba propia: el camino no es alcanzable desde la API) |

## Detalle HU-008 (revisión del 2026-11-26, pasada P1)

Alcance: AC-021 (a, b, c), único AC de HU-008, P1. Decisiones aplicadas: DEC-505, DEC-510 a DEC-518. Por DEC-512, AC-021 b y c se verifican sobre la guardia `autorizar()` con una operación de administrador montada solo en las pruebas (backend/tests/api/test_hu008_eleccion.py:60-77); "generar código" es HU-004 (RF-007).

### Requisitos y reglas → código

| ID | Código (ruta:línea) | Estado |
|---|---|---|
| RF-011 | backend/app/servicios/permisos.py:30-60 (eleccion_vigente: elección guardada solo si sigue siendo propia; única opción elegida y guardada); backend/app/servicios/identidad.py:132-158 (consultar_yo: eleccion, requiere_eleccion, roles), :161-170 (elegir_contexto); backend/app/api/identidad.py:27-29, :76-82 (PUT /v1/yo/eleccion); backend/app/persistencia/repositorios/identidad.py:53-67 (solo vinculaciones Activas y asociaciones); bot/bot/handlers/inicio.py:62-69, :153-212, :220-226; bot/bot/teclados.py:92-106; bot/bot/textos.py:80-96 | Cubierto |
| RF-010 (guardia) | backend/app/servicios/permisos.py:63-84 (autorizar) | Cubierto en la guardia; sin uso en producción hasta HU-004 (no existe aún ninguna operación de administrador) |
| BR-009 (viñeta 2: elección guardada y validada; rechazo si no es la elegida) | backend/app/servicios/permisos.py:74-83; backend/app/servicios/identidad.py:163-170 (la elección no toca vinculaciones ni asociaciones) | Cubierto. Viñeta 1 (sin duplicados) es de HU-002/HU-005 |
| BR-002 | backend/app/servicios/permisos.py:18-27 (mensaje sin datos ajenos, mismo 403 exista o no el lavadero), :20-22, :80-83 (caso BR-009: requiere elegir el rol administrador); bot/bot/textos.py:99-114; bot/bot/handlers/inicio.py:206-209 | Cubierto |
| BR-018 (elegir lavadero y rol solo entre los propios; operaciones de administrador solo con A y el rol administrador elegidos) | backend/app/servicios/identidad.py:164-167; backend/app/servicios/permisos.py:74-84 | Cubierto (guardia); las operaciones concretas llegan en HU-004, HU-006 y HU-007 |
| RNF-001 | backend/app/servicios/permisos.py:63-84 (la verificación está en el backend; el bot no decide) | Cubierto sobre la guardia con solicitudes directas al backend; la verificación de cada operación de BR-018 queda para HU-007 (AC-017) |
| CL-013 | backend/app/servicios/permisos.py:80-83 | Cubierto (guardia) |
| BR-019 (cambiar lavadero o rol con más de una opción) | backend/app/dominio/opciones_menu.py:47-48; bot/bot/teclados.py:70-74 (DEC-506) | Cubierto |

### AC → pruebas

| AC | Ejemplo | Pruebas (ruta:línea) | Estado |
|---|---|---|---|
| AC-021 | a | backend/tests/api/test_hu008_eleccion.py:129, :169 (5 casos), :187, :196, :408, :437 (2 casos); bot/tests/test_eleccion.py:64, :79, :95, :106, :116, :178 (4 casos), :215 | Cubierto |
| AC-021 | b (guardia, CL-013, RNF-001) | backend/tests/api/test_hu008_eleccion.py:207, :257 (5 casos), :275, :291, :451, :479; bot/tests/test_eleccion.py:127 (texto del rechazo) | Cubierto sobre la guardia (DEC-512) |
| AC-021 | b (punta a punta: generar código con rol cliente elegido no crea código) | backend/tests/api/test_hu008_eleccion.py:304-314 (omitida) | PENDIENTE (DEC-512): activar con HU-004 |
| AC-021 | c (guardia) | backend/tests/api/test_hu008_eleccion.py:226, :467, :479; bot/tests/test_eleccion.py:226 | Cubierto sobre la guardia (DEC-512) |
| AC-021 | c (punta a punta: genera el código Pendiente) | backend/tests/api/test_hu008_eleccion.py:317-330 (omitida) | PENDIENTE (DEC-512): activar con HU-004 |
| DEC-505/DEC-514/DEC-517 (RF-011, una sola opción; nunca menú vacío) | — | backend/tests/api/test_hu008_eleccion.py:336, :356, :370, :387, :499, :513, :522; bot/tests/test_eleccion.py:142, :159, :279 | Cubierto |

## Detalle HU-003 y HU-002 (revisión del 2026-11-26, pasada P1)

Alcance: AC P1 de HU-003 (AC-007 a, b, c) y de HU-002 (AC-006 a, b, c; AC-026 a, b, c), más los casos de AC-031 b que activan estas HU. Decisiones aplicadas: DEC-505, DEC-510 a DEC-533 (DEC-519 a DEC-533 son de estas HU). QA adelantó las pruebas de concurrencia de AC-079, AC-081 y AC-082 (P2, marca `p2`), que pasan. Suite: backend 120 pasan, 3 omitidas; bot 98 pasan (docs/pruebas/evidencias/20261126-HU-003-HU-002.md). Informe: docs/revisiones/20261126-revision-HU-003-HU-002.md.

### Requisitos y reglas → código (HU-003)

| ID | Código (ruta:línea) | Estado |
|---|---|---|
| RF-005 | backend/app/servicios/identidad.py:210-284 (registrar_lavadero; administrador único :267-271); backend/app/api/identidad.py:105-127 (POST /v1/lavaderos, rol registrado); backend/app/persistencia/repositorios/identidad.py:115-129; bot/bot/handlers/lavadero.py:75-83, :176-223 (solo al confirmar se llama a la API); bot/bot/textos.py:151-154 (resumen), :162-169 | Cubierto |
| RF-006 | backend/app/dominio/lavadero.py:40-77 (campo y regla); backend/app/servicios/identidad.py:183-196, :227-232, :259-265 (409 lavadero_duplicado sin datos ajenos); backend/app/api/identidad.py:99-102 (POST /v1/lavaderos/validacion); bot/bot/handlers/lavadero.py:86-126 (vuelve a pedir el dato), :199-205; bot/bot/textos.py:139-148, :206-209 | Cubierto en código (DEC-520); pruebas de aceptación por ejemplo (AC-010, AC-011) pendientes de la pasada P2 |
| RF-013 | backend/app/servicios/identidad.py:272-282 (auditoría lavadero_registrado, sin teléfono, DEC-525) | Cubierto para HU-003 |
| RF-014 | bot/bot/handlers/lavadero.py:166-173 (cancelar en cualquier paso), :226-229 y :383-386 (Menú, /start u otra opción cierran sin guardar); el formulario vive solo en la memoria del bot (ADR-009) | Parcial: cancelar cubierto; descarte a los 30 minutos sin implementar (DEC-527; AC-059, P3); el ingreso de código de invitación es HU-005 |
| RF-016 | backend/app/persistencia/repositorios/identidad.py:89, :104 (estado En configuración); backend/app/persistencia/modelos.py:104 (valor por defecto) | Cubierto (parte de HU-003) |
| BR-005 | bot/bot/handlers/lavadero.py:62-64 (resumen), :176-223 (confirmación explícita; quita botones), :166-173 (cancelar); backend/app/servicios/identidad.py:190-196 (la validación no guarda nada) | Parcial: confirmación y cancelación cubiertas; abandono a los 30 minutos sin implementar (DEC-527) |
| BR-006 | backend/app/servicios/identidad.py:272-282; backend/app/servicios/auditoria.py | Cubierto para el registro de lavadero; la asociación no se audita porque BR-006 no la incluye (DEC-525) |
| BR-008 (viñeta 1 y administrador único) | backend/app/servicios/identidad.py:267-271; backend/app/persistencia/repositorios/identidad.py:115-129; backend/app/persistencia/modelos.py:157 (uq_vinculacion_administrador) | Cubierto para HU-003; el resto de BR-008 (desvinculación del administrador, vincularse como operario) es de HU-005 y HU-006 |
| BR-012 | backend/app/dominio/lavadero.py:40-77; backend/app/dominio/normalizacion.py:15-29; backend/app/persistencia/repositorios/identidad.py:74-112 (on conflict uq_lavadero_identidad); backend/app/persistencia/modelos.py:121 | Cubierto en código; pruebas unitarias y una de API por rechazo; aceptación de AC-010, AC-011 (P2), AC-083, AC-085 (P3) pendiente |
| BR-018 (registrar lavadero: todo usuario registrado, sin importar la elección) | backend/app/servicios/identidad.py:221-226 (no llama a la guardia); backend/app/api/identidad.py:105-108 (UsuarioRegistrado) | Cubierto |
| RNF-003 | bot/bot/textos.py:125-169; bot/bot/teclados.py:37-47, :116-144 | Cubierto (resumen y confirmación; DEC-526 aprueba el resumen de 5 líneas) |
| RNF-004 (AC-079, AC-081) | backend/app/persistencia/repositorios/identidad.py:74-112; backend/app/persistencia/modelos.py:121 | Cubierto por adelantado (P2) |

### Requisitos y reglas → código (HU-002)

| ID | Código (ruta:línea) | Estado |
|---|---|---|
| RF-004 | backend/app/servicios/identidad.py:290-345 (lista, asociar por código o lista; no toca vinculaciones ni elección); backend/app/api/identidad.py:133-168 (GET /v1/lavaderos/activos, POST /v1/asociaciones); backend/app/persistencia/repositorios/identidad.py:135-161; bot/bot/handlers/inicio.py:103-135 (asociar_y_mostrar), :160-165 y :170-178 (/start con enlace); bot/bot/handlers/lavadero.py:235-301 (lista y código escrito), :304-314 (DEC-533); bot/bot/teclados.py:147-167 | Cubierto |
| RF-016 (no mostrar ni asociar lavaderos En configuración) | backend/app/persistencia/repositorios/identidad.py:141-147 (solo Activos); backend/app/servicios/identidad.py:337-339 | Cubierto |
| BR-009 (viñeta 1: sin asociaciones repetidas; viñeta 2: conserva las anteriores) | backend/app/persistencia/repositorios/identidad.py:150-161 (on conflict uq_asociacion_cliente); backend/app/persistencia/modelos.py:176; backend/app/servicios/identidad.py:340-345 | Cubierto para asociaciones; las vinculaciones duplicadas son de HU-005 |
| BR-016 | backend/app/servicios/identidad.py:337-339 (también con enlace o código); backend/app/persistencia/repositorios/identidad.py:141-147 | Cubierto |
| BR-018 (asociarse: todo registrado si A está Activo, incluidos operario y administrador de A; rechazo si En configuración o código inexistente) | backend/app/servicios/identidad.py:311-345 (sin guardia de elección); backend/app/api/identidad.py:139-147 | Cubierto en código; sin prueba del caso "administrador de A Activo se asocia como cliente" (hallazgo baja) |
| BR-002 / E8 / E9 (rechazos sin datos ajenos) | backend/app/servicios/identidad.py:301-308 (mensajes sin datos), :334-336 (DEC-522: id inexistente igual que no disponible); bot/bot/textos.py:211-219 | Cubierto |
| RNF-004 (AC-082) | backend/app/persistencia/repositorios/identidad.py:150-161 | Cubierto por adelantado (P2) |

### AC → pruebas (HU-003 y HU-002)

| AC | Ejemplo | Pruebas (ruta:línea) | Estado |
|---|---|---|---|
| AC-007 | a | backend/tests/api/test_hu003_registrar_lavadero.py:43, :77, :169, :227, :251; bot/tests/test_lavadero.py:122, :651 | Cubierto |
| AC-007 | b | backend/tests/api/test_hu003_registrar_lavadero.py:88; bot/tests/test_lavadero.py:97 | Cubierto |
| AC-007 | c | backend/tests/api/test_hu003_registrar_lavadero.py:105, :189-190 (2 casos, CL-030, DEC-524); bot/tests/test_lavadero.py:147 | Cubierto |
| AC-007 | mínimo de BR-012 (DEC-520) | backend/tests/api/test_hu003_registrar_lavadero.py:131, :147; backend/tests/unit/test_datos_lavadero.py:13-75; bot/tests/test_lavadero.py:175, :205 | Cubierto |
| AC-007 | formulario (DEC-526, DEC-531, DEC-532) | bot/tests/test_lavadero.py:223, :238, :248, :260, :583, :659, :679, :693 | Cubierto |
| AC-006 | a | backend/tests/api/test_hu002_asociacion.py:40-41 (enlace, código escrito, lista), :109, :183-188, :197 (guardia: sin permisos de administrador ni de operario); bot/tests/test_lavadero.py:313, :391, :401, :742 | Cubierto |
| AC-006 | b | backend/tests/api/test_hu002_asociacion.py:72; bot/tests/test_lavadero.py:334 | Cubierto |
| AC-006 | c | backend/tests/api/test_hu002_asociacion.py:89, :220; bot/tests/test_lavadero.py:348 | Cubierto |
| AC-026 | a | backend/tests/api/test_hu002_asociacion.py:128, :238; bot/tests/test_lavadero.py:368, :381 | Cubierto |
| AC-026 | b | backend/tests/api/test_hu002_asociacion.py:147-148 (enlace y lista), :259; bot/tests/test_lavadero.py:422-426, :445-446 | Cubierto |
| AC-026 | c | backend/tests/api/test_hu002_asociacion.py:164, :280, :299-300 (4 casos); bot/tests/test_lavadero.py:422-426, :465, :566 | Cubierto |
| AC-031 | b (registrar lavadero; enlace del lavadero A) | ver Detalle HU-001 | Cubierto |
| AC-079 | único (P2) | backend/tests/concurrencia/test_ac_079_081_082_lavadero_y_asociacion.py:139; bot/tests/test_lavadero.py:659 | Cubierto por adelantado |
| AC-081 | único (P2) | backend/tests/concurrencia/test_ac_079_081_082_lavadero_y_asociacion.py:170, :209 | Cubierto por adelantado |
| AC-082 | único (P2) | backend/tests/concurrencia/test_ac_079_081_082_lavadero_y_asociacion.py:250 | Cubierto por adelantado |
| AC-008 | a (cancelar el registro de lavadero) | bot/tests/test_lavadero.py:248 (cancelar no llama a la API) | Parcial (P2): falta el caso "responde que no confirma" en el resumen como prueba de aceptación; b a e son de HU-004, HU-005 y HU-006 |
| AC-010 | a, b, c (P2) | backend/tests/unit/test_datos_lavadero.py:16-18 (a), :30 (c); backend/tests/api/test_hu003_registrar_lavadero.py:147 (variante de a) | Parcial: falta prueba de aceptación de cada ejemplo; b (otra ciudad se permite) sin prueba |
| AC-011 | a a m (P2) | backend/tests/unit/test_datos_lavadero.py:53-67 (a, b, e, g, i, m); backend/tests/api/test_hu003_registrar_lavadero.py:131 (g) | Parcial: c, d, f, h, j, k, l sin prueba |
| AC-059 | a, b (P3) | Sin código ni pruebas (DEC-527) | Sin implementar |
| AC-083 | único (P3) | backend/tests/unit/test_datos_lavadero.py:70 (unitaria) | Parcial: falta prueba de aceptación |
| AC-085 | a, b (P3) | backend/tests/unit/test_datos_lavadero.py:31-32 (unitaria) | Parcial: falta prueba de aceptación |
