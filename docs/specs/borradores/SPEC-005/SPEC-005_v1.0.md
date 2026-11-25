# SPEC-005. Notificaciones y reportes - Versión 1.0

Estado: Candidata (pendiente de aprobación del estudiante)
Modo: Iteración (respuestas del estudiante a OPEN-Q-400 a OPEN-Q-409 del 2026-11-25)
Necesidad original: "SPEC-005 Notificaciones y reportes (IDs desde 400). Esta SPEC reemplaza a SPEC-005 y SPEC-006; anota en docs/specs/registro.md que SPEC-006 se fusionó aquí. Debe ser corta: máximo 5 HU. Decisiones ya tomadas por el estudiante (regístralas como DEC-4xx): 1. Un solo recordatorio al cliente por Telegram, 3 h antes del inicio (para que aún pueda cancelar antes del plazo de 2 h). Si la reserva se crea con menos de 3 h de anticipación, no hay recordatorio. Si la reserva se cancela o modifica, el recordatorio se anula o se reprograma. Si no se entrega, no se reintenta. 2. No hay avisos nuevos al lavadero; el aviso al cliente cuando el administrador cancela ya está en SPEC-004. 3. Reportes solo para el administrador, como comandos de texto en Telegram, para un rango de fechas (por defecto el mes actual): a) cantidad de reservas por estado; b) ingresos = suma del precio de las Finalizadas; c) servicios más pedidos; d) ocupación por día = horas reservadas / horas disponibles de puestos Activos. 4. Sin exportar a archivos ni gráficas; el operario y el cliente no ven reportes."
Base: SPEC-001 v1.4, SPEC-002 v1.1, SPEC-003 v1.2 y SPEC-004 v1.1 (Aprobadas y congeladas, no se modifican). Fusión: por decisión del estudiante, esta SPEC reemplaza a SPEC-005 (Notificaciones y recordatorios) y a SPEC-006 (Reportes) del plan de la sección 4 del contexto; SPEC-006 no se escribirá por separado.

## Análisis
- Objetivo: que el cliente reciba un único recordatorio de su reserva con tiempo para cancelarla o modificarla, y que el administrador consulte reportes básicos de la operación de su lavadero.
- Alcance inicial: programación, envío, anulación y reprogramación del recordatorio; cuatro reportes de texto para el administrador (reservas por estado, valor de servicios finalizados, servicios más pedidos y ocupación por día) sobre un rango de fechas.
- Actores: cliente (recibe el recordatorio), administrador (consulta reportes), operario (sin acceso a reportes), Telegram como servicio externo.
- Contexto aplicable: 2.3, 3.1, 3.2, 3.3 (reportes básicos, protección de datos), 3.4 (módulos 7 y 9), 3.5 (paso 5), 3.7 (momentos de recordatorio), 3.8, 3.9 y 4. SPEC-001 (BR-002, BR-019, DEC-023), SPEC-002 (DEC-102, DEC-107, DEC-108, DEC-111, DEC-113, BR-112, RF-112), SPEC-003 (DEC-202, DEC-205, DEC-212), SPEC-004 (BR-301, BR-302, BR-304, BR-305, BR-306, BR-308, DEC-309, DEC-313, DEC-314).

## Modelo de dominio
- Lavadero: tiene nombre, dirección y teléfono de contacto, un horario por día de la semana, puestos y un plazo para modificar o cancelar. Origen: SPEC-001 BR-012, SPEC-002 DEC-101, DEC-102, DEC-108.
- Reserva: pertenece a un lavadero y a un cliente; guarda servicio, tipo de vehículo, duración, precio, hora de inicio vigente, estado y quién canceló si aplica. Origen: SPEC-003, SPEC-004 BR-302, BR-304, DEC-314.
- Recordatorio: pertenece a una reserva; cada reserva tiene a lo sumo uno, enviado al cliente de la reserva. Se sabe si está programado, si ya se envió o si se anuló. Origen: DEC-400, DEC-403.
- Reporte: consulta de solo lectura sobre las reservas de un lavadero en un rango de fechas; no se guarda. Origen: DEC-406, DEC-407.
- Puesto: pertenece a un lavadero; estado Activo o Inactivo; la capacidad es el número de puestos Activos. Origen: SPEC-002 DEC-102.
- Servicio: pertenece a un lavadero; estado Activo o Inactivo. Origen: SPEC-002 DEC-106.

## Contradicciones detectadas
- Resuelta: la decisión 1 original suponía un plazo fijo de 2 h, pero el plazo es configurable por lavadero de 0 a 48 h (SPEC-002 DEC-107 y DEC-108). El estudiante la corrigió eligiendo la opción b de OPEN-Q-400 (DEC-400) sin reabrir SPEC-002. No quedan contradicciones con el contexto 3 ni con SPEC-001 a SPEC-004.
- Nota (no es contradicción): el contexto 3.9 deja fuera la contabilidad; el reporte de "ingresos" se presenta como valor informativo (DEC-412).

## Análisis de impacto
- DEC-400 a DEC-404 (recordatorio): definen BR-400 a BR-404, RF-400 a RF-402, CL-400 a CL-406 y AC-401 a AC-411. Todos escritos con la decisión 1 corregida; no queda ningún texto con "3 h antes" ni con "plazo de 2 h" fijo.
- DEC-405 (sin avisos al lavadero): BR-405, AC-401 y AC-405.
- DEC-406 a DEC-414 (reportes): BR-406 a BR-412, RF-403 a RF-408, CL-407 a CL-411 y AC-400 y AC-412 a AC-422.
- Simplificaciones del agente por la condición del estudiante ("opción más simple"): DEC-401, DEC-402, DEC-403, DEC-404 y DEC-414. Revisé que ninguna agregue datos nuevos, archivos, exportaciones ni más de un recordatorio.

