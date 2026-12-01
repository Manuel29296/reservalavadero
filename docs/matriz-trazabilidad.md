# Matriz de trazabilidad — ReservaLavadero

La actualiza el agente `revisor-trazabilidad` al cerrar cada HU.

Diseño de referencia: ARQ-001 v1.2 (`docs/arquitectura/aprobadas/ARQ-001_v1.2.md`, aprobada el 2026-11-25). La columna Diseño indica el incremento de la sección 12E; la columna Prioridad AC toma la prioridad de cada AC de la sección 12F (P1 imprescindible, P2 importante, P3 caso límite secundario).

| HU | RF | BR | Diseño | Código | AC | Prioridad AC (ARQ-001 v1.2, 12F) | Pruebas | Estado |
|---|---|---|---|---|---|---|---|---|
| HU-001 | RF-001, RF-002, RF-003, RF-013, RF-014 | BR-001, BR-006, BR-019 | ARQ-001 v1.2, Inc 1 | backend/app/api/identidad.py; backend/app/servicios/identidad.py; backend/app/persistencia/repositorios/identidad.py; backend/app/dominio/opciones_menu.py; backend/app/api/dependencias.py; backend/app/servicios/auditoria.py; bot/bot/handlers/inicio.py; bot/bot/teclados.py; bot/bot/textos.py; bot/bot/perfil.py (detalle abajo) | AC-001, AC-002, AC-003, AC-031, AC-038 | P1: AC-001, AC-002, AC-003, AC-031; P2: AC-038 | backend/tests/api/test_hu001_identificacion.py; backend/tests/concurrencia/test_ac_003_aceptacion_aviso.py; backend/tests/unit/test_opciones_menu.py; bot/tests/test_inicio.py. Backend 32 pasan, 3 omitidas; bot 25 pasan (docs/pruebas/evidencias/20261126-HU-001.md); siguen pasando en la suite de HU-008 (backend 62/5 omitidas, bot 45) y en la de HU-003/HU-002 (backend 120/3 omitidas, bot 98; docs/pruebas/evidencias/20261126-HU-003-HU-002.md) | Parcial (todos sus AC P1 cubiertos): AC-001, AC-002, AC-003 y AC-031 (a y los tres casos de b) cubiertos; el caso de ingresar código de AC-031 b se activó en HU-005 y pasa (backend/tests/api/test_hu001_identificacion.py:344; bot/tests/test_codigos.py:277; suite backend 165 pasan, 0 omitidas, docs/pruebas/evidencias/20261126-HU-004-HU-005.md). Pendiente: AC-038 (P2) sin implementar; RF-014 de HU-001 (formulario del teléfono) sin implementar (DEC-508). Hallazgos media 2, media 3 y baja 4 de la revisión 20261126 resueltos (ver detalle) |
| HU-002 | RF-004, RF-016 | BR-009, BR-016, BR-018; RNF-004 | ARQ-001 v1.2, Inc 1 | backend/app/servicios/identidad.py; backend/app/api/identidad.py; backend/app/persistencia/repositorios/identidad.py; bot/bot/handlers/inicio.py; bot/bot/handlers/lavadero.py; bot/bot/textos.py; bot/bot/teclados.py; bot/bot/main.py (detalle abajo) | AC-006, AC-026, AC-082 | P1: AC-006, AC-026; P2: AC-082 | backend/tests/api/test_hu002_asociacion.py (22 pasan); backend/tests/concurrencia/test_ac_079_081_082_lavadero_y_asociacion.py:250 (AC-082, marca p2); backend/tests/api/test_hu001_identificacion.py:318 (AC-031 b); bot/tests/test_lavadero.py; bot/tests/test_inicio.py:310. Suite: backend 120 pasan, 3 omitidas; bot 98 pasan (docs/pruebas/evidencias/20261126-HU-003-HU-002.md) | Cubierta: AC-006 a, b, c y AC-026 a, b, c (P1) cubiertos; AC-082 (P2) cubierto por adelantado. Falta prueba del administrador de un lavadero Activo que se asocia como cliente (BR-018, viñeta asociarse; hallazgo baja) |
| HU-003 | RF-005, RF-006, RF-013, RF-014, RF-016 | BR-005, BR-006, BR-008, BR-012; RNF-003, RNF-004 | ARQ-001 v1.2, Inc 1 | backend/app/dominio/lavadero.py; backend/app/dominio/normalizacion.py; backend/app/servicios/identidad.py; backend/app/api/identidad.py; backend/app/persistencia/repositorios/identidad.py; bot/bot/handlers/lavadero.py; bot/bot/handlers/inicio.py; bot/bot/textos.py; bot/bot/teclados.py; bot/bot/main.py (detalle abajo) | AC-007, AC-008, AC-010, AC-011, AC-059, AC-079, AC-081, AC-083, AC-085 | P1: AC-007; P2: AC-008, AC-010, AC-011, AC-079, AC-081; P3: AC-059, AC-083, AC-085 | backend/tests/api/test_hu003_registrar_lavadero.py (12 pasan); backend/tests/unit/test_datos_lavadero.py (18 pasan); backend/tests/concurrencia/test_ac_079_081_082_lavadero_y_asociacion.py:139, :170, :209 (AC-079, AC-081, marca p2); backend/tests/api/test_hu001_identificacion.py:292 (AC-031 b); bot/tests/test_lavadero.py (53 pasan en total con HU-002) | Parcial: AC-007 (P1) cubierto; AC-079 y AC-081 (P2) cubiertos por adelantado; AC-008 a, AC-010 y AC-011 (P2) con código pero sin pruebas de aceptación por ejemplo (solo unitarias y una de API por rechazo, DEC-520); AC-083 y AC-085 (P3) con código y solo pruebas unitarias; AC-059 (P3) y el descarte a los 30 minutos de RF-014/BR-005 sin implementar (DEC-527) |
| HU-004 | RF-007, RF-013, RF-015, RF-018, RF-019 | BR-005, BR-006, BR-010; RNF-003, RNF-005 | ARQ-001 v1.2, Inc 1 | backend/app/servicios/identidad.py (generar_codigo); backend/app/servicios/permisos.py (autorizar); backend/app/persistencia/repositorios/identidad.py; backend/app/persistencia/bloqueos.py; backend/app/api/identidad.py (POST /v1/lavaderos/{id}/codigos); bot/bot/handlers/lavadero.py; bot/bot/textos.py; bot/bot/teclados.py (detalle abajo) | AC-008, AC-012, AC-029, AC-033, AC-041, AC-048 | P1: AC-012; P2: AC-008, AC-029, AC-033, AC-041, AC-048 | backend/tests/api/test_hu004_generar_codigo.py (19 pasan); backend/tests/api/test_hu008_eleccion.py:304, :314 (AC-021 b y c); bot/tests/test_codigos.py (36 pasan con HU-005). Suite: backend 165 pasan, 0 omitidas; bot 134 pasan (docs/pruebas/evidencias/20261126-HU-004-HU-005.md) | Parcial: AC-012 a y b (P1) cubiertos; AC-008 b cubierto solo en el bot (cancelar, sin prueba nombrada AC-008); RF-015 (aviso al administrador, AC-041, DEC-541), RF-018 (anular, AC-033) y RF-019 (consultar códigos y estado Vencido, AC-048) sin implementar (P2); AC-029 es de HU-005 (ver abajo) |
| HU-005 | RF-008, RF-014 | BR-008, BR-009, BR-010; RNF-004 | ARQ-001 v1.2, Inc 1 | backend/app/servicios/identidad.py (canjear_codigo); backend/app/persistencia/repositorios/identidad.py; backend/app/persistencia/bloqueos.py; backend/app/api/identidad.py (POST /v1/codigos/canje); bot/bot/handlers/lavadero.py; bot/bot/handlers/inicio.py (vista_resultado); bot/bot/textos.py; bot/bot/teclados.py (detalle abajo) | AC-008, AC-013, AC-015, AC-029, AC-080 | P1: AC-013; P2: AC-008, AC-015, AC-029, AC-080 | backend/tests/api/test_hu005_ingresar_codigo.py (19 pasan); backend/tests/concurrencia/test_ac_080_mismo_codigo.py (4 pasan, marca p2); backend/tests/api/test_hu001_identificacion.py:344 (AC-031 b canje); bot/tests/test_codigos.py | Parcial: AC-013 a, b, c, d (P1) cubiertos; AC-080 (P2) cubierto por adelantado; AC-015 a y b (P2) con código y pruebas de API por CL/DEC (sin prueba nombrada AC-015); AC-029 a, b, c (P2) parciales (rechazo probado; estado Vencido derivado sin consulta, RF-019); AC-008 e (P2) cubierto solo en el bot; descarte a los 30 minutos de RF-014 sin implementar (DEC-527) |
| HU-006 | RF-009, RF-012 | BR-005, BR-006, BR-008, BR-018 (BR-015 de SPEC-004 HU-303 no aplica aquí) | ARQ-001 v1.2, Inc 1 (AC-027 en Inc 4) | backend/app/api/identidad.py:234-257 (GET operarios, POST desvinculación); backend/app/servicios/identidad.py:511-574 (listar_operarios, desvincular_operario); backend/app/persistencia/repositorios/identidad.py:240-285; backend/app/persistencia/bloqueos.py:11-20; backend/app/dominio/opciones_menu.py:13-14, :24-31 (operaciones en la API, sin pantalla en el bot, DEC-503/DEC-550) | AC-016 c, d; AC-017 b; AC-084 (estos AC figuran en HU-007 en SPEC-001 sec. 16; se cuentan aquí por DEC-503); AC-008, AC-018, AC-019, AC-020 (P2); AC-027 | P1: ninguno propio; P2: AC-008, AC-018, AC-019, AC-020; AC-027: cubierto por SPEC-004 (AC-316 a, AC-322 b) | backend/tests/api/test_hu006_hu007_operarios_y_enlace.py:125, :142, :247, :258, :274, :350, :363, :390, :406; backend/tests/api/test_guardia_operaciones_administrador.py:157-244. Suite de la evidencia: backend 222 pasan, 3 omitidas (DEC-550); bot 143 pasan (docs/pruebas/evidencias/20261126-HU-006-HU-007.md) | Parcial: endpoints y guardia listos y probados en backend (AC-016 c, d; AC-017 b; AC-084). Sin pantallas en el bot (DEC-503, DEC-550): AC-018 y AC-019 (P2) pendientes; AC-008 y AC-020 (P2) sin prueba; AC-027 en SPEC-004. Ver hallazgo ALTA 1 y MEDIA 2 en docs/revisiones/20261126-revision-Inc1.md |
| HU-007 | RF-010, RF-017 | BR-002, BR-003, BR-018 | ARQ-001 v1.2, Inc 1 | backend/app/servicios/identidad.py:581-593 (consultar_enlace), :511-512, :539-541, :582 (guardia autorizar); backend/app/api/identidad.py:264-266 (GET /v1/lavaderos/{id}/enlace); backend/app/api/operaciones.py:35-39; backend/app/servicios/permisos.py:64-84; bot/bot/handlers/lavadero.py:416-475 (ver_enlace); bot/bot/handlers/lavadero.py:419-422 (usuario del bot, DEC-549); bot/bot/teclados.py:77; bot/bot/textos.py:308-320 | AC-016 a, b, c, d, e, f; AC-017 a, b; AC-018 (P2); AC-032; AC-084 | P1: AC-016, AC-017, AC-032, AC-084; P2: AC-018 | backend/tests/api/test_hu006_hu007_operarios_y_enlace.py:125, :142, :158, :173 (skip), :178 (skip), :207, :225, :243 (skip), :247, :258, :274, :295, :316, :332; backend/tests/api/test_guardia_operaciones_administrador.py:198, :244; bot/tests/test_enlace.py:43, :69, :82, :96, :114, :124, :139, :149. Suite de la evidencia: backend 222 pasan, 3 omitidas (DEC-550); bot 143 pasan (docs/pruebas/evidencias/20261126-HU-006-HU-007.md) | Parcial: AC-032, AC-084, AC-016 a, c, d, f y AC-017 a (generar, desvincular, ver operarios, enlace de B) y b cubiertos. Omitidos por DEC-550: AC-016 b y e y la parte "anular Z" y "consultar códigos de B" de AC-017 a (P1 en SPEC-001; dependen de RF-018 y RF-019, P2). Hueco P1 aceptado solo en el registro, no validado por el estudiante (ver ALTA 1). AC-018 (P2) sin pantalla del bot |
| HU-008 | RF-011 (y RF-010 en la guardia) | BR-009 (y BR-002, BR-018 en la guardia); RNF-001; CL-013 | ARQ-001 v1.2, Inc 1 | backend/app/servicios/permisos.py; backend/app/servicios/identidad.py; backend/app/api/identidad.py; backend/app/persistencia/repositorios/identidad.py; backend/app/dominio/opciones_menu.py; bot/bot/handlers/inicio.py; bot/bot/teclados.py; bot/bot/textos.py (detalle abajo) | AC-021 | P1: AC-021 | backend/tests/api/test_hu008_eleccion.py (32 pasan, 0 omitidas); bot/tests/test_eleccion.py (20 pasan); bot/tests/test_codigos.py:138 (AC-021 b en el bot). Suite: backend 165 pasan, 0 omitidas; bot 134 pasan (docs/pruebas/evidencias/20261126-HU-004-HU-005.md) | Cubierta: AC-021 a, b y c cubiertos de punta a punta; b y c además sobre la guardia (DEC-512). Las 2 pruebas con generar código se activaron en HU-004 y pasan (test_hu008_eleccion.py:304, :314) |
| Transversal SPEC-001 (sin HU) | RF-013 (RNF-005) | BR-006 | ARQ-001 v1.2, Inc 1 | backend/app/servicios/identidad.py:404-412 (codigo_generado), :475-493 (codigo_usado, operario_vinculado); backend/app/servicios/auditoria.py:16-39 | AC-023 | P2: AC-023 | Sin prueba nombrada AC-023; las filas se verifican por separado en backend/tests/api/test_hu004_generar_codigo.py:98-107 y test_hu005_ingresar_codigo.py:101-110 | Parcial: el registro de generación y uso existe; falta la prueba de aceptación de AC-023 (P2) y la desvinculación (HU-006) |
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
| HU-204 | RF-206 | BR-208, BR-209 | ARQ-001 v1.2, Inc 3 | backend/app/servicios/reservas.py:82 (_en_el_maximo), :86 (_maximo_alcanzado), :95 (_ya_tienes_esa_reserva), :101 (consultar_disponibilidad), :253-300 (crear_reserva: máximo y repetidas); backend/app/persistencia/repositorios/reservas.py:163-184 (conteo de activas y de repetidas); backend/app/api/reservas.py:33-72; bot/bot/handlers/reservas.py:139-160 (ver_horas) | AC-214 a-d, AC-216 a-d, AC-222, AC-223 | P1: AC-214, AC-216, AC-222, AC-223 | backend/tests/api/test_hu204_maximo_y_repetidas.py (test_ac_214_a..d, test_ac_216_a..d); backend/tests/concurrencia/test_ac_222_223_cliente.py (test_ac_222_maximo_por_cliente[0-9], test_ac_223_solicitud_identica[0-9]); bot/tests/test_hu204_maximo_y_repetidas.py (test_ac_214_*, test_ac_216_a_d_*) | Cubierta: AC P1 con prueba nombrada; concurrencia contra PostgreSQL (10 repeticiones) |
| HU-205 | RF-208, RF-211 | BR-213 | ARQ-001 v1.2, Inc 3 | backend/app/servicios/reservas.py:323-346 (mis_reservas_activas: guardia de rol cliente elegido :327-329, agrupación :332-346); backend/app/persistencia/repositorios/reservas.py:203 (activas_del_cliente); backend/app/api/reservas.py:73-74 (GET /v1/yo/reservas-activas); bot/bot/handlers/reservas.py:251-271 (ver_mis_reservas) | AC-225, AC-226 | P1: AC-225; P2: AC-226 | backend/tests/api/test_hu205_mis_reservas_activas.py (test_ac_225_solo_las_no_iniciadas_agrupadas_y_ordenadas, test_ac_225_sin_reservas_activas_lista_vacia, test_ac_226_cada_cliente_ve_solo_las_propias); bot/tests/test_hu205_mis_reservas.py (test_ac_225_agrupadas_por_lavadero_con_todos_los_datos, test_ac_225_sin_reservas_activas) | Cubierta: AC-225 (P1) y AC-226 (P2) con prueba de API y de bot |
| HU-206 | RF-209 | BR-206 | ARQ-001 v1.2, Inc 3 | backend/app/servicios/configuracion.py:57-61 (guardia de administrador con bloqueo), :364-414 (desactivar_puesto: reserva en curso, reasignación y reacomodo :391-404); backend/app/dominio/reacomodo.py:37 (asignar_directo), :49 (reacomodar), :79 (movimientos), :90 (ubicar_nueva); backend/app/persistencia/repositorios/reservas.py:128-147 (BR-206); backend/app/api/configuracion.py:108-109 (POST .../puestos/{id}/desactivacion); bot/bot/handlers/configuracion.py:359-361 (cambio_rechazado, reserva_en_curso) | AC-227, AC-228, AC-231, AC-233, AC-234; DEC-553: AC-109, AC-110, AC-117 b y c, AC-119 d, AC-128 a | P1: AC-227, AC-228, AC-231, AC-233, AC-234 | backend/tests/api/test_hu206_desactivar_puesto.py (test_ac_227_*, test_ac_228_*, test_ac_231_*, test_ac_233_*, test_ac_200_g_*); backend/tests/unit/test_reacomodo.py (test_ac_227_*, test_ac_228_*, test_ac_231_*); backend/tests/concurrencia/test_ac_234_desactivar_y_reservar.py (test_ac_234_desactivar_y_reservar[0-9]); DEC-553: backend/tests/api/test_hu106_cambios_y_reservas.py (test_ac_109_*), backend/tests/api/test_hu100_datos_y_horario.py (test_ac_117_ac_128_con_reservas_reales_de_la_tabla_reserva, test_ac_128_b_*), backend/tests/api/test_hu102_catalogo.py (test_ac_119_d_la_reserva_ya_creada_conserva_45_minutos_y_30000); bot/tests/test_hu206_desactivar_puesto.py (test_ac_227_informa_las_reservas_reasignadas, test_ac_233_con_reserva_en_curso_dice_a_que_hora_termina) | Cubierta: P1 de HU-206 con prueba nombrada; DEC-553 cerrado (AC-110 = AC-234 en concurrencia) |
| HU-300 | RF-300, RF-302, RF-308, RF-310 | BR-300, BR-301, BR-304, BR-313 | ARQ-001 v1.2, Inc 4 | backend/app/api/atencion.py:36-45 (POST .../cancelacion); backend/app/servicios/atencion.py:69-91 (_bloquear_y_leer: guardia del cliente dueño y bloqueos), :164-184 (cancelar_cliente; motivo al confirmar :173); backend/app/dominio/plazos.py:19-35 (hora_limite, motivo_cliente); bot/bot/handlers/gestion.py:128 (la API valida el plazo al confirmar) | AC-300 a-c, AC-301, AC-302 a-b, AC-303, AC-304, AC-305, AC-313, AC-325 | P1: AC-300, AC-301, AC-302, AC-303, AC-313, AC-325; P2: AC-304, AC-305 | backend/tests/api/test_hu300_cancelar_cliente.py (test_ac_300_a_b_c_otros_no_cancelan_la_reserva_de_carlos, test_ac_301_cancelacion_por_el_cliente, test_ac_302_a_*, test_ac_302_b_*, test_ac_303_bordes_del_plazo_y_reserva_iniciada, test_ac_313_*); backend/tests/concurrencia/test_ac_325_331_spec004.py (test_ac_325_misma_reserva[a, b, c]); bot/tests/test_hu300_hu301_gestion.py (test_ac_301_resumen_confirmacion_y_resultado, test_ac_303_b_*, test_ac_305_a_*) | Parcial: P1 completos. AC-304 (P2, plazo vigente al confirmar) sin prueba nombrada. AC-305 c (P2, descarte a los 30 minutos, DEC-310) sin código ni prueba |
| HU-301 | RF-301, RF-302, RF-310 | BR-301, BR-302, BR-303, BR-313, BR-314 | ARQ-001 v1.2, Inc 4 | backend/app/api/atencion.py:50-58 (POST .../modificacion); backend/app/servicios/atencion.py:193-262 (modificar: validación de hora :214-216, ubicación :234, reacomodo sin subir versión ni avisar :239, reprograma recordatorio :253); :264-288 (_cupo_agotado_sin_propia: la propia reserva no cuenta); backend/app/dominio/disponibilidad.py:117-140 (motivo_hora_invalida, motivo_fuera_de_ventana); backend/app/dominio/reacomodo.py:90 (ubicar_nueva) | AC-303 c, AC-305 c, AC-306 a AC-312, AC-327 a AC-331 | P1: AC-303, AC-306, AC-308, AC-309, AC-312, AC-327, AC-328, AC-329, AC-330, AC-331; P2: AC-305, AC-307, AC-310, AC-311 | backend/tests/api/test_hu301_modificar.py (test_ac_306_modificacion_exitosa, test_ac_303_c_modificar_fuera_de_plazo, test_ac_308_sin_cupo_todo_o_nada, test_ac_309_la_propia_reserva_no_cuenta, test_ac_312_reacomodo_al_modificar, test_ac_307_conserva_duracion_y_precio_guardados, test_ac_310_validacion_de_la_hora_nueva, test_ac_310_f_servicio_inactivo_solo_cancelar, test_ac_311_el_maximo_no_se_recuenta); backend/tests/concurrencia/test_ac_325_331_spec004.py (test_ac_327 a test_ac_331); bot/tests/test_hu300_hu301_gestion.py (test_ac_306_resumen_con_hora_anterior_y_nueva_y_resultado, test_ac_308_sin_cupo_ofrece_las_horas_libres) | Parcial: P1 completos y P2 AC-307, AC-310, AC-311 con prueba. AC-305 c sin código ni prueba (compartido con HU-300 y HU-302) |
| HU-302 | RF-303 | BR-304, BR-305 | ARQ-001 v1.2, Inc 4 | backend/app/api/atencion.py:63-74 (POST .../cancelacion-lavadero: aviso después del commit, sin reintento, BR-305); backend/app/servicios/atencion.py:290-318 (cancelar_lavadero: guardia de administrador con bloqueo :293-295, motivo :297); backend/app/dominio/plazos.py:37-40 (motivo_lavadero) | AC-300 c, e, f; AC-305 c; AC-313 a AC-315; AC-325 | P1: AC-300, AC-313, AC-314, AC-325; P2: AC-305, AC-315 | backend/tests/api/test_hu302_cancelar_lavadero.py (test_ac_314_a_*, test_ac_314_b_*, test_ac_313_ana_no_cancela_una_reserva_iniciada_o_en_atencion, test_ac_300_f_ana_con_el_rol_cliente_requiere_el_rol_administrador, test_ac_300_c_e_*, test_ac_315_*); bot/tests/test_hu302_hu305_agenda.py (test_ac_314_cancelacion_por_el_administrador) | Parcial: P1 y AC-315 (P2) con prueba. AC-305 c sin implementar (compartido con HU-300 y HU-301) |
| HU-303 | RF-304, RF-309 | BR-309 | ARQ-001 v1.2, Inc 4 | backend/app/servicios/atencion.py:333-369 (agenda: consulta por rol :334; responsable y teléfono solo para administrador :337, :340-346, :365-366); backend/app/persistencia/repositorios/reservas.py:247 (agenda, BR-309); backend/app/api/atencion.py:77-82 (GET .../agenda) | AC-300 d, e, i; AC-316 a, b, c (SPEC-001 AC-027 a) | P1: AC-300, AC-316 | backend/tests/api/test_hu303_agenda_operario.py (test_ac_316_a_agenda_del_operario, test_ac_316_b_sin_fecha_es_hoy, test_ac_316_c_otras_fechas, test_ac_300_d_e_cliente_o_administrador_de_b_no_consultan_la_agenda_de_a, test_ac_300_i_el_operario_no_recibe_telefonos_ni_responsables); bot/tests/test_hu302_hu305_agenda.py (test_ac_316_agenda_del_operario_sin_telefono) | Cubierta: AC-300 d, e, i y AC-316 a, b, c (P1) con prueba |
| HU-304 | RF-306 | BR-306, BR-307, BR-308, BR-311 | ARQ-001 v1.2, Inc 4 | backend/app/api/atencion.py:86-95 (POST .../estado); backend/app/servicios/atencion.py:397-420 (cambiar_estado: guardia operario o administrador :401-403), :135-146 (_registrar_estado: fecha, hora y responsable, BR-311), :372-383 (_acciones); backend/app/dominio/transiciones.py:30-41 (motivo_transicion), :44-48 (estado_visible) | AC-318 a-b, AC-319 a-f, AC-320, AC-322 (= SPEC-001 AC-027 b), AC-326 | P1: AC-318, AC-319, AC-320, AC-321, AC-326; P2: AC-322 | backend/tests/api/test_hu304_atencion.py (test_ac_318_momento_de_en_atencion, test_ac_319_a_*, test_ac_319_b_a_e_*, test_ac_319_f_*, test_ac_320_*, test_ac_300_d_e_*, test_ac_322_c_*); backend/tests/concurrencia/test_ac_325_331_spec004.py (test_ac_326_dos_transiciones[0-9]); bot/tests/test_hu302_hu305_agenda.py (test_ac_318_b_*, test_ac_305_e_*) | Cubierta: AC P1 de HU-304 y AC-322 (P2) con prueba; AC-321 probado en test_hu303_agenda_operario.py |
| HU-305 | RF-305 | BR-310 | ARQ-001 v1.2, Inc 4 | backend/app/servicios/atencion.py:333-369 (agenda del administrador: responsable :340-346, teléfono :365-366); backend/app/api/atencion.py:77-82 (GET .../agenda) | AC-300 (i), AC-317, AC-322 a-b | P1: AC-300, AC-317; P2: AC-322 | backend/tests/api/test_hu305_agenda_administrador.py (test_ac_317_agenda_del_administrador, test_ac_322_a_b_responsable_desvinculado_con_nombre_vigente); backend/tests/api/test_hu303_agenda_operario.py (test_ac_300_i_el_operario_no_recibe_telefonos_ni_responsables); bot/tests/test_hu302_hu305_agenda.py (test_ac_317_agenda_del_administrador_con_telefono_y_responsable) | Cubierta: AC-317 (P1), AC-322 a-b (P2) y AC-300 i con prueba |
| HU-306 | RF-307 | BR-312 | ARQ-001 v1.2, Inc 4 | backend/app/api/atencion.py:98-102 (GET /v1/yo/historial); backend/app/servicios/atencion.py:421-462 (_pagina_historial, _pagina_valida, historial_cliente: rol cliente elegido :456-458, página de 10 :460) | AC-321 (prueba en HU-303), AC-300 g, AC-323, AC-324 | P1: AC-321; P2: AC-323, AC-324 | backend/tests/api/test_hu306_historial.py (test_ac_323_historial_del_cliente, test_ac_324_paginas_de_10, test_ac_300_g_*); bot/tests/test_hu300_hu301_gestion.py (test_ac_323_historial_agrupado_con_quien_cancelo_y_paginas) | Cubierta: AC-323 y AC-324 (P2) y AC-300 g con prueba; AC-321 probado en backend/tests/api/test_hu303_agenda_operario.py (test_ac_321_confirmada_sin_atencion_registrada) |
| HU-400 | RF-400, RF-401 | BR-400, BR-401, BR-403, BR-404, BR-405, BR-413 | ARQ-001 v1.2, Inc 5 | backend/app/servicios/recordatorios.py:35-37 (momento_m, BR-400), :40-49 (programar_recordatorio, BR-401), :53-58 (anular_recordatorio), :73-92 (texto_recordatorio, BR-403), :100-130 (_decidir, BR-413), :133-165 (procesar, BR-404, un intento); backend/app/programador.py:22-31 (tarea periódica); backend/alembic/versions/0007_inc5_recordatorio.py:21-51 (estados) | AC-401 a AC-404, AC-408, AC-423 | P1: AC-401, AC-402, AC-423; P2: AC-403, AC-404, AC-408 | backend/tests/concurrencia/test_hu400_hu401_recordatorios.py (test_ac_401_recordatorio_enviado_una_sola_vez, test_ac_402_borde_al_crear[a, b, c], test_ac_403_cambio_de_plazo_despues_de_programar, test_ac_404_plazos_extremos, test_ac_408_no_entregado_sin_reintento, test_ac_423_recordatorio_atrasado, test_ac_423_d_cancelada_antes_de_la_caida_no_se_envia) | Cubierta: P1 y P2 con prueba nombrada. BR-405 cumplida: el notificador solo se llama en backend/app/api/atencion.py:71 (aviso de BR-305 de SPEC-004) y recordatorios.py:159 |
| HU-401 | RF-402 | BR-402 | ARQ-001 v1.2, Inc 5 | backend/app/servicios/recordatorios.py:53-58 (anular_recordatorio: Programado a Anulado); backend/app/servicios/atencion.py:152 (_cancelar anula), :252-253 (modificar anula y reprograma) | AC-405 a AC-407, AC-409 a AC-411 | P1: AC-405, AC-406, AC-410, AC-411; P2: AC-407, AC-409 | backend/tests/concurrencia/test_hu400_hu401_recordatorios.py (test_ac_405_cancelacion_anula[cliente, lavadero], test_ac_406_a_modificacion_reprograma, test_ac_406_b_modificacion_despues_de_m_no_reprograma, test_ac_406_c_reserva_sin_recordatorio_que_se_modifica, test_ac_411_a_varias_modificaciones_un_solo_recordatorio, test_ac_410_ac_411_b_operacion_durante_el_envio, test_ac_410_cancelacion_antes_que_la_tarea, test_ac_410_error_inesperado_cierra_la_conexion) | Parcial: P1 completos. AC-407 y AC-409 (P2) sin prueba nombrada |
| HU-402 | RF-403, RF-407, RF-408 | BR-406, BR-407, BR-408, BR-412 | ARQ-001 v1.2, Inc 5 | backend/app/api/reportes.py:21-26 (GET .../reportes/{tipo}); backend/app/servicios/reportes.py:56-65 (guardia de administrador :57, tipo :58, lavadero Activo :60, rango :62-65), :72-73 (estados); backend/app/dominio/reportes.py:48-62 (interpretar_rango), :67-82 (estados); backend/app/api/operaciones.py:84 | AC-400 a-f, AC-412, AC-413, AC-414, AC-421, AC-422, AC-424, AC-425 | P1: AC-400, AC-412, AC-425; P2: AC-413, AC-414, AC-422, AC-424; P3: AC-421 | backend/tests/api/test_hu402_hu405_reportes.py (test_ac_412_estados_con_el_mes_actual, test_ac_413_rango_explicito_con_bordes, test_ac_414_ac_424_rango_invalido, test_ac_414_d_sin_reservas_en_el_rango, test_ac_424_a_31_lineas, test_ac_425_lavadero_no_activo, test_ac_400_*); bot/tests/test_hu402_hu406_reportes.py (test_ac_412_el_comando_muestra_el_texto_de_la_api, test_ac_414_rango_invalido_indica_el_motivo) | Parcial: P1 y P2 con prueba, salvo AC-422 (P2, solo texto) y AC-421 (P3) sin prueba nombrada |
| HU-403 | RF-404, RF-405, RF-407, RF-408 | BR-406, BR-407, BR-409, BR-410, BR-412 | ARQ-001 v1.2, Inc 5 | backend/app/servicios/reportes.py:72-81 (valor de servicios finalizados y servicios más pedidos); backend/app/dominio/reportes.py:84-96 (valor_finalizados, servicios_mas_pedidos); backend/app/api/reportes.py:21-26 | AC-400, AC-414 e-f, AC-415, AC-416, AC-422, AC-425 | P1: AC-400, AC-415, AC-416, AC-425; P2: AC-414, AC-422 | backend/tests/api/test_hu402_hu405_reportes.py (test_ac_415_valor_de_servicios_finalizados, test_ac_416_servicios_mas_pedidos, test_ac_400_*, test_ac_425_lavadero_no_activo) | Parcial: P1 completos. AC-422 (P2) sin prueba. Sub-casos e) y f) de AC-414 sin prueba nombrada |
| HU-404 | RF-406, RF-407, RF-408 | BR-406, BR-407, BR-411, BR-412 | ARQ-001 v1.2, Inc 5 | backend/app/servicios/reportes.py:82-92 (ocupación: minutos por día y puestos activos); backend/app/dominio/reportes.py:97-118 (porcentaje, ocupacion) | AC-400, AC-414 g, AC-417 a AC-420, AC-422, AC-424, AC-425 | P1: AC-400, AC-417, AC-425; P2: AC-414, AC-418, AC-422, AC-424; P3: AC-419, AC-420 | backend/tests/api/test_hu402_hu405_reportes.py (test_ac_417_ocupacion_por_dia, test_ac_418_configuracion_vigente_al_consultar, test_ac_424_a_31_lineas) | Parcial: AC-417 y AC-418 con prueba. AC-419 y AC-420 (P3) y AC-422 (P2) sin prueba. AC-414 g sin prueba nombrada |
| HU-405 | RF-407, RF-408, RF-409 | BR-405, BR-406, BR-407, BR-412, BR-414 | ARQ-001 v1.2, Inc 5 | backend/app/servicios/reportes.py:93-105 (lista de clientes, tope de 20, teléfono solo para el administrador); backend/app/dominio/reportes.py:120-140 (FilaCliente, clientes); backend/app/api/operaciones.py:83 | AC-400 f, AC-422, AC-424 d, AC-425, AC-426, AC-427, AC-429 a a e | P1: AC-400, AC-425, AC-426, AC-429; P2: AC-422, AC-424, AC-427 | backend/tests/api/test_hu402_hu405_reportes.py (test_ac_426_lista_de_clientes, test_ac_427_tope_de_20_y_sin_clientes, test_ac_400_c_ana_con_rol_cliente, test_ac_400_e_ac_429_e_persona_sin_rol_no_recibe_reportes, test_ac_400_f_reportes_solo_en_el_menu_del_administrador, test_ac_400_ac_429_otros_no_reciben_reportes); backend/tests/api/test_hu406_historial_de_cliente.py (test_ac_429_a_b_d_otros_no_consultan_el_historial_en_a, test_ac_429_c_ana_con_rol_cliente_requiere_administrador, test_ac_429_e_persona_sin_rol_no_consulta_el_historial); bot/tests/test_hu402_hu406_reportes.py (test_ac_426_clientes_con_un_boton_por_cliente, test_ac_400_f_opcion_reportes_con_los_cinco) | Parcial: P1 y AC-426, AC-427, AC-429 a-e con prueba. AC-422 (P2) sin prueba |
| HU-406 | RF-408, RF-410 | BR-405, BR-406, BR-412, BR-414 (Historial; SPEC-004 BR-312) | ARQ-001 v1.2, Inc 4 (AC-428) e Inc 5 (AC-425, AC-429 completos) | backend/app/api/atencion.py:105-114 (GET .../clientes/{usuario_id}/historial); backend/app/servicios/atencion.py:466-482 (historial_de_cliente_para_admin: guardia :469, lavadero Activo :471, DEC-428 :476-477), :421-446 (_pagina_historial); backend/app/persistencia/repositorios/reservas.py:306 (historial), :328 (tiene_reservas_en_lavadero); backend/app/api/operaciones.py:82 | AC-422, AC-425, AC-428, AC-429 a a g (SPEC-004 AC-300 g) | P1: AC-425, AC-428, AC-429; P2: AC-422 | backend/tests/api/test_hu406_historial_de_cliente.py (test_ac_428_a_historial_de_carlos_solo_en_a, test_ac_428_b_bruno_ve_solo_la_de_b, test_ac_428_c_hernan_sin_reservas_pasadas, test_ac_428_d_paginas_de_10, test_ac_429_f_ana_no_consulta_el_historial_de_carlos_en_b, test_ac_429_g_sin_reservas_en_a_o_inexistente_misma_respuesta, test_br_406_lavadero_en_configuracion); bot/tests/test_hu402_hu406_reportes.py (test_ac_428_historial_de_un_cliente_y_sin_reservas_pasadas) | Parcial: P1 con prueba. AC-422 (P2) sin prueba. Caso Gloria (historial directo con solo reservas Canceladas, pendiente de la matriz previa) sin prueba nombrada |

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

