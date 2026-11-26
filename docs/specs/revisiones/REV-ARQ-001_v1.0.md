# REV-ARQ-001 v1.0. Revisión de la arquitectura candidata

- Documento revisado: docs/arquitectura/borradores/ARQ-001/ARQ-001_v1.0.md (estado Candidata, no aprobada).
- Contra: SPEC-001 v1.4, SPEC-002 v1.1, SPEC-003 v1.2, SPEC-004 v1.3, SPEC-005 v1.4 (docs/specs/aprobadas/).
- Fecha: 2026-11-25. Tipo: revisión de diseño (todavía no hay código).
- Revisor: agente revisor-trazabilidad. Esta revisión no aprueba nada; la decisión es del estudiante.
- Las referencias "ARQ línea N" apuntan al archivo de la ARQ revisada.

## Resumen

| Severidad | Cantidad |
|---|---|
| Alta | 2 |
| Media | 5 |
| Baja | 8 |
| Total | 15 |

Hallazgos de severidad Alta:
1. H-01. El recordatorio "a tiempo" se descarta si el administrador subió el plazo, en contra de AC-403 b y BR-403 (sección 12H).
2. H-02. El bloqueo de la fila de la reserva no garantiza AC-325 b y c ("nunca ambas"): una modificación seguida de una cancelación simultánea quedarían aplicadas las dos (secciones 12C, 12A y 12B).

Conclusión general: la arquitectura es sólida, cubre todos los RF de las cinco SPEC y la estrategia de concurrencia (bloqueo por lavadero más restricción de exclusión) es correcta para crear, confirmar, modificar, reacomodar, desactivar puestos y cambiar el horario. Los dos hallazgos Altos se corrigen con cambios pequeños y localizados (una condición en procesar(ahora) y una columna de versión en reserva). Se recomienda corregirlos en una v1.1 antes de aprobar.

## 1. Cobertura de RF, BR y AC

Verificado sin hallazgo:
- RF: los 66 RF (RF-001 a RF-019, RF-100 a RF-112, RF-200 a RF-211, RF-300 a RF-310, RF-400 a RF-410) aparecen en la trazabilidad (ARQ líneas 928 a 953) y tienen endpoint en 12B o están explicados como efecto interno (ARQ línea 748).
- AC en 12F: conté los AC de cada SPEC contra la priorización. Los 158 AC están todos asignados, sin repetidos ni huérfanos: SPEC-001 35 (SPEC-001 líneas 280 a 314; AC-027 remitido a AC-316 y AC-322), SPEC-002 29 (SPEC-002 líneas 162 a 190), SPEC-003 32 (SPEC-003 líneas 154 a 186), SPEC-004 32 (SPEC-004 líneas 177 a 208), SPEC-005 30 (SPEC-005 líneas 214 a 244). P1 84 + P2 65 + P3 8 + AC-027 = 158, igual a lo declarado (ARQ línea 863).
- Sumas de las cinco matrices de decisión (D1 a D4 y 12C): recalculadas, todas correctas.

### H-03. Clasificación P1/P2 incoherente en algunos AC (Media; sección 12F y sección 3)
El criterio pedido pone en P1 identificación y roles, disponibilidad y reserva con concurrencia, estados y agenda, recordatorio y reportes. Estos AC quedaron en P2 aunque caen en esas categorías:
- Concurrencia: AC-331 (modificación y cambio de horario, SPEC-004 línea 208) y AC-411 (modificación simultánea con el envío del recordatorio, SPEC-005 línea 225). RNF-300 se verifica con AC-325 a AC-331 y RNF-402 con AC-410 y AC-411; dejar uno de cada par en P2 deja el RNF a medias.
- Seguridad y privacidad: AC-429 y AC-425 (permisos de reportes e historial), AC-031 (persona sin registrar) y AC-084 (rechazo sin datos ajenos). Además, las medidas de DRV-002 y DRV-003 (ARQ líneas 130 y 131) usan precisamente AC-429, AC-031 y AC-084, mientras DRV-004 (ARQ línea 132) solo garantiza los P1 al 3/12: la sección 3 promete medir con AC que podrían no estar listos.
- Regla crítica por horario y puestos: AC-128 (cambio de horario que corta una reserva) y AC-117 (cambio de horario), AC-231 (reasignación con reacomodo) y AC-233 (desactivar con reserva en curso). R-003 (ARQ línea 896) pide escribir primero la prueba de AC-231, pero AC-231 está en P2.
- Estados y agenda: AC-321 (sin cambios automáticos; "Confirmada, sin atención registrada"), que también alimenta el reporte de estados (AC-412, P1).
Recomendación: subir a P1 al menos AC-331, AC-411, AC-429 y AC-031 (son baratos: reutilizan la guardia y las pruebas de concurrencia ya planeadas), o dejar escrito en 12F por qué se aceptan en P2 y ajustar las medidas de la sección 3.