## Preguntas de aclaración
- OPEN-Q-410. ¿Con qué tolerancia se considera que el recordatorio se envió "a la hora M"?
  Por qué importa: precisa la verificación de AC-401 y AC-404; no cambia ninguna regla.
  Crítica: no
  Propuesta del agente: nunca antes de M y a más tardar 1 minuto después de M.
  Estado: Pendiente
  Responsable: estudiante

## Especificación

### 1. Objetivo
Enviar al cliente un único recordatorio de cada reserva antes de que venza su plazo para modificar o cancelar, y darle al administrador cuatro reportes de texto sobre la operación de su lavadero en un rango de fechas.

### 2. Contexto
Esta SPEC cubre los módulos 7 (recordatorios) y 9 (reportes) del contexto 3.4, el paso 5 del flujo general (contexto 3.5) y el parámetro "momentos de recordatorio" del contexto 3.7, que SPEC-002 DEC-107 dejó para esta SPEC. Las confirmaciones ya están en SPEC-003 (DEC-212) y en SPEC-004 (DEC-309), y el aviso de cancelación por el administrador está en SPEC-004 (BR-305, DEC-313); aquí no se repiten. Completa lo que SPEC-003 DEC-212 y SPEC-004 DEC-309 dejaron pendiente para SPEC-005, y reemplaza a SPEC-006 (Reportes), que se fusionó aquí. El backend verifica usuario, rol y lavadero en cada operación (contexto 3.2 y 3.3). Todas las fechas y horas están en America/Bogota (SPEC-003 DEC-202).
Decisiones del estudiante (2026-11-25):
- DEC-400. Un solo recordatorio por reserva, por Telegram, al cliente de la reserva, a la hora M = inicio - (plazo del lavadero + 1 h). Si la reserva se confirma después de M, no hay recordatorio. Si la reserva se cancela o se modifica, el recordatorio se anula o se reprograma (DEC-403). Si no se entrega, no se reintenta. Corrige la decisión 1 original ("3 h antes del inicio"); no reabre SPEC-002. Responde a OPEN-Q-400 (opción b).
- DEC-401. El plazo que se usa para calcular M es el vigente al confirmar la reserva o la modificación. Si después el administrador cambia el plazo, los recordatorios ya programados no se recalculan (como SPEC-002 DEC-111). Simplificación del agente por la condición del estudiante (opción más simple, sin reprogramación masiva); precisa DEC-400.
- DEC-402. El recordatorio se programa si, al confirmar, ahora <= M (borde incluido, como SPEC-003 DEC-205). Si ahora = M, se envía de inmediato después del mensaje de confirmación. Si ahora > M, no hay recordatorio. Responde a OPEN-Q-401 (propuesta aceptada, adaptada a DEC-400 con la opción más simple).
- DEC-403. Al confirmar una modificación: si el recordatorio de la reserva ya se envió, no se programa otro; si no se había enviado, se anula y se aplica DEC-400 a DEC-402 a la hora nueva con el plazo vigente al confirmar la modificación. Al confirmarse una cancelación (del cliente o del administrador), se anula el recordatorio pendiente. Nunca hay más de un recordatorio por reserva. Responde a OPEN-Q-402 (simplificación del agente: la propuesta original permitía un segundo recordatorio).
- DEC-404. El recordatorio nombra el lavadero, su dirección, el servicio, el tipo de vehículo, la fecha, la hora de inicio y de fin, y la hora límite para modificar o cancelar, calculada como inicio - plazo vigente al momento de enviarlo (es la que se aplicará al confirmar, SPEC-004 BR-301). Si esa hora límite ya pasó porque el administrador subió el plazo, el mensaje dice que ya no se puede modificar ni cancelar desde el bot e incluye el teléfono de contacto del lavadero. No lleva botones; el cliente usa las opciones de SPEC-004. Solo se envía si la reserva sigue Confirmada. Responde a OPEN-Q-403 (simplificación del agente: se calcula al enviar, sin reprogramar; todos los datos ya existen).
- DEC-405. No hay avisos nuevos al administrador ni al operario. El aviso al cliente cuando el administrador cancela sigue siendo el de SPEC-004 BR-305. Decisión 2 del estudiante.
- DEC-406. Los reportes son solo para el administrador, como comandos de texto en Telegram, sobre un rango de fechas (por defecto el mes actual): a) cantidad de reservas por estado; b) ingresos, como la suma del precio de las Finalizadas; c) servicios más pedidos; d) ocupación por día, como horas reservadas / horas disponibles de puestos Activos. Decisión 3 del estudiante.
- DEC-407. No se exportan archivos ni se generan gráficas; el operario y el cliente no ven reportes. Decisión 4 del estudiante.
- DEC-408. Cada reserva se cuenta por la fecha de su hora de inicio vigente, en hora de Bogotá. El rango incluye la fecha inicial y la final. "Mes actual" va del día 1 al último día del mes e incluye los días futuros. Las fechas se escriben DD/MM/AAAA. Se rechaza, indicando el motivo, una fecha mal escrita, una sola fecha o una fecha inicial posterior a la final. No hay máximo de días. Responde a OPEN-Q-404 (acepta la propuesta).
- DEC-409. El reporte de estados muestra una cantidad por cada estado de SPEC-004 BR-306 (incluidos los que tienen 0). Las Confirmadas se separan en "Confirmada" y "Confirmada, sin atención registrada" (Confirmada con hora de fin <= ahora; se deriva del estado y la hora, sin datos nuevos). Las Canceladas se separan en "canceló el cliente" y "canceló el lavadero" (dato existente, SPEC-004 BR-304). Responde a OPEN-Q-405 (acepta la propuesta).
- DEC-410. Servicios más pedidos: cuentan las reservas no Canceladas, agrupadas por servicio (sumando todos los tipos de vehículo), incluidos los servicios que hoy están Inactivos; se muestran todos los servicios con al menos una reserva, de mayor a menor cantidad y, en empate, por nombre en orden alfabético. Responde a OPEN-Q-406 (acepta la propuesta).
- DEC-411. Ocupación por día: horas reservadas = suma de las duraciones de las reservas no Canceladas que inician ese día (incluye No asistió y Finalizadas antes de su fin, SPEC-004 BR-308); horas disponibles = (cierre - apertura del día de la semana) x número de puestos Activos, ambos con la configuración vigente al consultar. Los días cerrados se muestran como "cerrado", sin porcentaje. Se acepta la limitación: en días pasados, si cambiaron los puestos o el horario, el porcentaje puede no reflejar la configuración de ese día e incluso pasar de 100 %. Responde a OPEN-Q-407 (acepta la propuesta con la limitación anotada).
- DEC-412. El reporte de ingresos se llama "Valor de servicios finalizados (informativo)": suma en pesos del precio guardado (SPEC-004 BR-302) de las reservas Finalizadas del rango; no es contabilidad, no incluye pagos y no tiene desglose. Responde a OPEN-Q-408 (acepta la propuesta).
- DEC-413. Hay un comando de texto por reporte (estados, ingresos, servicios y ocupación). Solo el comando usa el mes actual; el comando seguido de "DD/MM/AAAA DD/MM/AAAA" usa ese rango. La opción "Reportes" del menú del administrador lista esos comandos (completa SPEC-001 BR-019). El backend verifica en cada consulta el rol administrador elegido y el lavadero propio; a cualquier otro se le rechaza con el mensaje de SPEC-001 BR-002. Responde a OPEN-Q-409 (acepta la propuesta).
- DEC-414. El porcentaje de ocupación se redondea al entero más cercano (0,5 hacia arriba), y un día de atención sin puestos Activos se muestra como "sin puestos Activos", sin porcentaje, para no dividir por cero. Si no hay reservas en el rango, los reportes de estados, ingresos y servicios responden "no hay reservas en el rango" con las fechas usadas. Simplificación del agente por la condición del estudiante (opción más simple); precisa DEC-409 a DEC-411.

