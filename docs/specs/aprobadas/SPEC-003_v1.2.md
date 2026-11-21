# SPEC-003. Disponibilidad y creación de reservas - Versión 1.2

Estado: Aprobada y congelada (aprobada por el estudiante Juan Manuel Carmona Villegas el 2026-11-20)
Modo: Iteración
Necesidad original: "SPEC-003 - Disponibilidad y reservas (núcleo del sistema): el cliente consulta disponibilidad (elige lavadero Activo, tipo de vehículo, servicio y fecha; ve horas de inicio disponibles), crea una reserva con confirmación automática y ve sus reservas activas, sin superposición ni sobrecupo, también con concurrencia."
Base: SPEC-001 v1.4 y SPEC-002 v1.1 (Aprobadas y congeladas). No se modifican.

## Análisis
- Objetivo: que el cliente consulte las horas de inicio disponibles de un servicio y reserve una, sin superposición ni sobrecupo, aun cuando varios clientes reserven al mismo tiempo.
- Alcance inicial: consulta de disponibilidad, creación de reserva con resumen y confirmación, asignación de puesto, reacomodo, reasignación al desactivar un puesto, límite de reservas activas por cliente y consulta de "Mis reservas activas".
- Actores: cliente (principal), administrador (por la reasignación al desactivar un puesto), Telegram como servicio externo.
- Contexto aplicable: 2.3, 2.4, 3.2, 3.3, 3.5, 3.6, 3.7, 3.9 y 4. SPEC-001 (BR-002, BR-003, BR-005, BR-009, BR-016, BR-018, BR-019, DEC-015). SPEC-002 (BR-100, BR-102 a BR-107, BR-112, BR-113, BR-114, RF-110, RF-111, DEC-107, DEC-108).

## Modelo de dominio
- Reserva: pertenece a un lavadero y a un cliente; un cliente tiene varias; ocupa un solo puesto durante todo su intervalo [inicio, inicio + duración); guarda servicio, tipo de vehículo, duración y precio al crearla, y tiene un estado. Origen: contexto 2.4 y 3.6, DEC-208.
- Puesto: pertenece a un lavadero (SPEC-002); atiende un vehículo a la vez; cualquier puesto atiende cualquier tipo de vehículo. Origen: SPEC-002 BR-102, DEC-201.
- Combinación servicio y tipo de vehículo: define duración y tarifa vigentes. Origen: SPEC-002 BR-104.
- Cliente: usuario asociado a un lavadero Activo; cuenta sus reservas activas por lavadero. Origen: SPEC-001 RF-004, DEC-206.
- Franja: hora de inicio ofrecida, calculada desde la apertura del día. Origen: DEC-203.

## Contradicciones detectadas
- Ninguna con el contexto 3 ni con SPEC-001 y SPEC-002. Corrección de la v1.0 (ya resuelta en la v1.1): su BR-206 exigía un puesto Activo libre sin mover otras reservas, más estricta que SPEC-002 RF-111 y BR-107 (que solo rechazan si hay más simultáneas que puestos Activos). Con DEC-214 quedó alineada y la diferencia ya no existe.

## Análisis de impacto
- DEC-217 (orden de validaciones al confirmar): afecta RF-203, BR-209, paso 5 del flujo principal, AC-216 (ejemplo d), sección 15 y Verificación. Todos actualizados; se retiró la marca de inferido.
- DEC-218 (precisiones de redacción): afecta RF-203 (motivo), RF-205 (motivo y horas libres), RF-207 (misma respuesta), BR-205 (mismo día), RNF-202, AC-213 (misma respuesta), AC-218 (motivo y horas libres), sección 15 y Verificación. Todos actualizados sin cambiar su sentido; se retiraron las marcas de inferido.
- No se cambió ningún otro HU, BR ni AC. Los ejemplos de los AC conservan su formato por decisión del estudiante.

## Preguntas de aclaración
No hay preguntas pendientes.

## Especificación

### 1. Objetivo
Permitir que el cliente consulte horas de inicio disponibles y cree reservas confirmadas automáticamente, cumpliendo en todo momento la regla crítica de disponibilidad (contexto 3.6): sin superposición ni sobrecupo, incluso con solicitudes simultáneas.

