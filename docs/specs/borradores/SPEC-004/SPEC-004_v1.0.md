# SPEC-004. Gestión y atención de reservas - Versión 1.0

Estado: Candidata (pendiente de aprobación del estudiante)
Modo: Inicial (con las respuestas del estudiante a OPEN-Q-300 a OPEN-Q-309, dadas el 2026-11-25)
Necesidad original: "SPEC-004 Gestión y atención de reservas (IDs desde 300). Alcance: 1) el cliente modifica y cancela su reserva respetando el plazo de 2 h de SPEC-002; 2) estados de la reserva y quién los cambia, incluida la reserva en curso que dejó pendiente SPEC-003; 3) agenda del operario (BR-015 de SPEC-002 y lo que ve el operario según SPEC-001); 4) historial de reservas. Incluye una HU de operario que complete la parte de BR-015 pendiente de SPEC-001/HU-006 (verifica AC-027 (a) y (b): el operario ve nombre, vehículo, servicio y hora, sin teléfono ni datos de otros lavaderos, y se conserva lo que registró un operario desvinculado)."
Base: SPEC-001 v1.4, SPEC-002 v1.1 y SPEC-003 v1.2 (Aprobadas y congeladas). No se modifican. Nota: BR-015 pertenece a SPEC-001 (no a SPEC-002); el plazo de 2 horas es el valor inicial de SPEC-002 (DEC-108).

## Análisis
- Objetivo: que el cliente cancele o cambie la hora de sus reservas dentro del plazo sin romper la regla crítica de disponibilidad, que el administrador pueda cancelar reservas de su lavadero, que el operario y el administrador consulten la agenda y registren la atención, y que el cliente consulte su historial.
- Alcance inicial: cancelación y modificación por el cliente, cancelación por el administrador, estados de la reserva y sus transiciones (incluida la reserva en curso), agenda del operario y del administrador, responsable de cada cambio (incluido el operario desvinculado), historial del cliente y opciones de menú.
- Actores: cliente, operario, administrador del lavadero, Telegram como servicio externo.
- Contexto aplicable: 2.3, 2.4, 3.2, 3.3, 3.4 (módulos 5, 6, 7 y 8), 3.5 (paso 6), 3.6, 3.7, 3.9 y 4. SPEC-001 (BR-002, BR-003, BR-005, BR-009, BR-012, BR-015, BR-018, BR-019, DEC-005, DEC-008, DEC-010, DEC-019, DEC-023, AC-027). SPEC-002 (BR-106, BR-107, BR-112, BR-113, RF-100, RF-111, DEC-105, DEC-108, DEC-111). SPEC-003 (BR-201 a BR-205, BR-207 a BR-209, BR-213, RF-205, DEC-202, DEC-207, DEC-209, DEC-212, DEC-213, DEC-216).

## Modelo de dominio
- Reserva: pertenece a un lavadero y a un cliente; ocupa un solo puesto durante [inicio, inicio + duración); guarda servicio, tipo de vehículo, duración, precio, estado y, por cada cambio, fecha, hora y responsable. Origen: SPEC-003 (modelo de dominio), DEC-300.
- Estado de la reserva: uno de Confirmada, En atención, Finalizada, No asistió o Cancelada. Origen: DEC-300.
- Cambio de estado: pertenece a una reserva; una reserva tiene varios; guarda estado nuevo, fecha, hora y responsable (usuario). Origen: contexto 3.3, DEC-307.
- Puesto: pertenece a un lavadero; una reserva ocupa uno. Origen: SPEC-002, SPEC-003 DEC-200.
- Operario: usuario con vinculación (Activa o Desvinculada) en un lavadero; no tiene reservas asignadas. Origen: SPEC-001, DEC-307.
- Cliente: usuario asociado a uno o varios lavaderos; tiene varias reservas. Origen: SPEC-001, SPEC-003.
- Lavadero: tiene teléfono de contacto obligatorio. Origen: SPEC-001 BR-012, SPEC-002 RF-100.
- Parámetro de plazo para modificar o cancelar: pertenece al lavadero; uno por lavadero. Origen: SPEC-002 BR-106.

## Contradicciones detectadas
- Ninguna con el contexto 3 ni con SPEC-001 v1.4, SPEC-002 v1.1 y SPEC-003 v1.2.
- Nota de alcance (no es contradicción): SPEC-002 DEC-105 y RF-111 dicen que las reservas que bloquean un cambio de configuración "tendrían que cancelarse o moverse (SPEC-004)". Por DEC-305 esta SPEC lo cubre solo con la cancelación por el administrador; el administrador no mueve reservas. Mover una reserva solo lo hace su cliente con la modificación (DEC-304).
- Verificación pedida por el estudiante en OPEN-Q-303: el teléfono de contacto del lavadero ya existe (SPEC-001 BR-012 y DEC-006, obligatorio, 10 dígitos; SPEC-002 RF-100 y BR-109, editable por el administrador). Por eso se muestra en el rechazo fuera de plazo y no se agrega ningún campo nuevo.

## Análisis de impacto
No aplica (modo inicial). Las decisiones DEC-300 a DEC-309 se aplicaron desde la creación.

## Preguntas de aclaración
- OPEN-Q-310. Una reserva que quedó En atención y nunca se pasa a Finalizada no aparece en el historial del cliente (DEC-308 incluye solo Finalizadas, No asistió, Canceladas y Confirmadas cuyo fin ya pasó). ¿Se incluye también En atención en el historial?
  Por qué importa: BR-312 y AC-323; hoy se anota como limitación aceptada.
  Crítica: no
  Propuesta del agente: incluir en el historial las reservas En atención cuya hora de fin ya pasó, con su estado.
  Estado: Pendiente
  Responsable: estudiante

## Especificación

### 1. Objetivo
Permitir que el cliente cancele y cambie la hora de sus reservas dentro del plazo, que el administrador cancele reservas, que el operario y el administrador consulten la agenda y registren la atención hasta finalizar el servicio, y que el cliente consulte su historial, cumpliendo siempre la regla crítica de disponibilidad (contexto 3.6), también con concurrencia.