Código y pruebas: pendientes para los 158 AC, salvo HU-001 (ver detalle abajo: AC-001, AC-002, AC-003 y AC-031 cubiertos), HU-008 (AC-021 a, b y c cubiertos de punta a punta), HU-003 (AC-007 cubierto; AC-079 y AC-081 adelantados), HU-002 (AC-006 y AC-026 cubiertos; AC-082 adelantado), HU-004 (AC-012 cubierto) y HU-005 (AC-013 cubierto; AC-080 adelantado). Cierre del Incremento 1 (revisión del 2026-11-26, sección "Estado del Incremento 1" al final): todos los AC P1 de HU-001, HU-002, HU-003, HU-004, HU-005 y HU-008 están cubiertos; HU-006 no tiene AC P1 propios; HU-007 queda con AC P1 incompletos (AC-016 b y e, y la parte "anular" y "consultar códigos de B" de AC-017 a), omitidos por DEC-550 y dependientes de RF-018 y RF-019 (P2). Orden de trabajo según 12E: primero los AC P1 de Inc 1 a Inc 5, luego los P2 en el mismo orden y los P3 solo si sobra tiempo.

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
| AC-031 | b (ingresar un código Pendiente del lavadero A; activado en HU-005) | backend/tests/api/test_hu001_identificacion.py:344-367 (403 aviso_requerido, sin usuario, sin vinculación, sin auditoría, código Pendiente); bot/tests/test_codigos.py:277 | Cubierto (revisión del 2026-11-26, HU-004 y HU-005). Código: backend/app/api/identidad.py:211-215 (dependencia UsuarioRegistrado); bot/bot/handlers/lavadero.py:439-442 |
| AC-038 | a, b, c | Sin código ni pruebas | Sin implementar (P2, fuera de esta pasada) |