### 2. Contexto
Esta SPEC es núcleo del proyecto junto con SPEC-002 (contexto 4). Consume horario, puestos, duraciones, tarifas y parámetros de SPEC-002. El backend verifica usuario, rol y lavadero en cada operación (contexto 3.2 y 3.3).
Decisiones del estudiante:
- DEC-200. Al crear la reserva el sistema asigna un puesto Activo concreto, libre durante todo el servicio; el cliente no elige puesto. Si el administrador desactiva un puesto con reservas futuras, el sistema las reasigna según DEC-214; si no puede con todas, aplica la regla de SPEC-002 (rechaza e informa cuántas y cuáles reservas hay que mover o cancelar).
- DEC-201. Cualquier puesto atiende cualquier tipo de vehículo.
- DEC-202. Todas las fechas y horas (horario, franjas, anticipación, horizonte, plazos) están en zona horaria America/Bogota.
- DEC-203. Las franjas se cuentan desde la apertura de cada día: hora válida = apertura + k x intervalo, y el servicio termina a más tardar al cierre (SPEC-002 BR-103). Responde a OPEN-Q-200.
- DEC-204. No hay tiempo de limpieza; cada reserva ocupa [inicio, inicio + duración) con el fin excluido. Responde a OPEN-Q-201.
- DEC-205. Anticipación mínima con borde incluido (inicio >= ahora + anticipación); horizonte medido por instante, borde incluido (confirmado en DEC-215). Responde a OPEN-Q-202.
- DEC-206. El máximo de reservas activas se aplica por cliente y por lavadero; activa es una reserva Confirmada que todavía no ha empezado; el estado inicial es Confirmada (SPEC-002 DEC-107); al dejar de estar activa deja de contar. Responde a OPEN-Q-203.
- DEC-207. Se permite reacomodar reservas existentes para encajar una nueva, solo si no han empezado, dentro del mismo lavadero y del mismo día, y todo o nada. La condición es que en todo instante las reservas simultáneas sean menos o igual que los puestos Activos. Criterio de asignación: primer puesto Activo libre por orden de creación. No se avisa al cliente del cambio de puesto y el cliente no ve el puesto (administrador y operario sí, en la agenda de SPEC-004). Responde a OPEN-Q-204.
- DEC-208. Antes de crear, el bot muestra un resumen (lavadero, servicio, tipo de vehículo, fecha, hora de inicio y fin, duración, precio) con botón de confirmar; la reserva se crea solo al confirmar y guarda la duración y la tarifa vigentes (SPEC-002 BR-112); solo se pide el tipo de vehículo. Responde a OPEN-Q-205.
- DEC-209. La consulta de disponibilidad es solo informativa, sin retención de cupo; la validación definitiva se hace al confirmar; si el cupo se agotó, el cliente recibe el aviso con las horas libres actualizadas de esa fecha y servicio, o la invitación a elegir otra fecha si no quedan. Responde a OPEN-Q-206.
- DEC-210. Un cliente puede tener reservas activas que se cruzan si hay capacidad y no pasa el máximo; una solicitud repetida idéntica (mismo lavadero, servicio, tipo y hora) no crea otra reserva y recibe "ya tienes esa reserva". Responde a OPEN-Q-207.
- DEC-211. "Mis reservas activas" muestra lavadero, servicio, tipo de vehículo, fecha, hora de inicio y fin, precio y estado; de la más próxima a la más lejana; todas las activas del cliente agrupadas por lavadero; solo las propias (SPEC-001 BR-003). Responde a OPEN-Q-208.
- DEC-212. La confirmación es el mensaje al cliente con el resumen; no se avisa al administrador ni al operario de cada reserva nueva; los recordatorios son de SPEC-005. Responde a OPEN-Q-209.
- DEC-213. Una reserva que ya empezó (inicio <= ahora < fin) no se mueve y cuenta para la simultaneidad hasta su hora de fin. No se permite desactivar un puesto mientras tenga una reserva en curso: se rechaza informando a qué hora termina. El tratamiento de estados de la reserva en curso queda para SPEC-004. Responde a OPEN-Q-210.
- DEC-214. Al desactivar un puesto, el sistema puede reacomodar también otras reservas futuras con las condiciones de BR-205 (no iniciadas, mismo lavadero y día, todo o nada). Si aun así no caben, se aplica la regla de SPEC-002. Responde a OPEN-Q-211.
- DEC-215. Horizonte: inicio <= ahora + (días x 24 h), borde incluido. Responde a OPEN-Q-212.
- DEC-216. El formulario de reserva se descarta a los 30 minutos sin respuesta y no crea la reserva (SPEC-001 BR-005, SPEC-002 BR-114). Responde a OPEN-Q-213.
- DEC-217. Orden de validaciones al confirmar (BR-209): 1) permisos; 2) oferta, franja, horario, anticipación y horizonte; 3) solicitud repetida; 4) máximo de reservas activas; 5) capacidad. Responde a OPEN-Q-214.
- DEC-218. Precisiones de redacción: a) "mensaje claro" es el motivo del rechazo y, si es por cupo, las horas libres actualizadas o la invitación a elegir otra fecha; b) "de inmediato" es en la misma respuesta con la que se confirma la reserva; c) el "mismo día" del reacomodo es el día de la reserva que se acomoda. Responde a OPEN-Q-215.

### 3. Alcance
- Consulta de horas de inicio disponibles (lavadero Activo, tipo de vehículo, servicio y fecha).
- Creación de reserva con resumen, confirmación del cliente y confirmación automática de la reserva.
- Asignación de puesto y reacomodo de reservas no iniciadas.
- Reasignación de reservas cuando el administrador desactiva un puesto.
- Límite de reservas activas por cliente y por lavadero y manejo de solicitudes repetidas.
- Consulta de "Mis reservas activas" y opciones de menú del cliente para reservar.

### 4. Actores e historias de usuario
Actores: cliente, administrador, Telegram.
- HU-200. Como cliente, quiero elegir lavadero, tipo de vehículo, servicio y fecha y ver las horas de inicio disponibles, para escoger una hora que me sirva.
- HU-201. Como cliente, quiero revisar un resumen y confirmar mi reserva, para quedar con mi cita confirmada y con el precio y la duración claros.
- HU-202. Como cliente, quiero que, si otra persona toma el último cupo antes que yo, el sistema me lo diga y me muestre las horas libres de esa fecha y servicio sin repetir tipo de vehículo ni servicio, para elegir otra hora.
- HU-203. Como administrador, quiero que ninguna reserva se superponga ni exceda mis puestos Activos, ni siquiera con solicitudes simultáneas, para no tener cruces en mi agenda.
- HU-204. Como cliente, quiero que el sistema respete el máximo de reservas activas y evite reservas repetidas por error, para no ocupar cupos de más.
- HU-205. Como cliente, quiero ver mis reservas activas agrupadas por lavadero, para saber cuándo me atienden.
- HU-206. Como administrador, quiero que al desactivar un puesto el sistema reasigne sus reservas futuras (reacomodando otras si hace falta) y no me deje desactivarlo con una reserva en curso, para no mover cada reserva a mano ni dejar un vehículo sin puesto.

