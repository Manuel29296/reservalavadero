# Revisión única de trazabilidad y calidad (DEC-545) — Incrementos 3, 4 y 5, pasada P1

- Fecha: 2026-12-01
- Agente: revisor-trazabilidad (auditoría estática: lectura de código, búsqueda de IDs y de nombres de prueba). No se ejecutaron las suites; el estado de pasa/falla se toma de la evidencia de QA docs/pruebas/evidencias/20261201-Inc3-Inc4-Inc5.md (994 pruebas del backend pasan y 3 omitidas por DEC-550; 286 del bot pasan).
- Alcance: HU-204 a HU-206 y lo pendiente de DEC-553 (SPEC-003 v1.2); HU-300 a HU-306 (SPEC-004 v1.3); HU-400 a HU-406 (SPEC-005 v1.4). Referencia de diseño: ARQ-001 v1.2 (sección 12F para prioridades).
- Matriz actualizada: docs/matriz-trazabilidad.md (filas HU-204 a HU-206, HU-300 a HU-306 y HU-400 a HU-406; nueva sección "Estado de los Incrementos 3 a 5" al final).
- No se modificó código de producción ni SPEC. No se hizo commit.

## 1. Resultado de trazabilidad

| Indicador | Valor |
|---|---|
| HU del alcance | 17 |
| HU cubiertas (todo P1 y P2 con prueba) | 8 de 17 (47 %) |
| HU parciales | 9 de 17 (53 %) |
| HU sin implementar | 0 |
| HU con todos sus AC P1 cubiertos | 17 de 17 (100 %) |
| DEC-553 | Cerrado (AC-109, AC-117 b y c, AC-119 d, AC-128 a con reservas reales; AC-110 = AC-234 en concurrencia) |

Cubiertas: HU-204, HU-205, HU-206, HU-303, HU-304, HU-305, HU-306, HU-400.
Parciales: HU-300, HU-301, HU-302, HU-401, HU-402, HU-403, HU-404, HU-405, HU-406. En todas, lo que falta son AC P2 o P3 (nunca un AC P1).

Los AC P1 de SPEC-003, SPEC-004 y SPEC-005 que aparecen en ARQ-001 v1.2 (sección 12F) tienen prueba nombrada. Verificado nombre por nombre contra los archivos de backend/tests y bot/tests.

## 2. Huecos (AC sin código o sin prueba)

| AC | Prioridad | HU | Estado | Evidencia |
|---|---|---|---|---|
| AC-305 c (descarte del formulario a los 30 minutos, DEC-310) | P2 | HU-300, HU-301, HU-302 | Sin implementar. La búsqueda de abandono, descarte o timeout en bot/bot no encuentra coincidencias (salvo timeouts de red en bot/bot/main.py:64-66) | SPEC-004 DEC-310; progreso Inc 4 |
| AC-304 (plazo vigente al confirmar) | P2 | HU-300 | Código presente (backend/app/servicios/atencion.py:173 y :204 evalúan motivo_cliente al confirmar). Sin prueba nombrada | backend/tests/api/test_hu300_cancelar_cliente.py sin test_ac_304 |
| AC-407 (modificación después del recordatorio) | P2 | HU-401 | Código presente (backend/app/servicios/atencion.py:252-253). Sin prueba nombrada | backend/tests/concurrencia/test_hu400_hu401_recordatorios.py sin test_ac_407 |
| AC-409 (cancelación en el minuto anterior a M) | P2 | HU-401 | Sin prueba nombrada. Código de decisión en backend/app/servicios/recordatorios.py:100-130 | sin test_ac_409 en el repositorio |
| AC-422 (solo texto, sin exportar) | P2 | HU-402, HU-403, HU-404, HU-405, HU-406 | Sin prueba. Los reportes son texto (backend/app/servicios/reportes.py:56-105) pero ningún test verifica ausencia de adjuntos ni de comandos de exportación | sin test_ac_422 |
| AC-414 e), f), g) (sub-casos de BR-409, BR-410, BR-411) | P2 | HU-403, HU-404 | Sin prueba nombrada por sub-caso. Solo se prueban a) y d) y el rango inválido | backend/tests/api/test_hu402_hu405_reportes.py:97, :103 |
| AC-421 (P3) | P3 | HU-402 | Sin prueba nombrada | sin test_ac_421 |
| AC-419 y AC-420 (P3) | P3 | HU-404 | Sin prueba nombrada | sin test_ac_419 ni test_ac_420 |
| Caso Gloria: historial directo de un cliente con solo reservas Canceladas (pendiente de la matriz previa) | — (cubre AC-428 y AC-429) | HU-406 | Sin prueba. Gloria aparece en AC-426 solo como excluida de la lista | backend/tests/api/test_hu406_historial_de_cliente.py sin el caso |