### H-08. BR sin mención explícita (Baja; secciones 8, 11 y 16)
Comparé las BR de las SPEC con las citadas en la ARQ. No se citan: BR-003 y BR-015 (SPEC-001), BR-101, BR-111 y BR-113 (SPEC-002), BR-201, BR-202 y BR-207 (SPEC-003), BR-405 y BR-412 (SPEC-005). En todos los casos el diseño sí las atiende de forma implícita (lavadero_id y guardia; DELETE con 405; código "solo_cancelar" y "no_ofrecido"; motor puro de franjas, anticipación y horizonte vía el orden de BR-209; solo mensajes de texto y sin avisos extra). No hay huecos funcionales, pero la matriz de trazabilidad pedirá el vínculo explícito. Recomendación: agregarlas a la sección 16 o a la descripción del componente.

## 2. Modelo de datos

Verificado sin hallazgo: lavadero_id en todas las tablas de negocio (usuario es de plataforma, correcto); roles por lavadero con índices únicos parciales para un rol de trabajo por lavadero y un administrador por lavadero (ARQ línea 652); historial de estados con responsable y fecha que se conserva al desvincular (ARQ línea 671); tabla de recordatorios con un solo Programado por reserva (ARQ línea 674); restricciones CHECK de parámetros, teléfono y formatos; índices para disponibilidad, agenda, reportes e historial.

### H-02 (parte de modelo). Falta una columna de versión en reserva (Alta; ver sección 3 de esta revisión)

### H-09. Restricciones compuestas incompletas y columnas sobrantes (Baja; sección 12A)
- reserva tiene FK compuesta solo para puesto (ARQ línea 666); para servicio_id y tipo_vehiculo_id no, aunque tarifa sí la tiene (ARQ línea 664). Una reserva podría apuntar a un servicio de otro lavadero si falla la aplicación.
- cambio_estado_reserva y recordatorio dicen "lavadero_id igual al de la reserva" (ARQ líneas 671 y 673) pero no hay restricción que lo imponga; basta una FK compuesta (reserva_id, lavadero_id) con UNIQUE (id, lavadero_id) en reserva.
- reserva.creado_por repite cliente_id (solo el cliente crea reservas) y recordatorio.origen no lo pide ninguna SPEC. Se pueden quitar para simplificar.

## 3. Concurrencia

Verificado sin hallazgo: el bloqueo SELECT ... FOR UPDATE de la fila del lavadero como primera sentencia (ARQ línea 764) serializa crear, confirmar, modificar, reacomodar, desactivar puestos, cambiar horario, parámetros y activación, y cubre las reglas que cruzan días (máximo por cliente, solicitud repetida). Revisé AC-110, AC-220 a AC-224, AC-234, AC-326 a AC-331 y AC-410: con el diseño propuesto todos dan el resultado esperado. La prueba propuesta (ARQ líneas 773 a 778) es creíble: PostgreSQL real, hilos con Barrier, punto de pausa entre leer y escribir, prueba de control sin bloqueo, invariantes por SQL y repeticiones.