Nota: las referencias de línea de backend/app/servicios/identidad.py, backend/app/api/identidad.py y bot/bot/handlers/inicio.py en las filas RF-001, RF-003, RF-013, BR-001, BR-006 y RNF-002 son de la revisión del 2026-11-26 (antes de HU-008); las funciones siguen existiendo con el mismo nombre. Ubicación vigente: aviso :20-28, registrar_usuario :55-121, actualizar_perfil :124-129, consultar_yo :132-158 (servicio); GET /v1/aviso :33-35, POST /v1/usuarios :39-58, PUT /v1/yo/perfil :62-67 (API); _mostrar_aviso :36-43, _asegurar_perfil :46-59, aceptar_aviso :112-142, rechazar_aviso :145-150 (bot); obtener_usuario_registrado backend/app/api/dependencias.py:70-75.

### Hallazgos de la revisión 20261126 resueltos en HU-008 (revisión del 2026-11-26, HU-008)

| Hallazgo | Resolución | Evidencia | Estado |
|---|---|---|---|
| Media 2: elección pendiente sin salida (RF-011) | DEC-505 y DEC-514: con una sola opción la API la elige y la guarda; con varias, el bot muestra los botones de lavadero y rol. DEC-517: botón viejo sin roles muestra el menú | backend/app/servicios/permisos.py:51-60; backend/app/servicios/identidad.py:135-152; bot/bot/handlers/inicio.py:62-69, :173-177; pruebas backend/tests/api/test_hu008_eleccion.py:336, :370, :499, :513, :522; bot/tests/test_eleccion.py:142, :279 | Resuelto |
| Media 3: skip de AC-031 b sin condición | Skip por caso con su HU en el motivo (DEC-504) | backend/tests/api/test_hu001_identificacion.py:285, :298, :306, :314 | Resuelto y cerrado: los tres casos se activaron (HU-003, HU-002 y HU-005; test_hu001_identificacion.py:298, :324, :344); ya no queda ningún skip en la suite (backend 165 pasan, 0 omitidas) |
| Baja 4: assert en código de producción | DEC-513: `_usuario_existente` lanza ErrorDominio(500, "error_interno") | backend/app/servicios/identidad.py:37-44, :94, :120 | Resuelto (sin prueba propia: el camino no es alcanzable desde la API) |