### 2. Contexto
Esta SPEC cubre los módulos 6 (modificación y cancelación), 8 (estados, servicios realizados e historial del cliente) y la parte de la agenda del módulo 5 (contexto 3.4), y el paso 6 del flujo general (contexto 3.5). Consume las reservas creadas en SPEC-003, los parámetros de SPEC-002 y los usuarios, roles y vinculaciones de SPEC-001. Completa SPEC-001 BR-015 (lo que ve el operario y la conservación del responsable, AC-027 a y b), lo que SPEC-003 DEC-213 dejó pendiente sobre la reserva en curso y lo que SPEC-002 DEC-105 dejó pendiente sobre cancelar reservas. El backend verifica usuario, rol y lavadero en cada operación (contexto 3.2 y 3.3).
Decisiones del estudiante (todas del 2026-11-25):
- DEC-300. Estados: Confirmada, En atención, Finalizada, No asistió y Cancelada. "En curso" no es un estado; es la condición de tiempo inicio <= ahora < fin de SPEC-003. Ningún estado cambia de forma automática; una reserva Confirmada cuya hora de fin ya pasó sin registro se muestra en la agenda y en el historial como "Confirmada, sin atención registrada". Finalizada, No asistió y Cancelada son finales e irreversibles; corregir un error queda fuera de alcance. Responde a OPEN-Q-300 (acepta la propuesta).
- DEC-301. Registran la atención cualquier operario del lavadero (con el rol operario elegido) y el administrador (con el rol administrador elegido); el cliente no. Confirmada a En atención solo cuando inicio <= ahora < fin (no antes del inicio). En atención a Finalizada en cualquier momento. Confirmada a Finalizada directamente desde el inicio (si se olvidó marcar el comienzo). Confirmada a No asistió desde el inicio. No hay límite para registrar estos estados después del fin. Pasar a Finalizada o a No asistió pide confirmación; pasar a En atención no. Responde a OPEN-Q-301 (acepta la propuesta).
- DEC-302. No se libera capacidad: la reserva ocupa su puesto hasta la hora de fin aunque se finalice antes o el cliente no llegue (SPEC-003 BR-203 no se reabre). El sistema no extiende la reserva si el servicio se demora; el retraso real queda fuera de alcance. Solo Cancelada libera la capacidad de inmediato y deja de contar para el máximo de reservas activas. Responde a OPEN-Q-302 (acepta la propuesta).
- DEC-303. El cliente puede modificar o cancelar si ahora <= inicio - plazo (borde incluido, como SPEC-003 DEC-205), con el plazo vigente en el momento de la solicitud (SPEC-002 DEC-111). Con plazo 0 se permite hasta antes del inicio; una reserva que ya empezó nunca se modifica ni se cancela. Fuera de plazo se rechaza indicando el plazo, la hora límite y el teléfono de contacto del lavadero, porque ese dato ya existe (SPEC-001 BR-012, SPEC-002 RF-100); no se agregan campos. Responde a OPEN-Q-303 (acepta la propuesta con el ajuste del estudiante, verificado).
- DEC-304. El cliente solo modifica la fecha y la hora de inicio, en el mismo lavadero, con el mismo servicio y tipo de vehículo; para cambiarlos cancela y reserva de nuevo. Se conservan la duración y el precio guardados (SPEC-002 BR-112). Se valida en el orden de SPEC-003 BR-209 sin volver a contar el máximo de reservas activas (la cantidad no cambia); para la capacidad se excluye la propia reserva; se permite asignar puesto y reacomodar según SPEC-003 BR-204 y BR-205; todo o nada (si la nueva hora falla, la reserva original no cambia); si el servicio o el tipo están Inactivos se rechaza la modificación y solo se permite cancelar; antes de confirmar se muestra un resumen con la hora anterior y la nueva; no hay límite de modificaciones. Responde a OPEN-Q-304 (acepta la propuesta).
- DEC-305. El administrador cancela cualquier reserva Confirmada no iniciada de su lavadero, sin plazo, con resumen y confirmación, sin motivo obligatorio y registrando que canceló el lavadero. No mueve reservas. El operario no cancela. El cliente recibe un solo aviso de la cancelación; si no se puede entregar, no se reintenta (como SPEC-001 DEC-023). Esto cubre lo pendiente de SPEC-002 DEC-105 y RF-111 ("cancelar o mover") solo con cancelación. Responde a OPEN-Q-305 (acepta la propuesta).
- DEC-306. Agenda de una fecha elegida (por defecto hoy, pasada o futura), ordenada por hora de inicio y luego por puesto. Muestra nombre del cliente, tipo de vehículo, servicio, hora de inicio y fin, puesto y estado. El operario no ve el teléfono ni datos de otros lavaderos. El administrador ve además el teléfono del cliente (si lo dio) y el responsable de cada cambio de estado. Las Canceladas no aparecen en la agenda. Desde la agenda se registran los estados de DEC-301. Responde a OPEN-Q-306 (acepta la propuesta).
- DEC-307. No hay asignación de operario a la reserva: cualquier operario del lavadero atiende cualquier reserva; al desvincular no hay nada que reasignar, y una reserva En atención de un operario desvinculado la puede finalizar otro operario o el administrador. Cada cambio de estado guarda fecha, hora y responsable y se conserva al desvincular. Se muestra el nombre vigente del usuario, con la marca "(desvinculado)" si ya no está vinculado. Responde a OPEN-Q-307 (acepta la propuesta).
- DEC-308. El cliente consulta su historial: reservas Finalizadas, No asistió, Canceladas y Confirmadas cuya hora de fin ya pasó, de todos sus lavaderos, agrupadas por lavadero, de la más reciente a la más antigua, en páginas de 10, cada una con lavadero, servicio, tipo de vehículo, fecha, hora de inicio y fin, precio, estado y quién canceló si aplica. El administrador y el operario no consultan historiales de clientes (el administrador usa la agenda de fechas pasadas). Responde a OPEN-Q-308 (el estudiante elige la alternativa c para el administrador y la propuesta para el cliente).
- DEC-309. Cuando el cliente modifica o cancela, recibe el resultado con el resumen en la misma respuesta con la que confirma (como SPEC-003 DEC-212 y DEC-218); no se avisa al administrador ni al operario (la agenda refleja el cambio). Ajustar o anular recordatorios de una reserva modificada o cancelada queda para SPEC-005. Responde a OPEN-Q-309 (acepta la propuesta).

### 3. Alcance
- Cancelación de una reserva por su cliente dentro del plazo.
- Modificación de la fecha y la hora de una reserva por su cliente dentro del plazo, sin superposición ni sobrecupo.
- Cancelación de reservas no iniciadas por el administrador, con aviso al cliente.
- Estados de la reserva, transiciones, responsables y tratamiento de la reserva en curso.
- Agenda del operario y del administrador, y registro de la atención desde ella.
- Conservación del responsable de cada cambio, incluido el operario desvinculado.
- Historial del cliente.
- Opciones de menú de cliente, operario y administrador para estas operaciones.

### 4. Actores e historias de usuario
Actores: cliente, operario, administrador, Telegram.
- HU-300. Como cliente, quiero cancelar mi reserva dentro del plazo del lavadero, para liberar el cupo cuando no puedo asistir.
- HU-301. Como cliente, quiero cambiar la fecha y la hora de mi reserva dentro del plazo, conservando el servicio y el precio, para acomodar la cita sin perderla.
- HU-302. Como administrador, quiero cancelar una reserva no iniciada de mi lavadero y que se avise al cliente, para resolver imprevistos y poder hacer cambios de configuración que esas reservas bloquean.
- HU-303. Como operario, quiero consultar la agenda de mi lavadero con el nombre del cliente, el tipo de vehículo, el servicio, la hora, el puesto y el estado, sin ver teléfonos ni datos de otros lavaderos, para organizar mi trabajo del día. (Completa SPEC-001 BR-015 y la parte pendiente de HU-006.)
- HU-304. Como operario o administrador, quiero registrar que un vehículo está en atención, que se finalizó o que el cliente no asistió, y que quede quién lo registró aunque después se desvincule, para llevar el estado real de los servicios.
- HU-305. Como administrador, quiero consultar la agenda de mi lavadero con el teléfono del cliente y el responsable de cada cambio de estado, para supervisar la operación.
- HU-306. Como cliente, quiero consultar el historial de mis reservas pasadas y canceladas, para saber qué servicios me hicieron y cuándo.