### H-02. AC-325 b y c no quedan garantizados (Alta; sección 12C paso 5, 12A, 12B)
ARQ línea 768 dice que el FOR UPDATE de la fila de la reserva "también cumple una sola operación por reserva" (AC-325, AC-326). Eso vale para AC-325 a (la segunda cancelación ve Cancelada) y para AC-326 (BR-307 rechaza la segunda transición), pero no para AC-325 b y c (SPEC-004 línea 202): si la modificación de Carlos obtiene el bloqueo primero, la cancelación de Ana llega después, encuentra la reserva Confirmada en la hora nueva y la cancela. Quedan aplicadas las dos operaciones, justo lo que el AC prohíbe ("nunca ambas"; "la otra se rechaza informando el estado actual"). El bloqueo serializa, pero no rechaza.
Recomendación: agregar a reserva una columna version (entero que sube en cada cancelación, modificación o transición); GET de agenda, "Mis reservas activas" y los resúmenes la devuelven; los POST de cancelación, modificación, cancelación del lavadero y estado reciben version_esperada y, si no coincide (verificado ya con el bloqueo), responden 409 "reserva_cambio" con el estado actual. Es un cambio pequeño y hace verificable AC-325 en P1.

### H-05. La cancelación con bloqueo del lavadero puede esperar un envío a Telegram (Media; 12C paso 6, ADR-008, R-004)
El paso 6 (ARQ línea 769) envía el recordatorio con su fila bloqueada. Una cancelación o modificación ya tiene el bloqueo del lavadero cuando hace UPDATE recordatorio y queda esperando a que termine el envío. En ese tiempo, todas las escrituras del lavadero esperan. Esto contradice la mitigación de R-004 (ARQ línea 897: "ninguna llamada a Telegram dentro de transacciones con el bloqueo del lavadero"), y el tiempo de espera del envío no tiene valor.
Recomendación: dejarlo como excepción explícita en R-004 y ADR-008, fijar un tiempo de espera corto para el envío (por ejemplo, 5 segundos, propuesta a validar) y procesar cada recordatorio en su propia transacción (ver H-12).

### H-10. La red de seguridad no cubre todo lo que sugiere el ADR (Baja; ADR-005, 12C paso 4)
La restricción de exclusión impide la superposición en un puesto, pero no impide una reserva asignada a un puesto que se está desactivando ni el sobrecupo frente a puestos Activos (AC-110, AC-234, AC-330). Esos casos dependen solo del bloqueo. ADR-005 (ARQ línea 386) habla de "red de seguridad en la base" sin ese matiz. Recomendación: precisarlo en ADR-005, y considerar SELECT ... FOR NO KEY UPDATE en lugar de FOR UPDATE: protege igual y no bloquea las inserciones con llave foránea al lavadero que hacen otras operaciones (códigos, asociaciones, auditoría).

### H-11. La guardia lee permisos antes de tomar el bloqueo (Baja; sección 11)
La guardia corre "antes de leer datos del lavadero" (ARQ línea 452) y el bloqueo es la primera sentencia de la escritura (ARQ línea 764). Una desvinculación simultánea con una transición del operario podría dejar pasar la transición con la vinculación ya retirada. Recomendación: en operaciones de escritura, tomar el bloqueo antes de llamar a autorizar(), o volver a verificar la vinculación después del bloqueo.

## 4. DEC-202 y DEC-415 a DEC-417

Verificado sin hallazgo: DEC-202 (instantes en UTC con timestamptz, horario como hora local por día, fecha_local calculada en Bogotá, reloj inyectable y tzdata, ARQ líneas 403 a 413 y 886); DEC-415 (comparación al minuto con truncar_minuto, ARQ línea 887); DEC-416 (tarea cada 10 segundos que solo toma momento_m <= ahora, nunca antes de M, ARQ línea 888); DEC-417 (procesar(ahora) al arrancar, ARQ línea 889).

