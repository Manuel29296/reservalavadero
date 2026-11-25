# SPEC-005. Notificaciones y reportes - Versión 1.2

Estado: Aprobada y congelada (aprobada por el estudiante Juan Manuel Carmona Villegas el 2026-11-25, después de revisar la verificación docs/specs/revisiones/SPEC-005_v1.1_revision.md y el resumen de cambios de la v1.2)
Modo: Aprobación (el contenido es el de la v1.2 Candidata, docs/specs/borradores/SPEC-005/SPEC-005_v1.2.md, sin cambios funcionales)
Necesidad original: "SPEC-005 Notificaciones y reportes (IDs desde 400). Esta SPEC reemplaza a SPEC-005 y SPEC-006; anota en docs/specs/registro.md que SPEC-006 se fusionó aquí. Debe ser corta: máximo 5 HU. Decisiones ya tomadas por el estudiante (regístralas como DEC-4xx): 1. Un solo recordatorio al cliente por Telegram, 3 h antes del inicio (para que aún pueda cancelar antes del plazo de 2 h). Si la reserva se crea con menos de 3 h de anticipación, no hay recordatorio. Si la reserva se cancela o modifica, el recordatorio se anula o se reprograma. Si no se entrega, no se reintenta. 2. No hay avisos nuevos al lavadero; el aviso al cliente cuando el administrador cancela ya está en SPEC-004. 3. Reportes solo para el administrador, como comandos de texto en Telegram, para un rango de fechas (por defecto el mes actual): a) cantidad de reservas por estado; b) ingresos = suma del precio de las Finalizadas; c) servicios más pedidos; d) ocupación por día = horas reservadas / horas disponibles de puestos Activos. 4. Sin exportar a archivos ni gráficas; el operario y el cliente no ven reportes."
Base: SPEC-005 v1.0, v1.1 y v1.2 (Candidatas, se conservan en borradores/SPEC-005/), SPEC-001 v1.4, SPEC-002 v1.1, SPEC-003 v1.2 y SPEC-004 v1.1 (Aprobadas y congeladas, no se modifican). Fusión: esta SPEC reemplaza a SPEC-005 (Notificaciones y recordatorios) y a SPEC-006 (Reportes) del plan de la sección 4 del contexto; SPEC-006 no se escribirá por separado.

## Análisis
- Objetivo: que el cliente reciba un recordatorio de la hora vigente de su reserva con tiempo para cancelarla o modificarla, y que el administrador consulte reportes básicos de la operación de su lavadero.
- Alcance inicial: programación, envío, anulación, reprogramación y descarte del recordatorio; cuatro reportes de texto para el administrador (reservas por estado, valor de servicios finalizados, servicios más pedidos y ocupación por día) sobre un rango de hasta 31 días.
- Actores: cliente (recibe el recordatorio), administrador (consulta reportes), operario (sin acceso a reportes), Telegram como servicio externo.
- Contexto aplicable: 2.3, 3.1, 3.2, 3.3 (reportes básicos, protección de datos), 3.4 (módulos 7 y 9), 3.5 (paso 5), 3.7 (momentos de recordatorio), 3.8, 3.9 y 4. SPEC-001 (BR-002, BR-012, BR-019, DEC-006, DEC-023), SPEC-002 (DEC-102, DEC-107, DEC-108, DEC-111, DEC-113, DEC-114, BR-107, BR-112, BR-113), SPEC-003 (DEC-202, DEC-205, DEC-212), SPEC-004 (BR-301, BR-302, BR-304, BR-306, BR-307, BR-308, DEC-309, DEC-311, DEC-313, DEC-314).

## Modelo de dominio
- Lavadero: tiene nombre, dirección y teléfono de contacto, estado (En configuración o Activo), un horario por día de la semana, puestos y un plazo para modificar o cancelar. Origen: SPEC-001 BR-012, DEC-006, SPEC-002 DEC-101, DEC-102, DEC-108.
- Reserva: pertenece a un lavadero y a un cliente; guarda servicio, tipo de vehículo, duración, precio, hora de inicio vigente, estado y quién canceló si aplica. Origen: SPEC-003, SPEC-004 BR-302, BR-304, DEC-314.
- Recordatorio: pertenece a una reserva y se crea por la confirmación de la reserva o por una modificación confirmada (vigencia de la hora). Una reserva tiene a lo sumo un recordatorio por la confirmación de la reserva y a lo sumo uno por cada modificación confirmada, y nunca más de uno Programado en cada momento. Se envía al cliente de la reserva. Origen: DEC-400, DEC-403.
- Reporte: consulta de solo lectura sobre las reservas de un lavadero Activo en un rango de fechas; no se guarda. Origen: DEC-406, DEC-407, DEC-420.
- Puesto: pertenece a un lavadero; estado Activo o Inactivo; la capacidad es el número de puestos Activos. Origen: SPEC-002 DEC-102.
- Servicio: pertenece a un lavadero; estado Activo o Inactivo. Origen: SPEC-002 DEC-106.

## Contradicciones detectadas
- Resuelta en la v1.0: la decisión 1 original suponía un plazo fijo de 2 h, pero el plazo es configurable de 0 a 48 h (SPEC-002 DEC-107 y DEC-108). El estudiante la corrigió con la opción b de OPEN-Q-400 (DEC-400) sin reabrir SPEC-002.
- Resuelta en la v1.1: en la v1.0, BR-402 y la sección "Estados del recordatorio" daban resultados distintos para una reserva con recordatorio No entregado que se modifica (hallazgo B1). Con DEC-403 modificada, al modificar siempre se anula el pendiente y se programa uno para la hora nueva, cualquiera sea el estado del anterior.
- Resuelta en la v1.2: BR-413 mandaba a Descartado el recordatorio atrasado de una reserva que ya no estaba Confirmada, mientras la sección de estados lo mandaba a Anulado (observación n1). Ahora ambos dicen Anulado para ese caso y Descartado solo cuando pasó la hora límite.
- No quedan contradicciones con el contexto 3 ni con SPEC-001 a SPEC-004.
- Nota (no es contradicción): el contexto 3.9 deja fuera la contabilidad; el reporte de "ingresos" se presenta como valor informativo (DEC-412).

## Análisis de impacto
- Aprobación: no hay decisiones nuevas ni cambios de contenido. El estudiante confirma DEC-421, DEC-401, DEC-402, DEC-404 y DEC-414, que ya figuraban como decididas o confirmadas en la v1.2.
- Análisis de la v1.2 (se conserva):
  - Confirmación de DEC-421 por el estudiante: afecta el texto de DEC-421 y la verificación (No invención). Sin cambio de reglas; BR-407 a BR-411, CL-410 y AC-414 quedan igual.
  - Confirmación del alcance de DEC-419 por el estudiante: afecta el texto de DEC-419 y la verificación (No ambigüedad). BR-407, RF-407 y AC-424 ya aplicaban el máximo a los cuatro reportes; quedan igual.
  - n1: afecta BR-413. La sección de estados, A5, CL-412 y AC-423 ya eran coherentes con el nuevo texto.
  - n2: afecta DEC-400, el modelo de dominio, el Alcance (sección 3) y la sección 14. DEC-403, BR-402 y la sección de estados quedan igual.
  - n3: afecta solo AC-406 c).
  - n4: afecta solo AC-411 b), resultado 1).
  - No se agregan ni se quitan HU, RF, RNF, BR, CL ni AC.

## Preguntas de aclaración
No hay preguntas pendientes.

## Especificación

### 1. Objetivo
Enviar al cliente un recordatorio de la hora vigente de cada reserva antes de que venza su plazo para modificarla o cancelarla, y darle al administrador cuatro reportes de texto sobre la operación de su lavadero en un rango de hasta 31 días.