### 5. Requisitos funcionales
- RF-300. El sistema debe permitir que el cliente, con el lavadero de la reserva y el rol cliente elegidos, cancele una reserva propia Confirmada no iniciada dentro del plazo de BR-301, con resumen y confirmación, dejándola Cancelada con efecto según BR-304. Origen: contexto 3.4 (módulo 6), DEC-303, DEC-302.
- RF-301. El sistema debe permitir que el cliente, con el lavadero de la reserva y el rol cliente elegidos, cambie la fecha y la hora de inicio de una reserva propia Confirmada no iniciada dentro del plazo, aplicando BR-302 y BR-303, con resumen de la hora anterior y la nueva y confirmación. Origen: contexto 3.4 (módulo 6) y 3.6, DEC-304.
- RF-302. El sistema debe rechazar la modificación o cancelación del cliente fuera de plazo o de una reserva ya iniciada, indicando el plazo, la hora límite y el teléfono de contacto del lavadero, sin cambiar nada. Origen: DEC-303.
- RF-303. El sistema debe permitir que el administrador cancele una reserva Confirmada no iniciada de su lavadero según BR-305 y enviar un único aviso al cliente, sin reintento. Origen: DEC-305.
- RF-304. El sistema debe permitir que el operario consulte la agenda de su lavadero para una fecha con el contenido de BR-309. Origen: SPEC-001 BR-015 y DEC-010, DEC-306.
- RF-305. El sistema debe permitir que el administrador consulte la agenda de su lavadero con el contenido de BR-309 más lo de BR-310. Origen: DEC-306, SPEC-001 DEC-010.
- RF-306. El sistema debe permitir que el operario y el administrador registren desde la agenda las transiciones de BR-307, guardando fecha, hora y responsable. Origen: contexto 2.3 y 3.5 (paso 6), DEC-301.
- RF-307. El sistema debe permitir que el cliente consulte su historial con el contenido, orden y paginación de BR-312. Origen: contexto 3.4 (módulo 8), DEC-308.
- RF-308. El sistema debe verificar en el backend, en cada operación de esta SPEC, el usuario, su rol, el lavadero sobre el que actúa y su lavadero y rol elegidos; rechazar con el mensaje de SPEC-001 BR-002 la operación no autorizada, sin cambios; y registrar fecha, hora y responsable de cada cancelación, modificación y cambio de estado. Origen: contexto 3.2 y 3.3, SPEC-001 BR-002, BR-009, BR-018.
- RF-309. El sistema debe mostrar las opciones según el lavadero y rol elegidos: cliente, modificar y cancelar sus reservas activas de ese lavadero y consultar su historial; operario, agenda y registro de atención; administrador, agenda, registro de atención y cancelar reservas. Ningún rol tiene opción de mover reservas de otros ni de historial de clientes (completa SPEC-001 BR-019 y SPEC-003 RF-211). Origen: SPEC-001 BR-019, DEC-305, DEC-306, DEC-308.
- RF-310. El sistema debe enviar al cliente el resultado de su modificación o cancelación con el resumen en la misma respuesta con la que confirma, sin avisar al administrador ni al operario. Origen: DEC-309.

### 6. Requisitos no funcionales
- RNF-300. Integridad ante concurrencia. Modificaciones, reservas nuevas, cancelaciones, desactivación de puestos y cambios de estado que llegan al mismo tiempo no producen superposición, sobrecupo, ocupación de dos intervalos por una misma reserva ni dos transiciones sobre la misma reserva. Se verifica con: AC-325 a AC-330. Origen: contexto 3.6 y 3.3.
- RNF-301. Seguridad. Ninguna operación se ejecuta si el backend no la autoriza, aunque llegue sin pasar por los menús del bot. Se verifica con: AC-300. Origen: contexto 3.2.
- RNF-302. Privacidad. El operario nunca ve el teléfono del cliente ni datos de otros lavaderos; un cliente solo ve sus reservas. Se verifica con: AC-300, AC-316 y AC-323. Origen: contexto 3.3, SPEC-001 BR-015.
- RNF-303. Usabilidad. Mensajes en español que indican el resultado y el motivo del rechazo; las operaciones de BR-313 muestran un resumen antes de confirmar. Se verifica con: AC-303, AC-305, AC-306 y AC-310. Origen: contexto 1 y 3.3.

### 7. Reglas de negocio
- BR-300. Permisos por operación en el lavadero A: modificar y cancelar una reserva de A solo su cliente, con A y el rol cliente elegidos; consultar su historial solo el cliente sobre sus propias reservas, con el rol cliente elegido; consultar la agenda de A y registrar la atención solo el operario de A con vinculación Activa (con A y el rol operario elegidos) y el administrador de A (con A y el rol administrador elegidos); cancelar como lavadero solo el administrador de A con A y el rol administrador elegidos. Cualquier otro usuario o rol (incluidos usuarios de otros lavaderos, el operario desvinculado y el administrador con otro rol elegido) queda rechazado con el mensaje de SPEC-001 BR-002, sin cambios ni datos ajenos. Origen: contexto 2.3, 3.2 y 3.3, SPEC-001 BR-002, BR-003, BR-009, BR-018, DEC-301, DEC-305, DEC-308.
- BR-301. Plazo del cliente: puede modificar o cancelar si la reserva está Confirmada, ahora < inicio y ahora <= inicio - plazo (borde incluido), con el plazo del lavadero vigente al confirmar la operación. Fuera de esto se rechaza indicando el plazo, la hora límite (inicio - plazo) y el teléfono de contacto del lavadero. Origen: DEC-303, SPEC-002 BR-106, DEC-111.
- BR-302. La modificación solo cambia la fecha y la hora de inicio; lavadero, servicio y tipo de vehículo no cambian, y se conservan la duración y el precio guardados (fin nuevo = inicio nuevo + duración guardada). Si el servicio o el tipo están Inactivos, la modificación se rechaza indicando que solo puede cancelar. No hay límite de modificaciones. Origen: DEC-304, SPEC-002 BR-112, BR-113.
- BR-303. Validación de la modificación, definitiva al confirmar: 1) permisos y plazo (BR-300, BR-301); 2) oferta, franja, horario, anticipación y horizonte de la hora nueva (SPEC-003 BR-201, BR-202, BR-207); 3) solicitud repetida (SPEC-003 BR-209: si la hora nueva coincide con una reserva activa idéntica del cliente, incluida la misma reserva, "ya tienes esa reserva"); 4) el máximo de reservas activas no se vuelve a contar; 5) capacidad (SPEC-003 BR-203 a BR-205) sin contar el intervalo actual de la propia reserva, con asignación de puesto y reacomodo. Todo o nada: si algo falla, la reserva conserva su hora y su puesto; si falla por cupo, se informa como SPEC-003 RF-205. Origen: DEC-304, contexto 3.6.
- BR-304. Una reserva Cancelada libera su capacidad de inmediato, deja de contar para el máximo de reservas activas y para los cambios de configuración (SPEC-002 BR-107), y guarda fecha, hora, responsable y quién canceló (cliente o lavadero). Origen: DEC-302, DEC-305, SPEC-003 BR-208.
- BR-305. El administrador cancela reservas Confirmadas no iniciadas (ahora < inicio) de su lavadero sin aplicar el plazo, con resumen y confirmación y sin motivo obligatorio. No existe operación para que el administrador mueva una reserva ni para que el operario cancele. Esta cancelación es la única forma con que esta SPEC atiende lo pendiente de SPEC-002 DEC-105 y RF-111 ("cancelar o mover"): el administrador cancela; mover queda solo en manos del cliente (BR-302). El cliente recibe un único aviso; si no se entrega, no se reintenta y la cancelación se mantiene. Origen: DEC-305, SPEC-001 DEC-023.
- BR-306. Estados: Confirmada (inicial, SPEC-003), En atención, Finalizada, No asistió y Cancelada. "En curso" es la condición de tiempo inicio <= ahora < fin y no es un estado. Ningún estado cambia de forma automática; una Confirmada con fin <= ahora se muestra como "Confirmada, sin atención registrada". Finalizada, No asistió y Cancelada son finales e irreversibles. Origen: DEC-300, SPEC-003 DEC-213.
- BR-307. Transiciones permitidas (las demás se rechazan indicando el estado actual): Confirmada a Cancelada (BR-301, BR-305); Confirmada a En atención si inicio <= ahora < fin, sin confirmación; Confirmada a Finalizada y Confirmada a No asistió si ahora >= inicio, con confirmación; En atención a Finalizada en cualquier momento, con confirmación. No hay límite para registrar después del fin. Las provocan el operario o el administrador, salvo Cancelada. Origen: DEC-301, DEC-300.
- BR-308. Toda reserva no Cancelada ocupa su puesto durante [inicio, fin) cualquiera sea su estado, aunque se finalice antes o el cliente no llegue; para SPEC-003 BR-203 y BR-206 cuenta como en curso mientras inicio <= ahora < fin. El sistema no extiende la reserva si el servicio se demora. Origen: DEC-302, SPEC-003 BR-203.
- BR-309. Agenda (operario y administrador): reservas no Canceladas del lavadero en la fecha elegida (por defecto hoy; puede ser pasada o futura), ordenadas por hora de inicio y luego por puesto, cada una con nombre del cliente, tipo de vehículo, servicio, hora de inicio y fin, puesto y estado. El operario no ve el teléfono del cliente ni datos de otros lavaderos. Origen: SPEC-001 BR-015 (viñeta 1) y DEC-010, SPEC-003 DEC-207, DEC-306.
- BR-310. La agenda del administrador muestra además el teléfono del cliente, si lo dio, y el responsable (nombre según BR-311), fecha y hora de cada cambio de estado. Origen: DEC-306, SPEC-001 DEC-010.
- BR-311. Las reservas no se asignan a operarios: cualquier operario Activo del lavadero registra la atención de cualquier reserva. Cada cambio de estado conserva su responsable aunque el operario se desvincule; se muestra el nombre vigente del usuario con la marca "(desvinculado)" si ya no tiene vinculación Activa. Una reserva En atención de un operario desvinculado la finaliza otro operario o el administrador. Origen: SPEC-001 BR-015 (viñeta 2), DEC-008, DEC-005, DEC-307.
- BR-312. Historial del cliente: sus reservas Finalizadas, No asistió, Canceladas y Confirmadas con fin <= ahora, de todos sus lavaderos, agrupadas por lavadero, de la más reciente a la más antigua por fecha y hora de inicio, en páginas de 10, cada una con lavadero, servicio, tipo de vehículo, fecha, hora de inicio y fin, precio, estado y quién canceló si aplica. Solo las propias. El administrador y el operario no consultan historiales de clientes. Origen: DEC-308, SPEC-001 BR-003.
- BR-313. Piden resumen y confirmación explícita: cancelar (cliente o administrador), modificar (resumen con hora anterior y nueva), pasar a Finalizada y pasar a No asistió. Si no confirma o cancela, nada cambia; un formulario con 30 minutos sin respuesta se descarta (a los 29 todavía continúa). El cliente recibe el resultado en la misma respuesta con la que confirma; no se avisa al administrador ni al operario de lo que hace el cliente; los recordatorios son de SPEC-005. Origen: contexto 3.3, DEC-301, DEC-304, DEC-305, DEC-309, SPEC-001 BR-005, SPEC-003 DEC-216.
- BR-314. Operaciones simultáneas: la modificación cumple la regla crítica de disponibilidad también cuando coincide con reservas nuevas, otras modificaciones o la desactivación de un puesto; sobre una misma reserva solo se aplica una operación (cancelación, modificación o transición) y las demás se rechazan informando el estado actual. Todas las fechas y horas se evalúan y muestran en America/Bogota. Origen: contexto 3.6 y 3.3, SPEC-003 DEC-202.