### 3. Alcance
- Programación, envío único, anulación y reprogramación del recordatorio de cada reserva.
- Reporte de reservas por estado, incluidas las cancelaciones.
- Reporte del valor de servicios finalizados.
- Reporte de servicios más pedidos.
- Reporte de ocupación por día.
- Rango de fechas de los reportes, opción de menú y permisos.

### 4. Actores e historias de usuario
Actores: cliente, administrador, operario (solo para el rechazo), Telegram.
- HU-400. Como cliente, quiero recibir un recordatorio de mi reserva antes de que venza el plazo para modificarla o cancelarla, para no olvidar la cita y poder cambiarla a tiempo.
- HU-401. Como cliente, quiero que, si cancelo o cambio mi reserva, no me llegue un recordatorio equivocado, para no confundirme de hora.
- HU-402. Como administrador, quiero consultar cuántas reservas hay en cada estado en un rango de fechas, incluidas las canceladas por el cliente y por el lavadero, para conocer cómo va la operación.
- HU-403. Como administrador, quiero consultar el valor de los servicios finalizados y los servicios más pedidos en un rango de fechas, para apoyar mis decisiones del negocio.
- HU-404. Como administrador, quiero consultar la ocupación por día de mi lavadero en un rango de fechas, para saber qué días tengo capacidad libre.

### 5. Requisitos funcionales
- RF-400. El sistema debe, al confirmarse una reserva (SPEC-003), programar su recordatorio a la hora M de BR-400 cuando se cumpla BR-401. Origen: DEC-400, DEC-401, DEC-402.
- RF-401. El sistema debe enviar al cliente, a la hora M, un único recordatorio por Telegram con el contenido de BR-403, solo si la reserva sigue Confirmada, en un solo intento (BR-404). Origen: DEC-400, DEC-404.
- RF-402. El sistema debe anular el recordatorio pendiente al confirmarse la cancelación de la reserva y, al confirmarse su modificación, aplicar BR-402. Origen: DEC-403.
- RF-403. El sistema debe entregar al administrador el reporte de reservas por estado según BR-408. Origen: DEC-406, DEC-409.
- RF-404. El sistema debe entregar al administrador el reporte "Valor de servicios finalizados (informativo)" según BR-409. Origen: DEC-406, DEC-412.
- RF-405. El sistema debe entregar al administrador el reporte de servicios más pedidos según BR-410. Origen: DEC-406, DEC-410.
- RF-406. El sistema debe entregar al administrador el reporte de ocupación por día según BR-411. Origen: DEC-406, DEC-411, DEC-414.
- RF-407. El sistema debe interpretar el rango de fechas de cada reporte según BR-407 y rechazar el rango inválido indicando el motivo. Origen: DEC-408.
- RF-408. El sistema debe verificar en el backend, en cada consulta de reportes, el usuario, el rol administrador elegido y el lavadero propio elegido, rechazar cualquier otra con el mensaje de SPEC-001 BR-002 y mostrar la opción "Reportes" solo al administrador con ese rol elegido. Origen: contexto 3.2 y 3.3, SPEC-001 BR-002, BR-019, DEC-413.