## Detalle HU-008 (revisión del 2026-11-26, pasada P1)

Alcance: AC-021 (a, b, c), único AC de HU-008, P1. Decisiones aplicadas: DEC-505, DEC-510 a DEC-518. Por DEC-512, AC-021 b y c se verifican sobre la guardia `autorizar()` con una operación de administrador montada solo en las pruebas (backend/tests/api/test_hu008_eleccion.py:60-77); "generar código" es HU-004 (RF-007).

### Requisitos y reglas → código

| ID | Código (ruta:línea) | Estado |
|---|---|---|
| RF-011 | backend/app/servicios/permisos.py:30-60 (eleccion_vigente: elección guardada solo si sigue siendo propia; única opción elegida y guardada); backend/app/servicios/identidad.py:132-158 (consultar_yo: eleccion, requiere_eleccion, roles), :161-170 (elegir_contexto); backend/app/api/identidad.py:27-29, :76-82 (PUT /v1/yo/eleccion); backend/app/persistencia/repositorios/identidad.py:53-67 (solo vinculaciones Activas y asociaciones); bot/bot/handlers/inicio.py:62-69, :153-212, :220-226; bot/bot/teclados.py:92-106; bot/bot/textos.py:80-96 | Cubierto |
| RF-010 (guardia) | backend/app/servicios/permisos.py:63-84 (autorizar) | Cubierto en la guardia; desde HU-004 la usa en producción generar código (backend/app/servicios/identidad.py:380, :383) |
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
| AC-021 | b (punta a punta: generar código con rol cliente elegido no crea código) | backend/tests/api/test_hu008_eleccion.py:304-311 (403 requiere_rol_administrador, 0 códigos); backend/tests/api/test_hu004_generar_codigo.py:151, :215 (Ana con rol cliente); bot/tests/test_codigos.py:138 | Cubierto (activada en HU-004, revisión del 2026-11-26) |
| AC-021 | c (guardia) | backend/tests/api/test_hu008_eleccion.py:226, :467, :479; bot/tests/test_eleccion.py:226 | Cubierto sobre la guardia (DEC-512) |
| AC-021 | c (punta a punta: genera el código Pendiente) | backend/tests/api/test_hu008_eleccion.py:314-324 | Cubierto (activada en HU-004, revisión del 2026-11-26). Nota: la prueba no verifica el estado HTTP del PUT /v1/yo/eleccion previo (hallazgo baja) |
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

