# REV-ARQ-001 v1.1. Verificación corta de hallazgos H-01 a H-06

- Documento verificado: docs/arquitectura/borradores/ARQ-001/ARQ-001_v1.1.md (estado Candidata, no aprobada).
- Contra: docs/specs/revisiones/REV-ARQ-001_v1.0.md y las SPEC aprobadas (SPEC-001 v1.4, SPEC-002 v1.1, SPEC-003 v1.2, SPEC-004 v1.3, SPEC-005 v1.4).
- Fecha: 2026-11-25. Tipo: verificación puntual (no es revisión completa; todavía no hay código).
- Revisor: agente revisor-trazabilidad. Esta verificación no aprueba nada; la decisión es del estudiante.
- "ARQ línea N" se refiere al archivo ARQ-001_v1.1.md.

## Resultado

| Hallazgo | Resultado |
|---|---|
| H-01 | Resuelto |
| H-02 | Resuelto |
| H-03 | Resuelto (recuento confirmado: P1 95, P2 54, P3 8, más AC-027 = 158) |
| H-04 | Resuelto |
| H-05 | Resuelto (condicionado a la respuesta de TQ-010) |
| H-06 | Resuelto |

## H-01. Descarte solo de recordatorios atrasados. Resuelto
- La regla quedó así: si la reserva no está Confirmada, Anulado; si está atrasado (truncar_minuto(ahora) > M + 1 minuto) y además pasó la hora límite, Descartado; en otro caso, se envía. "Un recordatorio a tiempo nunca se descarta" (ARQ línea 928). Coincide con ADR-004 (ARQ línea 388), COMP-007 (ARQ línea 328) y C-07 (ARQ línea 72).
- AC-403 b (SPEC-005 línea 217) queda cubierto: prueba de procesar() a las 7:00 con plazo 4 horas, que envía con el texto alterno y el teléfono 6068881234 (ARQ líneas 928 y 929); 12F lo deja explícito con la prioridad P2 de AC-403 (ARQ línea 896). R-007 incluye AC-403 b (ARQ línea 939).
- La contradicción interna de la v1.0 (texto alterno que nunca se usaba) desapareció.

## H-02. Versión de la reserva. Resuelto
- Columna: reserva.version int, no nulo, por defecto 1, sube en cancelación, modificación y transición; no sube por reacomodo (ARQ líneas 641 y 697; estados en líneas 711 a 718).
- Versión esperada: cancelación, modificación, cancelación del lavadero y cambio de estado reciben version_esperada y responden 409 "reserva_cambio" con el estado actual (ARQ líneas 765 a 769). Las consultas que muestran reservas devuelven la versión (ARQ líneas 761, 762 y 768). El bot guarda la versión y la envía (COMP-001, ARQ línea 322) y muestra los motivos de rechazo.
- Mecanismo: 12C paso 4 compara con la fila bloqueada y hace rollback si no coincide (ARQ línea 796); ADR-011 (ARQ líneas 467 a 477).
- Prueba de concurrencia: test_ac_325_misma_reserva[a], [b-modificar-y-cancelar-lavadero], [c-cancelar-y-modificar] y test_ac_326_dos_transiciones, con "exactamente una aplicada, la otra 409 con el estado actual, nunca ambas" (ARQ línea 809). Coincide con AC-325 b y c (SPEC-004 línea 202) y AC-326 (SPEC-004 línea 203).

## H-03. Repriorización. Resuelto
- Los 11 AC pedidos están en P1 y ya no en P2: AC-031 y AC-084 (ARQ línea 872), AC-117 y AC-128 (línea 878), AC-231 y AC-233 (línea 883), AC-321 y AC-331 (línea 888), AC-411, AC-425 y AC-429 (línea 893).
- Recuento propio por SPEC (contrastado con las listas de AC de SPEC-001 líneas 280 a 314 y SPEC-003 líneas 154 a 186; SPEC-002, SPEC-004 y SPEC-005 con rangos continuos):

| SPEC | P1 | P2 | P3 | Otros | Total |
|---|---|---|---|---|---|
| SPEC-001 | 14 | 17 | 3 | AC-027 | 35 |
| SPEC-002 | 13 | 15 | 1 | | 29 |
| SPEC-003 | 29 | 2 | 1 | | 32 |
| SPEC-004 | 23 | 9 | 0 | | 32 |
| SPEC-005 | 16 | 11 | 3 | | 30 |
| Total | 95 | 54 | 8 | 1 | 158 |

- Sin repetidos ni huérfanos. Coincide con lo declarado (ARQ línea 898).
- Las medidas de DRV-001, DRV-002 y DRV-003 (ARQ líneas 138 a 140) y R-003 (ARQ línea 935) ahora usan solo AC en P1.