Estados
- Confirmada: estado inicial (SPEC-003). Una modificación la deja Confirmada con la nueva hora.
- Confirmada a Cancelada: el cliente (BR-301) o el administrador (BR-305), antes del inicio, con confirmación. Final.
- Confirmada a En atención: operario o administrador, inicio <= ahora < fin, sin confirmación.
- Confirmada a Finalizada: operario o administrador, ahora >= inicio, con confirmación. Final.
- Confirmada a No asistió: operario o administrador, ahora >= inicio, con confirmación. Final.
- En atención a Finalizada: operario o administrador, en cualquier momento, con confirmación. Final.
- No existen transiciones automáticas ni de salida de Finalizada, No asistió o Cancelada. "En curso" y "Confirmada, sin atención registrada" son condiciones de tiempo, no estados.

### 8. Flujo principal
Cancelación o modificación por el cliente:
1. El cliente, con el lavadero de la reserva y el rol cliente elegidos, elige una de sus reservas activas de ese lavadero; el backend verifica permisos (RF-308, BR-300).
2. Elige cancelar o modificar; si modifica, elige fecha y hora entre las disponibles para el mismo servicio y tipo (SPEC-003 RF-200, RF-201).
3. El sistema muestra el resumen (reserva a cancelar, o hora anterior y nueva con la misma duración y precio) y pide confirmación (BR-313).
4. Al confirmar, el sistema valida en el orden de BR-303 (o BR-301 si cancela) y aplica la operación todo o nada (RF-300, RF-301).
5. El sistema responde al cliente con el resultado y el resumen y registra fecha, hora y responsable (RF-310, RF-308).
Atención:
6. El operario o el administrador consulta la agenda de la fecha (RF-304, RF-305).
7. Desde la agenda registra En atención, Finalizada o No asistió según BR-307; el sistema guarda fecha, hora y responsable (RF-306).

### 9. Flujos alternativos y de excepción
- A1. El administrador cancela una reserva no iniciada: resumen, confirmación, Cancelada y un aviso al cliente (RF-303, BR-305).
- A2. El administrador cancela reservas que bloquean un cambio de configuración de SPEC-002 y luego repite el cambio (BR-305).
- A3. El cliente consulta su historial (RF-307).
- A4. Se registra Finalizada sin haber marcado En atención, o se registra el estado de una reserva de días anteriores (BR-307).
- A5. Otro operario o el administrador finaliza una reserva En atención de un operario desvinculado (BR-311).
- E1. Usuario o rol no autorizado: mensaje de SPEC-001 BR-002, sin cambios (BR-300).
- E2. Fuera de plazo o reserva ya iniciada: rechazo con plazo, hora límite y teléfono de contacto del lavadero (RF-302, BR-301).
- E3. Hora nueva inválida (franja, horario, anticipación, horizonte), servicio o tipo Inactivo, o solicitud repetida: rechazo con el motivo; la reserva no cambia (BR-302, BR-303).
- E4. Sin cupo para la hora nueva: aviso como SPEC-003 RF-205; la reserva conserva su hora y su puesto (BR-303).
- E5. Transición no permitida o fuera de su momento: rechazo indicando el estado actual o la condición (BR-307).
- E6. El usuario no confirma, cancela o deja 30 minutos el formulario: nada cambia (BR-313).
- E7. El aviso al cliente de una cancelación del administrador no se entrega: la cancelación se mantiene y no se reintenta (BR-305).
- E8. Dos operaciones simultáneas sobre la misma reserva: solo se aplica una (BR-314).