### 2. Contexto
Esta SPEC cubre los módulos 7 (recordatorios) y 9 (reportes) del contexto 3.4, el paso 5 del flujo general (contexto 3.5) y el parámetro "momentos de recordatorio" del contexto 3.7, que SPEC-002 DEC-107 dejó para esta SPEC. Las confirmaciones ya están en SPEC-003 (DEC-212) y en SPEC-004 (DEC-309), y el aviso de cancelación por el administrador está en SPEC-004 (BR-305, DEC-313); aquí no se repiten. Completa lo que SPEC-003 DEC-212 y SPEC-004 DEC-309 dejaron pendiente para SPEC-005, y reemplaza a SPEC-006 (Reportes), que se fusionó aquí. El backend verifica usuario, rol y lavadero en cada operación (contexto 3.2 y 3.3). Todas las fechas y horas están en America/Bogota (SPEC-003 DEC-202).
Decisiones del estudiante (todas del 2026-11-25):
- DEC-400. Recordatorio por Telegram al cliente de la reserva, a la hora M = inicio - (plazo del lavadero + 1 h). Si la reserva se confirma después de M, no hay recordatorio. Si la reserva se cancela, el recordatorio pendiente se anula; si se modifica, se reprograma según DEC-403. Si no se entrega, no se reintenta. Hay a lo sumo un recordatorio por la confirmación de la reserva y a lo sumo uno por cada modificación confirmada, y nunca más de uno pendiente (precisado por DEC-403). Corrige la decisión 1 original ("3 h antes del inicio"); no reabre SPEC-002. Responde a OPEN-Q-400 (opción b).
- DEC-401. El plazo que se usa para calcular M es el vigente al confirmar la reserva o la modificación. Si después el administrador cambia el plazo, los recordatorios ya programados no se recalculan (como SPEC-002 DEC-111). Propuesta del agente confirmada por el estudiante. Precisa DEC-400.
- DEC-402. El recordatorio se programa si, al confirmar, ahora <= M (borde incluido, como SPEC-003 DEC-205). Si ahora = M, se envía de inmediato después del mensaje de confirmación. Si ahora > M, no hay recordatorio. Comparación al minuto según DEC-415. Responde a OPEN-Q-401; confirmada por el estudiante.
- DEC-403. Al confirmarse una modificación, se anula el recordatorio pendiente, si lo hay, y se programa uno nuevo para la hora nueva con M = inicio nuevo - (plazo vigente al confirmar la modificación + 1 h), aplicando DEC-402, aunque el recordatorio de la hora anterior ya se haya enviado, haya quedado No entregado o no haya existido. Nunca hay más de un recordatorio pendiente por reserva. Al confirmarse una cancelación (del cliente o del administrador), se anula el pendiente. Responde a OPEN-Q-402; modificada en la v1.1 por el estudiante (opción b, hallazgos I3 y B1), reemplaza el texto de la v1.0 ("si ya se envió, no se programa otro").
- DEC-404. El recordatorio nombra el lavadero, su dirección, el servicio, el tipo de vehículo, la fecha, la hora de inicio y de fin, y la hora límite para modificar o cancelar, calculada como inicio - plazo vigente al enviarlo. Si esa hora límite ya pasó porque el administrador subió el plazo, el mensaje dice que ya no se puede modificar ni cancelar desde el bot e incluye el teléfono de contacto del lavadero. No lleva botones; el cliente usa las opciones de SPEC-004. Solo se envía si la reserva sigue Confirmada. Responde a OPEN-Q-403; confirmada por el estudiante.
- DEC-405. No hay avisos nuevos al administrador ni al operario. El aviso al cliente cuando el administrador cancela sigue siendo el de SPEC-004 BR-305. Decisión 2 del estudiante.
- DEC-406. Los reportes son solo para el administrador, como comandos de texto en Telegram, sobre un rango de fechas (por defecto el mes actual): a) cantidad de reservas por estado; b) ingresos, como la suma del precio de las Finalizadas; c) servicios más pedidos; d) ocupación por día, como horas reservadas / horas disponibles de puestos Activos. Decisión 3 del estudiante.
- DEC-407. No se exportan archivos ni se generan gráficas; el operario y el cliente no ven reportes. Decisión 4 del estudiante.
- DEC-408. Cada reserva se cuenta por la fecha de su hora de inicio vigente, en hora de Bogotá. El rango incluye la fecha inicial y la final. "Mes actual" va del día 1 al último día del mes e incluye los días futuros. Las fechas se escriben DD/MM/AAAA. Se rechaza, indicando el motivo, una fecha mal escrita, una sola fecha o una fecha inicial posterior a la final. El máximo de días lo fija DEC-419. Responde a OPEN-Q-404.
- DEC-409. El reporte de estados muestra una cantidad por cada estado de SPEC-004 BR-306 (incluidos los que tienen 0). Las Confirmadas se separan en "Confirmada" y "Confirmada, sin atención registrada" (Confirmada con hora de fin <= ahora; se deriva del estado y la hora, sin datos nuevos). Las Canceladas se separan en "canceló el cliente" y "canceló el lavadero" (dato existente, SPEC-004 BR-304). Responde a OPEN-Q-405.
- DEC-410. Servicios más pedidos: cuentan las reservas no Canceladas, agrupadas por servicio (sumando todos los tipos de vehículo), incluidos los servicios que hoy están Inactivos; se muestran todos los servicios con al menos una reserva, de mayor a menor cantidad y, en empate, por nombre en orden alfabético. Responde a OPEN-Q-406.
- DEC-411. Ocupación por día: horas reservadas = suma de las duraciones de las reservas no Canceladas que inician ese día (incluye No asistió y Finalizadas antes de su fin, SPEC-004 BR-308); horas disponibles = (cierre - apertura del día de la semana) x número de puestos Activos, ambos con la configuración vigente al consultar. Los días cerrados se muestran como "cerrado", sin porcentaje. Se acepta la limitación: en días pasados, si cambiaron los puestos o el horario, el porcentaje puede no reflejar la configuración de ese día e incluso pasar de 100 %, y un día que hoy está cerrado pero tuvo reservas se muestra "cerrado" aunque tenga horas reservadas (agregado en la v1.1 por el hallazgo m7). Responde a OPEN-Q-407.
- DEC-412. El reporte de ingresos se llama "Valor de servicios finalizados (informativo)": suma en pesos del precio guardado (SPEC-004 BR-302) de las reservas Finalizadas del rango; no es contabilidad, no incluye pagos y no tiene desglose. Responde a OPEN-Q-408.
- DEC-413. Hay un comando de texto por reporte (estados, ingresos, servicios y ocupación). Solo el comando usa el mes actual; el comando seguido de "DD/MM/AAAA DD/MM/AAAA" usa ese rango. La opción "Reportes" del menú del administrador lista esos comandos (completa SPEC-001 BR-019). El backend verifica en cada consulta el rol administrador elegido y el lavadero propio; a cualquier otro se le rechaza con el mensaje de SPEC-001 BR-002. Responde a OPEN-Q-409.
- DEC-414. El porcentaje de ocupación se redondea al entero más cercano (0,5 hacia arriba). Si no hay reservas en el rango, los reportes de estados, ingresos y servicios responden "no hay reservas en el rango" con las fechas usadas (las demás salidas sin datos están en DEC-421). Propuesta del agente confirmada por el estudiante; en la v1.1 se quitó la rama "sin puestos Activos" por DEC-420.
- DEC-415. La comparación ahora <= M se hace al minuto, como el borde incluido de SPEC-003 DEC-205: una confirmación a las 7:00:40 cuenta como 7:00. Precisa DEC-402. Responde al hallazgo I1.
- DEC-416. Tolerancia del envío: con el sistema funcionando, el recordatorio nunca se envía antes de M y se envía a más tardar 1 minuto después de M. Responde a OPEN-Q-410 (acepta la propuesta).
- DEC-417. Si el sistema no estaba funcionando a la hora M, el recordatorio se envía tarde solo si todavía no pasó la hora límite para modificar o cancelar (ahora <= inicio - plazo vigente, al minuto); si ya pasó, se descarta y no se envía. Responde a OPEN-Q-411 (opción b, hallazgo I2).
- DEC-418. El estudiante acepta como limitación que, si el administrador sube el plazo después de programado el recordatorio, este puede llegar cuando ya no se puede modificar ni cancelar (ejemplo AC-403 b); la hora límite del mensaje es indicativa: si el plazo cambia después del envío, se aplica el vigente al confirmar la operación (SPEC-004 BR-301, DEC-311). Ligada a HU-400. Responde al hallazgo I4.
- DEC-419. El rango de fechas tiene como máximo 31 días contando ambos bordes, y este máximo aplica a los cuatro reportes: estados, ingresos, servicios y ocupación. Un rango de 32 días o más se rechaza indicando el máximo. El estudiante confirmó el 2026-11-25 que aplica a los cuatro reportes. Precisa DEC-408. Responde a OPEN-Q-412 (opción a, hallazgo I5).
- DEC-420. Los reportes solo se consultan con el lavadero Activo; con el lavadero En configuración se rechazan indicando que los reportes están disponibles cuando el lavadero esté Activo. Como un lavadero Activo siempre tiene al menos un puesto Activo (SPEC-002 DEC-113), no existe el caso de día de atención sin puestos Activos. Responde a OPEN-Q-413 (hallazgo m6).
- DEC-421. Salidas sin datos: "no hay reservas en el rango" se usa cuando el rango no tiene ninguna reserva en ningún estado y prevalece sobre mostrar estados en 0; si hay reservas pero ninguna Finalizada, el valor de servicios finalizados es 0 pesos; si todas las reservas del rango están Canceladas, servicios más pedidos responde "no hay servicios pedidos en el rango (todas las reservas están Canceladas)"; la ocupación siempre muestra los días del rango, con 0 % en los días de atención sin reservas. La propuso el agente en la v1.1 (hallazgo m5) y el estudiante la confirmó el 2026-11-25. Precisa DEC-414.