### 6. Requisitos no funcionales
- RNF-400. Seguridad. Ninguna consulta de reportes se responde si el backend no la autoriza, aunque llegue sin pasar por los menús del bot. Se verifica con: AC-400. Origen: contexto 3.2.
- RNF-401. Privacidad. Los reportes solo contienen cantidades, sumas y porcentajes del lavadero propio, sin nombres ni teléfonos de clientes; el recordatorio solo llega al cliente de la reserva. Se verifica con: AC-400, AC-401 y AC-412. Origen: contexto 3.3.
- RNF-402. Integridad ante concurrencia. Una cancelación o una modificación que coincide con el envío del recordatorio nunca produce un recordatorio después de registrada la cancelación ni más de un recordatorio por reserva. Se verifica con: AC-410 y AC-411. Origen: contexto 3.3, DEC-403.
- RNF-403. Usabilidad. Los reportes y el recordatorio son mensajes de texto en español, con fechas DD/MM/AAAA y horas de Bogotá, y cada reporte indica el rango usado. Se verifica con: AC-401, AC-412 y AC-414. Origen: contexto 1 y 3.1, DEC-407, DEC-408.

### 7. Reglas de negocio
- BR-400. Momento del recordatorio: M = inicio - (plazo + 1 h), con el plazo del lavadero vigente al confirmar la reserva o la modificación. Un cambio posterior del plazo no recalcula M. Origen: DEC-400, DEC-401.
- BR-401. Al confirmar, el recordatorio se programa si ahora <= M; si ahora = M, se envía de inmediato después del mensaje de confirmación; si ahora > M, no hay recordatorio y la reserva se crea o modifica igual. Origen: DEC-400, DEC-402.
- BR-402. Cada reserva tiene a lo sumo un recordatorio. Al confirmarse una cancelación (cliente o administrador), el pendiente se anula. Al confirmarse una modificación: si ya se envió, no se programa otro; si no, se anula y se aplican BR-400 y BR-401 a la hora nueva. Origen: DEC-400, DEC-403.
- BR-403. Contenido del recordatorio: lavadero, dirección, servicio, tipo de vehículo, fecha, hora de inicio y de fin, y hora límite = inicio - plazo vigente al enviarlo. Si ahora > hora límite, en lugar de la hora límite dice que ya no se puede modificar ni cancelar desde el bot e incluye el teléfono de contacto del lavadero. Sin botones. Solo se envía si la reserva está Confirmada. Origen: DEC-404, SPEC-004 BR-301.
- BR-404. Si el recordatorio no se puede entregar, no se reintenta, la reserva no cambia y no se avisa a nadie. Origen: DEC-400, SPEC-001 DEC-023.
- BR-405. Esta SPEC no envía avisos al administrador ni al operario, ni otros mensajes al cliente fuera del recordatorio. Origen: DEC-405, SPEC-003 DEC-212, SPEC-004 DEC-309.
- BR-406. Permisos: solo el administrador del lavadero A, con A y el rol administrador elegidos, consulta los reportes de A, que solo incluyen reservas de A. Operario, cliente, administrador con otro rol elegido y usuarios de otros lavaderos quedan rechazados con el mensaje de SPEC-001 BR-002, sin datos. La opción "Reportes" se muestra solo en ese caso. Origen: contexto 3.2 y 3.3, SPEC-001 BR-002, BR-019, DEC-406, DEC-407, DEC-413.
- BR-407. Rango: sin fechas, del día 1 al último día del mes actual (incluidos días futuros); con "DD/MM/AAAA DD/MM/AAAA", ese rango con ambos bordes incluidos. Una reserva entra si la fecha de su hora de inicio vigente, en hora de Bogotá, está en el rango. Se rechaza, indicando el motivo, una fecha mal escrita, una sola fecha o una fecha inicial posterior a la final. Sin máximo de días. Cada reporte indica el rango usado; si no hay reservas, los reportes de estados, ingresos y servicios responden "no hay reservas en el rango". Origen: DEC-406, DEC-408, DEC-414, SPEC-003 DEC-202, SPEC-004 DEC-314.
- BR-408. Reporte de estados: cantidad por Confirmada, Confirmada sin atención registrada (Confirmada con fin <= ahora), En atención, Finalizada, No asistió, Cancelada por el cliente y Cancelada por el lavadero, y total de Canceladas; los estados sin reservas aparecen con 0. Origen: DEC-406, DEC-409, SPEC-004 BR-304, BR-306.
- BR-409. "Valor de servicios finalizados (informativo)": suma en pesos del precio guardado de las reservas Finalizadas del rango, sin desglose; no cuenta ninguna otra reserva. Origen: DEC-406, DEC-412, SPEC-004 BR-302, contexto 3.9.
- BR-410. Servicios más pedidos: por cada servicio con al menos una reserva no Cancelada en el rango, su cantidad (sumando tipos de vehículo y aunque el servicio esté Inactivo), de mayor a menor y, en empate, por nombre en orden alfabético. Origen: DEC-406, DEC-410.
- BR-411. Ocupación: una línea por cada día del rango, en orden. Día de atención: porcentaje = horas reservadas (duraciones de reservas no Canceladas que inician ese día) / ((cierre - apertura) x puestos Activos), con horario y puestos vigentes al consultar, redondeado al entero más cercano (0,5 hacia arriba); puede pasar de 100 % en días pasados. Día cerrado: "cerrado". Día de atención sin puestos Activos: "sin puestos Activos". Origen: DEC-406, DEC-411, DEC-414, SPEC-004 BR-308.
- BR-412. Los reportes son solo mensajes de texto: no se exportan archivos ni se generan gráficas. Origen: DEC-407, contexto 3.1.

Estados del recordatorio
- Programado: al confirmarse la reserva o la modificación con ahora <= M (sistema).
- Programado a Enviado: el sistema, a la hora M, con la reserva Confirmada. Final.
- Programado a No entregado: falla el envío; sin reintento. Final.
- Programado a Anulado: el cliente o el administrador confirma la cancelación, o el cliente confirma una modificación (después se programa uno nuevo para la hora nueva si cumple BR-401). Final.
- Una reserva con recordatorio Enviado o No entregado no vuelve a tener recordatorio.