### 10. Casos límite
- CL-300. Solicitud del cliente exactamente en inicio - plazo: se permite; un minuto después, se rechaza. Con plazo 0, un minuto antes del inicio se permite y en el inicio se rechaza. Origen: DEC-303.
- CL-301. El administrador cambia el plazo entre la creación y la solicitud: se aplica el plazo vigente al confirmar. Origen: DEC-303, SPEC-002 DEC-111.
- CL-302. Modificar a una hora que se cruza con el intervalo actual de la misma reserva cuando no hay otro puesto libre: se acepta, porque la propia reserva no cuenta. Origen: DEC-304.
- CL-303. La hora nueva no tiene cupo: se rechaza y la reserva conserva su hora y su puesto. Origen: DEC-304.
- CL-304. Un cliente con más reservas activas que el nuevo máximo (SPEC-002 CL-108) modifica una: se acepta. Origen: DEC-304, SPEC-002 DEC-111.
- CL-305. El servicio o el tipo de vehículo de la reserva fue desactivado: no se puede modificar, sí cancelar. Origen: DEC-304, SPEC-002 BR-113.
- CL-306. Modificar a la misma hora que ya tiene, o a una hora idéntica a otra reserva activa del cliente: "ya tienes esa reserva", sin cambios. Origen: DEC-304, SPEC-003 BR-209.
- CL-307. Se finaliza antes del fin o se marca No asistió: el puesto sigue ocupado hasta el fin. Origen: DEC-302.
- CL-308. Reserva cuya hora de fin pasó sin registro: sigue Confirmada, se muestra "sin atención registrada" y se puede registrar después sin límite. Origen: DEC-300, DEC-301.
- CL-309. Operario desvinculado con registros previos o con una reserva En atención: los registros conservan su nombre vigente con "(desvinculado)"; otro operario o el administrador finaliza. Origen: DEC-307, SPEC-001 DEC-008.
- CL-310. Aviso al cliente de una cancelación del administrador que no se entrega: la cancelación se mantiene, sin reintento. Origen: DEC-305.
- CL-311. Una modificación y una reserva nueva, dos modificaciones, una modificación con reacomodo y otra reserva, o una modificación y la desactivación de un puesto llegan al mismo tiempo por la última capacidad: solo se acepta lo que no supere los puestos Activos. Origen: contexto 3.6.
- CL-312. Sobre la misma reserva llegan a la vez dos cancelaciones, una cancelación y una modificación, o dos transiciones de estado: se aplica solo una. Origen: contexto 3.3, DEC-300.

