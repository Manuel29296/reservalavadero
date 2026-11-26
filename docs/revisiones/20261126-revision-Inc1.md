# Revisión de cierre del Incremento 1 — trazabilidad y calidad (DEC-545)

Fecha: 2026-11-26. Revisor: agente `revisor-trazabilidad`. No se modificó código, pruebas ni SPEC; no se hizo commit.

Alcance: SPEC-001 v1.4 (docs/specs/aprobadas/SPEC-001_v1.4.md), HU-001 a HU-008. HU-006 y HU-007 con sus AC P1 (y los endpoints de HU-006 que AC-016 necesita, DEC-503). Se consultó la SPEC solo por ID con grep, como pide DEC-544. Evidencias: docs/pruebas/evidencias/20261126-HU-006-HU-007.md (backend 222 pasan, 3 omitidas; bot 143 pasan) y las revisiones de HU-001 a HU-005 y HU-008 ya existentes en docs/revisiones/.

Actualizados: docs/matriz-trazabilidad.md (filas HU-006 y HU-007, detalle HU-006 y HU-007, y nueva sección "Estado del Incremento 1") y docs/mejoras-futuras.md (hallazgos baja).

## 1. Estado de las cadenas (resumen; detalle en la matriz)

| HU | Estado | AC P1 | Pendiente P2/P3 u omisión |
|---|---|---|---|
| HU-001 | Parcial | Completos | AC-038 (P2), RF-014 del teléfono |
| HU-002 | Cubierta | Completos | Ninguno |
| HU-003 | Parcial | Completos | AC-008 a, AC-010, AC-011 (varios), AC-059, AC-083, AC-085; descarte a 30 min (DEC-527) |
| HU-004 | Parcial | Completos | AC-008 b, AC-029, AC-033, AC-041, AC-048; RF-015, RF-018, RF-019 sin implementar |
| HU-005 | Parcial | Completos | AC-008 e, AC-015, AC-029; descarte a 30 min |
| HU-006 | Parcial | Sin AC P1 propios | AC-008, AC-018, AC-019, AC-020 (P2); sin pantallas en el bot (DEC-503, DEC-550) |
| HU-007 | Parcial | Incompletos: AC-016 b y e; AC-017 a (partes anular y consultar) | AC-018 (P2); ver ALTA 1 |
| HU-008 | Cubierta | Completos | Ninguno |

- Porcentaje de HU cubiertas (todo P1 y P2 de la HU): **2 de 8 = 25 %** (HU-002 y HU-008).
- HU con todos sus AC P1 cubiertos: **6 de 8 = 75 %** (HU-001, 002, 003, 004, 005, 008). HU-006 no tiene AC P1 propios; HU-007 queda fuera por AC-016 b y e y AC-017 a.
- Omisiones aceptadas: DEC-503 (decidida por el estudiante; P2 de HU-006); DEC-504 (resuelta: AC-031 b activo en HU-003, HU-002 y HU-005); DEC-550 (registrada por el agente bajo DEC-510; no validada por el estudiante, ver ALTA 1).

### Cadena HU-006 y HU-007 (verificada)

- Endpoints: backend/app/api/identidad.py:234 (GET operarios), :242 (POST desvinculación), :264 (GET enlace).
- Servicios con guardia: backend/app/servicios/identidad.py:511-512 (listar_operarios → autorizar), :539 y :541 (desvincular, antes y después del bloqueo H-11), :582 (consultar_enlace). Son las cuatro operaciones de administrador de la HU-006/007 y todas llaman a `autorizar()`.
- Clasificación: backend/app/api/operaciones.py:19-40 lista las 14 rutas de /v1. Las cuatro operaciones de administrador (:35-39) coinciden con las rutas registradas en backend/app/api/identidad.py (`sin_registrar`, `registrado` y `administrador`).
- Prueba de guardia: backend/tests/api/test_guardia_operaciones_administrador.py:157 (todas las rutas clasificadas), :166 (rutas sobre lavadero exigen rol), :178 (hay operaciones que probar), :198 (cada operación de administrador rechaza a 5 usuarios sin cambios), :244 (cada operación llama a la guardia).
- Bot: solo `ver_enlace` tiene handler (bot/bot/handlers/lavadero.py:426; bot/bot/teclados.py:77). Las opciones ver_operarios y desvincular_operario existen en el backend (backend/app/dominio/opciones_menu.py:13-14, :24-31) pero no están en el bot (DEC-506, DEC-550).

## 2. Revisión de calidad

### Seguridad por rol y lavadero
- Toda operación de administrador pasa por `autorizar()`: verificado en las cuatro funciones de servicio citadas arriba y en generar código (backend/app/servicios/identidad.py:382 y :385).
- Lavadero de la ruta: la vinculación a desvincular se busca por lavadero y vinculación (backend/app/servicios/identidad.py:543 → repositorio `buscar_vinculacion_del_lavadero`, backend/app/persistencia/repositorios/identidad.py:274). Una vinculación de otro lavadero responde 404 igual que una inexistente (backend/app/servicios/identidad.py:521-523, DEC-547), sin revelar datos de otro lavadero.
- El administrador no se desvincula: backend/app/servicios/identidad.py:546-552 (409).
- Autenticación de la API: la clave de servicio se compara con `hmac.compare_digest` (backend/app/api/dependencias.py:32) y todo /v1 la exige (backend/app/main.py:19).
- Sin hallazgos altos de seguridad de rol o lavadero.