### 3. Alcance
- Programación, envío, anulación, reprogramación y descarte del recordatorio de una reserva: uno por su confirmación y uno por cada modificación confirmada, nunca más de uno pendiente.
- Reporte de reservas por estado, incluidas las cancelaciones.
- Reporte del valor de servicios finalizados.
- Reporte de servicios más pedidos.
- Reporte de ocupación por día.
- Rango de fechas de los reportes (hasta 31 días), opción de menú, permisos y lavadero Activo.

### 4. Actores e historias de usuario
Actores: cliente, administrador, operario (solo para el rechazo), Telegram.
- HU-400. Como cliente, quiero recibir un recordatorio de mi reserva antes de que venza el plazo para modificarla o cancelarla, para no olvidar la cita y poder cambiarla a tiempo.
- HU-401. Como cliente, quiero que, si cancelo o cambio mi reserva, no me llegue un recordatorio de una hora que ya no vale y sí me llegue el de la hora nueva, para no confundirme de hora.
- HU-402. Como administrador, quiero consultar cuántas reservas hay en cada estado en un rango de fechas, incluidas las canceladas por el cliente y por el lavadero, para detectar cancelaciones y reservas sin atención registrada.
- HU-403. Como administrador, quiero consultar el valor de los servicios finalizados y los servicios más pedidos en un rango de fechas, para apoyar mis decisiones del negocio.
- HU-404. Como administrador, quiero consultar la ocupación por día de mi lavadero en un rango de fechas, para saber qué días tengo capacidad libre.

### 5. Requisitos funcionales
- RF-400. El sistema debe, al confirmarse una reserva (SPEC-003), programar su recordatorio a la hora M de BR-400 cuando se cumpla BR-401. Origen: DEC-400, DEC-401, DEC-402, DEC-415.
- RF-401. El sistema debe enviar al cliente, a la hora M y con la tolerancia de RNF-404, el recordatorio por Telegram con el contenido de BR-403, solo si la reserva sigue Confirmada, en un solo intento (BR-404); si a la hora M no estaba funcionando, aplicar BR-413. Origen: DEC-400, DEC-404, DEC-416, DEC-417.
- RF-402. El sistema debe anular el recordatorio pendiente al confirmarse la cancelación de la reserva y, al confirmarse su modificación, aplicar BR-402. Origen: DEC-403.
- RF-403. El sistema debe entregar al administrador el reporte de reservas por estado según BR-408. Origen: DEC-406, DEC-409.
- RF-404. El sistema debe entregar al administrador el reporte "Valor de servicios finalizados (informativo)" según BR-409. Origen: DEC-406, DEC-412.
- RF-405. El sistema debe entregar al administrador el reporte de servicios más pedidos según BR-410. Origen: DEC-406, DEC-410.
- RF-406. El sistema debe entregar al administrador el reporte de ocupación por día según BR-411. Origen: DEC-406, DEC-411, DEC-414.
- RF-407. El sistema debe interpretar el rango de fechas de cada reporte según BR-407 y rechazar el rango inválido o de más de 31 días indicando el motivo. Origen: DEC-408, DEC-419.
- RF-408. El sistema debe verificar en el backend, en cada consulta de reportes, el usuario, el rol administrador elegido, el lavadero propio elegido y que ese lavadero esté Activo; rechazar las demás según BR-406; y mostrar la opción "Reportes" solo al administrador con ese rol elegido. Origen: contexto 3.2 y 3.3, SPEC-001 BR-002, BR-019, DEC-413, DEC-420.

### 6. Requisitos no funcionales
- RNF-400. Seguridad. Ninguna consulta de reportes se responde si el backend no la autoriza, aunque llegue sin pasar por los menús del bot. Se verifica con: AC-400 y AC-425. Origen: contexto 3.2.
- RNF-401. Privacidad. Los reportes solo contienen cantidades, sumas y porcentajes del lavadero propio, sin nombres ni teléfonos de clientes; el recordatorio solo llega al cliente de la reserva. Se verifica con: AC-400, AC-401 y AC-412. Origen: contexto 3.3.
- RNF-402. Integridad ante concurrencia. Una cancelación o una modificación que coincide con el envío del recordatorio nunca produce un recordatorio después de registrada la cancelación, ni el recordatorio de la hora anterior después de registrada la modificación, ni más de un recordatorio pendiente por reserva. Se verifica con: AC-410 y AC-411. Origen: contexto 3.3, DEC-403.
- RNF-403. Usabilidad. Los reportes y el recordatorio son mensajes de texto en español, con fechas DD/MM/AAAA y horas de Bogotá, y cada reporte indica el rango usado. Se verifica con: AC-401, AC-412 y AC-414. Origen: contexto 1 y 3.1, DEC-407, DEC-408.
- RNF-404. Oportunidad. Con el sistema funcionando, el recordatorio nunca sale antes de M y sale a más tardar 1 minuto después de M. Se verifica con: AC-401, AC-404 y AC-406. Origen: DEC-416.