### 11. Criterios de aceptación
Conteo: 31 AC. 27 están dentro del límite de 30 de la regla 12 (AC-300 a AC-326, incluidos AC-325 y AC-326, de concurrencia sobre la misma reserva, que no son de disponibilidad). 4 son de concurrencia de disponibilidad del contexto 3.6 (AC-327 a AC-330) y son excepción a ese límite. Cada AC tiene Dado, Cuando y Entonces; los ejemplos con letra se prueban por separado. Salvo que se diga otra cosa: lavadero A Activo, de lunes a viernes de 8:00 a 17:00, intervalo de 30 minutos, anticipación 1 hora, horizonte 30 días, plazo 2 horas, máximo 3 reservas, puestos P1 y P2 (en ese orden de creación), servicios de 60 minutos, ahora a las 7:00 del lunes 7 de diciembre de 2026, hora de Bogotá; administradora Ana, operarios Beto y Carla, cliente Carlos (teléfono 3001234567) y cliente Diana (sin teléfono). Todo rechazo indica el motivo y no cambia nada.
- AC-300. Rechazo por permisos y menú. Dada la reserva R de Carlos en A, cuando alguien intenta una operación de esta SPEC por el bot o directamente en el backend, entonces solo se permite según BR-300 y el resto se rechaza con el mensaje de SPEC-001 BR-002, sin cambios y sin datos de R ni de A. Ejemplos: a) Diana intenta cancelar o modificar R; b) Carlos con el lavadero B elegido intenta cancelar R; c) Beto intenta cancelar o modificar R; d) un cliente de A o una persona sin rol intenta consultar la agenda de A o registrar la atención de R; e) el operario o el administrador de B intenta consultar la agenda de A o registrar la atención de R; f) Ana con el rol cliente elegido intenta cancelar R como lavadero: rechazado indicando que requiere el rol administrador; g) Ana o Beto envían al backend una consulta del historial de Carlos o una solicitud de mover R: rechazada; h) con el rol cliente el menú muestra modificar, cancelar e historial; con el rol operario, agenda; con el rol administrador, agenda y cancelar; ningún menú muestra mover reservas ni historial de clientes.
- AC-301. Cancelación por el cliente. Dada R de Carlos el 9/12/2026 de 10:00 a 11:00 y ahora el 8/12/2026 a las 15:00, cuando Carlos elige cancelar R, ve el resumen y confirma, entonces R queda Cancelada con fecha, hora, responsable Carlos y "canceló el cliente"; en la misma respuesta recibe el resultado con el resumen; Ana y Beto no reciben aviso; R ya no aparece en "Mis reservas activas" y aparece en su historial.
- AC-302. La cancelación libera capacidad y máximo. Ejemplos: a) Dados 2 reservas el 9/12/2026 de 9:00 a 10:00 en P1 y P2 (una de Carlos), cuando Carlos cancela la suya, entonces otro cliente que consulta ese día ve las 9:00 disponibles y puede reservar. b) Dado Carlos con 3 reservas activas en A (máximo 3), cuando cancela una, entonces puede crear otra en A.
- AC-303. Bordes del plazo. Dada R el 9/12/2026 a las 10:00 y plazo 2 horas, cuando Carlos confirma cancelar o modificar, entonces: a) ahora 9/12/2026 8:00: se permite; b) ahora 8:01: se rechaza indicando el plazo de 2 horas, la hora límite (9/12/2026 8:00) y el teléfono de contacto del lavadero, y R sigue Confirmada; c) igual que b) para una modificación; d) con plazo 0: a las 9:59 se permite y a las 10:00 se rechaza porque la reserva ya empezó.
- AC-304. Plazo vigente. Dada R creada el 7/12/2026 con plazo 2 horas para el 9/12/2026 a las 10:00, cuando Ana cambia el plazo y luego Carlos confirma cancelar, entonces: a) plazo 4 horas y ahora 9/12/2026 7:00: se rechaza (hora límite 6:00); b) plazo 1 hora y ahora 9/12/2026 8:30: se permite.
- AC-305. Sin confirmar o abandono. Ejemplos: a) Carlos ve el resumen de cancelación y cancela: R sigue Confirmada; b) ve el resumen de modificación y no confirma: R conserva hora y puesto; c) el bot mostró un resumen a las 10:00 y Carlos responde a las 10:29 y confirma: se aplica; responde a las 10:30: se descarta y no cambia nada; d) Ana ve el resumen de cancelación y no confirma: R sigue Confirmada; e) Beto pide pasar R a Finalizada o a No asistió y no confirma: el estado no cambia.
- AC-306. Modificación exitosa. Dada R de Carlos el 9/12/2026 de 10:00 a 11:00 (60 minutos, 30000 pesos) y otra reserva el 9/12/2026 de 10:00 a 11:00 que ocupan P1 y P2, cuando Carlos elige el 10/12/2026 a las 14:00, ve el resumen con "9/12/2026 10:00 a 11:00" y "10/12/2026 14:00 a 15:00", misma duración y precio, y confirma, entonces R queda Confirmada de 14:00 a 15:00 el 10/12/2026 con 30000 pesos, Carlos sigue con el mismo número de reservas activas, recibe el resultado en la misma respuesta, no se avisa a Ana ni a Beto, se registran fecha, hora y responsable, y otro cliente ya ve las 10:00 del 9/12/2026 disponibles.
- AC-307. Duración y precio guardados. Dada R creada con 45 minutos y 30000 pesos, cuando Ana cambia ese servicio a 60 minutos y 35000 pesos y Carlos modifica R al 10/12/2026 a las 9:00, entonces R queda de 9:00 a 9:45 con 30000 pesos.
- AC-308. Sin cupo, todo o nada. Dado el 10/12/2026 de 14:00 a 15:00 con P1 y P2 ocupados por otros clientes, cuando Carlos intenta modificar R (9/12/2026 10:00, en P1) a esa hora, entonces se rechaza por cupo agotado con las horas libres actualizadas de esa fecha y servicio (SPEC-003 RF-205), y R sigue el 9/12/2026 a las 10:00 en P1.
- AC-309. La propia reserva no cuenta. Dado un lavadero con un solo puesto Activo y R de 10:00 a 11:00 el 9/12/2026 como única reserva, cuando Carlos la modifica a las 10:30 del mismo día, entonces se acepta y R queda de 10:30 a 11:30.
- AC-310. Validación de la hora nueva. Dada R el 9/12/2026 a las 10:00, cuando Carlos confirma una hora nueva, entonces se rechaza con el motivo y R no cambia en estos ejemplos: a) 9/12/2026 8:15: no es una franja válida; b) 9/12/2026 16:30: terminaría después del cierre; c) domingo 13/12/2026 8:00: el lavadero no atiende; d) ahora 8/12/2026 15:00 y nueva hora 8/12/2026 15:30: no cumple la anticipación de 1 hora; e) ahora 7/12/2026 8:00 y nueva hora 6/1/2027 8:30: supera el horizonte de 30 días; f) el servicio de R está Inactivo: "el servicio ya no está disponible; solo puedes cancelar la reserva", y la cancelación sí se permite; g) la misma hora 9/12/2026 10:00, o una hora idéntica a otra reserva activa de Carlos con el mismo servicio y tipo: "ya tienes esa reserva".
- AC-311. El máximo no se recuenta. Dado Carlos con 3 reservas activas en A y el máximo cambiado a 2 por Ana, cuando Carlos modifica una de ellas a una hora con cupo, entonces se acepta y sigue con 3; una reserva nueva en A se rechaza por el máximo (SPEC-003).
- AC-312. Reacomodo al modificar. Dados el 10/12/2026 P1 con R1 de 10:00 a 11:00 y P2 con R2 de 11:00 a 12:00 (futuras) y R3 de Carlos el 11/12/2026 a las 9:00, cuando Carlos modifica R3 al 10/12/2026 a las 10:30, entonces R2 pasa a P1, R3 queda en P2 de 10:30 a 11:30, ninguna se superpone y al dueño de R2 no se le avisa.
- AC-313. Reserva iniciada. Dada R el 9/12/2026 de 10:00 a 11:00 y ahora 10:30, cuando Carlos intenta cancelarla o modificarla, o Ana intenta cancelarla, estando Confirmada o En atención, entonces se rechaza indicando que la reserva ya empezó.
- AC-314. Cancelación por el administrador. Dada R el 9/12/2026 a las 10:00 y ahora 9:30 (fuera del plazo del cliente), cuando Ana, con A y el rol administrador elegidos, elige cancelar R, ve el resumen y confirma, entonces R queda Cancelada con responsable Ana y "canceló el lavadero", las 10:00 quedan libres y Carlos recibe un aviso de que el lavadero canceló su reserva del 9/12/2026 a las 10:00. Ejemplo b) si el aviso no se puede entregar, R sigue Cancelada y el aviso no se reintenta.
- AC-315. Cancelar para destrabar una configuración (SPEC-002 DEC-105 y RF-111). Dado A con P1 y P2 y dos reservas futuras el 7/12/2026 de 9:00 a 10:00 y de 9:30 a 10:30, cuando Ana pide desactivar P2, entonces se rechaza informando 1 reserva y listando las 2 (SPEC-002 AC-109 a); cuando Ana cancela la reserva de 9:30 y vuelve a pedir desactivar P2 y confirma, entonces P2 queda Inactivo y la reserva de 9:00 queda en P1. En ningún paso existe la opción de mover la reserva.
- AC-316. Agenda del operario (cubre SPEC-001 AC-027 ejemplo a). Dado el 9/12/2026 en A: R1 de Carlos, Automóvil, Lavado básico, 9:00 a 10:00 en P1; R2 de Diana, Moto, Polichado, 9:00 a 10:00 en P2; R3 de Carlos de 10:00 a 11:00 en P1; R4 Cancelada a las 11:00; y reservas del lavadero B ese día; cuando Beto, con A y el rol operario elegidos, consulta la agenda del 9/12/2026, entonces ve R1, R2 y R3 en ese orden, cada una con nombre del cliente, tipo de vehículo, servicio, hora de inicio y fin, puesto y estado; no ve el teléfono de Carlos, no ve R4 y no ve nada de B. Ejemplos: b) sin elegir fecha, con ahora el 9/12/2026, ve la agenda de ese día; c) puede consultar el 7/12/2026 y el 10/12/2026.
- AC-317. Agenda del administrador. Dado el escenario de AC-316 con R1 pasada a En atención por Beto a las 9:00, cuando Ana consulta la agenda del 9/12/2026, entonces ve lo mismo que Beto más el teléfono 3001234567 en R1 y R3, ningún teléfono en R2 (Diana no lo dio) y en R1 "En atención, 9/12/2026 9:00, Beto"; R4 no aparece.
- AC-318. Momento de En atención. Dada R el 9/12/2026 de 10:00 a 11:00 Confirmada, cuando Beto la pasa a En atención, entonces: a) a las 9:59 se rechaza porque aún no empieza; b) a las 10:00 queda En atención sin pedir confirmación, con fecha, hora y responsable Beto; c) a las 11:00 se rechaza (ya terminó), y sí puede registrar Finalizada o No asistió.
- AC-319. Finalizada, No asistió y capacidad hasta el fin. Dado un lavadero con un solo puesto Activo, intervalo 15 minutos, anticipación 0 y R el 9/12/2026 de 10:00 a 11:00, cuando se registra la atención, entonces: a) En atención a las 10:00 y Finalizada a las 10:40 con confirmación: R queda Finalizada y un cliente que consulta a las 10:40 no ve las 10:45 disponibles y sí las 11:00; b) Confirmada a Finalizada directamente a las 10:30 con confirmación: se acepta; c) Confirmada a No asistió a las 10:20 con confirmación: se acepta y las 10:45 siguen sin estar disponibles; d) Finalizada o No asistió a las 9:59: se rechaza; e) el 10/12/2026, Finalizada sobre R del 9/12/2026: se acepta.
- AC-320. Estados finales y transiciones no permitidas. Dada una reserva, cuando se pide una transición fuera de BR-307, entonces se rechaza indicando el estado actual. Ejemplos: a) Finalizada a cualquier estado; b) No asistió a En atención; c) Cancelada a En atención; d) En atención a No asistió; e) En atención a Cancelada.
- AC-321. Sin cambios automáticos. Dada R el 9/12/2026 de 10:00 a 11:00 sin registros, cuando a las 10:30 se consulta, entonces sigue Confirmada y no aparece en "Mis reservas activas"; cuando a las 11:30 se consulta, entonces sigue Confirmada, la agenda la muestra como "Confirmada, sin atención registrada", aparece en el historial de Carlos, y Beto todavía puede registrar Finalizada o No asistió.
- AC-322. Responsable de un operario desvinculado (cubre SPEC-001 AC-027 ejemplo b). Dados R1 pasada a Finalizada por Beto el 9/12/2026 a las 10:50 y R2 pasada a En atención por Beto, cuando Ana desvincula a Beto, entonces: a) en la agenda de Ana, R1 sigue Finalizada con "9/12/2026 10:50, Beto (desvinculado)"; b) si Beto cambia su nombre en Telegram a "Alberto" y vuelve a usar el bot, se muestra "Alberto (desvinculado)"; c) Beto ya no puede registrar la atención de R2 (AC-300) y Carla la pasa a Finalizada con confirmación, quedando Carla como responsable de ese cambio y Beto del de En atención.
- AC-323. Historial del cliente. Dado Carlos con, en A, una Finalizada, una No asistió, una Cancelada por el lavadero y una Confirmada cuyo fin ya pasó; en B, una Cancelada por él; además una activa y una Confirmada en curso en A; y Diana con una Finalizada en A; cuando Carlos consulta su historial, entonces ve las 5 primeras, agrupadas por lavadero, de la más reciente a la más antigua, cada una con lavadero, servicio, tipo de vehículo, fecha, hora de inicio y fin, precio, estado y quién canceló cuando aplica; no ve la activa, la en curso ni la de Diana.
- AC-324. Páginas del historial. Dado Carlos con 12 reservas en su historial, cuando lo consulta, entonces ve las 10 más recientes y puede pasar a una segunda página con las 2 restantes.
- AC-325. Simultaneidad sobre la misma reserva. Dada R Confirmada dentro del plazo, cuando llegan al mismo tiempo, entonces solo se aplica una operación y la otra se rechaza informando el estado actual. Ejemplos: a) dos confirmaciones de cancelación de Carlos: una sola cancelación registrada; b) Carlos confirma modificar R y Ana confirma cancelarla: R queda Cancelada sin ocupar la hora nueva, o Confirmada en la hora nueva sin cancelación, nunca ambas; c) Carlos confirma cancelar y modificar R: lo mismo que b).
- AC-326. Simultaneidad de cambios de estado. Dada R Confirmada en curso, cuando Beto la pasa a En atención y Carla la pasa a No asistió al mismo tiempo, entonces solo se aplica una transición y el otro operario recibe el estado actual.
- AC-327. Concurrencia (contexto 3.6), modificación y reserva por el último cupo. Dado el 10/12/2026 de 14:00 a 15:00 con P1 ocupado y P2 libre, cuando Carlos confirma modificar R a esa hora y Diana confirma una reserva nueva a esa hora al mismo tiempo, entonces solo una se acepta; el otro recibe el aviso de cupo agotado con horas libres, y si es Carlos, R conserva su hora y su puesto.
- AC-328. Concurrencia (contexto 3.6), dos modificaciones por el último cupo. Dado el mismo caso de AC-327, cuando Carlos y Diana confirman al mismo tiempo modificar sus reservas a esa hora, entonces solo una modificación se acepta y la otra reserva conserva su hora y su puesto.
- AC-329. Concurrencia (contexto 3.6), modificación con reacomodo. Dados el 10/12/2026 P1 con R1 de 10:00 a 11:00 y P2 con R2 de 11:00 a 12:00, cuando Carlos confirma modificar R3 a las 10:30 y Diana confirma una reserva nueva a las 10:30 al mismo tiempo, entonces solo una se acepta (con ambas habría 3 simultáneas de 10:30 a 11:00) y la otra recibe el aviso de cupo agotado.
- AC-330. Concurrencia (contexto 3.6), modificación y desactivación de puesto. Dados P1 y P2 Activos y una reserva el 10/12/2026 de 9:00 a 10:00, cuando Carlos confirma modificar R a esa hora y Ana confirma desactivar P2 al mismo tiempo, entonces solo una operación se acepta y nunca hay 2 reservas simultáneas con 1 puesto Activo.