## Detalle HU-004 y HU-005 (revisión del 2026-11-26, pasada P1)

Alcance: AC P1 de HU-004 (AC-012 a, b) y de HU-005 (AC-013 a, b, c, d), más las pruebas activadas AC-021 b y c de punta a punta (HU-008) y AC-031 b canje (HU-001). Decisiones aplicadas: DEC-510 a DEC-542 (DEC-535 a DEC-542 son de estas HU). QA adelantó AC-080 (P2, marca `p2`). Suite: backend 165 pasan, 0 omitidas; bot 134 pasan (docs/pruebas/evidencias/20261126-HU-004-HU-005.md). Informe: docs/revisiones/20261126-revision-HU-004-HU-005.md.

### Requisitos y reglas → código (HU-004)

| ID | Código (ruta:línea) | Estado |
|---|---|---|
| RF-007 | backend/app/servicios/identidad.py:359-366 (24 horas, 8 caracteres con `secrets`), :369-417 (generar_codigo); backend/app/api/identidad.py:189-203 (POST /v1/lavaderos/{id}/codigos, 201 con código y vencimiento en hora de Bogotá, DEC-535); backend/app/persistencia/repositorios/identidad.py:175-199; backend/app/persistencia/modelos.py:29 (alfabeto), :198-200 (CHECK formato, estado y vence_en = generado_en + 24 h); bot/bot/handlers/lavadero.py:343-370 (resumen), :374-403 (solo al confirmar llama a la API); bot/bot/textos.py:238-270; bot/bot/teclados.py:172-183 | Cubierto (incluye En configuración, CL-031: la guardia no revisa el estado) |
| RF-013 / BR-006 | backend/app/servicios/identidad.py:403-412 (codigo_generado: fecha, hora, administrador; sin el texto del código) | Cubierto para la generación; la anulación es RF-018 (sin implementar) |
| BR-018 / BR-009 / BR-002 (solo el administrador de A con A y el rol administrador elegidos) | backend/app/servicios/identidad.py:379-383 (guardia antes y después del bloqueo, DEC-537); backend/app/servicios/permisos.py:64-84; backend/app/persistencia/bloqueos.py:11-20 | Cubierto |
| BR-005 (confirmación explícita con resumen del nombre del lavadero) | bot/bot/handlers/lavadero.py:343-370, :374-380 (quita botones), :407-412 (cancelar); bot/bot/textos.py:256-262, :273 | Cubierto (DEC-540: sin Corregir); abandono a 30 minutos no aplica (no hay formulario de texto) |
| BR-010 (aleatorio, 8 caracteres, un uso, 24 horas) | backend/app/servicios/identidad.py:359-366, :387-401; backend/app/persistencia/modelos.py:198-200 | Cubierto en la generación |
| RNF-003 | bot/bot/textos.py:256-273; bot/bot/teclados.py:175-183 | Cubierto para generar; anular (RF-018) pendiente |
| RNF-005 | backend/app/dominio/opciones_menu.py:21-33 (ninguna opción de trazabilidad) | Cubierto |
| RF-015 (aviso al administrador) | backend/app/servicios/identidad.py:495 (comentario: se agrega en su pasada, DEC-541) | Sin implementar (P2, AC-041) |
| RF-018 (anular código) | Solo el código de opción `anular_codigo` en backend/app/dominio/opciones_menu.py:12, :27 (el bot no lo pinta, DEC-506) | Sin implementar (P2, AC-033) |
| RF-019 (consultar códigos; Vencido derivado) | Solo el código de opción `consultar_codigos` en backend/app/dominio/opciones_menu.py:11, :26 | Sin implementar (P2, AC-048) |