### 8. Flujo principal
Recordatorio:
1. El cliente confirma una reserva o una modificación (SPEC-003, SPEC-004); el sistema calcula M con el plazo vigente (BR-400).
2. Si ahora <= M, programa el recordatorio (RF-400, BR-401).
3. A la hora M, si la reserva sigue Confirmada, envía al cliente el recordatorio con el contenido de BR-403 (RF-401).
Reportes:
4. El administrador, con su lavadero y el rol administrador elegidos, abre "Reportes" y envía un comando, con o sin rango (RF-408, BR-407).
5. El backend verifica permisos y el rango (RF-408, RF-407).
6. El sistema responde con el reporte en texto, indicando el rango usado (RF-403 a RF-406).

### 9. Flujos alternativos y de excepción
- A1. La reserva se confirma después de M: no hay recordatorio (BR-401).
- A2. El cliente o el administrador cancela antes de M: el recordatorio se anula (BR-402).
- A3. El cliente modifica antes de M: se anula y se programa para la hora nueva si cumple BR-401; si ya se envió, no hay otro (BR-402).
- A4. El administrador subió el plazo después de programado el recordatorio y la hora límite ya pasó al enviarlo: el mensaje lo dice e incluye el teléfono de contacto (BR-403).
- A5. Rango sin reservas: "no hay reservas en el rango" (BR-407).
- E1. Usuario o rol no autorizado pide un reporte: mensaje de SPEC-001 BR-002, sin datos (BR-406).
- E2. Rango inválido: rechazo con el motivo (BR-407).
- E3. El recordatorio no se entrega: sin reintento y sin cambios (BR-404).
- E4. Cancelación o modificación simultánea con el envío: a lo sumo un recordatorio y nunca después de registrada la cancelación (BR-402).

### 10. Casos límite
- CL-400. La reserva se confirma exactamente en M: el recordatorio se envía de inmediato después de la confirmación; un minuto después de M, no hay recordatorio. Origen: DEC-402.
- CL-401. El administrador cambia el plazo después de programado el recordatorio: M no cambia; la hora límite del mensaje se calcula con el plazo vigente al enviarlo y, si ya pasó, se informa que no se puede modificar ni cancelar y el teléfono. Origen: DEC-401, DEC-404.
- CL-402. El cliente modifica la reserva después de recibir el recordatorio: no recibe otro. Origen: DEC-403.
- CL-403. El cliente modifica a una hora cuyo M ya pasó: no hay recordatorio. Origen: DEC-403, DEC-402.
- CL-404. Plazo 0: M = inicio - 1 h. Plazo 48: M = inicio - 49 h. Origen: DEC-400, SPEC-002 DEC-108.
- CL-405. La cancelación o la modificación llega al mismo tiempo que el envío: o se envía antes de registrarse (y la modificación no programa otro), o se anula; nunca hay un recordatorio después de registrada la cancelación ni dos recordatorios. Origen: DEC-403, contexto 3.3.
- CL-406. El cliente bloqueó el bot: el recordatorio queda No entregado, sin reintento. Origen: DEC-400.
- CL-407. Una reserva modificada de un mes a otro se cuenta en el mes de su hora vigente. Origen: DEC-408, SPEC-004 DEC-314.
- CL-408. Día cerrado o sin puestos Activos dentro del rango de ocupación: sin porcentaje. Origen: DEC-411, DEC-414.
- CL-409. Los puestos o el horario cambiaron después del día consultado: el porcentaje usa la configuración vigente y puede pasar de 100 % (limitación aceptada). Origen: DEC-411.
- CL-410. Un servicio Inactivo con reservas en el rango aparece en servicios más pedidos. Origen: DEC-410.
- CL-411. El precio de una tarifa cambió después de finalizar una reserva: el reporte usa el precio guardado. Origen: DEC-412, SPEC-002 BR-112.