### 12. Dependencias
- Identificación, lavaderos, roles, vinculaciones y elección de trabajo (SPEC-001 aprobada), incluido el teléfono opcional del usuario y el nombre vigente.
- Configuración del lavadero (SPEC-002 aprobada): plazo para modificar o cancelar, horario, puestos, servicios, tipos, teléfono de contacto del lavadero y regla de cambios con reservas futuras.
- Disponibilidad y creación de reservas (SPEC-003 aprobada): cálculo de franjas, capacidad, asignación de puesto, reacomodo, máximo y "Mis reservas activas".
- Notificaciones y recordatorios (SPEC-005): ajuste o anulación de recordatorios de reservas modificadas o canceladas.
- Reportes (SPEC-006): consumen estados y cancelaciones.

### 13. Restricciones
- Regla crítica de disponibilidad, incluida la concurrencia (contexto 3.6).
- El backend verifica usuario, rol y lavadero en cada operación (contexto 3.2 y 3.3).
- Separación por lavadero y protección de datos personales (contexto 3.3, SPEC-001 BR-015).
- Zona horaria America/Bogota (SPEC-003 DEC-202).
- Plazo del proyecto: se prioriza lo esencial (contexto 3.8).

Limitaciones aceptadas
- Una reserva que queda En atención y nunca se pasa a Finalizada no aparece en el historial del cliente (DEC-308); ver OPEN-Q-310, no crítica.
- Una reserva en curso no aparece ni en "Mis reservas activas" (SPEC-003) ni en el historial hasta que termina su hora de fin o se registra un estado final.
- Finalizar antes del fin o marcar No asistió no libera el puesto (DEC-302).
- Algunos AC agrupan escenarios como ejemplos con letra (AC-300, AC-303, AC-305, AC-310, AC-319, AC-320, AC-322, AC-325); cada ejemplo se prueba por separado, como en SPEC-003.

### 14. Fuera de alcance
- Mover o reprogramar reservas por el administrador; lo pendiente de SPEC-002 DEC-105 y RF-111 se cubre solo con cancelación (DEC-305).
- Cancelación por el operario (DEC-305).
- Cambiar el servicio o el tipo de vehículo al modificar (DEC-304).
- Corregir estados finales, estados automáticos y liberación de capacidad antes del fin (DEC-300, DEC-302).
- Extender una reserva cuando el servicio se demora (DEC-302).
- Asignación de operarios a reservas y reasignación al desvincular (DEC-307).
- Historial de clientes para el administrador o el operario (DEC-308).
- Avisos al administrador u operario por acciones del cliente; recordatorios (SPEC-005, DEC-309). Reportes (SPEC-006).
- Motivos de cancelación obligatorios, multas o penalidades por no asistir, pagos (contexto 3.9).
- Estructura de datos, mecanismo de control de concurrencia, forma técnica de la paginación y tecnología (tema de arquitectura).

### 15. Preguntas abiertas
- OPEN-Q-300: Respondida (DEC-300).
- OPEN-Q-301: Respondida (DEC-301).
- OPEN-Q-302: Respondida (DEC-302).
- OPEN-Q-303: Respondida (DEC-303).
- OPEN-Q-304: Respondida (DEC-304).
- OPEN-Q-305: Respondida (DEC-305).
- OPEN-Q-306: Respondida (DEC-306).
- OPEN-Q-307: Respondida (DEC-307).
- OPEN-Q-308: Respondida (DEC-308).
- OPEN-Q-309: Respondida (DEC-309).
- OPEN-Q-310: Pendiente (no crítica).