Ningún AC P1 de estas HU queda sin prueba.

## 3. Seguridad: rol y lavadero en endpoints nuevos

Las 12 rutas nuevas (atencion: 7; reportes: 1; reservas: 4) están registradas en backend/app/main.py:38-43 bajo el prefijo /v1, que exige la clave de servicio (backend/app/api/dependencias.py:27-35). Cada una aparece en backend/app/api/operaciones.py:66-84 con su permiso. La prueba backend/tests/api/test_guardia_operaciones_administrador.py:197-218 compara la lista con las rutas registradas y falla si una ruta no está clasificada o si una operación de administrador no llama a la guardia (:284).

Verificación de la guardia en cada servicio:

- POST cancelación del cliente (backend/app/api/atencion.py:38): servicios/atencion.py:164-168 pasa ROL_CLIENTE a _bloquear_y_leer; :87-88 exige que la reserva sea del usuario y del lavadero.
- POST modificación del cliente (api/atencion.py:50): servicios/atencion.py:193-200 con ROL_CLIENTE.
- POST cancelación como lavadero (api/atencion.py:63): servicios/atencion.py:290-295 con permisos.ROL_ADMINISTRADOR.
- GET agenda (api/atencion.py:78): servicios/atencion.py:333-334 con permisos.autorizar_consulta y ROLES_AGENDA (operario o administrador). Teléfono y responsable solo si es administrador (:337, :340-346, :365-366).
- POST estado (api/atencion.py:86): servicios/atencion.py:397-403 con la misma guardia de agenda.
- GET /yo/historial (api/atencion.py:98): servicios/atencion.py:455-458 exige la elección vigente con rol cliente.
- GET historial de un cliente (api/atencion.py:107): servicios/atencion.py:466-477 exige administrador del lavadero, lavadero Activo y reservas en A (DEC-428, mismo 403 si no existe).
- GET reportes (api/reportes.py:21): servicios/reportes.py:56-65 exige administrador antes de validar el tipo (404) y el rango (422).
- Reservas (api/reservas.py:33, :53, :64, :73): servicios/reservas.py:112, :220, :259-262 con ROL_CLIENTE; :327-329 con la elección de rol cliente.

No hay endpoints nuevos sin guardia. Las lecturas que no pasan por autorizar() (el historial del cliente y mis reservas) validan la elección de rol de forma equivalente.

Secretos: búsqueda de tokens de Telegram, contraseñas y cadenas de conexión con credenciales en el repositorio sin coincidencias. El token del bot se pasa desde la configuración (backend/app/api/dependencias.py:58) y el repr del notificador lo enmascara (backend/app/integraciones/telegram.py:30). No hay print ni logs con datos sensibles en backend/app.

Lógica de negocio en el bot: no encontrada. Los handlers nuevos (bot/bot/handlers/reservas.py, gestion.py, agenda.py, reportes.py) solo llaman a la API y muestran textos. Las excepciones de presentación se listan como hallazgos bajos (B7).

Notificaciones y BR-405 (SPEC-005, "sin avisos al administrador ni al operario"): las únicas llamadas al notificador son el aviso de cancelación del lavadero al cliente (backend/app/api/atencion.py:71, permitido por SPEC-004 BR-305) y el recordatorio (backend/app/servicios/recordatorios.py:159). Se cumple.

## 4. Código muerto y funciones sin especificación

- Código muerto: no se encontraron funciones sin uso en backend/app/dominio/ (plazos, transiciones, reportes, reacomodo, disponibilidad, configuracion). Cada función está referenciada desde servicios o desde pruebas unitarias.
- Función de prueba en producción: backend/app/servicios/ganchos_pruebas.py (ver hallazgo M2).
- Función sin especificación: no se encontraron funciones de negocio nuevas sin RF o BR. Los nombres de tipo de reporte (estados, ingresos, servicios, ocupacion, clientes) son los de la API; "ingresos" no coincide con la SPEC (B5).

## 5. Hallazgos por severidad

### Críticos
Ninguno.

### Altos
Ninguno.

### Medios