### 11. Criterios de aceptación
Conteo: 23 AC. Cada AC tiene Dado, Cuando y Entonces; los ejemplos con letra se prueban por separado. Salvo que se diga otra cosa: lavadero A Activo con dirección registrada y teléfono de contacto 6068881234, de lunes a viernes de 8:00 a 17:00, plazo 2 horas, anticipación 1 hora, intervalo 30 minutos, puestos P1 y P2 Activos, servicios de 60 minutos, hora de Bogotá; administradora Ana, operario Beto, cliente Carlos. Todos los datos son ficticios.
- AC-400. Permisos y menú de reportes. Dado A y otro lavadero B, cuando alguien pide un reporte de A por el bot o directamente en el backend, entonces solo Ana con A y el rol administrador elegidos lo recibe, y se rechaza con el mensaje de SPEC-001 BR-002, sin datos: a) Beto (operario de A); b) Carlos (cliente de A); c) Ana con el rol cliente de A elegido; d) el administrador de B; e) una persona sin rol. Además: f) el menú de Ana con el rol administrador muestra "Reportes" con los cuatro comandos; los menús de cliente y operario no lo muestran.
- AC-401. Recordatorio enviado. Dada R de Carlos, Lavado básico, Automóvil, el miércoles 9/12/2026 de 10:00 a 11:00, confirmada el 7/12/2026 a las 7:00 con plazo 2 horas (M = 9/12/2026 7:00), cuando llega el 9/12/2026, entonces a las 6:59 no se ha enviado nada, y a las 7:00 Carlos recibe un único mensaje con A, su dirección, Lavado básico, Automóvil, 09/12/2026, 10:00 a 11:00 y hora límite 8:00, sin botones; Ana y Beto no reciben ningún mensaje.
- AC-402. Borde al crear. Dado plazo 2 horas y una reserva para el 9/12/2026 a las 10:00 (M = 7:00), cuando Carlos la confirma: a) a las 7:00: recibe la confirmación y luego, de inmediato, el recordatorio; b) a las 7:01: recibe solo la confirmación, la reserva queda Confirmada y no se envía recordatorio.
- AC-403. Cambio de plazo después de programar. Dada R del AC-401 programada para las 7:00 del 9/12/2026, cuando Ana cambia el plazo antes de esa hora, entonces el recordatorio se envía igual a las 7:00 y: a) con plazo 1 hora, dice hora límite 9:00; b) con plazo 4 horas, dice que ya no se puede modificar ni cancelar desde el bot e incluye el teléfono 6068881234.
- AC-404. Plazos extremos. Dada una reserva de Carlos el 9/12/2026 a las 10:00 confirmada el 7/12/2026 a las 7:00, cuando el plazo vigente al confirmar es: a) 0 horas, el recordatorio se envía el 9/12/2026 a las 9:00; b) 48 horas, se envía el 7/12/2026 a las 9:00.
- AC-405. Cancelación anula. Dada R del AC-401, cuando el 8/12/2026 a las 15:00 se confirma su cancelación, entonces el 9/12/2026 a las 7:00 no se envía recordatorio: a) si cancela Carlos, no recibe nada más que el resultado de SPEC-004; b) si cancela Ana, Carlos solo recibe el aviso de cancelación de SPEC-004 BR-305.
- AC-406. Modificación antes del recordatorio. Dada R del AC-401, cuando Carlos confirma: a) el 8/12/2026 a las 15:00 el cambio a jueves 10/12/2026 a las 14:00, entonces no hay recordatorio el 9/12/2026 a las 7:00 y recibe uno solo el 10/12/2026 a las 11:00 con la hora nueva; b) el 8/12/2026 a las 13:30 el cambio al 8/12/2026 a las 16:00 (M = 13:00 ya pasó), entonces la modificación se aplica y no hay recordatorio.
- AC-407. Modificación después del recordatorio. Dada R del AC-401 con el recordatorio enviado el 9/12/2026 a las 7:00, cuando Carlos confirma a las 7:30 el cambio al 10/12/2026 a las 14:00, entonces la modificación se aplica y no recibe ningún otro recordatorio.
- AC-408. No entregado. Dado que Carlos bloqueó el bot, cuando llega M de R, entonces el envío falla, no se reintenta, R sigue Confirmada y nadie recibe aviso.
- AC-409. Solo reservas Confirmadas. Dada R del AC-401 que al llegar M ya no está Confirmada (por ejemplo, cancelada en el mismo instante del ejemplo de AC-410), cuando llega M, entonces no se envía recordatorio.
- AC-410. Simultaneidad con cancelación. Dada R del AC-401, cuando Carlos confirma la cancelación el 9/12/2026 a las 7:00, al mismo tiempo que el envío del recordatorio, entonces ocurre una sola de estas dos cosas: el recordatorio se envía y luego R queda Cancelada, o R queda Cancelada y no se envía; nunca se envía después de registrada la cancelación.
- AC-411. Un solo recordatorio por reserva. Dada R del AC-401, cuando Carlos la modifica dos veces antes de M (al 10/12/2026 14:00 y luego al 11/12/2026 9:00), o confirma una modificación al mismo tiempo que se envía el recordatorio, entonces recibe a lo sumo un recordatorio en total, y en el primer caso solo el de las 9:00 del 11/12/2026 (enviado a las 6:00).
Datos para AC-412 a AC-418: ahora martes 15/12/2026 a las 12:00. Tarifas: Lavado básico Automóvil 30000, Lavado básico Moto 15000, Polichado Automóvil 80000. Reservas de A (60 minutos): R9 30/11 9:00 Lavado básico Automóvil Finalizada; R1 1/12 9:00 Lavado básico Automóvil Finalizada; R2 2/12 10:00 Lavado básico Moto Finalizada; R3 3/12 11:00 Polichado Automóvil No asistió; R4 4/12 9:00 Lavado básico Automóvil Cancelada por el cliente; R5 4/12 10:00 Polichado Automóvil Cancelada por el lavadero; R6 14/12 9:00 Lavado básico Automóvil Confirmada sin registro; R7 15/12 11:30 Lavado básico Automóvil En atención; R8 18/12 9:00 Polichado Automóvil Confirmada. En B, una Finalizada el 2/12.
- AC-412. Estados con el mes actual. Cuando Ana envía el comando de estados sin fechas, entonces recibe el rango 01/12/2026 a 31/12/2026 y: Confirmada 1, Confirmada sin atención registrada 1, En atención 1, Finalizada 2, No asistió 1, Cancelada por el cliente 1, Cancelada por el lavadero 1, total Canceladas 2; no cuenta R9 ni la de B, y no muestra nombres ni teléfonos.
- AC-413. Rango explícito con bordes. Cuando Ana envía el comando de estados con "30/11/2026 01/12/2026", entonces Finalizada 2 (R9 y R1) y los demás estados en 0.
- AC-414. Rango inválido o vacío. Cuando Ana envía un comando con: a) "31/12/2026 01/12/2026": se rechaza indicando que la fecha inicial es posterior a la final; b) "32/12/2026 31/12/2026": se rechaza indicando fecha mal escrita; c) solo "01/12/2026": se rechaza indicando que faltan las dos fechas; d) "05/01/2027 06/01/2027" en estados, ingresos o servicios: responde "no hay reservas en el rango" con esas fechas.
- AC-415. Valor de servicios finalizados. Dado que Ana cambió Lavado básico Automóvil a 35000 el 10/12/2026, cuando envía el comando de ingresos sin fechas, entonces recibe "Valor de servicios finalizados (informativo)": 45000 pesos (R1 30000 y R2 15000), sin contar R3, R6, R7, R8 ni las Canceladas, y sin desglose.
- AC-416. Servicios más pedidos. Dado que Ana desactivó Polichado el 10/12/2026, cuando envía el comando de servicios: a) sin fechas, entonces recibe Lavado básico 4 (R1, R2, R6, R7) y Polichado 2 (R3, R8), en ese orden; b) con "02/12/2026 03/12/2026", recibe Lavado básico 1 y Polichado 1, en ese orden alfabético.
- AC-417. Ocupación por día. Cuando Ana envía el comando de ocupación con "03/12/2026 05/12/2026", entonces recibe tres líneas en orden: 03/12/2026 6 % (1 hora de 18, incluye la No asistió), 04/12/2026 0 % (solo Canceladas), 05/12/2026 cerrado (sábado).
- AC-418. Configuración vigente al consultar. Dado que Ana desactivó P2 el 10/12/2026, cuando consulta la ocupación con "01/12/2026 01/12/2026", entonces recibe 01/12/2026 11 % (1 hora de 9 horas disponibles con 1 puesto Activo).
- AC-419. Redondeo. Dado un lavadero con el martes de 8:00 a 16:00 y un solo puesto Activo, y una reserva de 60 minutos ese martes, cuando su administrador consulta la ocupación de ese día, entonces recibe 13 % (12,5 % redondeado hacia arriba).
- AC-420. Más de 100 %. Dado que el 1/12/2026 había 2 reservas de 60 minutos a las 9:00 y desde el 10/12/2026 A tiene un solo puesto Activo y atiende ese día de 8:00 a 9:30, cuando Ana consulta la ocupación del 1/12/2026, entonces recibe 133 % (2 horas de 1,5), según la limitación aceptada.
- AC-421. Reserva modificada entre meses. Dada una reserva de Carlos del 30/11/2026 que se modificó al 2/12/2026, cuando Ana consulta estados de diciembre y de noviembre, entonces cuenta en diciembre y no en noviembre.
- AC-422. Solo texto. Cuando Ana consulta cualquiera de los cuatro reportes, entonces recibe un mensaje de texto, sin archivos adjuntos ni gráficas, y ningún comando ofrece exportar.