### 7. Reglas de negocio
- BR-400. Momento del recordatorio: M = inicio - (plazo + 1 h), con la hora de inicio vigente y el plazo del lavadero vigente al confirmar la reserva o la modificación. Un cambio posterior del plazo no recalcula M. Origen: DEC-400, DEC-401, DEC-403.
- BR-401. Al confirmar, el recordatorio se programa si ahora <= M, comparando al minuto (7:00:40 cuenta como 7:00); si ahora = M, se envía de inmediato después del mensaje de confirmación; si ahora > M, no hay recordatorio y la reserva se crea o modifica igual. Origen: DEC-400, DEC-402, DEC-415.
- BR-402. Una reserva tiene a lo sumo un recordatorio Programado en cada momento. Al confirmarse una cancelación (cliente o administrador), el Programado pasa a Anulado. Al confirmarse una modificación, el Programado, si lo hay, pasa a Anulado y se aplican BR-400 y BR-401 a la hora nueva, cualquiera sea el estado del recordatorio anterior (Enviado, No entregado, Descartado) o aunque la reserva no haya tenido recordatorio. El recordatorio de una hora anterior nunca se envía después de registrada la modificación. Origen: DEC-400, DEC-403.
- BR-403. Contenido del recordatorio: lavadero, dirección, servicio, tipo de vehículo, fecha, hora de inicio y de fin, y hora límite = inicio - plazo vigente al enviarlo. Si ahora > hora límite, en lugar de la hora límite dice que ya no se puede modificar ni cancelar desde el bot e incluye el teléfono de contacto del lavadero. La hora límite es indicativa: si el plazo cambia después del envío, vale el plazo vigente al confirmar la operación (SPEC-004 BR-301). Sin botones. Solo se envía si la reserva está Confirmada. Origen: DEC-404, DEC-418, SPEC-004 BR-301, DEC-311.
- BR-404. Si el recordatorio no se puede entregar, queda No entregado, no se reintenta, la reserva no cambia y no se avisa a nadie. Origen: DEC-400, SPEC-001 DEC-023.
- BR-405. Esta SPEC no envía avisos al administrador ni al operario, ni otros mensajes al cliente fuera del recordatorio. Origen: DEC-405, SPEC-003 DEC-212, SPEC-004 DEC-309.
- BR-406. Permisos: solo el administrador del lavadero A, con A y el rol administrador elegidos y A Activo, consulta los reportes de A, que solo incluyen reservas de A. Operario, cliente, administrador con otro rol elegido y usuarios de otros lavaderos quedan rechazados con el mensaje de SPEC-001 BR-002, sin datos. Con A En configuración, el administrador recibe el rechazo "los reportes están disponibles cuando el lavadero esté Activo". La opción "Reportes" se muestra solo al administrador con el rol administrador elegido. Origen: contexto 3.2 y 3.3, SPEC-001 BR-002, BR-019, DEC-406, DEC-407, DEC-413, DEC-420.
- BR-407. Rango: sin fechas, del día 1 al último día del mes actual (incluidos días futuros); con "DD/MM/AAAA DD/MM/AAAA", ese rango con ambos bordes incluidos, de máximo 31 días en los cuatro reportes. Una reserva entra si la fecha de su hora de inicio vigente, en hora de Bogotá, está en el rango. Se rechaza, indicando el motivo, una fecha mal escrita, una sola fecha ("se requieren dos fechas, inicial y final"), una fecha inicial posterior a la final o un rango de más de 31 días ("el rango máximo es de 31 días"). Cada reporte indica el rango usado. Si el rango no tiene ninguna reserva, los reportes de estados, ingresos y servicios responden "no hay reservas en el rango", y esto prevalece sobre mostrar estados en 0. Origen: DEC-406, DEC-408, DEC-414, DEC-419, DEC-421, SPEC-003 DEC-202, SPEC-004 DEC-314.
- BR-408. Reporte de estados (si hay al menos una reserva en el rango): cantidad por Confirmada, Confirmada sin atención registrada (Confirmada con fin <= ahora), En atención, Finalizada, No asistió, Cancelada por el cliente y Cancelada por el lavadero, y total de Canceladas; los estados sin reservas aparecen con 0. Origen: DEC-406, DEC-409, DEC-421, SPEC-004 BR-304, BR-306.
- BR-409. "Valor de servicios finalizados (informativo)": suma en pesos del precio guardado de las reservas Finalizadas del rango, sin desglose; no cuenta ninguna otra reserva; si hay reservas pero ninguna Finalizada, muestra 0 pesos. Origen: DEC-406, DEC-412, DEC-421, SPEC-004 BR-302, contexto 3.9.
- BR-410. Servicios más pedidos: por cada servicio con al menos una reserva no Cancelada en el rango, su cantidad (sumando tipos de vehículo y aunque el servicio esté Inactivo), de mayor a menor y, en empate, por nombre en orden alfabético. Si todas las reservas del rango están Canceladas, responde "no hay servicios pedidos en el rango (todas las reservas están Canceladas)". Origen: DEC-406, DEC-410, DEC-421.
- BR-411. Ocupación: una línea por cada día del rango, en orden. Día de atención: porcentaje = horas reservadas (duraciones de reservas no Canceladas que inician ese día) / ((cierre - apertura) x puestos Activos), con horario y puestos vigentes al consultar, redondeado al entero más cercano (0,5 hacia arriba); 0 % si no tiene reservas; puede pasar de 100 % en días pasados. Día que hoy es cerrado: "cerrado", aunque haya tenido reservas. Origen: DEC-406, DEC-411, DEC-414, DEC-420, DEC-421, SPEC-004 BR-308.
- BR-412. Los reportes son solo mensajes de texto: no se exportan archivos ni se generan gráficas. Origen: DEC-407, contexto 3.1.
- BR-413. Recordatorio atrasado: si a la hora M el sistema no estaba funcionando, al volver a funcionar revisa el recordatorio Programado. Si la reserva ya no está Confirmada, el recordatorio pasa a Anulado. Si ya pasó la hora límite (ahora > inicio - plazo vigente, comparando al minuto), pasa a Descartado. En esos dos casos no se envía; en cualquier otro caso se envía. Origen: DEC-417, DEC-415, DEC-404.

Estados del recordatorio
- Sin recordatorio: condición de una reserva confirmada (o modificada) después de M; no es un estado del recordatorio. Si la reserva se modifica a una hora con ahora <= M, se programa uno (BR-402).
- Programado: el sistema lo crea al confirmarse la reserva o la modificación con ahora <= M. A lo sumo uno por reserva en cada momento.
- Programado a Enviado: el sistema, a la hora M (o tarde según BR-413), con la reserva Confirmada. Final.
- Programado a No entregado: falla el envío; sin reintento. Final.
- Programado a Anulado: el cliente o el administrador confirma la cancelación, o el cliente confirma una modificación, o la reserva ya no está Confirmada a la hora de enviarlo, también en un envío atrasado (BR-413). Final.
- Programado a Descartado: el sistema, al volver a funcionar después de M, cuando la reserva sigue Confirmada pero ya pasó la hora límite (BR-413). Final.
- Un recordatorio Enviado, No entregado, Anulado o Descartado no impide que, al confirmarse una modificación, se programe uno nuevo para la hora nueva (BR-402).

### 8. Flujo principal
Recordatorio:
1. El cliente confirma una reserva o una modificación (SPEC-003, SPEC-004); el sistema calcula M con la hora vigente y el plazo vigente (BR-400).
2. Si es una modificación, el sistema anula el recordatorio Programado, si lo hay (BR-402).
3. Si ahora <= M (al minuto), programa el recordatorio (RF-400, BR-401).
4. A la hora M, si la reserva sigue Confirmada, envía al cliente el recordatorio con el contenido de BR-403 (RF-401, RNF-404).
Reportes:
5. El administrador, con su lavadero Activo y el rol administrador elegidos, abre "Reportes" y envía un comando, con o sin rango (RF-408, BR-407).
6. El backend verifica permisos, estado del lavadero y rango (RF-408, RF-407).
7. El sistema responde con el reporte en texto, indicando el rango usado (RF-403 a RF-406).

### 9. Flujos alternativos y de excepción
- A1. La reserva se confirma después de M: no hay recordatorio (BR-401).
- A2. El cliente o el administrador cancela antes de M: el recordatorio se anula (BR-402).
- A3. El cliente modifica: se anula el pendiente y se programa uno para la hora nueva si ahora <= M nuevo, aunque el anterior ya se haya enviado, no se haya entregado o no haya existido (BR-402).
- A4. El administrador subió el plazo después de programado el recordatorio y la hora límite ya pasó al enviarlo: el mensaje lo dice e incluye el teléfono de contacto (BR-403, limitación aceptada).
- A5. El sistema no funcionaba a la hora M: se envía tarde si aún no pasó la hora límite; si pasó, se descarta (BR-413).
- A6. Rango sin reservas, sin Finalizadas o solo con Canceladas: salidas de BR-407, BR-409 y BR-410.
- E1. Usuario o rol no autorizado pide un reporte: mensaje de SPEC-001 BR-002, sin datos (BR-406).
- E2. Lavadero En configuración: rechazo indicando que los reportes están disponibles cuando el lavadero esté Activo (BR-406).
- E3. Rango inválido o de más de 31 días: rechazo con el motivo (BR-407).
- E4. El recordatorio no se entrega: sin reintento y sin cambios (BR-404).
- E5. Cancelación o modificación simultánea con el envío: nunca hay recordatorio después de registrada la cancelación, ni de la hora anterior después de registrada la modificación, ni dos pendientes (BR-402).