### 5. Requisitos funcionales
- RF-200. El sistema debe permitir que el cliente elija un lavadero Activo al que está asociado, un tipo de vehículo y un servicio Activos con duración y tarifa definidas, y una fecha, y mostrarle las horas de inicio disponibles de esa fecha sin retener cupo. Origen: contexto 3.5 (pasos 1 a 3), SPEC-002 BR-104, DEC-209.
- RF-201. El sistema debe calcular una hora como disponible solo si cumple BR-202, BR-203, BR-207 y, para el cliente, no supera el máximo de BR-208. Origen: contexto 3.6, DEC-203 a DEC-206.
- RF-202. El sistema debe mostrar al cliente un resumen (lavadero, servicio, tipo de vehículo, fecha, hora de inicio y fin, duración y precio) y crear la reserva solo cuando confirma, sin pedir placa ni otros datos. Origen: DEC-208, contexto 3.3.
- RF-203. El sistema debe validar de nuevo, de forma definitiva y en el orden de BR-209, todas las reglas al confirmar, y crear la reserva en estado Confirmada con la duración y la tarifa vigentes, o rechazarla indicando el motivo. Origen: DEC-206, DEC-208, DEC-209, DEC-217, DEC-218.
- RF-204. El sistema debe asignar a la reserva un puesto Activo según BR-204, reacomodando reservas según BR-205 cuando sea necesario. Origen: DEC-200, DEC-207.
- RF-205. El sistema debe, si el cupo se agotó antes de confirmar, informar al cliente el motivo y las horas libres actualizadas de esa fecha y servicio, o invitarlo a elegir otra fecha si no quedan. Origen: DEC-209, DEC-218.
- RF-206. El sistema debe rechazar una solicitud repetida idéntica con el mensaje "ya tienes esa reserva", sin crear otra reserva. Origen: DEC-210.
- RF-207. El sistema debe enviar al cliente, en la misma respuesta con la que se confirma la reserva, el mensaje con el resumen de la reserva creada, sin avisar al administrador ni al operario. Origen: DEC-212, DEC-218, contexto 3.5 (paso 5).
- RF-208. El sistema debe permitir que el cliente consulte sus reservas activas con el contenido y orden de BR-213. Origen: DEC-211.
- RF-209. El sistema debe, cuando el administrador desactiva un puesto (SPEC-002), rechazar si tiene una reserva en curso, reasignar sus reservas futuras según BR-206 o, si no puede con todas, aplicar el rechazo de SPEC-002 (RF-111, BR-107). Origen: DEC-200, DEC-213, DEC-214.
- RF-210. El sistema debe verificar en el backend el usuario, su rol, el lavadero sobre el que actúa y su lavadero y rol elegidos en cada operación de esta SPEC, rechazar con el mensaje de SPEC-001 BR-002 la que no esté autorizada, y registrar fecha, hora y responsable de cada reserva creada. Origen: contexto 3.2 y 3.3, SPEC-001 BR-002, BR-009, BR-018.
- RF-211. El sistema debe mostrar las opciones de reservar y de consultar "Mis reservas activas" solo cuando el usuario tiene su lavadero y el rol cliente elegidos (completa SPEC-001 BR-019). Origen: SPEC-001 BR-019, BR-018.

### 6. Requisitos no funcionales
- RNF-200. Integridad ante concurrencia. Solicitudes simultáneas no producen superposición, sobrecupo, reservas duplicadas ni más reservas activas que el máximo del cliente. Se verifica con: AC-220 a AC-224 y AC-234. Origen: contexto 3.6.
- RNF-201. Seguridad. Ninguna operación se ejecuta si el backend no la autoriza, aunque llegue sin pasar por los menús del bot. Se verifica con: AC-200. Origen: contexto 3.2.
- RNF-202. Usabilidad. Mensajes en español que indican el resultado y el motivo del rechazo (con las horas libres actualizadas o la invitación a otra fecha si es por cupo, DEC-218), y en la creación muestran el resumen antes de confirmar. Se verifica con: AC-211, AC-213, AC-218 y AC-230. Origen: contexto 1 y 3.3, DEC-218.

### 7. Reglas de negocio
- BR-200. Solo un cliente asociado al lavadero Activo, con ese lavadero y el rol cliente elegidos, puede consultar disponibilidad y reservar en él; cualquier otro usuario o rol queda rechazado con el mensaje de SPEC-001 BR-002. Solo ve sus propias reservas. Origen: SPEC-001 BR-002, BR-003, BR-009, BR-016, BR-018, DEC-211.
- BR-201. Solo se ofrece un servicio para un tipo de vehículo si el lavadero está Activo, el servicio y el tipo están Activos y la combinación tiene duración y tarifa (SPEC-002 BR-104); se usan la duración y la tarifa vigentes. Origen: SPEC-002 BR-104, BR-112, DEC-208.
- BR-202. Una hora de inicio es válida si es apertura del día + k x intervalo (k entero >= 0, intervalo de SPEC-002), el día es de atención y el servicio termina a más tardar a la hora de cierre. Origen: DEC-203, SPEC-002 BR-103.
- BR-203. Una reserva ocupa [inicio, inicio + duración) con el fin excluido y sin tiempo de limpieza. En todo instante, las reservas simultáneas deben ser menos o igual que los puestos Activos, y ninguna reserva se superpone con otra en un puesto. Una reserva en curso (inicio <= ahora < fin) cuenta hasta su hora de fin. Origen: contexto 3.6, DEC-204, DEC-207, DEC-213.
- BR-204. Al crear, el sistema asigna el primer puesto Activo libre durante todo el servicio, por orden de creación del puesto. El cliente no elige ni ve el puesto y no se le avisa si luego cambia de puesto. Origen: DEC-200, DEC-201, DEC-207.
- BR-205. Si ningún puesto está libre, el sistema puede reacomodar reservas existentes para encajar la nueva solo si: no han empezado (una reserva en curso no se mueve), son del mismo lavadero y del mismo día que la reserva que se acomoda, y el resultado es todo o nada (si reacomodar no alcanza, se rechaza la nueva y no se mueve ninguna). Origen: DEC-207, DEC-213, DEC-218.
- BR-206. Solo el administrador del lavadero, con ese lavadero y el rol administrador elegidos, desactiva un puesto; cualquier otro rol queda rechazado con el mensaje de SPEC-001 BR-002 y sin cambios (SPEC-002 BR-100, RF-110). Si el puesto tiene una reserva en curso, se rechaza informando a qué hora termina. Si no, el sistema reasigna sus reservas futuras a otros puestos Activos, pudiendo reacomodar otras reservas con las condiciones de BR-205. La única condición para rechazar es que, tras reacomodar todo o nada, en algún instante haya más reservas simultáneas que puestos Activos restantes; entonces aplica SPEC-002 RF-111 y BR-107 (cantidad y lista de reservas, y ninguna se mueve ni se desactiva el puesto). Origen: DEC-200, DEC-213, DEC-214, SPEC-002 BR-100, RF-110, RF-111, BR-107.
- BR-207. El inicio debe ser >= ahora + anticipación mínima y <= ahora + (horizonte en días x 24 horas), ambos con borde incluido, con los parámetros de SPEC-002 vigentes al confirmar. Origen: DEC-205, DEC-215, SPEC-002 BR-106.
- BR-208. Un cliente no puede superar el máximo de reservas activas del lavadero (SPEC-002 BR-106), contado por cliente y por lavadero. Activa es una reserva Confirmada que todavía no ha empezado; al dejar de estarlo, deja de contar (aunque en curso siga contando para BR-203). Origen: DEC-206.
- BR-209. Una solicitud idéntica a una reserva activa del mismo cliente (mismo lavadero, servicio, tipo de vehículo y hora de inicio) no crea otra reserva. Un cliente sí puede tener reservas activas que se cruzan si hay capacidad y no pasa el máximo. Orden de validación al confirmar: 1) permisos (BR-200); 2) oferta, franja, horario, anticipación y horizonte (BR-201, BR-202, BR-207); 3) solicitud repetida; 4) máximo (BR-208); 5) capacidad (BR-203 a BR-205). Origen: DEC-210, DEC-217.
- BR-210. La consulta no retiene cupo; la validación definitiva ocurre al confirmar: si dos clientes piden el último cupo a la vez, solo uno lo obtiene y el otro recibe el aviso de RF-205. Origen: contexto 3.6, DEC-209.
- BR-211. La reserva se crea solo cuando el cliente confirma el resumen; si cancela, no confirma o el formulario lleva 30 minutos sin respuesta (descartado; una respuesta a los 29 minutos aún lo continúa), no se crea. Al crearla guarda la duración y la tarifa vigentes, que no cambian si SPEC-002 las modifica. Solo se pide el tipo de vehículo. Origen: DEC-208, DEC-216, SPEC-002 BR-112, BR-114.
- BR-212. La reserva nace Confirmada, de forma automática, y el cliente recibe el mensaje con el resumen; no se avisa al administrador ni al operario; los recordatorios son de SPEC-005. Origen: SPEC-002 DEC-107, DEC-212.
- BR-213. "Mis reservas activas" muestra lavadero, servicio, tipo de vehículo, fecha, hora de inicio y fin, precio y estado; de la más próxima a la más lejana; todas las activas del cliente agrupadas por lavadero. Origen: DEC-211.
- BR-214. Todas las fechas y horas se evalúan y se muestran en la zona horaria America/Bogota. Origen: DEC-202.