### 12. Dependencias
- Identificación, roles, elección de lavadero y rol, y menús por rol (SPEC-001 aprobada).
- Configuración del lavadero: plazo, horario, puestos, servicios, tarifas, dirección y teléfono de contacto (SPEC-002 aprobada).
- Creación y confirmación de reservas (SPEC-003 aprobada).
- Cancelación, modificación, estados, precio guardado y quién canceló (SPEC-004 aprobada).
- Entrega de mensajes por Telegram.

### 13. Restricciones
- El backend verifica usuario, rol y lavadero en cada consulta (contexto 3.2 y 3.3).
- Separación por lavadero y protección de datos personales (contexto 3.3).
- Zona horaria America/Bogota (SPEC-003 DEC-202).
- Sin contabilidad, facturación ni pagos (contexto 3.9).
- Plazo del proyecto: notificaciones y reportes van después del núcleo (contexto 3.8).

Limitaciones aceptadas
- La ocupación de días pasados usa la configuración vigente al consultar y puede no reflejar la de ese día, incluso pasar de 100 % (DEC-411).
- Si el administrador cambia el plazo, los recordatorios ya programados no se mueven; solo se ajusta la hora límite del mensaje (DEC-401, DEC-404).
- Un recordatorio que no se entrega no se reintenta (DEC-400).

### 14. Fuera de alcance
- Más de un recordatorio por reserva, momentos de recordatorio configurables por lavadero y reintentos (DEC-400, DEC-403).
- Avisos al administrador o al operario (DEC-405).
- Confirmaciones y aviso de cancelación por el administrador, ya cubiertos en SPEC-003 y SPEC-004.
- Exportar a archivos, gráficas y reportes para el operario o el cliente (DEC-407).
- Contabilidad, facturación y pagos (contexto 3.9).
- Usar el historial de cambios de configuración para calcular la ocupación (DEC-411).
- Texto exacto de los comandos, mecanismo de programación y envío de recordatorios, control de concurrencia y tecnología (tema de arquitectura).

### 15. Preguntas abiertas
- OPEN-Q-400: Respondida (DEC-400, precisada por DEC-401).
- OPEN-Q-401: Respondida (DEC-402).
- OPEN-Q-402: Respondida (DEC-403).
- OPEN-Q-403: Respondida (DEC-404).
- OPEN-Q-404: Respondida (DEC-408).
- OPEN-Q-405: Respondida (DEC-409).
- OPEN-Q-406: Respondida (DEC-410).
- OPEN-Q-407: Respondida (DEC-411, precisada por DEC-414).
- OPEN-Q-408: Respondida (DEC-412).
- OPEN-Q-409: Respondida (DEC-413).
- OPEN-Q-410: Pendiente (no crítica).