### 10. Casos límite
- CL-400. La reserva se confirma en el minuto de M (por ejemplo, a las 7:00 o a las 7:00:40 con M = 7:00): el recordatorio se envía de inmediato después de la confirmación; a las 7:01, no hay recordatorio. Origen: DEC-402, DEC-415.
- CL-401. El administrador cambia el plazo después de programado el recordatorio: M no cambia; la hora límite del mensaje se calcula con el plazo vigente al enviarlo y, si ya pasó, se informa que no se puede modificar ni cancelar y el teléfono (limitación aceptada ligada a HU-400). Origen: DEC-401, DEC-404, DEC-418.
- CL-402. El cliente modifica la reserva después de que su recordatorio se envió o quedó No entregado: se programa uno nuevo para la hora nueva si ahora <= M nuevo. Origen: DEC-403.
- CL-403. El cliente modifica a una hora cuyo M ya pasó: el pendiente se anula y no hay recordatorio; una reserva sin recordatorio que se modifica a una hora con M futuro sí lo tiene. Origen: DEC-403, DEC-402.
- CL-404. Plazo 0: M = inicio - 1 h. Plazo 48: M = inicio - 49 h. Origen: DEC-400, SPEC-002 DEC-108.
- CL-405. La cancelación o la modificación llega al mismo tiempo que el envío: o el recordatorio se envía antes de registrarse la operación, o se anula; nunca se envía después de registrada; con modificación, en ambos casos se programa el de la hora nueva si cumple BR-401. Origen: DEC-403, contexto 3.3.
- CL-406. El cliente bloqueó el bot: el recordatorio queda No entregado, sin reintento. Origen: DEC-400.
- CL-407. Una reserva modificada de un mes a otro se cuenta en el mes de su hora vigente. Origen: DEC-408, SPEC-004 DEC-314.
- CL-408. Día que hoy es cerrado dentro del rango de ocupación: "cerrado", sin porcentaje, aunque haya tenido reservas. No existe día de atención sin puestos Activos porque los reportes exigen lavadero Activo. Origen: DEC-411, DEC-420, SPEC-002 DEC-113.
- CL-409. Los puestos o el horario cambiaron después del día consultado: el porcentaje usa la configuración vigente y puede pasar de 100 % (limitación aceptada). Origen: DEC-411.
- CL-410. Rango con reservas pero sin Finalizadas, o solo con Canceladas: 0 pesos, o "no hay servicios pedidos en el rango"; un servicio Inactivo con reservas en el rango sí aparece en servicios más pedidos. Origen: DEC-410, DEC-421.
- CL-411. El precio de una tarifa cambió después de finalizar una reserva: el reporte usa el precio guardado. Origen: DEC-412, SPEC-002 BR-112.
- CL-412. El sistema estaba detenido a la hora M: al volver, envía el recordatorio si ahora <= hora límite (borde incluido, al minuto); si no, lo descarta. Origen: DEC-417.