Estados
- Reserva: nace Confirmada por la acción del cliente (RF-203) y es activa mientras no empiece; desde su inicio hasta su fin está en curso (por tiempo, DEC-213). Los demás estados y transiciones (cancelación, en atención, finalizada, entre otros) y sus responsables se definen en SPEC-004. En esta SPEC no hay estado final.

### 8. Flujo principal
1. El cliente, con su lavadero y el rol cliente elegidos, abre reservar; el backend verifica permisos (RF-210, RF-211, BR-200).
2. Elige tipo de vehículo, servicio y fecha (RF-200, BR-201).
3. El sistema muestra las horas de inicio disponibles (RF-201) sin retener cupo.
4. El cliente elige una hora y el sistema muestra el resumen (RF-202).
5. El cliente confirma; el sistema valida de nuevo todas las reglas en el orden de BR-209 (RF-203, BR-210).
6. El sistema asigna puesto, reacomodando si hace falta (RF-204), y crea la reserva Confirmada con duración y tarifa vigentes.
7. El sistema envía el mensaje de confirmación y registra fecha, hora y responsable (RF-207, RF-210).
8. El cliente puede consultar sus reservas activas (RF-208).

### 9. Flujos alternativos y de excepción
- A1. El cliente consulta "Mis reservas activas" (RF-208).
- A2. El administrador desactiva un puesto: si no tiene reserva en curso, se reasignan sus reservas futuras o se rechaza (RF-209, BR-206).
- E1. Usuario o rol no autorizado: se rechaza con el mensaje de SPEC-001 BR-002 (BR-200, BR-206).
- E2. Cupo agotado al confirmar: no se crea; se informa el motivo con horas libres actualizadas o invitación a otra fecha (RF-205).
- E3. Hora fuera de franja, de horario, de anticipación o de horizonte, o servicio o tipo desactivado: se rechaza indicando el motivo (BR-201, BR-202, BR-207).
- E4. Máximo de reservas activas alcanzado: se rechaza indicando el máximo (BR-208).
- E5. Solicitud repetida idéntica: "ya tienes esa reserva" (RF-206).
- E6. El cliente cancela el resumen: no se crea nada (BR-211).
- E7. El formulario lleva 30 minutos sin respuesta: se descarta y no se crea nada (BR-211).
- E8. Desactivar un puesto con reserva en curso: se rechaza informando a qué hora termina (BR-206).

### 10. Casos límite
- CL-200. Dos o más clientes confirman a la vez el último cupo de una hora: solo uno obtiene la reserva y los demás reciben el aviso con horas alternativas. Origen: contexto 3.6.
- CL-201. Servicio que termina exactamente al cierre, o que empieza exactamente cuando termina otra reserva: se permite; si termina un minuto después del cierre o se cruza un minuto, se rechaza. Origen: DEC-203, DEC-204.
- CL-202. Inicio exactamente en el borde de la anticipación mínima o del horizonte: se permite; un minuto fuera del borde, se rechaza. Origen: DEC-205, DEC-215.
- CL-203. Cupo agotado entre la consulta y la confirmación, o servicio, tipo o parámetros cambiados en ese lapso: se aplica la validación definitiva y se informa con horas actualizadas. Origen: DEC-209.
- CL-204. Dos solicitudes idénticas del mismo cliente al mismo tiempo: se crea una sola reserva. Origen: DEC-210.
- CL-205. Un cliente con una reserva menos que el máximo envía al mismo tiempo dos solicitudes distintas: solo una se acepta. Origen: DEC-206, contexto 3.6.
- CL-206. Dos reservas simultáneas que dependen del mismo reacomodo: no se aceptan ambas si en algún instante superarían los puestos Activos. Origen: DEC-207, contexto 3.6.
- CL-207. Desactivar un puesto cuando, aun reacomodando, no se pueden reasignar todas sus reservas: se rechaza, ninguna se mueve y se informa cantidad y lista (fecha y hora). Origen: DEC-200, DEC-214, SPEC-002 DEC-105.
- CL-208. Desactivar un puesto justo cuando una reserva en él está en curso o termina exactamente en ese instante: en curso (inicio <= ahora < fin) se rechaza; si ahora es igual al fin, ya no está en curso. Origen: DEC-213.
- CL-209. Desactivar un puesto y crear una reserva al mismo tiempo: solo se acepta una de las dos operaciones si juntas dejarían más simultáneas que puestos Activos. Origen: contexto 3.6, SPEC-002 CL-101.
- CL-210. Formulario sin respuesta: a los 29 minutos continúa; a los 30 se descarta. Origen: DEC-216.