### Requisitos y reglas → código (HU-005)

| ID | Código (ruta:línea) | Estado |
|---|---|---|
| RF-008 | backend/app/servicios/identidad.py:438-496 (canjear_codigo: busca, bloquea el lavadero del código, revisa rol, marca Usado, crea vinculación de operario solo en ese lavadero); backend/app/api/identidad.py:209-224 (POST /v1/codigos/canje, rol registrado); backend/app/persistencia/repositorios/identidad.py:202-254; bot/bot/handlers/lavadero.py:419-471; bot/bot/handlers/inicio.py:79-100 (pista DEC-524/DEC-542); bot/bot/textos.py:276-299 | Cubierto |
| RF-014 (cancelar el ingreso de código) | bot/bot/handlers/lavadero.py:474-487 (cancelar sin llamar a la API), :571-588 (formulario y fallbacks) | Parcial: cancelar cubierto; descarte a los 30 minutos sin implementar (DEC-527) |
| BR-008 (el administrador no se vincula como operario de su lavadero) / BR-009 viñeta 1 (sin vinculaciones duplicadas) | backend/app/servicios/identidad.py:458-461 (409 ya_tiene_rol, sin escribir); backend/app/persistencia/repositorios/identidad.py:206-217; backend/app/persistencia/modelos.py:149 (uq_vinculacion_activa) | Cubierto (DEC-539) |
| BR-010 (un uso, Pendiente, no vencido; inexistente, Usado, Anulado o Vencido no sirven) | backend/app/servicios/identidad.py:429-435, :449-451, :464-469; backend/app/persistencia/repositorios/identidad.py:220-237 (UPDATE condicionado `estado = Pendiente AND vence_en > ahora`) | Cubierto |
| RNF-004 (AC-080) | backend/app/persistencia/repositorios/identidad.py:220-237; backend/app/servicios/identidad.py:457 (bloqueo del lavadero, DEC-537) | Cubierto por adelantado (P2) |
| RF-013 / BR-006 (uso del código y vinculación) | backend/app/servicios/identidad.py:474-493 (codigo_usado y operario_vinculado; solo `codigo_id`, nunca el texto) | Cubierto |
| BR-018 (canje: todo registrado sin rol de trabajo en el lavadero; no cambia la elección) | backend/app/servicios/identidad.py:439-447 (sin guardia de elección); backend/app/api/dependencias.py (UsuarioRegistrado: 403 aviso_requerido) | Cubierto |