### 16. Trazabilidad
- HU-400: RF-400, RF-401; BR-400, BR-401, BR-403, BR-404, BR-405; CL-400, CL-401, CL-404, CL-406; AC-401, AC-402, AC-403, AC-404, AC-408, AC-409.
- HU-401: RF-402; BR-402; CL-402, CL-403, CL-405; AC-405, AC-406, AC-407, AC-410, AC-411.
- HU-402: RF-403, RF-407, RF-408; BR-406, BR-407, BR-408, BR-412; CL-407; AC-400, AC-412, AC-413, AC-414, AC-421, AC-422.
- HU-403: RF-404, RF-405, RF-407, RF-408; BR-406, BR-407, BR-409, BR-410, BR-412; CL-410, CL-411; AC-400, AC-415, AC-416, AC-422.
- HU-404: RF-406, RF-407, RF-408; BR-406, BR-407, BR-411, BR-412; CL-408, CL-409; AC-400, AC-417, AC-418, AC-419, AC-420, AC-422.
- RF-400: AC-401, AC-402, AC-404. RF-401: AC-401, AC-408, AC-409. RF-402: AC-405, AC-406, AC-407. RF-403: AC-412, AC-413. RF-404: AC-415. RF-405: AC-416. RF-406: AC-417 a AC-420. RF-407: AC-413, AC-414. RF-408: AC-400.
- BR-400: AC-403, AC-404. BR-401: AC-402, AC-406. BR-402: AC-405, AC-406, AC-407, AC-410, AC-411. BR-403: AC-401, AC-403. BR-404: AC-408. BR-405: AC-401, AC-405. BR-406: AC-400. BR-407: AC-412, AC-413, AC-414, AC-421. BR-408: AC-412, AC-413. BR-409: AC-415. BR-410: AC-416. BR-411: AC-417 a AC-420. BR-412: AC-422.
- CL-400: AC-402. CL-401: AC-403. CL-402: AC-407. CL-403: AC-406. CL-404: AC-404. CL-405: AC-410, AC-411. CL-406: AC-408. CL-407: AC-421. CL-408: AC-417 (el caso "sin puestos Activos" no tiene ejemplo porque un lavadero Activo siempre tiene al menos un puesto Activo, SPEC-002 DEC-113; se verifica con un lavadero En configuración en la prueba de BR-411). CL-409: AC-418, AC-420. CL-410: AC-416. CL-411: AC-415.

### 17. Historial de cambios
- Versión 1.0: creación como Candidata a partir de las decisiones del estudiante y de sus respuestas a OPEN-Q-400 a OPEN-Q-409 (DEC-400 a DEC-414). La decisión 1 original (3 h antes, plazo de 2 h) se corrigió con OPEN-Q-400 b, porque el plazo es configurable (SPEC-002 DEC-107, DEC-108). DEC-401 a DEC-404 y DEC-414 son simplificaciones del agente autorizadas por el estudiante ("opción más simple"). SPEC-006 (Reportes) se fusionó en esta SPEC por decisión del estudiante. Las preguntas OPEN-Q-400 a OPEN-Q-409 se formularon en una ejecución anterior del 2026-11-25 que no generó archivo.

## Verificación
- Completitud: cumple. Revisé las 17 secciones; 5 HU (máximo pedido por el estudiante), 9 RF, 4 RNF, 13 BR, 12 CL y 23 AC (debajo de los límites de la regla 12); cada RF y cada BR tiene al menos un AC; los estados del recordatorio están en la sección 7.
- Consistencia interna: cumple. Comparé BR-400 a BR-403 con RF-400 a RF-402, el flujo 1 a 3, A1 a A4, CL-400 a CL-405 y AC-401 a AC-411: todos usan M = inicio - (plazo al confirmar + 1 h), borde incluido, y hora límite con el plazo al enviar. Comparé BR-407 a BR-411 con AC-412 a AC-421: los números de los ejemplos cuadran (45000; 4 y 2; 6 %, 11 %, 13 %, 133 %).
- Consistencia con el contexto: cumple. DEC-400 respeta el plazo configurable de SPEC-002 DEC-107 y DEC-108 sin modificarla; DEC-401 sigue SPEC-002 DEC-111; DEC-404 usa la regla del plazo al confirmar de SPEC-004 BR-301; DEC-405 coincide con SPEC-003 DEC-212 y SPEC-004 DEC-309; DEC-409 usa los estados de SPEC-004 BR-306 y BR-304; DEC-411 sigue SPEC-004 BR-308; DEC-412 respeta el contexto 3.9; DEC-413 completa SPEC-001 BR-019.
- No ambigüedad: cumple. Definí los bordes (ahora <= M, rango inclusivo), el plazo que se usa en cada cálculo, el redondeo, los empates y los días sin porcentaje. Queda OPEN-Q-410 (tolerancia del envío), no crítica.
- Verificabilidad: cumple. Los AC usan fechas, horas, montos y porcentajes concretos; AC-401 verifica que no se envíe antes de M; la tolerancia posterior queda en OPEN-Q-410.
- Trazabilidad: cumple. Revisé la sección 16: cada HU, RF, BR y CL apunta a AC existentes; CL-408 anota cómo se prueba la rama "sin puestos Activos".
- No invención: cumple. Todo viene del contexto, de las SPEC aprobadas o de DEC-400 a DEC-414. Las simplificaciones del agente (DEC-401, DEC-402, DEC-403, DEC-404 y DEC-414) se registraron como decisiones autorizadas por la condición del estudiante a las respuestas 2 a 5; el estudiante debe confirmarlas al revisar. La dirección y el teléfono del lavadero ya existen (SPEC-001 BR-012). Los datos de los AC son ficticios.
- Delimitación: cumple. La sección 14 deja fuera exportaciones, gráficas, más recordatorios, avisos al lavadero, contabilidad y los temas técnicos para arquitectura.

## Siguiente paso
La SPEC-005 versión 1.0 está lista para revisión. Confirma el objetivo y el alcance, las reglas de negocio, los criterios de aceptación críticos, las restricciones y lo que está fuera de alcance. Confirma también las simplificaciones DEC-401, DEC-402, DEC-403, DEC-404 y DEC-414, y responde, si quieres, OPEN-Q-410 (no crítica). Si la apruebas, queda congelada y lista para el Architecture Agent.