### 11. Criterios de aceptación
Conteo: 32 AC (26 sin concurrencia y 6 de concurrencia: AC-220 a AC-224 y AC-234). Los números AC-215, AC-217 y AC-219 no se usan (integrados en AC-214, AC-216 y AC-218). Cada AC tiene Dado, Cuando y Entonces; los ejemplos, con letra, van debajo y cada uno se prueba por separado. Salvo que se diga otra cosa, se supone un lavadero Activo con horario de lunes a viernes de 8:00 a 17:00, intervalo de 30 minutos, anticipación de 1 hora, horizonte de 30 días, máximo de 3 reservas y "ahora" a las 7:00 del lunes 7 de diciembre de 2026, hora de Bogotá. Todo rechazo indica el motivo y no crea ni cambia nada.
- AC-200. Rechazo por permisos y menú. Dado el lavadero A, cuando alguien intenta consultar disponibilidad o reservar en A, o desactivar un puesto de A, por el bot o directamente en el backend, entonces el sistema lo rechaza con el mensaje de SPEC-001 BR-002 y solo el cliente de A con A y el rol cliente elegidos puede consultar y reservar. Ejemplos:
  a) persona sin rol; b) operario de A con el rol operario elegido; c) cliente asociado solo a B; d) administrador de A con el rol administrador elegido intenta reservar; e) cliente de A con otro lavadero elegido; f) operario de A con el rol cliente elegido y asociado como cliente (SPEC-001 BR-018): sí puede reservar; g) cliente u operario de A intenta desactivar un puesto de A: rechazado; h) con el rol operario o administrador elegido, el menú no muestra las opciones de reservar.