### AC → pruebas (HU-004 y HU-005)

| AC | Ejemplo | Pruebas (ruta:línea) | Estado |
|---|---|---|---|
| AC-012 | a | backend/tests/api/test_hu004_generar_codigo.py:74, :110, :256, :288; bot/tests/test_codigos.py:106, :123, :196 | Cubierto |
| AC-012 | a (permisos y separación, RNF-001) | backend/tests/api/test_hu004_generar_codigo.py:154 (4 casos), :170, :184, :218 (5 casos), :239, :266, :277; bot/tests/test_codigos.py:165 | Cubierto |
| AC-012 | b | backend/tests/api/test_hu004_generar_codigo.py:123 | Cubierto |
| AC-013 | a | backend/tests/api/test_hu005_ingresar_codigo.py:71, :113, :288, :313; bot/tests/test_codigos.py:203, :230, :429 | Cubierto |
| AC-013 | b | backend/tests/api/test_hu005_ingresar_codigo.py:134 (09:59:59 sirve), :153 (10:00:00 ya no sirve); bot/tests/test_codigos.py:406 | Cubierto |
| AC-013 | c | backend/tests/api/test_hu005_ingresar_codigo.py:169; bot/tests/test_codigos.py:406 | Cubierto |
| AC-013 | d | backend/tests/api/test_hu005_ingresar_codigo.py:193; bot/tests/test_codigos.py:406 | Cubierto |
| AC-021 | b y c de punta a punta (HU-008) | ver Detalle HU-008 | Cubierto |
| AC-031 | b canje (HU-001) | ver Detalle HU-001 | Cubierto |
| AC-080 | único (P2) | backend/tests/concurrencia/test_ac_080_mismo_codigo.py:128, :157 (cruce forzado), :195 (5 usuarios), :209 (mismo usuario dos veces) | Cubierto por adelantado (llama al servicio, no a la API HTTP) |
| AC-008 | b (no confirmar la generación, P2) | bot/tests/test_codigos.py:155 | Parcial: cubierto solo en el bot, sin prueba nombrada AC-008 |
| AC-008 | e (cancelar el ingreso de código, P2) | bot/tests/test_codigos.py:297 | Parcial: cubierto solo en el bot, sin prueba nombrada AC-008 |
| AC-015 | a, b (P2) | backend/tests/api/test_hu005_ingresar_codigo.py:243-262 (operario y administrador; código sigue Pendiente); bot/tests/test_codigos.py:267 | Parcial: comportamiento probado por CL-007/CL-014 y DEC-539; falta la prueba nombrada AC-015 |
| AC-029 | a, b, c (P2) | backend/tests/api/test_hu005_ingresar_codigo.py:153 (a: rechazo a las 10:00:00), :355 caso vencido (b: 10:01), :216 (c con "ABCD2345") | Parcial: a no verifica el estado Vencido (derivado de RF-019, sin implementar); c no usa el ejemplo literal "ABCD1234" |
| AC-033 | a, b (P2) | Sin código ni pruebas | Sin implementar |
| AC-041 | a, b (P2) | Sin código ni pruebas (DEC-541) | Sin implementar |
| AC-048 | a, b (P2) | Sin código ni pruebas | Sin implementar |

## Detalle HU-006 y HU-007 (revisión del 2026-11-26, cierre Inc 1)

Alcance: AC P1 de HU-007 (AC-016, AC-017, AC-032, AC-084) y los endpoints de HU-006 que esos AC necesitan (DEC-503). Decisiones: DEC-503 (estudiante), DEC-546 a DEC-551 y DEC-550 (registrada por el agente bajo DEC-510; pendiente de validación del estudiante). Evidencia QA: docs/pruebas/evidencias/20261126-HU-006-HU-007.md. Informe: docs/revisiones/20261126-revision-Inc1.md.

### Requisitos y reglas → código (HU-006 y HU-007)

| ID | Código (ruta:línea) | Estado |
|---|---|---|
| RF-009 | backend/app/api/identidad.py:242-257 (POST desvinculación); backend/app/servicios/identidad.py:533-574 (pasa a Desvinculada, fecha y responsable, :559-561) | Cubierto en backend; sin pantalla en el bot (AC-019, P2) |
| RF-012 | backend/app/api/identidad.py:234-237; backend/app/servicios/identidad.py:511-518; backend/app/persistencia/repositorios/identidad.py:261 | Cubierto en backend; sin pantalla en el bot (AC-018, P2) |
| RF-017 | backend/app/api/identidad.py:264-266; backend/app/servicios/identidad.py:581-593; bot/bot/handlers/lavadero.py:416-475 | Cubierto (AC-032) |
| RF-010 (guardia) | backend/app/api/operaciones.py:35-39; backend/app/servicios/identidad.py:512, :539, :541, :582 | Cubierto: las cuatro operaciones de administrador llaman a autorizar() |
| RF-013 / BR-006 (desvinculación) | backend/app/servicios/identidad.py:562-571 (auditoría operario_desvinculado) | Cubierto |
| BR-002 / BR-003 | backend/app/servicios/identidad.py:521-523 (404 igual para vinculación ajena, DEC-547); backend/app/servicios/permisos.py:18-27 | Cubierto (AC-084) |
| BR-008 (el administrador no se desvincula) | backend/app/servicios/identidad.py:544-552 (409 no_se_puede_desvincular_administrador) | Cubierto |
| BR-018 | backend/app/api/operaciones.py:35-39; backend/app/servicios/permisos.py:64-84 | Cubierto para las operaciones implementadas |
| BR-005 (confirmar la desvinculación) | Sin pantalla del bot para desvincular (DEC-503); el backend no pide confirmación (la pide el bot) | Pendiente con AC-019 (P2) |
| RF-018, RF-019 (usados por AC-016 b, e y AC-017 a) | Sin código de operación (solo códigos de opción en backend/app/dominio/opciones_menu.py:11-12) | Sin implementar (P2, AC-033 y AC-048; DEC-550) |

### AC → pruebas (HU-006 y HU-007)