### Lógica de negocio dentro del bot
- Revisada la parte nueva (HU-007): el bot decide solo si muestra la opción (bot/bot/handlers/lavadero.py:445, presentación, la API vuelve a verificar), y lo demás lo entrega la API. Hay una excepción: MEDIA 1.

### Código muerto y funciones sin especificación
- Todas las funciones nuevas tienen RF/BR/AC en comentario (identidad.py:233, :239, :263, :509, :532, :580; api/operaciones.py:1-13).
- Sin código muerto de producción nuevo, salvo lo indicado en BAJA 2 y BAJA 3.
- No hay funcionalidad fantasma: `consultar_enlace` y `ver_enlace` son RF-017 (HU-007) y AC-032.

### Secretos
- No hay tokens ni contraseñas en el código fuente. Los secretos llegan por variables de entorno (backend/app/config.py:36-39, `repr=False` en :25-27). `.gitignore` excluye `.env` y `.env.*` (.gitignore:2-3).
- Excepción menor: contraseña por defecto de Postgres en docker-compose (BAJA 1).

## 3. Hallazgos priorizados

Conteo: **Alta 1 · Media 2 · Baja 7**. Hallazgos de revisiones previas resueltos: Media 1 de HU-004 y HU-005 (DEC-543, bot/bot/textos.py) y Baja 4 de HU-001 (DEC-513, backend/app/servicios/identidad.py). Siguen abiertos los bajos arrastrados de BAJA 5 y BAJA 7.

### ALTA

**ALTA 1. AC-016 b y e, y la parte "anular" y "consultar" de AC-017 a (P1) no cubiertos; la omisión la registró el agente sin validación del estudiante.**
- Dónde: docs/decisiones-implementacion.md:57 (DEC-550, responsable "Claude Code, por DEC-510"). Pruebas omitidas: backend/tests/api/test_hu006_hu007_operarios_y_enlace.py:172-173, :177-178, :242-243 (`@pytest.mark.skip`, motivo DEC-550).
- Problema: la matriz (ARQ-001 v1.2, sección 12F) marca AC-016 como P1. Sus partes b y e, y la de AC-017 a, dependen de RF-018 y RF-019 (anular y consultar códigos), que la misma planificación asigna como P2 (AC-033, AC-048). Un AC P1 depende de uno P2. DEC-510 permite a la IA decidir dudas menores que no contradigan SPEC o ARQ; omitir un P1 sí contradice el plan de 12E/12F, así que debía consultarse al estudiante.
- Riesgo: la evidencia y la matriz dicen "Pasa" para AC-016 y AC-017 con 3 pruebas omitidas. La cobertura real de AC-016 y AC-017 es incompleta, y las operaciones "anular" y "consultar" no tienen guardia implementada (no aparecen en backend/app/api/operaciones.py). Hoy no hay ruta que las exponga; al implementar RF-018 y RF-019, la prueba de clasificación de backend/tests/api/test_guardia_operaciones_administrador.py:157 fallará hasta que se clasifiquen, lo cual mitiga el riesgo.
- Decisión que le toca al estudiante (no se corrige en código): (a) aceptar formalmente que AC-016 b, e y AC-017 a queden fuera de Inc 1 y cambiar la prioridad en SPEC-001 o la ARQ (lo que requiere su aprobación), o (b) incluir RF-018 y RF-019 con AC-033 y AC-048 en esta entrega. Hasta entonces, la matriz deja HU-007 como **Parcial**.

### MEDIA

**MEDIA 1. El bot arma el enlace del lavadero cuando la API no lo entrega (regla de formato del backend duplicada en el bot).**
- Dónde: bot/bot/handlers/lavadero.py:469-472 (`enlace = f"https://t.me/{...}?start={datos['codigo_publico']}"`) y :419-422 (`_usuario_del_bot`).
- Problema: el formato del enlace (TQ-006, RF-017) lo define el backend (backend/app/servicios/identidad.py:585-587). El bot repite esa regla cuando la API devuelve `enlace: null` (DEC-549). El bot no decide permisos, pero sí construye un dato de negocio con su propia copia de la regla. CLAUDE.md pide que el bot sea solo cliente del backend.
- Impacto: bajo hoy (el enlace coincide), pero si el formato cambia en el backend, el bot seguirá generando el anterior.
- Sugerencia (decisión del estudiante): que la API reciba el usuario del bot desde la configuración del despliegue (TELEGRAM_BOT_USUARIO, backend/app/config.py:39) y que siempre entregue el enlace, o aceptar DEC-549 como excepción documentada en ARQ-001.