- AC-201. Oferta. Dado que el lavadero, el servicio, el tipo de vehículo o la combinación no cumplen BR-201, cuando un cliente consulta o intenta confirmar, entonces no se ofrece o se rechaza indicando el motivo, y no se crea reserva. Ejemplos: a) lavadero En configuración: no disponible (SPEC-001 BR-016); b) servicio Inactivo, tipo Inactivo o combinación sin duración y tarifa: no se ofrece; c) el cliente consultó con el servicio Activo, el administrador lo desactiva y luego el cliente confirma: se rechaza con "el servicio ya no está disponible".
- AC-202. Franjas y horario. Dado un servicio de 60 minutos y capacidad libre, cuando el cliente consulta un día, entonces ve solo las horas apertura + k x intervalo que terminan a más tardar al cierre. Ejemplos: a) lunes 8:00 a 17:00, intervalo 30: 8:00, 8:30, hasta 16:00; 16:30 no; b) intervalo 60: 8:00, 9:00, hasta 16:00; 8:30 no; c) martes 8:15 a 17:00, intervalo 30: 8:15, 8:45, hasta 15:45; 16:15 no (terminaría a las 17:15); d) domingo cerrado: sin horas.
- AC-203. Duración real y fin excluido. Dado 1 puesto Activo con una reserva de 9:00 a 10:00 y un servicio de 60 minutos, cuando el cliente consulta ese lunes, entonces 8:00 y 10:00 aparecen disponibles y 8:30, 9:00 y 9:30 no.
- AC-204. Anticipación. Dada una anticipación de 1 hora y un servicio con capacidad libre, cuando el cliente consulta el mismo día, entonces solo ve horas con inicio >= ahora + 1 hora. Ejemplos: a) ahora 8:00: 9:00 disponible, 8:30 no; b) ahora 8:10: 9:00 no, 9:30 sí.
- AC-205. Horizonte. Dado ahora el 7/12/2026 a las 8:00 y horizonte de 30 días (límite: 6/1/2027 a las 8:00, miércoles), cuando el cliente consulta el 6/1/2027 y luego intenta confirmar por el backend las 8:30 de ese día, entonces las 8:00 aparecen disponibles y las 8:30 se rechazan con "supera el horizonte de 30 días".
- AC-206. Sobrecupo. Dado un lavadero con puestos Activos e Inactivos, cuando un cliente intenta reservar, entonces se rechaza por falta de capacidad si en algún instante habría más simultáneas que puestos Activos. Ejemplos: a) 2 puestos Activos y 2 reservas de 60 minutos que inician a las 9:00, un cliente intenta a las 9:30 un servicio de 30 minutos: rechazado; b) 3 puestos con 1 Inactivo y 2 reservas simultáneas: un tercer cliente no encuentra la hora disponible.
- AC-207. Asignación de puesto. Dados los puestos P1 y P2 (en ese orden de creación) y una reserva en P1 de 9:00 a 10:00, cuando un cliente reserva de 9:30 a 10:30, entonces queda en P2; cuando otro reserva de 10:00 a 11:00, queda en P1; y ningún mensaje al cliente muestra el puesto.
- AC-208. Reacomodo. Dados P1 con R1 de 10:00 a 11:00 y P2 con R2 de 11:00 a 12:00 (ambas futuras), cuando un cliente reserva de 10:30 a 11:30, entonces R2 pasa a P1 y la nueva queda en P2; ninguna se superpone y al dueño de R2 no se le avisa.
- AC-209. Reacomodo todo o nada. Dados 2 puestos, P1 con R1 de 10:00 a 11:00 y P2 con R2 de 10:30 a 11:30, cuando un cliente intenta reservar de 10:30 a 11:00 (hora válida, servicio de 30 minutos), entonces se rechaza por capacidad con aviso de cupo agotado (habría 3 simultáneas de 10:30 a 11:00 con 2 puestos) y R1 y R2 no cambian de puesto.
- AC-210. Reservas iniciadas no se mueven. Dada anticipación 0, ahora 10:30, P2 con R1 en curso de 10:00 a 11:30 y P1 con R3 futura de 11:30 a 12:30, cuando un cliente reserva de 11:00 a 12:00 (válida con anticipación 0), entonces R3 pasa a P2, la nueva queda en P1 y R1 sigue en P2.
- AC-211. Resumen y confirmación. Dado un cliente que elige una hora disponible, cuando el bot muestra el resumen (lavadero, servicio, tipo de vehículo, fecha, hora de inicio y fin, duración, precio) y el cliente cancela o no confirma, entonces no se crea la reserva; cuando confirma, se crea. En ningún paso se pide placa u otro dato además del tipo de vehículo.
- AC-212. Duración y tarifa guardadas. Dada una reserva creada con 45 minutos y 30000 pesos, cuando el administrador cambia el servicio a 60 minutos y 35000, entonces "Mis reservas activas" sigue mostrando 30000 y el fin a los 45 minutos; una reserva nueva usa 60 minutos y 35000.
- AC-213. Confirmación automática. Dado un cliente que confirma el resumen, cuando se crea la reserva, entonces su estado es Confirmada, el cliente recibe el mensaje con el resumen en la misma respuesta de la confirmación, el administrador y el operario no reciben aviso, y se registran fecha, hora y responsable.
- AC-214. Máximo de reservas activas. Dado el máximo del lavadero, cuando un cliente que lo alcanza intenta otra reserva, entonces se rechaza indicando el máximo; las reservas que ya empezaron no cuentan. Ejemplos: a) máximo 3 y 3 activas en A: la cuarta en A se rechaza; b) el mismo cliente reserva en B (0 activas): se acepta; c) máximo 2 y 2 activas: la tercera se rechaza; d) 3 reservas Confirmadas en A, una ya empezó: tiene 2 activas y la nueva se acepta.
- AC-216. Solicitud repetida y reservas cruzadas. Dado un cliente con una reserva activa en A, servicio S, tipo T, el 9/12/2026 a las 9:00, cuando confirma de nuevo esa misma solicitud, entonces recibe "ya tienes esa reserva" y sigue con una sola reserva. Ejemplos: a) idéntica: mensaje y una sola reserva; b) otra hora, otro servicio u otro tipo: reserva distinta, se acepta si hay cupo y no pasa el máximo; c) reserva activa de 9:00 a 10:00 y nueva de 9:30 a 10:30 con otro servicio y capacidad libre: se acepta; d) cliente en el máximo que repite la idéntica: recibe "ya tienes esa reserva" y no el mensaje de máximo (orden de BR-209, DEC-217).
- AC-218. Cupo agotado. Dado un cliente que consultó y vio las 9:00 disponibles y otro cliente toma el último cupo, cuando el primero confirma, entonces no se crea su reserva y recibe el motivo (cupo agotado) y las horas libres actualizadas de esa fecha y servicio; la consulta no retuvo el cupo. Ejemplos: a) quedan 9:30, 10:00 y 10:30: las muestra; b) no queda ninguna hora ese día para ese servicio: el motivo y la invitación a elegir otra fecha.
- AC-220. Concurrencia, último cupo. Dado 1 puesto Activo sin reservas, cuando dos clientes confirman al mismo tiempo las 9:00 (servicio de 60 minutos), entonces solo una reserva se crea y el otro cliente recibe el aviso de AC-218 y puede elegir otra hora.
- AC-221. Concurrencia, varios solicitantes. Dados 2 puestos Activos, cuando tres clientes piden al mismo tiempo la misma hora, entonces no se supera la capacidad. Ejemplos: a) sin reservas, 9:00 a 10:00: se crean exactamente 2 y la tercera se rechaza; b) con 1 reserva de 9:00 a 10:00: se crea 1.
- AC-222. Concurrencia, máximo por cliente. Dado un máximo de 3 y un cliente con 2 reservas activas, cuando envía al mismo tiempo dos solicitudes distintas con capacidad libre, entonces solo una se acepta y queda con 3, y la otra se rechaza indicando el máximo.
- AC-223. Concurrencia, solicitud idéntica. Dado un cliente sin esa reserva, cuando envía al mismo tiempo dos solicitudes idénticas, entonces existe una sola reserva y la otra recibe "ya tienes esa reserva".
- AC-224. Concurrencia con reacomodo. Dados P1 con R1 de 10:00 a 11:00 y P2 con R2 de 11:00 a 12:00, cuando dos clientes piden al mismo tiempo de 10:30 a 11:30, entonces solo uno se acepta (con ambos habría 3 simultáneas de 10:30 a 11:00) y el otro recibe el aviso de cupo agotado.
- AC-225. Mis reservas activas. Dado un cliente con una reserva en A, dos en B y una ya iniciada, cuando consulta "Mis reservas activas", entonces ve solo las no iniciadas, agrupadas por lavadero, de la más próxima a la más lejana, cada una con lavadero, servicio, tipo de vehículo, fecha, hora de inicio y fin, precio y estado Confirmada. Los estados posteriores (cancelada y otros) dependen de SPEC-004.
- AC-226. Solo las propias. Dado el cliente X con 2 reservas en A (9/12/2026 9:00 y 10/12/2026 10:00) y 1 en B (8/12/2026 11:00), y el cliente Y con 1 reserva en A (9/12/2026 14:00), cuando X consulta "Mis reservas activas", entonces ve sus 3 reservas (2 en A, 1 en B) y ninguna de Y; cuando Y consulta, ve solo la suya y ninguna de B.
- AC-227. Reasignación al desactivar un puesto. Dados P1 con una reserva futura de 9:00 a 10:00 y P2 con una de 10:00 a 11:00 el mismo día, cuando el administrador desactiva P1 y confirma, entonces la reserva de P1 pasa a P2, P1 queda Inactivo, nadie se superpone y a su cliente no se le avisa.
- AC-228. Reasignación imposible. Dado un lavadero con 2 puestos y 2 reservas futuras que se cruzan (7/12/2026 de 9:00 a 10:00 y de 9:30 a 10:30), cuando el administrador desactiva un puesto y confirma, entonces el sistema rechaza, informa que 1 reserva tendría que cancelarse o moverse y lista las 2 (7/12/2026 9:00 y 9:30); los 2 puestos siguen Activos y ninguna reserva cambia de puesto.
- AC-229. Zona horaria. Dado ahora las 7:00 de Bogotá y una anticipación de 1 hora, cuando el cliente consulta el lunes, entonces las 8:00 están disponibles (borde incluido), y con ahora 7:01 las 8:00 no; una reserva para las 16:00 se muestra como 16:00 en el resumen, el mensaje de confirmación y "Mis reservas activas".
- AC-230. Rechazo al confirmar una hora inválida. Dado un cliente con el resumen de una hora que dejó de ser válida o que envía la hora directamente al backend, cuando confirma, entonces se rechaza indicando el motivo y no se crea reserva. Ejemplos (servicio de 60 minutos): a) 8:15 del 7/12/2026: "no es una hora de inicio válida; las franjas son cada 30 minutos desde las 8:00"; b) 16:30 del 7/12/2026: "el servicio terminaría después del cierre (17:00)"; c) domingo 13/12/2026 a las 8:00: "el lavadero no atiende ese día"; d) con ahora 8:10, las 9:00: "no cumple la anticipación mínima de 1 hora".
- AC-231. Reasignación con reacomodo. Dados el 7/12/2026 (futuras) P1 con R1 de 9:00 a 10:30, P2 con A de 9:00 a 9:30 y B de 10:00 a 10:30, y P3 con C de 9:30 a 10:00, cuando el administrador desactiva P1 y confirma (nunca hay más de 2 simultáneas), entonces C pasa a P2, R1 pasa a P3, P1 queda Inactivo, nadie se superpone y a los clientes no se les avisa.
- AC-232. Abandono del formulario. Dado un cliente con el resumen mostrado, cuando pasan 30 minutos sin respuesta, entonces se descarta y no se crea la reserva. Ejemplos: a) responde a los 29 minutos y confirma: se crea; b) confirma a los 30 minutos o después: no se crea y se le pide iniciar de nuevo.
- AC-233. Desactivar con reserva en curso. Dado un puesto P1 con una reserva de 10:00 a 11:00 y otro puesto libre, cuando el administrador pide desactivar P1 y confirma, entonces con ahora 10:30 se rechaza informando que la reserva termina a las 11:00, P1 sigue Activo y nada se mueve; con ahora 11:00 (fin excluido) ya no está en curso y se desactiva.
- AC-234. Concurrencia, desactivar puesto y reservar. Dados 2 puestos Activos y 1 reserva de 9:00 a 10:00, cuando el administrador desactiva el segundo puesto y un cliente reserva de 9:00 a 10:00 al mismo tiempo, entonces solo una operación se acepta: si se desactiva primero, la reserva se rechaza por cupo agotado; si se reserva primero, la desactivación se rechaza (2 simultáneas con 1 puesto); nunca hay 2 reservas simultáneas con 1 puesto Activo.