| AC | Ejemplo | Pruebas (ruta:línea) | Estado |
|---|---|---|---|
| AC-016 | a (generar código sin permiso; i a iv) | backend/tests/api/test_hu004_generar_codigo.py:154; backend/tests/api/test_guardia_operaciones_administrador.py:198 | Cubierto |
| AC-016 | b (anular código sin permiso) | backend/tests/api/test_hu006_hu007_operarios_y_enlace.py:172-173 (skip, DEC-550) | Sin cubrir (P1; depende de RF-018) |
| AC-016 | c (desvincular a Beto sin permiso) | backend/tests/api/test_hu006_hu007_operarios_y_enlace.py:125 | Cubierto |
| AC-016 | d (ver operarios sin permiso) | backend/tests/api/test_hu006_hu007_operarios_y_enlace.py:142 | Cubierto |
| AC-016 | e (consultar códigos sin permiso) | backend/tests/api/test_hu006_hu007_operarios_y_enlace.py:177-178 (skip, DEC-550) | Sin cubrir (P1; depende de RF-019) |
| AC-016 | f (enlace sin permiso) | backend/tests/api/test_hu006_hu007_operarios_y_enlace.py:158; bot/tests/test_enlace.py:96 | Cubierto |
| AC-017 | a (administrador de A sobre B) | backend/tests/api/test_hu006_hu007_operarios_y_enlace.py:207, :225; skip :242-243 (anular Z y consultar códigos de B, DEC-550) | Parcial: generar, desvincular, ver operarios y enlace cubiertos; anular y consultar sin cubrir (P1) |
| AC-017 | b (operario de A y cliente de A sobre B) | backend/tests/api/test_hu006_hu007_operarios_y_enlace.py:247, :258 | Cubierto |
| AC-018 | a (ver operarios; P2) | Sin pantalla del bot | Sin cubrir (P2, DEC-503) |
| AC-032 | único (enlace y código de A) | backend/tests/api/test_hu006_hu007_operarios_y_enlace.py:295, :316, :332; bot/tests/test_enlace.py:43, :69, :82, :139, :149 | Cubierto |
| AC-084 | único (ver operarios de A por el operario: sin datos ajenos) | backend/tests/api/test_hu006_hu007_operarios_y_enlace.py:274 | Cubierto |
| RF-009 (desvincular) | — | backend/tests/api/test_hu006_hu007_operarios_y_enlace.py:363, :390, :406 | Cubierto en backend |
| RNF-001 (todas las operaciones de administrador) | — | backend/tests/api/test_guardia_operaciones_administrador.py (31 casos; ruta nueva sin clasificar hace fallar la prueba) | Cubierto |

Estado HU-006: **Parcial** (sin AC P1 propios; endpoints listos; pantallas y AC P2 pendientes).
Estado HU-007: **Parcial** (AC-032 y AC-084 cubiertos; AC-016 b y e y parte de AC-017 a, P1, omitidos por DEC-550).

## Estado del Incremento 1 (cierre, revisión del 2026-11-26)

| HU | Estado | AC P1 | Pendientes P2/P3 y omisiones |
|---|---|---|---|
| HU-001 | Parcial | Completos | AC-038 a, b, c (P2); RF-014 del teléfono. DEC-504 cerrada (AC-031 b activo) |
| HU-002 | Cubierta | Completos | Ninguno (AC-082 adelantado) |
| HU-003 | Parcial | Completos | AC-008 a, AC-010 a-c, AC-011 (c, d, f, h, j, k, l), AC-059 (P3), AC-083 y AC-085 (P3, solo unitarias); descarte a 30 min (DEC-527) |
| HU-004 | Parcial | Completos | AC-008 b, AC-029, AC-033, AC-041, AC-048 (P2); RF-015, RF-018, RF-019 sin implementar |
| HU-005 | Parcial | Completos | AC-008 e, AC-015, AC-029 (P2); descarte a 30 min (DEC-527) |
| HU-006 | Parcial | Sin AC P1 propios | AC-008, AC-018, AC-019, AC-020 (P2); sin pantallas del bot (DEC-503 aceptada por el estudiante; DEC-550 no validada) |
| HU-007 | Parcial | Incompletos: AC-016 b y e; AC-017 a (partes anular y consultar) | AC-018 (P2). DEC-550 omite P1 (ver ALTA 1 del informe) |
| HU-008 | Cubierta | Completos | Ninguno |
| Transversal AC-023 (P2) | Parcial | — | Registros existen; sin prueba de aceptación |

Cobertura: HU cubiertas (todo P1 y P2 de la HU): 2 de 8 = 25 %. HU con todos sus AC P1 cubiertos: 6 de 8 = 75 % (HU-001, HU-002, HU-003, HU-004, HU-005, HU-008). HU-006 no tiene AC P1 propios; HU-007 queda incompleta por AC-016 b y e y AC-017 a (P1 omitidos).

Omisiones aceptadas en este cierre: DEC-503 (estudiante; P2 de HU-006), DEC-504 (resuelta: AC-031 b activo en HU-003, HU-002 y HU-005), DEC-550 (agente; no validada por el estudiante; AC-016 b, e y AC-017 a parcial, P1).

## Estado de los Incrementos 3 a 5 (revisión del 2026-12-01, DEC-545)

Alcance: HU-204 a HU-206 y lo pendiente de DEC-553 (SPEC-003 v1.2); HU-300 a HU-306 (SPEC-004 v1.3); HU-400 a HU-406 (SPEC-005 v1.4). Evidencia de QA: docs/pruebas/evidencias/20261201-Inc3-Inc4-Inc5.md. Informe: docs/revisiones/20261201-revision-Inc3-Inc4-Inc5.md.

| HU | Estado | AC P1 | Pendientes P2/P3 |
|---|---|---|---|
| HU-204 | Cubierta | Completos | Ninguno |
| HU-205 | Cubierta | Completos | Ninguno |
| HU-206 | Cubierta | Completos | Ninguno (DEC-553 cerrado) |
| HU-300 | Parcial | Completos | AC-304 (P2) sin prueba nombrada; AC-305 c (P2) sin código |
| HU-301 | Parcial | Completos | AC-305 c (P2) sin código |
| HU-302 | Parcial | Completos | AC-305 c (P2) sin código |
| HU-303 | Cubierta | Completos | Ninguno |
| HU-304 | Cubierta | Completos | Ninguno |
| HU-305 | Cubierta | Completos | Ninguno |
| HU-306 | Cubierta | Completos | Ninguno |
| HU-400 | Cubierta | Completos | Ninguno |
| HU-401 | Parcial | Completos | AC-407 y AC-409 (P2) sin prueba nombrada |
| HU-402 | Parcial | Completos | AC-422 (P2) sin prueba; AC-421 (P3) sin prueba |
| HU-403 | Parcial | Completos | AC-422 (P2) sin prueba; sub-casos e) y f) de AC-414 sin prueba nombrada |
| HU-404 | Parcial | Completos | AC-422 (P2) sin prueba; AC-419 y AC-420 (P3) sin prueba; AC-414 g sin prueba nombrada |
| HU-405 | Parcial | Completos | AC-422 (P2) sin prueba |
| HU-406 | Parcial | Completos | AC-422 (P2) sin prueba; caso Gloria (historial con solo reservas Canceladas) sin prueba nombrada |

Cobertura de las HU del alcance (17): cubiertas 8 (47 %), parciales 9 (53 %), sin implementar 0. Con todos los AC P1 cubiertos: 17 de 17 (100 %). Hubo cero defectos de QA sobre estas HU.

DEC-553 queda cerrado: AC-109, AC-117 b y c, AC-119 d y AC-128 a tienen prueba con reservas reales (backend/tests/api/test_hu106_cambios_y_reservas.py, test_hu100_datos_y_horario.py, test_hu102_catalogo.py), y AC-110 = AC-234 tiene prueba de concurrencia (backend/tests/concurrencia/test_ac_234_desactivar_y_reservar.py).

Pendiente de actualizar en esta matriz (fuera del alcance de esta revisión): las filas de HU-100 a HU-107 y HU-200 a HU-203 siguen en "pendiente", aunque docs/progreso.md las marca como hechas. Hay que revisarlas en la próxima pasada de trazabilidad.