### 11. Criterios de aceptación
Conteo: 26 AC (dentro del límite de 30). Cada AC tiene Dado, Cuando y Entonces; los ejemplos con letra se prueban por separado. "A las HH:MM" en un envío significa nunca antes de esa hora y a más tardar 1 minuto después (DEC-416). Salvo que se diga otra cosa: lavadero A Activo con dirección registrada y teléfono de contacto 6068881234, de lunes a viernes de 8:00 a 17:00, plazo 2 horas, anticipación 1 hora, intervalo 30 minutos, puestos P1 y P2 Activos, servicios de 60 minutos, hora de Bogotá; administradora Ana, operario Beto, cliente Carlos; R es la reserva de Carlos, Lavado básico, Automóvil, el miércoles 9/12/2026 de 10:00 a 11:00, confirmada el 7/12/2026 a las 7:00 con plazo 2 horas (M = 9/12/2026 7:00). Todos los datos son ficticios.
- AC-400. Permisos y menú de reportes. Dados A Activo y otro lavadero B, cuando alguien pide un reporte de A por el bot o directamente en el backend, entonces solo Ana con A y el rol administrador elegidos lo recibe, y se rechaza con el mensaje de SPEC-001 BR-002, sin datos: a) Beto (operario de A); b) Carlos (cliente de A); c) Ana con el rol cliente de A elegido; d) el administrador de B; e) una persona sin rol. Además: f) el menú de Ana con el rol administrador muestra "Reportes" con los cuatro comandos; los menús de cliente y operario no lo muestran.
- AC-401. Recordatorio enviado. Dada R, cuando llega el 9/12/2026, entonces a las 6:59 no se ha enviado nada, y a las 7:00 Carlos recibe un único mensaje con A, su dirección, Lavado básico, Automóvil, 09/12/2026, 10:00 a 11:00 y hora límite 8:00, sin botones; Ana y Beto no reciben ningún mensaje.
- AC-402. Borde al crear (al minuto). Dado plazo 2 horas y una reserva para el 9/12/2026 a las 10:00 (M = 7:00), cuando Carlos la confirma: a) a las 7:00: recibe la confirmación y luego, de inmediato, el recordatorio; b) a las 7:01: recibe solo la confirmación, la reserva queda Confirmada y no se envía recordatorio; c) a las 7:00:40: igual que a).
- AC-403. Cambio de plazo después de programar (limitación aceptada, HU-400). Dada R programada para las 7:00 del 9/12/2026, cuando Ana cambia el plazo antes de esa hora, entonces el recordatorio se envía igual a las 7:00 y: a) con plazo 1 hora, dice hora límite 9:00; b) con plazo 4 horas, dice que ya no se puede modificar ni cancelar desde el bot e incluye el teléfono 6068881234.
- AC-404. Plazos extremos. Dada una reserva de Carlos el 9/12/2026 a las 10:00 confirmada el 7/12/2026 a las 7:00, cuando el plazo vigente al confirmar es: a) 0 horas, el recordatorio se envía el 9/12/2026 a las 9:00; b) 48 horas, se envía el 7/12/2026 a las 9:00.
- AC-405. Cancelación anula. Dada R, cuando el 8/12/2026 a las 15:00 se confirma su cancelación, entonces el 9/12/2026 a las 7:00 no se envía recordatorio: a) si cancela Carlos, no recibe nada más que el resultado de SPEC-004; b) si cancela Ana, Carlos solo recibe el aviso de cancelación de SPEC-004 BR-305.
- AC-406. Modificación antes del recordatorio o sin recordatorio. Cuando Carlos confirma una modificación: a) de R, el 8/12/2026 a las 15:00, al jueves 10/12/2026 a las 14:00: no hay recordatorio el 9/12/2026 a las 7:00 y recibe uno solo el 10/12/2026 a las 11:00 con la hora nueva; b) de R, el 8/12/2026 a las 13:30, al 8/12/2026 a las 16:00 (M = 13:00 ya pasó): la modificación se aplica, el recordatorio de las 7:00 del 9/12/2026 se anula y no hay recordatorio; c) ejemplo independiente, en el que R no existe: de R2, reserva de Carlos confirmada el 9/12/2026 a las 7:30 para ese día a las 10:00 (sin recordatorio porque M = 7:00 ya pasó), el 9/12/2026 a las 7:45, al 10/12/2026 a las 14:00: recibe un recordatorio el 10/12/2026 a las 11:00.
- AC-407. Modificación después del recordatorio. Cuando Carlos confirma el 9/12/2026 a las 7:30 el cambio de R al 10/12/2026 a las 14:00, entonces la modificación se aplica y el 10/12/2026 a las 11:00 recibe un recordatorio con la hora nueva, en estos dos casos: a) el recordatorio de las 7:00 del 9/12/2026 se envió; b) el recordatorio de las 7:00 del 9/12/2026 quedó No entregado porque Carlos tenía bloqueado el bot y lo desbloqueó a las 7:20.
- AC-408. No entregado. Dado que Carlos bloqueó el bot, cuando llega M de R, entonces el envío falla, no se reintenta, R sigue Confirmada y nadie recibe aviso.
- AC-409. Cancelación en el minuto anterior. Dada R, cuando la cancelación de Carlos queda registrada el 9/12/2026 a las 6:59, entonces a las 7:00 no se envía recordatorio y Carlos solo tiene el resultado de su cancelación.
- AC-410. Simultaneidad con cancelación. Dada R, cuando Carlos confirma la cancelación el 9/12/2026 a las 7:00, al mismo tiempo que el envío del recordatorio, entonces ocurre una sola de estas dos cosas: el recordatorio se envía y luego R queda Cancelada, o R queda Cancelada y no se envía; nunca se envía después de registrada la cancelación.
- AC-411. Varias modificaciones y simultaneidad. Dada R: a) cuando Carlos confirma el 8/12/2026 a las 15:00 el cambio al 10/12/2026 a las 14:00 y el 8/12/2026 a las 16:00 el cambio al 11/12/2026 a las 9:00, entonces no recibe recordatorio el 9/12/2026 a las 7:00 ni el 10/12/2026 a las 11:00, y recibe uno solo el 11/12/2026 a las 6:00; b) cuando Carlos confirma el 9/12/2026 a las 7:00 el cambio al 10/12/2026 a las 14:00, al mismo tiempo que el envío del recordatorio de las 7:00, entonces ocurre uno de estos dos resultados válidos: 1) recibe el recordatorio de las 7:00 de la cita del 9/12/2026 a las 10:00 antes de registrarse la modificación y luego recibe el del 10/12/2026 a las 11:00; 2) la modificación se registra primero, el de las 7:00 se anula sin enviarse y recibe el del 10/12/2026 a las 11:00. En ningún caso hay dos recordatorios pendientes ni recibe el de la hora anterior después de registrada la modificación.
Datos para AC-412 a AC-418, AC-421 y AC-424 (AC-419, AC-420 y AC-425 no los usan): ahora martes 15/12/2026 a las 12:00. Tarifas: Lavado básico Automóvil 30000, Lavado básico Moto 15000, Polichado Automóvil 80000. Reservas de A (60 minutos): R9 30/11 9:00 Lavado básico Automóvil Finalizada; R1 1/12 9:00 Lavado básico Automóvil Finalizada; R2 2/12 10:00 Lavado básico Moto Finalizada; R3 3/12 11:00 Polichado Automóvil No asistió; R4 4/12 9:00 Lavado básico Automóvil Cancelada por el cliente; R5 4/12 10:00 Polichado Automóvil Cancelada por el lavadero; R6 14/12 9:00 Lavado básico Automóvil Confirmada sin registro; R7 15/12 11:30 Lavado básico Automóvil En atención; R8 18/12 9:00 Polichado Automóvil Confirmada. No hay reservas el 7/12. En B, una Finalizada el 2/12.
- AC-412. Estados con el mes actual. Cuando Ana envía el comando de estados sin fechas, entonces recibe el rango 01/12/2026 a 31/12/2026 y: Confirmada 1, Confirmada sin atención registrada 1, En atención 1, Finalizada 2, No asistió 1, Cancelada por el cliente 1, Cancelada por el lavadero 1, total Canceladas 2; no cuenta R9 ni la de B, y no muestra nombres ni teléfonos.
- AC-413. Rango explícito con bordes. Cuando Ana envía el comando de estados con "30/11/2026 01/12/2026", entonces Finalizada 2 (R9 y R1) y los demás estados en 0.
- AC-414. Rango inválido y salidas sin datos. Cuando Ana envía: a) "31/12/2026 01/12/2026": se rechaza indicando que la fecha inicial es posterior a la final; b) "32/12/2026 31/12/2026": se rechaza indicando fecha mal escrita; c) solo "01/12/2026": se rechaza indicando "se requieren dos fechas, inicial y final"; d) "05/01/2027 06/01/2027" en estados, ingresos o servicios: responde "no hay reservas en el rango" con esas fechas, sin lista de estados en 0; e) ingresos con "03/12/2026 04/12/2026" (solo No asistió y Canceladas): 0 pesos; f) servicios con "04/12/2026 04/12/2026" (solo Canceladas): "no hay servicios pedidos en el rango (todas las reservas están Canceladas)"; g) ocupación con "07/12/2026 07/12/2026": 07/12/2026 0 %.
- AC-415. Valor de servicios finalizados. Dado que Ana cambió Lavado básico Automóvil a 35000 el 10/12/2026, cuando envía el comando de ingresos sin fechas, entonces recibe "Valor de servicios finalizados (informativo)": 45000 pesos (R1 30000 y R2 15000), sin contar R3, R6, R7, R8 ni las Canceladas, y sin desglose.
- AC-416. Servicios más pedidos. Dado que Ana desactivó Polichado el 10/12/2026, cuando envía el comando de servicios: a) sin fechas, entonces recibe Lavado básico 4 (R1, R2, R6, R7) y Polichado 2 (R3, R8), en ese orden; b) con "02/12/2026 03/12/2026", recibe Lavado básico 1 y Polichado 1, en ese orden alfabético.
- AC-417. Ocupación por día. Cuando Ana envía el comando de ocupación con "03/12/2026 05/12/2026", entonces recibe tres líneas en orden: 03/12/2026 6 % (1 hora de 18, incluye la No asistió), 04/12/2026 0 % (solo Canceladas), 05/12/2026 cerrado (sábado).
- AC-418. Configuración vigente al consultar. Dado que Ana desactivó P2 el 10/12/2026, cuando consulta la ocupación con "01/12/2026 01/12/2026", entonces recibe 01/12/2026 11 % (1 hora de 9 horas disponibles con 1 puesto Activo).
- AC-419. Redondeo. Dado el lavadero D, Activo, que atiende el martes de 8:00 a 16:00 con un solo puesto Activo, y una reserva Finalizada de 60 minutos el martes 1/12/2026, cuando su administrador consulta la ocupación con "01/12/2026 01/12/2026", entonces recibe 01/12/2026 13 % (12,5 % redondeado hacia arriba).
- AC-420. Más de 100 %. Dado el lavadero C, Activo, que el martes 1/12/2026 tenía P1 y P2 Activos y horario de martes de 8:00 a 17:00, con 2 reservas Finalizadas de 60 minutos ese día a las 9:00 (una en cada puesto), y que el 10/12/2026, sin reservas futuras que lo impidan (SPEC-002 BR-107 y DEC-114), su administrador desactivó P2 y cambió el horario de los martes a 8:00 a 9:30, cuando el 15/12/2026 consulta la ocupación con "01/12/2026 01/12/2026", entonces recibe 01/12/2026 133 % (2 horas de 1,5), según la limitación aceptada.
- AC-421. Reserva modificada entre meses. Dados los datos comunes más R10 de Carlos en A, Lavado básico Automóvil, creada el 20/11/2026 para el 30/11/2026 a las 9:00 y modificada el 25/11/2026 al miércoles 2/12/2026 a las 14:00, que sigue Confirmada sin registro, cuando Ana consulta estados con "01/12/2026 31/12/2026" y con "01/11/2026 30/11/2026", entonces en diciembre recibe Confirmada sin atención registrada 2 (R6 y R10) y los demás valores de AC-412; en noviembre recibe Finalizada 1 (R9) y Confirmada sin atención registrada 0.
- AC-422. Solo texto. Cuando Ana consulta cualquiera de los cuatro reportes, entonces recibe un mensaje de texto, sin archivos adjuntos ni gráficas, y ningún comando ofrece exportar.
- AC-423. Recordatorio atrasado. Dada R y el sistema detenido el 9/12/2026 de 6:50 hasta la hora del ejemplo, cuando vuelve a funcionar: a) a las 7:40: envía el recordatorio con hora límite 8:00; b) a las 8:00: lo envía (borde incluido); c) a las 8:01: no lo envía y el recordatorio queda Descartado; d) a las 7:40, con R cancelada por Carlos el 9/12/2026 a las 6:45 (antes de la detención): no lo envía.
- AC-424. Rango máximo. Cuando Ana envía el comando de ocupación: a) con "01/12/2026 31/12/2026" (31 días): recibe 31 líneas; b) con "01/12/2026 01/01/2027" (32 días): se rechaza indicando "el rango máximo es de 31 días"; c) lo mismo que b) con el comando de estados.
- AC-425. Lavadero no Activo. Dado el lavadero E En configuración con su administradora Eva, con E y el rol administrador elegidos, cuando Eva envía cualquiera de los cuatro comandos de reporte por el bot o directamente al backend, entonces se rechaza indicando "los reportes están disponibles cuando el lavadero esté Activo", sin datos.