**M1. Matriz de trazabilidad desactualizada fuera del alcance.** docs/matriz-trazabilidad.md filas HU-100 a HU-107 (líneas 18 a 26) y HU-200 a HU-203 (líneas 27 a 30) siguen en "pendiente", aunque docs/progreso.md las marca como hechas (commits 2d50312 a 75ac42a, 6e24c6d a 7248964). La sección de resumen de la matriz (línea 68) también habla de pendientes del Inc 1. No se modificaron porque están fuera del alcance pedido. Recomendación: actualizarlas en la próxima pasada.

**M2. Código de pruebas en el camino de producción.** backend/app/servicios/ganchos_pruebas.py:12-13 define bloqueo_activo y pausa como globales mutables. Se consultan en producción en backend/app/servicios/reservas.py:260 (si bloqueo_activo es falso, se omite el bloqueo del lavadero al crear una reserva) y en backend/app/servicios/configuracion.py:403, backend/app/servicios/atencion.py:176, :233, :304, :408, y backend/app/servicios/recordatorios.py:139, :158. No hay ruta de activación desde la API ni desde variables de entorno (búsqueda sin coincidencias en backend/app/config.py), pero si alguien lo cambia, se pierde la protección de concurrencia de AC-220 y AC-222. Recomendación para una pasada posterior: inyectar el gancho solo desde los tests, o dejar el bloqueo fijo en producción.

### Bajos (solo se anotan)

- **B1.** AC-421, AC-419 y AC-420 (P3) sin prueba nombrada.
- **B2.** Sub-casos de AC-414 e), f) y g) sin prueba nombrada (backend/tests/api/test_hu402_hu405_reportes.py:97, :103).
- **B3.** Caso Gloria de historial sin prueba (ver sección 2).
- **B4.** Comentarios obsoletos "vacío hasta el Inc 5": backend/app/servicios/atencion.py:152 y :252 ("vacía/vacías hasta el Inc 5") y backend/app/servicios/reservas.py:309 ("vacío hasta el Inc 5 (12E)"). La anulación y la programación ya están implementadas (recordatorios.py:53-58 y :40-49).
- **B5.** Nombre del tipo de reporte "ingresos" (backend/app/servicios/reportes.py:3 y :74) frente al título "Valor de servicios finalizados (informativo)" y al RF-404 de SPEC-005. Solo afecta el nombre técnico; el texto que ve el usuario es correcto.
- **B6.** Legibilidad de la guardia: backend/app/servicios/atencion.py:401-403 pasa ROL_OPERARIO para el cambio de estado, aunque también lo ejecuta el administrador (la ruta admite ambos roles, :76-77). El comportamiento es correcto, pero el nombre del rol confunde.
- **B7.** Zona horaria en el bot: bot/bot/handlers/reservas.py:24 y :29 (ZONA_BOGOTA_FIJA y hoy()) y bot/bot/handlers/gestion.py:227 (fin de la reserva para mostrarla). Es presentación: la API decide las fechas y los plazos. Se anota para que no crezca.
- **B8.** IDs de reglas y requisitos incompletos en comentarios: RF-404, RF-405, RF-406 y RF-407 no aparecen en backend/app/servicios/reportes.py (su cabecera solo cita BR-406, BR-412 y BR-414). BR-405 (regla negativa de SPEC-005) no tiene comentario en el código. AC-321 aparece en la matriz bajo HU-304 y en SPEC-004 sección 16 bajo HU-306; las pruebas están en test_hu303_agenda_operario.py.
- **B9.** Observación de arquitectura (no es defecto): el aviso de cancelación del lavadero se envía desde la capa API después del commit (backend/app/api/atencion.py:68-74), lo que sigue ADR-008. Sin acción.

## 6. Verificación de consistencia de la matriz

- Las 17 filas en scope tienen 9 columnas en el formato existente (verificado con búsqueda de patrón).
- No quedan filas en scope con "pendiente" en las columnas Código, Pruebas o Estado.
- Se corrigió durante la edición una fila de HU-406 que había quedado con las columnas desordenadas.
- Las líneas de código citadas se verificaron con búsqueda en el código actual del commit dae0a7c.

## 7. Recomendaciones para la siguiente pasada (no se ejecutaron)

1. Agregar pruebas para AC-304, AC-407, AC-409, AC-422, AC-419, AC-420 y AC-421, y los sub-casos AC-414 e), f), g), y el caso Gloria.
2. Implementar AC-305 c (descarte a 30 minutos, DEC-310) o registrar su omisión como decisión del estudiante.
3. Quitar o aislar ganchos_pruebas del camino de producción (M2).
4. Actualizar las filas de HU-100 a HU-107 y HU-200 a HU-203 (M1).
5. Corregir los comentarios obsoletos (B4) y completar los IDs de RF y BR (B8).