### H-01. procesar(ahora) descarta recordatorios que deben salir a tiempo (Alta; 12H, COMP-007)
ARQ línea 889 aplica BR-413 a "cualquier Programado vencido": si truncar_minuto(ahora) > inicio - plazo vigente, Descartado. Pero BR-413 (SPEC-005 línea 144) solo aplica "si a la hora M el sistema no estaba funcionando". En AC-403 b (SPEC-005 línea 217) el administrador sube el plazo a 4 horas; a las 7:00 (envío a tiempo) la hora límite es 6:00 y ya pasó. Según el AC, el recordatorio se envía con el texto alterno y el teléfono 6068881234. Según la ARQ, queda Descartado y no se envía. La propia línea 890 de la ARQ promete el texto alterno de AC-403 b, así que también hay una contradicción interna: con la regla de la línea 889 ese texto nunca se usaría en envíos a tiempo.
Recomendación: aplicar la rama Descartado solo a los envíos atrasados, por ejemplo cuando truncar_minuto(ahora) > M + 1 minuto (el margen de DEC-416). Agregar AC-403 b a las pruebas de procesar() junto con AC-423.

### H-04. El recordatorio inmediato puede llegar antes que la confirmación (Media; TQ-003, 12H DEC-415, R-008)
Cuando ahora = M, la reserva se guarda con un recordatorio Programado cuyo momento_m ya es <= ahora (ARQ línea 887). La tarea periódica puede tomarlo en el instante entre el commit y el momento en que el bot muestra la confirmación, y entonces el recordatorio llega primero. Eso incumple AC-402 a y c (P1): "recibe la confirmación y luego, de inmediato, el recordatorio". R-008 (ARQ línea 901) solo contempla el caso contrario (que falle la llamada del bot).
Recomendación: que la tarea periódica ignore durante unos segundos los recordatorios creados con "recordatorio_inmediato" (por ejemplo, una columna despachar_desde = creado_en + 30 s, propuesta a validar), para que los despache el bot con POST /v1/recordatorios/inmediatos. Si la llamada del bot falla, la tarea lo envía al vencer esa espera, todavía dentro del minuto de DEC-416.

### H-12. Detalles de procesar(ahora) sin definir (Baja; 12C paso 6, 12H)
- No dice si cada recordatorio va en su propia transacción. Si se bloquean todos los vencidos en una sola, una cancelación espera el envío de todo el lote (agrava H-05) y con varios envíos en el mismo minuto se puede pasar del minuto de DEC-416.
- Se envía y luego se hace commit: si el commit falla después de un envío exitoso, el recordatorio sigue Programado y se reenvía. Es aceptable para la demo, pero conviene dejarlo como limitación conocida.

## 5. Simplicidad

### H-06. Plan de incrementos contradictorio y último incremento sobrecargado (Media; 12E, R-001)
12E (ARQ línea 826) pide en cada incremento "P1 primero y luego P2", es decir, terminar cada incremento completo. R-001 (ARQ línea 894) pide "P1 en todos los incrementos antes que P2", es decir, primero todo el P1. Con unos 6 días hábiles, la diferencia decide si se llega a recordatorios y reportes (P1, Inc 5). Además, Inc 5 junta recordatorio, cinco reportes, reporte de clientes, historial del administrador y la semilla de la demo en los últimos días.
Recomendación: adoptar la regla de R-001 (P1 de Inc 1 a Inc 5, luego P2, luego P3) y escribirla igual en 12E. Preparar la semilla mínima desde Inc 3, para ensayar la demo con tiempo.

### H-13. Semilla de demostración más costosa de lo necesario e incompleta (Baja; 12G, COMP-013)
- Crear la historia pasada con los servicios y un reloj fijado en el pasado (ARQ línea 870) obliga a cumplir anticipación, horizonte y transiciones con varios relojes. La frase "no inserta SQL directo salvo los estados pasados, que se registran con las transiciones permitidas" se contradice. Es más simple reutilizar las fábricas de datos de tests/conftest.py para lo pasado y usar los servicios solo para lo futuro.
- El lavadero B "Activo, un puesto, un servicio" (ARQ línea 878) no cumple BR-105: también necesita tipo de vehículo, tarifa (duración y precio) y horario.
- "Mañana" y "pasado mañana" (ARQ línea 881) pueden caer en día cerrado (si se ejecuta el jueves 3/12, pasado mañana es sábado). El script debe buscar los siguientes días de atención.