### 12. Dependencias
- Identificación, roles, elección de lavadero y rol, y menús por rol (SPEC-001 aprobada).
- Configuración del lavadero: estado del lavadero, plazo, horario, puestos, servicios, tarifas, dirección y teléfono de contacto (SPEC-001 y SPEC-002 aprobadas).
- Creación y confirmación de reservas (SPEC-003 aprobada).
- Cancelación, modificación, estados, precio guardado y quién canceló (SPEC-004 aprobada).
- Entrega de mensajes por Telegram.

### 13. Restricciones
- El backend verifica usuario, rol, lavadero y estado del lavadero en cada consulta (contexto 3.2 y 3.3).
- Separación por lavadero y protección de datos personales (contexto 3.3).
- Zona horaria America/Bogota (SPEC-003 DEC-202).
- Sin contabilidad, facturación ni pagos (contexto 3.9).
- Plazo del proyecto: notificaciones y reportes van después del núcleo (contexto 3.8).

Limitaciones aceptadas
- HU-400: si el administrador sube el plazo después de programado un recordatorio, este puede llegar cuando ya no se puede modificar ni cancelar (AC-403 b); la hora límite del mensaje es indicativa y vale el plazo vigente al confirmar la operación (DEC-401, DEC-404, DEC-418).
- Si el sistema estaba detenido a la hora M y ya pasó la hora límite, el recordatorio se descarta (DEC-417).
- La ocupación de días pasados usa la configuración vigente al consultar y puede no reflejar la de ese día, incluso pasar de 100 %; un día que hoy es cerrado se muestra "cerrado" aunque haya tenido reservas (DEC-411).
- Un recordatorio que no se entrega no se reintenta (DEC-400).
- HU-403 agrupa dos reportes independientes (valor de servicios finalizados y servicios más pedidos) por el límite de 5 HU del estudiante; se puede implementar en dos entregas, una por reporte, con AC-415 y AC-416 respectivamente.

### 14. Fuera de alcance
- Más de un recordatorio pendiente por reserva, más de un recordatorio por la confirmación de la reserva o por una misma modificación confirmada, momentos de recordatorio configurables por lavadero y reintentos (DEC-400, DEC-403).
- Avisos al administrador o al operario (DEC-405).
- Confirmaciones y aviso de cancelación por el administrador, ya cubiertos en SPEC-003 y SPEC-004.
- Exportar a archivos, gráficas y reportes para el operario o el cliente (DEC-407).
- Rangos de más de 31 días y reportes con el lavadero En configuración (DEC-419, DEC-420).
- Contabilidad, facturación y pagos (contexto 3.9).
- Usar el historial de cambios de configuración para calcular la ocupación (DEC-411).
- Texto exacto de los comandos, mecanismo de programación y envío de recordatorios, recuperación tras una detención, control de concurrencia y tecnología (tema de arquitectura).

### 15. Preguntas abiertas
- OPEN-Q-400: Respondida (DEC-400, precisada por DEC-401).
- OPEN-Q-401: Respondida (DEC-402, precisada por DEC-415).
- OPEN-Q-402: Respondida (DEC-403, modificada en la v1.1).
- OPEN-Q-403: Respondida (DEC-404, con la limitación de DEC-418).
- OPEN-Q-404: Respondida (DEC-408, precisada por DEC-419).
- OPEN-Q-405: Respondida (DEC-409).
- OPEN-Q-406: Respondida (DEC-410).
- OPEN-Q-407: Respondida (DEC-411, precisada por DEC-414 y DEC-421).
- OPEN-Q-408: Respondida (DEC-412).
- OPEN-Q-409: Respondida (DEC-413).
- OPEN-Q-410: Respondida (DEC-416).
- OPEN-Q-411: Respondida (DEC-417). Recordatorio cuya hora M pasó con el sistema detenido (hallazgo I2).
- OPEN-Q-412: Respondida (DEC-419). Máximo de días del rango frente al límite de longitud de mensajes de Telegram (hallazgo I5).
- OPEN-Q-413: Respondida (DEC-420). Reportes con el lavadero En configuración (hallazgo m6).

### 16. Trazabilidad
- HU-400: RF-400, RF-401; RNF-404; BR-400, BR-401, BR-403, BR-404, BR-405, BR-413; CL-400, CL-401, CL-404, CL-406, CL-412; AC-401, AC-402, AC-403, AC-404, AC-408, AC-423.
- HU-401: RF-402; RNF-402; BR-402; CL-402, CL-403, CL-405; AC-405, AC-406, AC-407, AC-409, AC-410, AC-411.
- HU-402: RF-403, RF-407, RF-408; BR-406, BR-407, BR-408, BR-412; CL-407; AC-400, AC-412, AC-413, AC-414, AC-421, AC-422, AC-424, AC-425.
- HU-403: RF-404, RF-405, RF-407, RF-408; BR-406, BR-407, BR-409, BR-410, BR-412; CL-410, CL-411; AC-400, AC-414, AC-415, AC-416, AC-422, AC-425.
- HU-404: RF-406, RF-407, RF-408; BR-406, BR-407, BR-411, BR-412; CL-408, CL-409; AC-400, AC-414, AC-417, AC-418, AC-419, AC-420, AC-422, AC-424, AC-425.
- RF-400: AC-401, AC-402, AC-404. RF-401: AC-401, AC-408, AC-423. RF-402: AC-405, AC-406, AC-407, AC-409. RF-403: AC-412, AC-413. RF-404: AC-415, AC-414 e). RF-405: AC-416, AC-414 f). RF-406: AC-417 a AC-420. RF-407: AC-413, AC-414, AC-424. RF-408: AC-400, AC-425.
- RNF-400: AC-400, AC-425. RNF-401: AC-400, AC-401, AC-412. RNF-402: AC-410, AC-411. RNF-403: AC-401, AC-412, AC-414. RNF-404: AC-401, AC-404, AC-406.
- BR-400: AC-403, AC-404. BR-401: AC-402, AC-406. BR-402: AC-405, AC-406, AC-407, AC-409, AC-410, AC-411. BR-403: AC-401, AC-403. BR-404: AC-408. BR-405: AC-401, AC-405. BR-406: AC-400, AC-425. BR-407: AC-412, AC-413, AC-414, AC-421, AC-424. BR-408: AC-412, AC-413. BR-409: AC-415, AC-414 e). BR-410: AC-416, AC-414 f). BR-411: AC-417 a AC-420, AC-414 g). BR-412: AC-422. BR-413: AC-423.
- CL-400: AC-402. CL-401: AC-403. CL-402: AC-407. CL-403: AC-406 b) y c). CL-404: AC-404. CL-405: AC-410, AC-411 b). CL-406: AC-408. CL-407: AC-421. CL-408: AC-417 (cerrado) y AC-425 (lavadero no Activo). CL-409: AC-418, AC-420. CL-410: AC-414 e) y f), AC-416. CL-411: AC-415. CL-412: AC-423.