## H-04. Eliminación del despacho inmediato y regla de 20 segundos. Resuelto
- Búsqueda de "inmediat" en la ARQ: las únicas apariciones dicen que el endpoint y el campo se eliminaron (ARQ líneas 47, 63, 68, 387, 925, 948, 964 y 1021). No quedan restos en 12B (ARQ línea 773: "Recordatorios: sin endpoint"), 12D (sin router de recordatorios, ARQ línea 857), diagrama de nivel 3 (nota de ARQ línea 319) ni COMP-001 (no pide recordatorios, ARQ línea 322).
- Regla: procesar(ahora) solo toma recordatorios con creado_en <= ahora - 20 segundos (ARQ líneas 387, 704 y 926), con creado_en = instante de la confirmación o modificación (ARQ líneas 704 y 925). Pruebas de AC-402 a, b y c con reloj fijo (ARQ línea 926). R-008 contempla el caso raro restante (ARQ línea 940).

## H-05. Telegram fuera del bloqueo y de las transacciones. Resuelto (condicionado a TQ-010)
- Restricción explícita (ARQ línea 129) y aplicada en ADR-008 "sin excepciones" (ARQ línea 436), 12C paso 5 (ARQ línea 797), 12C paso 8 (commit de Enviado y luego envío, ARQ línea 800), sección 9 (ARQ línea 339), COMP-010 (ARQ línea 331) y R-004 (ARQ línea 936).
- Tope de 10 segundos en toda llamada a Telegram: backend (ARQ líneas 331 y 339), respuestas del bot y polling (ARQ líneas 337, 338 y 850).
- Condición: la tarea mantiene un bloqueo consultivo por reserva mientras envía (ARQ línea 800). Cumple H-05 solo si "el bloqueo" de la decisión H-05 es el del lavadero, que es la interpretación que el agente deja en TQ-010 (ARQ línea 87). Si el estudiante rechaza TQ-010, este punto pasa a Parcial y reaparece el choque con RNF-402 que la ARQ ya documenta (ARQ línea 40).

## H-06. Orden de trabajo único. Resuelto
- Una sola redacción, igual en las tres secciones: restricciones (ARQ línea 124), 12E (ARQ línea 860) y R-001 (ARQ línea 933); 12F remite al orden de 12E (ARQ línea 869). No queda "P1 primero y luego P2" por incremento.
- Inc 5 rebalanceado: el historial del cliente para el administrador (RF-410, AC-428) pasa a Inc 4 (ARQ líneas 864 y 892) y la semilla empieza en Inc 3 y sigue en Inc 4 (ARQ líneas 863 y 864); Inc 5 queda con recordatorio, programador, endpoint único de reportes y la parte final de la semilla (ARQ línea 865).

## Observaciones nuevas relacionadas (breves, no bloquean)
- O-01 (TQ-010, implementación del bloqueo consultivo). 12C paso 8 usa pg_try_advisory_lock a nivel de sesión "fuera de transacción" y luego transacciones cortas en la misma ejecución (ARQ línea 800). Un bloqueo de sesión queda atado a la conexión: la tarea debe usar una sola conexión dedicada (en modo autocommit) para tomar el bloqueo, hacer las dos transacciones y liberarlo; si el pool de SQLAlchemy entrega otra conexión, el bloqueo no protege o queda sin liberar. Conviene dejarlo escrito en COMP-009 o 12C y cubrirlo con la prueba de AC-410.
- O-02 (TQ-011, cota de 30 segundos). C-03 dice que el recordatorio sale "en unos 30 segundos como máximo" (ARQ línea 68), pero la cota real es 20 s de espera + hasta 10 s del ciclo de la tarea + hasta 10 s del envío, unos 40 s (12H lo dice mejor: "unos 30 segundos ... más el envío", ARQ línea 927). Con confirmación a las 7:00:59 el envío termina hacia las 7:01:39, todavía dentro del minuto 7:01, así que cumple DEC-416 medido al minuto. Además, como la tarea procesa uno por uno con max_instances 1, varios envíos lentos en el mismo ciclo podrían pasar del minuto M + 1 (ya señalado en H-12 de la v1.0). Solo ajustar la cifra de C-03.
- No se encontró contradicción entre la nueva condición de "atrasado" (H-01) y la regla de 20 segundos (H-04): un recordatorio confirmado en el minuto de M se toma en el minuto M + 1, que no cuenta como atrasado según TQ-011.

## Siguiente paso sugerido
Los seis hallazgos quedan resueltos en la v1.1. Falta que el estudiante responda TQ-010 a TQ-012 (de TQ-010 depende el resultado de H-05) y, si quiere, ajustar O-01 y O-02 antes de aprobar. Esta verificación no cambia el estado de la ARQ ni de sus ADR.