**MEDIA 2. HU-006 sin pantallas en el bot: el administrador no puede ver ni desvincular operarios desde Telegram.**
- Dónde: backend/app/dominio/opciones_menu.py:13-14, :24-31 (las opciones existen para administrador); bot/bot/teclados.py:70-79 (`OPCIONES_IMPLEMENTADAS` no las incluye, DEC-506); bot/bot/textos.py:57-58 (etiquetas sin handler).
- Problema: los endpoints y la guardia están listos y probados en backend (RF-009, RF-012), pero la historia de usuario ("quiero ver y desvincular a los operarios") no se puede usar desde el bot. AC-018 y AC-019 (P2) son las pantallas.
- Estado: aceptado por el estudiante en DEC-503 (escrito por Juan Manuel Carmona Villegas) y clasificado P2, por eso es Media y no Alta. Sugerencia: confirmar que Inc 1 se entrega con HU-006 solo en backend, o incluir AC-018 y AC-019 antes del cierre.

### BAJA

Los bajos también están en docs/mejoras-futuras.md (filas de 2026-11-26).

- **BAJA 1.** docker-compose.yml:9 y :32 tiene la contraseña de Postgres por defecto (`reservalavadero_local`) cuando no hay `.env`. Es aceptable en local; para despliegue debería ser obligatoria.
- **BAJA 2.** backend/app/reloj.py:4 dice que las comparaciones "al minuto" usan `truncar_minuto`, pero ningún código de producción la llama (solo backend/tests/unit/test_reloj.py:7, :22). Corregir el comentario o eliminar la función.
- **BAJA 3.** Funciones solo para pruebas dentro de módulos de producción: backend/app/api/operaciones.py:43 (`operaciones_de_administrador`) y bot/bot/perfil.py:20 (`olvidar_todo`). Mover a tests/ o documentar.
- **BAJA 4.** Operaciones de lectura con `commit` en la capa de servicio: backend/app/servicios/identidad.py:517 y :584. backend/app/servicios/permisos.py:6 dice que `autorizar()` no confirma. DEC-514 lo justifica; conviene documentar el criterio en ARQ-001.
- **BAJA 5 (arrastrada).** backend/app/persistencia/bloqueos.py:3 dice que el bloqueo lo usa solo la desvinculación; hoy también lo usan generar código (identidad.py:382) y el canje (identidad.py:457).
- **BAJA 6 (diseño).** backend/app/api/dependencias.py:36-47 toma la identidad de Telegram de la cabecera `X-Telegram-Id`, confiada tras la clave de servicio (ADR-006). Si la clave se filtra, cualquiera puede actuar como cualquier usuario. Anotar como riesgo residual.
- **BAJA 7 (arrastrada).** Pruebas P2 sin el ID de su AC en el nombre (AC-015, AC-029, AC-008 b y e); HU-002 sin prueba del administrador de un lavadero Activo que se asocia como cliente (BR-018); AC-021 c no verifica el estado HTTP del PUT previo (test_hu008_eleccion.py:317-319); AC-023 sin prueba de aceptación; registros de auditoría sin prueba de que no guardan el texto del código (test_hu004_generar_codigo.py:98-107).

## 4. Huecos (HU, RF, BR o AC sin código o sin prueba)

- AC-016 b y e (P1): sin código (RF-018, RF-019) y sin prueba activa (skip DEC-550). ALTA 1.
- AC-017 a, partes "anular Z" y "consultar códigos de B" (P1): igual. ALTA 1.
- RF-018 / AC-033 (P2), RF-019 / AC-048 (P2), RF-015 / AC-041 (P2): sin código ni prueba (HU-004).
- AC-018 y AC-019 (P2, HU-006): sin pantalla del bot. MEDIA 2.
- AC-008 y AC-020 (P2, HU-006): sin prueba.
- AC-038 a, b, c (P2, HU-001) y RF-014 del teléfono: sin código ni prueba.
- AC-059 (P3), descarte a 30 minutos de RF-014 y BR-005 (DEC-527): sin código.
- AC-023 (transversal, P2): sin prueba de aceptación.

## 5. Cobertura

- HU cubiertas (P1 y P2 de la HU): 2 de 8 = **25 %**.
- HU con todos los AC P1 cubiertos: 6 de 8 = **75 %** (HU-001, 002, 003, 004, 005, 008). HU-006 sin AC P1 propios; HU-007 incompleta (ALTA 1).
- Rutas de /v1 clasificadas y guardadas: 14 de 14 (backend/app/api/operaciones.py:19-40 frente a backend/app/api/identidad.py).

## 6. Cambios realizados en esta revisión

- docs/matriz-trazabilidad.md: filas HU-006 y HU-007 con código, pruebas y estado Parcial; nuevas secciones "Detalle HU-006 y HU-007" y "Estado del Incremento 1"; párrafo de cierre corregido (ya no dice que todos los AC P1 están cubiertos).
- docs/mejoras-futuras.md: siete filas de hallazgos baja.
- No se modificó código, pruebas, SPEC ni decisiones. DEC-550 sigue sin validar y queda para el estudiante.