### H-14. Simplificaciones opcionales (Baja; 12B, 12C, 12D)
- Los cinco GET de reportes (ARQ líneas 740 a 744) pueden ser uno solo, /reportes/{tipo}, con la misma guardia y el mismo validador de rango.
- El gancho de pausa y la bandera que desactiva el bloqueo solo para pruebas (ARQ línea 776) deberían vivir solo en persistencia/bloqueos.py, para no tocar cada servicio.
- La capa de repositorios por módulo (ADR-002) puede limitarse a las consultas que se repiten (disponibilidad, agenda, reportes); en lo demás, el servicio puede consultar directo. Así se ahorra tiempo sin perder testabilidad.
No sobran componentes ni contenedores: tres contenedores, sin colas ni Mini App, y APScheduler con una sola tarea, que es una preferencia aceptable del estudiante.

## 6. Consistencia interna

Verificado sin hallazgo:
- Numeración de TQ: TQ-001 a TQ-009 en orden, sin repetidas ni saltadas. TQ-006 existe (ARQ línea 74, formatos de códigos) y hay una sola TQ-007 (ARQ línea 80, identificadores de Telegram de la demo). La sección 15 (ARQ líneas 917 a 925) y el historial (ARQ línea 961) coinciden. Lo que dijo el resumen anterior (dos TQ-007 y ninguna TQ-006) no corresponde al archivo: la ARQ está bien en este punto.
- DRV-001 a DRV-010, ADR-001 a ADR-010, COMP-001 a COMP-013 y R-001 a R-008 están completos y sin duplicados. Los conteos de la Verificación (ocho riesgos, diez supuestos) coinciden.

### H-07. Cabeceras HTTP con el nombre de Telegram (Media; sección 9, 12B convenciones)
El bot envía el nombre y el alias en las cabeceras X-Telegram-Nombre y X-Telegram-Alias (ARQ líneas 328 y 688). Los nombres de Telegram suelen tener tildes, ñ o emojis, y las cabeceras HTTP solo admiten texto ASCII o latin-1 (httpx y Starlette). Un usuario como "Begoña" o con un emoji podría quedar sin servicio en todas sus solicitudes. Recomendación: enviar nombre y alias en el cuerpo JSON de POST /v1/usuarios y de un PUT /v1/yo/perfil (o codificarlos en base64 en la cabecera). Dejar en cabecera solo X-Telegram-Id.

### H-15. Detalles menores de redacción y diagrama (Baja; secciones 6, 7 y 8)
- La sección 6 (ARQ línea 204) dice "cinco módulos" y lista seis nombres; 12D (ARQ línea 795) tiene seis routers.
- COMP-003 y COMP-004 no declaran dependencia de COMP-011 (Reloj), aunque la necesitan: el vencimiento de códigos y el estado Vencido usan "ahora", y BR-107 usa "reservas futuras". En el diagrama de nivel 3 faltan las flechas ident --> reloj y conf --> reloj.

## Verificaciones sin hallazgo (resumen)
- Separación por lavadero, guardia única, 403 idéntico cuando el lavadero no existe o es de otro, lavadero en la ruta: coherentes con BR-002, BR-018, BR-406 y AC-429 f y g.
- Autenticación con clave de servicio y API solo en 127.0.0.1: adecuada para la demo local; .env.example sin valores. No se ven secretos en la ARQ.
- Formularios en memoria del bot (ADR-009): coherente con BR-001, BR-005, BR-114, BR-211 y BR-313.
- Estados y transiciones de la reserva (ARQ líneas 678 a 685): coinciden con BR-306 y BR-307.

## Siguiente paso sugerido
Corregir H-01 y H-02 (Altas) y, si el estudiante está de acuerdo, H-03 a H-07 en una ARQ-001 v1.1 Candidata, y luego responder TQ-001 a TQ-009. Esta revisión no cambia el estado de la ARQ ni de sus ADR.