### 17. Historial de cambios
- Versión 1.0: creación como Candidata a partir de las decisiones del estudiante y de sus respuestas a OPEN-Q-400 a OPEN-Q-409 (DEC-400 a DEC-414). La decisión 1 original (3 h antes, plazo de 2 h) se corrigió con OPEN-Q-400 b. SPEC-006 (Reportes) se fusionó en esta SPEC por decisión del estudiante.
- Versión 1.1: correcciones del informe docs/specs/revisiones/SPEC-005_v1.0_revision.md y respuestas del estudiante del 2026-11-25.
  - B1 e I3: DEC-403 modificada (opción b del estudiante): al modificar siempre se anula el pendiente y se programa el de la hora nueva, aunque el anterior se haya enviado o no entregado; nunca más de un pendiente. Se reescribieron DEC-400, BR-402, RF-402, RNF-402, estados del recordatorio, A3, E5, CL-402, CL-403, CL-405, AC-406 (nuevo ejemplo c), AC-407 (ahora con recordatorio para la hora nueva y ejemplo b No entregado), AC-411 y la sección 14. Queda sin efecto el texto de la v1.0 "si ya se envió, no se programa otro" y "una reserva con recordatorio Enviado o No entregado no vuelve a tener recordatorio".
  - I1: DEC-415 (comparación al minuto); BR-401, CL-400 y AC-402 c).
  - I2: DEC-416 (cierra OPEN-Q-410) y RNF-404 nuevo; OPEN-Q-411 y DEC-417 (recordatorio atrasado), BR-413, CL-412, AC-423 y estado Descartado nuevos.
  - I4: DEC-418, limitación ligada a HU-400, BR-403 (hora límite indicativa), CL-401 y AC-403.
  - I5: OPEN-Q-412 y DEC-419 (máximo 31 días en los cuatro reportes), BR-407, RF-407 y AC-424 nuevo.
  - I6: AC-420 reescrito con el lavadero C y escenario propio coherente con SPEC-002 BR-107 y DEC-114.
  - m1: AC-409 reescrito con datos concretos (cancelación a las 6:59). m2: AC-411 separado en a) y b) con horas y resultados válidos. m3: AC-421 completo con R10. m4: AC-419 con lavadero D y fecha.
  - m5: DEC-421 (salidas sin datos y precedencia), BR-407 a BR-411, CL-410 y AC-414 d) a g).
  - m6: OPEN-Q-413 y DEC-420 (reportes solo con lavadero Activo); se quita la rama "sin puestos Activos" de DEC-414 y BR-411; CL-408, BR-406, RF-408 y AC-425 nuevo.
  - m7: limitación de DEC-411 ampliada. m8: texto de AC-414 c). m9: nota sobre HU-403 en Limitaciones aceptadas. m10: beneficio de HU-402.
  - El estudiante confirma DEC-401, DEC-402, DEC-404 y DEC-414.
  - Conteo: 5 HU, 9 RF, 5 RNF, 14 BR, 13 CL y 26 AC. La v1.0 se conserva.
- Versión 1.2: solo cambios de texto, por la verificación docs/specs/revisiones/SPEC-005_v1.1_revision.md (n1 a n4) y las confirmaciones del estudiante del 2026-11-25. No cambia ninguna regla ni se agregan HU, RF, BR ni AC.
  - DEC-421: el estudiante la confirma; se quita "el estudiante la revisa al aprobar".
  - DEC-419: el estudiante confirma que el máximo de 31 días aplica a los cuatro reportes (estados, ingresos, servicios y ocupación); queda escrito en DEC-419 y BR-407.
  - n1: BR-413 decía que el recordatorio atrasado pasaba a Descartado si la reserva "no sigue Confirmada". Ahora dice Anulado si la reserva ya no está Confirmada y Descartado si pasó la hora límite, igual que la sección de estados, que se precisa en el mismo sentido.
  - n2: DEC-400 decía "un solo recordatorio por cada hora vigente" y el modelo de dominio decía "a lo sumo uno por cada hora vigente". Ahora dicen "a lo sumo uno por la confirmación de la reserva y uno por cada modificación confirmada, nunca más de uno pendiente". Se ajustan en el mismo sentido el Alcance (sección 3) y la sección 14.
  - n3: AC-406 c) aclara que es un ejemplo independiente en el que R no existe.
  - n4: AC-411 b), resultado 1), decía "el recordatorio de las 10:00 del 9/12/2026". Ahora dice "el recordatorio de las 7:00 de la cita del 9/12/2026 a las 10:00".
  - Conteo sin cambios: 5 HU, 9 RF, 5 RNF, 14 BR, 13 CL y 26 AC. Las v1.0 y v1.1 se conservan.
- Versión 1.2, aprobación (2026-11-25): el estudiante Juan Manuel Carmona Villegas aprueba la v1.2 Candidata tal como está, después de revisar la verificación docs/specs/revisiones/SPEC-005_v1.1_revision.md y el resumen de cambios de la v1.2, y confirma DEC-421, DEC-401, DEC-402, DEC-404 y DEC-414. Texto del estudiante: "Apruebo SPEC-005 v1.2. Yo, Juan Manuel Carmona Villegas, revisé el informe de verificación SPEC-005_v1.1_revision.md y el resumen de cambios de la v1.2, confirmo DEC-421 y las decisiones DEC-401, DEC-402, DEC-404 y DEC-414." Sin cambios de contenido funcional: solo cambian el estado, el modo, la nota de aprobación, el análisis de impacto y el siguiente paso. La SPEC queda congelada. SPEC-006 (Reportes) quedó fusionada en esta SPEC y no se escribirá por separado.

## Verificación
- Completitud: cumple. Revisé las 17 secciones; 5 HU, 9 RF, 5 RNF, 14 BR, 13 CL y 26 AC, dentro de los límites de la regla 12 y del máximo de 5 HU del estudiante; cada RF, RNF y BR tiene al menos un AC; cada CL tiene AC; los estados del recordatorio, incluido Descartado y el caso sin recordatorio, están en la sección 7.
- Consistencia interna: cumple. Comparé BR-413 con la sección de estados, A5, CL-412 y AC-423: Anulado si la reserva ya no está Confirmada y Descartado si pasó la hora límite. Comparé DEC-400, el modelo de dominio, el Alcance, DEC-403, BR-402 y la sección 14: todos permiten uno por la confirmación y uno por cada modificación confirmada, con un solo pendiente, y ninguno permite dos recordatorios para la misma confirmación o modificación. AC-406 c) no comparte escenario con R. AC-411 b) nombra bien el recordatorio de las 7:00. Los números de AC-412 a AC-424 cuadran.
- Consistencia con el contexto: cumple. DEC-400 y DEC-401 respetan el plazo configurable y SPEC-002 DEC-111; DEC-417 y BR-413 usan la hora límite de SPEC-004 BR-301; DEC-420 se apoya en SPEC-002 DEC-113; DEC-409 y DEC-421 usan los estados de SPEC-004 BR-306 y BR-304; DEC-412 respeta el contexto 3.9; DEC-413 completa SPEC-001 BR-019.
- No ambigüedad: cumple. El alcance de DEC-419 (cuatro reportes) está confirmado por el estudiante. Las expresiones "por cada hora vigente" se reemplazaron por "por la confirmación y por cada modificación confirmada".
- Verificabilidad: cumple. Todos los AC tienen fechas, horas, montos y porcentajes concretos; AC-406 c) y AC-411 b) tienen escenario y resultado sin doble lectura.
- Trazabilidad: cumple. Cada HU, RF, RNF, BR y CL de la sección 16 apunta a AC existentes.
- No invención: cumple. Todo viene del contexto, de las SPEC aprobadas o de DEC-400 a DEC-421, todas decididas o confirmadas por el estudiante. Los datos de los AC son ficticios.
- Delimitación: cumple. La sección 14 deja fuera exportaciones, gráficas, recordatorios adicionales, rangos de más de 31 días, reportes con el lavadero En configuración, avisos al lavadero, contabilidad y los temas técnicos para arquitectura.

## Siguiente paso
La SPEC-005 versión 1.2 quedó aprobada y congelada. Con SPEC-001 a SPEC-005 aprobadas (SPEC-006 fusionada en SPEC-005), queda lista para el Architecture Agent.