### 12. Dependencias
- Identificación, lavaderos, roles y permisos (SPEC-001 aprobada).
- Configuración del lavadero (SPEC-002 aprobada): horario, puestos, tipos de vehículo, servicios, duraciones, tarifas y parámetros de reserva.
- Gestión de reservas y atención (SPEC-004): estados posteriores, reserva en curso, cancelación, modificación y agenda.
- Notificaciones y recordatorios (SPEC-005).

### 13. Restricciones
- Regla crítica de disponibilidad, incluida la concurrencia (contexto 3.6).
- El backend verifica usuario, rol y lavadero en cada operación (contexto 3.2 y 3.3).
- Separación de la información por lavadero (contexto 3.3).
- Zona horaria America/Bogota (DEC-202).
- Plazo del proyecto: se prioriza lo esencial (contexto 3.8).

Limitaciones aceptadas
- HU-200, HU-201 y HU-204 son grandes y no se dividen, porque pasarían de 8 HU; se estimarán por AC.
- Algunos AC agrupan varios escenarios como ejemplos con letra (AC-200, AC-201, AC-202, AC-206, AC-214, AC-216, AC-218, AC-221, AC-230, AC-232); cada ejemplo se prueba por separado. El estudiante decidió mantener el formato de los ejemplos.
- AC-225 muestra solo reservas Confirmadas no iniciadas; los demás estados se verifican en SPEC-004.

### 14. Fuera de alcance
- Modificar y cancelar reservas, cambios de estado (incluido el tratamiento de la reserva en curso), agenda del operario e historial (SPEC-004).
- Recordatorios y avisos de cambios (SPEC-005). Reportes (SPEC-006).
- Elección de puesto por el cliente, placa y otros datos del vehículo.
- Tiempo de limpieza entre reservas, retención de cupo durante la consulta, pagos y confirmación manual por el lavadero (contexto 3.9, SPEC-002 DEC-107).
- Estructura de datos, mecanismo técnico de control de concurrencia y tecnología (tema de arquitectura).

### 15. Preguntas abiertas
- OPEN-Q-200 a OPEN-Q-209: Respondidas (DEC-203 a DEC-212, en el orden de la v1.0).
- OPEN-Q-210: Respondida (DEC-213).
- OPEN-Q-211: Respondida (DEC-214).
- OPEN-Q-212: Respondida (DEC-215).
- OPEN-Q-213: Respondida (DEC-216).
- OPEN-Q-214: Respondida (DEC-217).
- OPEN-Q-215: Respondida (DEC-218).

### 16. Trazabilidad
- Siglas: D1 = DEC-200, D2 = DEC-201, D3 = DEC-202.
- HU-200: RF-200, RF-201, RF-211; BR-200, BR-201, BR-202, BR-203, BR-207, BR-214; CL-201, CL-202; AC-200 a AC-206, AC-229, AC-230.
- HU-201: RF-202, RF-203, RF-204, RF-207, RF-210; BR-204, BR-205, BR-211, BR-212; CL-206, CL-210; AC-207 a AC-213, AC-230, AC-232.
- HU-202: RF-205; BR-210; CL-200, CL-203; AC-218, AC-220.
- HU-203: RF-204; BR-203, BR-205, BR-210; CL-200, CL-206; AC-206, AC-208 a AC-210, AC-220, AC-221, AC-224.
- HU-204: RF-206; BR-208, BR-209; CL-204, CL-205; AC-214, AC-216, AC-222, AC-223.
- HU-205: RF-208, RF-211; BR-213; AC-225, AC-226.
- HU-206: RF-209; BR-206; CL-207, CL-208, CL-209; AC-227, AC-228, AC-231, AC-233, AC-234.
- RF-200: AC-201, AC-202. RF-201: AC-202 a AC-206, AC-214, AC-229. RF-202: AC-211. RF-203: AC-201, AC-213, AC-230. RF-204: AC-207 a AC-210. RF-205: AC-218. RF-206: AC-216. RF-207: AC-213. RF-208: AC-225. RF-209: AC-227, AC-228, AC-231, AC-233. RF-210: AC-200, AC-213. RF-211: AC-200, AC-225.
- RNF-200: AC-220 a AC-224, AC-234. RNF-201: AC-200. RNF-202: AC-211, AC-213, AC-218, AC-230.
- BR-200: AC-200, AC-226. BR-201: AC-201, AC-212. BR-202: AC-202, AC-230. BR-203: AC-203, AC-206, AC-210. BR-204: AC-207. BR-205: AC-208, AC-209, AC-210. BR-206: AC-200, AC-227, AC-228, AC-231, AC-233. BR-207: AC-204, AC-205, AC-230. BR-208: AC-214, AC-222. BR-209: AC-216, AC-223. BR-210: AC-218, AC-220, AC-221. BR-211: AC-211, AC-212, AC-232. BR-212: AC-213. BR-213: AC-225. BR-214: AC-229.
- CL-200: AC-220, AC-221. CL-201: AC-202, AC-203. CL-202: AC-204, AC-205. CL-203: AC-201 (c), AC-218. CL-204: AC-223. CL-205: AC-222. CL-206: AC-224. CL-207: AC-228. CL-208: AC-233. CL-209: AC-234. CL-210: AC-232.