### 16. Trazabilidad
- HU-300: RF-300, RF-302, RF-308, RF-310; BR-300, BR-301, BR-304, BR-313; CL-300, CL-301, CL-312; AC-300, AC-301, AC-302, AC-303, AC-304, AC-305, AC-313, AC-325.
- HU-301: RF-301, RF-302, RF-310; BR-301, BR-302, BR-303, BR-313, BR-314; CL-300, CL-302 a CL-306, CL-311; AC-303, AC-305 a AC-312, AC-327 a AC-330.
- HU-302: RF-303; BR-304, BR-305; CL-310; AC-300, AC-305, AC-313, AC-314, AC-315, AC-325.
- HU-303 (operario; completa SPEC-001 BR-015 viñeta 1 y la parte pendiente de HU-006): RF-304, RF-309; BR-309; AC-300, AC-316 (SPEC-001 AC-027 a).
- HU-304: RF-306; BR-306, BR-307, BR-308, BR-311; CL-307, CL-308, CL-309, CL-312; AC-318 a AC-322 (AC-322 = SPEC-001 AC-027 b), AC-326.
- HU-305: RF-305; BR-310; AC-317, AC-322.
- HU-306: RF-307; BR-312; AC-321, AC-323, AC-324.
- RF-300: AC-301, AC-302. RF-301: AC-306 a AC-312. RF-302: AC-303, AC-313. RF-303: AC-314, AC-315. RF-304: AC-316. RF-305: AC-317. RF-306: AC-318, AC-319, AC-322. RF-307: AC-323, AC-324. RF-308: AC-300, AC-301, AC-306. RF-309: AC-300 (h). RF-310: AC-301, AC-306.
- RNF-300: AC-325 a AC-330. RNF-301: AC-300. RNF-302: AC-300, AC-316, AC-323. RNF-303: AC-303, AC-305, AC-306, AC-310.
- BR-300: AC-300. BR-301: AC-303, AC-304, AC-313. BR-302: AC-306, AC-307, AC-310 (f). BR-303: AC-308 a AC-312. BR-304: AC-301, AC-302, AC-314. BR-305: AC-314, AC-315. BR-306: AC-320, AC-321. BR-307: AC-318, AC-319, AC-320. BR-308: AC-319. BR-309: AC-316. BR-310: AC-317. BR-311: AC-322. BR-312: AC-323, AC-324. BR-313: AC-305, AC-301, AC-306. BR-314: AC-325 a AC-330.
- CL-300: AC-303. CL-301: AC-304. CL-302: AC-309. CL-303: AC-308. CL-304: AC-311. CL-305: AC-310 (f). CL-306: AC-310 (g). CL-307: AC-319. CL-308: AC-321. CL-309: AC-322. CL-310: AC-314 (b). CL-311: AC-327 a AC-330. CL-312: AC-325, AC-326.
- Pendientes heredados que se cierran: SPEC-001 BR-015 y AC-027 (a con AC-316, b con AC-322); SPEC-003 DEC-213 (reserva en curso: BR-306, BR-308); SPEC-002 DEC-105 y RF-111 (solo cancelar: BR-305, AC-315).

### 17. Historial de cambios
- Versión 1.0: creación como Candidata con las respuestas del estudiante del 2026-11-25 a OPEN-Q-300 a OPEN-Q-309 (DEC-300 a DEC-309). OPEN-Q-303 con el ajuste del estudiante: se verificó que el teléfono de contacto del lavadero existe en SPEC-002 v1.1 (RF-100, BR-109) y en SPEC-001 (BR-012), así que se muestra en el rechazo fuera de plazo. OPEN-Q-308 con la alternativa (c): no hay historial para el administrador y se eliminó la HU prevista para ello (no se numeró). Nueva OPEN-Q-310, no crítica. 7 HU, 11 RF, 4 RNF, 15 BR, 13 CL y 31 AC (27 dentro del límite y 4 de concurrencia del contexto 3.6). No se aprobó nada.

## Verificación
- Completitud: cumple. Están las 17 secciones; 7 HU (HU-300 a HU-306), 11 RF, 4 RNF, 15 BR, 13 CL, 31 AC y 10 DEC. OPEN-Q-300 a OPEN-Q-309 respondidas; queda OPEN-Q-310, no crítica.
- Consistencia interna: cumple. Comparé BR-301 con RF-300, RF-302, CL-300 y AC-303, AC-304, AC-313 (borde incluido, plazo 0, ya iniciada); BR-303 con RF-301, paso 4 del flujo, CL-302 a CL-306 y AC-306 a AC-312 (orden, propia reserva excluida, máximo sin recontar, todo o nada); BR-306 y BR-307 con la sección de estados, AC-318 a AC-321 (momentos, confirmación, finales); BR-308 con AC-319 (capacidad hasta el fin); BR-309 a BR-311 con AC-316, AC-317 y AC-322; BR-305 con AC-314 y AC-315 (sin mover). Verifiqué los escenarios con cuentas: AC-309 (1 puesto, se excluye la propia), AC-312 (P1 R1 10-11 y R2 11-12; P2 R3 10:30-11:30), AC-319 (franja 10:45 con intervalo 15 y anticipación 0), AC-329 (3 simultáneas de 10:30 a 11:00 con 2 puestos).
- Consistencia con el contexto: cumple. DEC-300 a DEC-309 contra 2.3 (el operario actualiza estados), 3.3 (confirmación, trazabilidad, privacidad), 3.4 (módulos 6 y 8), 3.5 (paso 6), 3.6 (AC-327 a AC-330), 3.7 (plazo) y 3.9.
- Consistencia con SPEC-001, SPEC-002 y SPEC-003: cumple. BR-300 usa SPEC-001 BR-002, BR-009 y BR-018; BR-309 y BR-311 cumplen SPEC-001 BR-015 y DEC-008/DEC-010; BR-301 usa SPEC-002 BR-106 y DEC-111; BR-305 atiende SPEC-002 DEC-105 solo con cancelación; BR-306 y BR-308 mantienen SPEC-003 BR-203 y BR-208 (activa = Confirmada no iniciada; En atención solo desde el inicio) y no la reabren; BR-303 reutiliza SPEC-003 BR-201 a BR-205, BR-207 y BR-209. Identificadores desde 300, sin repetir.
- No ambigüedad: cumple. Los bordes tienen horas concretas; "en curso", "sin atención registrada", "responsable" y "plazo vigente" están definidos; los rechazos indican el motivo.
- Verificabilidad: cumple. Revisé los 31 AC: cada uno tiene Dado, Cuando y Entonces con datos concretos; cada RF, BR y CL tiene al menos un AC (sección 16).
- Trazabilidad: cumple. Las 7 HU, 11 RF, 4 RNF, 15 BR y 13 CL aparecen en la sección 16; AC-316 y AC-322 citan SPEC-001 AC-027 (a) y (b).
- No invención: cumple. Toda regla viene de DEC-300 a DEC-309, del contexto o de SPEC-001 a SPEC-003. Derivaciones directas que el estudiante puede revisar al aprobar: a) el plazo forma parte del paso 1 del orden de validación de la modificación, porque DEC-303 lo pone como condición para poder modificar; b) "Confirmadas que ya pasaron" (DEC-308) se lee como fin <= ahora, igual que la etiqueta de DEC-300; c) las transiciones no listadas en DEC-301 se rechazan; d) el aviso al cliente de DEC-305 identifica la reserva con su fecha y hora; e) el plazo se evalúa al confirmar, como la validación definitiva de SPEC-003 DEC-209. Ninguna agrega cifras ni comportamientos nuevos.
- Delimitación: cumple. 7 HU, 15 BR y 27 AC dentro del límite (más 4 AC de concurrencia del contexto 3.6 como excepción); sin tecnologías, modelo de datos ni endpoints.

## Siguiente paso
La SPEC-004 versión 1.0 está lista para revisión. Confirma el objetivo y el alcance, las reglas de negocio (en especial BR-301, BR-303, BR-305, BR-307 y BR-308), los criterios de aceptación críticos (AC-303, AC-309, AC-316, AC-319, AC-322 y AC-327 a AC-330), las derivaciones anotadas en "No invención", las restricciones y lo que está fuera de alcance, y responde OPEN-Q-310 si quieres. Si la apruebas, queda congelada y lista para el Architecture Agent.