### 17. Historial de cambios
- Versión 1.0: creación como Candidata (DEC-200 a DEC-212, OPEN-Q-200 a OPEN-Q-209 cerradas; OPEN-Q-210 a OPEN-Q-213 abiertas).
- Versión 1.1: corrección de la revisión de la v1.0. Se registran DEC-213 a DEC-216 (cierran OPEN-Q-210 a OPEN-Q-213); DEC-200 y DEC-205 se precisan con remisión a DEC-214 y DEC-215. C1: HU-203 con rol administrador. C2: AC-210 con anticipación 0 y reserva en curso. C3: AC-209 con hora 10:30. C4: todos los AC con Dado, Cuando y Entonces, ejemplos en lista, AC-230 nuevo y Verificación corregida. C5: BR-206 alineada con SPEC-002 y AC-231 nuevo. Menores: RF-210 reescrito, RF-211 nuevo (menú, SPEC-001 BR-019), AC-200, AC-225, AC-226, AC-229 reescritos, "atómica" retirada de BR-210, orden de validaciones en BR-209, día de referencia en BR-205, AC-232, AC-233 y AC-234 nuevos, CL-208 a CL-210 nuevos. AC-215, AC-217 y AC-219 integrados en AC-214, AC-216 y AC-218 (sus números no se reutilizan). Nuevas OPEN-Q-214 y OPEN-Q-215, no críticas. No se aprobó nada.
- Versión 1.2: el estudiante aceptó OPEN-Q-214 y OPEN-Q-215. Se registran DEC-217 (orden de validaciones al confirmar, BR-209) y DEC-218 (precisiones: "mensaje claro", "de inmediato" y "mismo día"). Se retiran las marcas de inferido de RF-203, RF-205, RF-207, BR-205 y BR-209, y la remisión a OPEN-Q-214 en AC-216 (ejemplo d); se agregan referencias a DEC-217 y DEC-218 en RF-203, RF-205, RF-207, RNF-202, BR-205 y BR-209. OPEN-Q-214 y OPEN-Q-215 pasan a Respondidas; no queda ninguna pregunta abierta. El estudiante decidió no cambiar el formato de los ejemplos en los AC (se anota en Limitaciones aceptadas). Sin cambios en HU, ni en el sentido de BR y AC; se mantienen 7 HU, 15 BR y 32 AC.
- Aprobación de la versión 1.2 (2026-11-20): el estudiante Juan Manuel Carmona Villegas aprueba la v1.2 y confirma D1, D2 y D3, el reacomodo todo o nada, la regla de no desactivar un puesto con una reserva en curso y el orden de validaciones. Queda Aprobada y congelada, sin cambios de contenido. Las versiones v1.0 y v1.1 quedan en borradores/SPEC-003/.

## Verificación
- Completitud: cumple. Están las 17 secciones; 7 HU, 12 RF, 3 RNF, 15 BR, 11 CL, 32 AC y 19 DEC (DEC-200 a DEC-218). OPEN-Q-200 a OPEN-Q-215 respondidas; no queda ninguna abierta.
- Consistencia interna: cumple. Comparé BR-203, BR-205 y BR-206 con RF-204, RF-209, CL-207 a CL-209 y AC-208 a AC-210, AC-227, AC-228, AC-231, AC-233 y AC-234 (reserva en curso, reacomodo, todo o nada). Verifiqué con cuentas de simultaneidad AC-209, AC-210, AC-224 y AC-231. Comparé BR-209 (orden, DEC-217) con RF-203, paso 5 del flujo principal, AC-216d y AC-230; comparé DEC-218 con RF-205, RF-207, BR-205, AC-213 y AC-218 (coinciden).
- Consistencia con el contexto: cumple. DEC-200 a DEC-218 contra 3.5, 3.6 (BR-203, BR-210, AC-220 a AC-224, AC-234), 3.7 (parámetros de SPEC-002) y 3.9; DEC-217 y DEC-218 solo ordenan y precisan reglas ya existentes.
- Consistencia con SPEC-001 y SPEC-002: cumple. BR-206 usa SPEC-002 BR-100, RF-110, RF-111 y BR-107 y no es más estricta que ellas; AC-228 reproduce SPEC-002 AC-109a; BR-211 usa BR-112 y BR-114; BR-200 y RF-211 usan SPEC-001 BR-002, BR-009, BR-016, BR-018, BR-019. Identificadores desde 200, sin repetir los de SPEC-001 ni SPEC-002.
- No ambigüedad: cumple. Los bordes tienen horas concretas y cada rechazo dice su motivo; "motivo y horas libres", "misma respuesta" y "mismo día" quedaron definidos en DEC-218. Los ejemplos de los AC conservan su formato por decisión del estudiante.
- Verificabilidad: cumple. Revisé los 32 AC uno por uno: cada uno tiene Dado, Cuando y Entonces (los ejemplos con letra los detallan); los escenarios de AC-209, AC-210 y AC-231 son válidos contra BR-202 y BR-207; cada CL tiene AC.
- Trazabilidad: cumple. 7 HU, 12 RF, 3 RNF, 15 BR y 11 CL aparecen en la sección 16 con al menos un AC; D1, D2 y D3 coinciden con DEC-200, DEC-201 y DEC-202.
- No invención: cumple. Busqué en la SPEC las marcas "inferido" y "Pendiente de": no queda ninguna; DEC-217 y DEC-218 son decisiones aceptadas por el estudiante. El resto viene de DEC-200 a DEC-216, del contexto o de SPEC-001 y SPEC-002.
- Delimitación: cumple. 7 HU, 15 BR y 32 AC (26 sin concurrencia y 6 de concurrencia); sin tecnologías ni modelo de datos.

## Siguiente paso
La SPEC-003 versión 1.2 está Aprobada y congelada. Queda disponible para el Architecture Agent cuando el estudiante lo pida. Cualquier cambio requiere una nueva versión.
