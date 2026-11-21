# SPEC-003. Disponibilidad y creación de reservas - Versión 1.0

Estado: Candidata (pendiente de aprobación del estudiante)
Modo: Inicial (con las decisiones y respuestas del estudiante ya incorporadas)
Necesidad original: "SPEC-003 - Disponibilidad y reservas (núcleo del sistema): el cliente consulta disponibilidad (elige lavadero Activo, tipo de vehículo, servicio y fecha; ve horas de inicio disponibles), crea una reserva con confirmación automática y ve sus reservas activas, sin superposición ni sobrecupo, también con concurrencia."
Base: SPEC-001 v1.4 y SPEC-002 v1.1 (Aprobadas y congeladas). No se modifican.

## Análisis
- Objetivo: que el cliente consulte las horas de inicio disponibles de un servicio y reserve una, sin superposición ni sobrecupo, aun cuando varios clientes reserven al mismo tiempo.
- Alcance inicial: consulta de disponibilidad, creación de reserva con resumen y confirmación, asignación de puesto, reacomodo, reasignación al desactivar un puesto, límite de reservas activas por cliente y consulta de "Mis reservas activas".
- Actores: cliente (principal), administrador (solo por la reasignación al desactivar un puesto), Telegram como servicio externo.
- Contexto aplicable: 2.3, 2.4, 3.2, 3.3, 3.5, 3.6, 3.7, 3.9 y 4. SPEC-001 (BR-002, BR-003, BR-009, BR-016, BR-018, DEC-015). SPEC-002 (BR-102, BR-103, BR-104, BR-105, BR-106, BR-107, BR-112, BR-113, RF-111, DEC-107, DEC-108).

## Modelo de dominio
- Reserva: pertenece a un lavadero y a un cliente; un cliente tiene varias; ocupa un solo puesto durante todo su intervalo [inicio, inicio + duración); tiene un servicio, un tipo de vehículo, duración y precio guardados al crearla, y un estado. Origen: contexto 2.4 y 3.6, DEC-208.
- Puesto: pertenece a un lavadero (SPEC-002); atiende un vehículo a la vez; cualquier puesto atiende cualquier tipo de vehículo. Origen: SPEC-002 BR-102, DEC-201.
- Combinación servicio y tipo de vehículo: define duración y tarifa vigentes (SPEC-002). Origen: SPEC-002 BR-104.
- Cliente: usuario asociado a un lavadero Activo (SPEC-001); cuenta sus reservas activas por lavadero. Origen: SPEC-001 RF-004, DEC-206.
- Franja: hora de inicio ofrecida, calculada desde la apertura del día. Origen: DEC-203.

## Contradicciones detectadas
- Ninguna. Se comparó cada decisión con el contexto 3 y con SPEC-001 y SPEC-002 aprobadas. La reasignación de DEC-200 usa el rechazo de SPEC-002 (RF-111, BR-107), sin contradecirlo.

## Análisis de impacto
No aplica.

## Preguntas de aclaración
- OPEN-Q-210. Cuando se desactiva un puesto, ¿qué pasa con una reserva que ya empezó y está ocupando ese puesto en ese momento?
  Por qué importa: SPEC-002 y esta SPEC solo regulan reservas futuras que no han empezado; la reserva en curso no tiene regla.
  Crítica: no
  Propuesta del agente: esta SPEC no la toca; la reserva en curso se atiende hasta terminar y su tratamiento se define en SPEC-004 (estados y atención).
  Estado: Pendiente
  Responsable: estudiante
- OPEN-Q-211. Al reasignar reservas por la desactivación de un puesto (BR-206), ¿puede el sistema también reacomodar otras reservas futuras del lavadero, con las condiciones de BR-205, cuando mover solo las del puesto no basta?
  Por qué importa: con la regla literal (otro puesto Activo libre), un cambio que SPEC-002 aceptaría por simultaneidad podría rechazarse por la forma en que quedaron repartidas las reservas.
  Crítica: no
  Propuesta del agente: sí, con las mismas condiciones de BR-205 (no iniciadas, mismo lavadero, todo o nada), para que el único criterio de aceptación sea la simultaneidad de SPEC-002.
  Estado: Pendiente
  Responsable: estudiante
- OPEN-Q-212. Interpreté "horizonte medido por instante, borde incluido" así: el inicio debe ser menor o igual a (ahora + horizonte en días x 24 horas). ¿Es correcto?
  Por qué importa: define el límite exacto de BR-207 y AC-205.
  Crítica: no
  Propuesta del agente: aceptar la interpretación.
  Estado: Pendiente
  Responsable: estudiante
- OPEN-Q-213. ¿El formulario de reserva (selección y resumen) se descarta a los 30 minutos sin respuesta, como SPEC-001 BR-005 y SPEC-002 BR-114?
  Por qué importa: define el abandono del flujo de reserva.
  Crítica: no
  Propuesta del agente: sí, 30 minutos, sin crear reserva; una respuesta posterior no lo continúa.
  Estado: Pendiente
  Responsable: estudiante

## Especificación

### 1. Objetivo
Permitir que el cliente consulte horas de inicio disponibles y cree reservas confirmadas automáticamente, cumpliendo en todo momento la regla crítica de disponibilidad (contexto 3.6): sin superposición ni sobrecupo, incluso con solicitudes simultáneas.

### 2. Contexto
Esta SPEC es núcleo del proyecto junto con SPEC-002 (contexto 4). Consume horario, puestos, duraciones, tarifas y parámetros de SPEC-002. El backend verifica usuario, rol y lavadero en cada operación (contexto 3.2 y 3.3).
Decisiones del estudiante:
- DEC-200. Al crear la reserva el sistema asigna un puesto Activo concreto, libre durante todo el servicio; el cliente no elige puesto. Si el administrador desactiva un puesto con reservas futuras, el sistema intenta reasignarlas a otro puesto Activo libre; si no puede con todas, aplica la regla de SPEC-002 (rechaza la desactivación e informa cuántas y cuáles reservas hay que mover o cancelar).
- DEC-201. Cualquier puesto atiende cualquier tipo de vehículo.
- DEC-202. Todas las fechas y horas (horario, franjas, anticipación, horizonte, plazos, vencimientos) están en zona horaria America/Bogota.
- DEC-203. Las franjas se cuentan desde la apertura de cada día: hora válida = apertura + k x intervalo, y el servicio termina a más tardar al cierre (SPEC-002 BR-103). Responde a OPEN-Q-200.
- DEC-204. No hay tiempo de limpieza; cada reserva ocupa [inicio, inicio + duración) con el fin excluido. Responde a OPEN-Q-201.
- DEC-205. Anticipación mínima con borde incluido (inicio >= ahora + anticipación); horizonte medido por instante, borde incluido. Responde a OPEN-Q-202 (la interpretación del horizonte se confirma en OPEN-Q-212).
- DEC-206. El máximo de reservas activas se aplica por cliente y por lavadero; activa es una reserva Confirmada que todavía no ha empezado; el estado inicial es Confirmada (SPEC-002 DEC-107); al dejar de estar activa deja de contar. Responde a OPEN-Q-203.
- DEC-207. Se permite reacomodar reservas existentes para encajar una nueva, solo si no han empezado, dentro del mismo lavadero y del mismo día, y todo o nada. La condición de disponibilidad es que en todo instante las reservas simultáneas sean menos o igual que los puestos Activos. Criterio de asignación: primer puesto Activo libre por orden de creación. No se avisa al cliente del cambio de puesto y el cliente no ve el puesto (administrador y operario sí, en la agenda de SPEC-004). Responde a OPEN-Q-204.
- DEC-208. Antes de crear, el bot muestra un resumen (lavadero, servicio, tipo de vehículo, fecha, hora de inicio y fin, duración, precio) con botón de confirmar; la reserva se crea solo al confirmar y guarda la duración y la tarifa vigentes (SPEC-002 BR-112); solo se pide el tipo de vehículo (sin placa ni otros datos). Responde a OPEN-Q-205.
- DEC-209. La consulta de disponibilidad es solo informativa, sin retención de cupo; la validación definitiva se hace al confirmar; si el cupo se agotó, el cliente recibe un mensaje claro con las horas libres actualizadas de esa fecha y servicio, o la invitación a elegir otra fecha si no quedan. Responde a OPEN-Q-206.
- DEC-210. Un cliente puede tener reservas activas que se cruzan si hay capacidad y no pasa el máximo; una solicitud repetida idéntica (mismo lavadero, servicio, tipo y hora) no crea una segunda reserva y recibe el mensaje "ya tienes esa reserva". Responde a OPEN-Q-207.
- DEC-211. "Mis reservas activas" muestra lavadero, servicio, tipo de vehículo, fecha, hora de inicio y fin, precio y estado; de la más próxima a la más lejana; todas las activas del cliente agrupadas por lavadero; solo las propias (SPEC-001 BR-003). Responde a OPEN-Q-208.
- DEC-212. La confirmación es el mensaje inmediato al cliente con el resumen; no se avisa al administrador ni al operario de cada reserva nueva; los recordatorios son de SPEC-005 y esta SPEC no los crea. Responde a OPEN-Q-209.

### 3. Alcance
- Consulta de horas de inicio disponibles (lavadero Activo, tipo de vehículo, servicio y fecha).
- Creación de reserva con resumen, confirmación del cliente y confirmación automática de la reserva.
- Asignación de puesto y reacomodo de reservas no iniciadas.
- Reasignación de reservas cuando el administrador desactiva un puesto.
- Límite de reservas activas por cliente y por lavadero y manejo de solicitudes repetidas.
- Consulta de "Mis reservas activas".

### 4. Actores e historias de usuario
Actores: cliente, administrador, Telegram.
- HU-200. Como cliente, quiero elegir lavadero, tipo de vehículo, servicio y fecha y ver las horas de inicio disponibles, para escoger una hora que me sirva.
- HU-201. Como cliente, quiero revisar un resumen y confirmar mi reserva, para quedar con mi cita confirmada y con el precio y la duración claros.
- HU-202. Como cliente, quiero que, si otra persona toma el último cupo antes que yo, el sistema me lo diga con horas alternativas, para elegir otra hora sin empezar de cero.
- HU-203. Como lavadero, quiero que ninguna reserva se superponga ni exceda mis puestos Activos, ni siquiera con solicitudes simultáneas, para no tener cruces en la agenda.
- HU-204. Como cliente, quiero que el sistema respete el máximo de reservas activas y evite reservas repetidas por error, para no ocupar cupos de más.
- HU-205. Como cliente, quiero ver mis reservas activas agrupadas por lavadero, para saber cuándo me atienden.
- HU-206. Como administrador, quiero que al desactivar un puesto el sistema reasigne sus reservas futuras a otro puesto libre cuando sea posible, para no tener que mover cada reserva a mano.

### 5. Requisitos funcionales
- RF-200. El sistema debe permitir que el cliente elija un lavadero Activo al que está asociado, un tipo de vehículo y un servicio Activos con duración y tarifa definidas, y una fecha, y mostrarle las horas de inicio disponibles de esa fecha sin retener cupo. Origen: contexto 3.5 (pasos 1 a 3), SPEC-002 BR-104, DEC-209.
- RF-201. El sistema debe calcular una hora como disponible solo si cumple BR-202, BR-203, BR-207 y, para el cliente, no supera el máximo de BR-208. Origen: contexto 3.6, DEC-203 a DEC-206.
- RF-202. El sistema debe mostrar al cliente un resumen (lavadero, servicio, tipo de vehículo, fecha, hora de inicio y fin, duración y precio) y crear la reserva solo cuando confirma, sin pedir placa ni otros datos. Origen: DEC-208, contexto 3.3.
- RF-203. El sistema debe validar de nuevo, de forma definitiva, todas las reglas al confirmar, y crear la reserva en estado Confirmada con la duración y la tarifa vigentes, o rechazarla con un mensaje claro. Origen: DEC-206, DEC-208, DEC-209.
- RF-204. El sistema debe asignar a la reserva un puesto Activo según BR-204, reacomodando reservas según BR-205 cuando sea necesario. Origen: DEC-200, DEC-207.
- RF-205. El sistema debe, si el cupo se agotó antes de confirmar, informar al cliente con las horas libres actualizadas de esa fecha y servicio, o invitarlo a elegir otra fecha si no quedan. Origen: DEC-209.
- RF-206. El sistema debe rechazar una solicitud repetida idéntica con el mensaje "ya tienes esa reserva", sin crear otra reserva. Origen: DEC-210.
- RF-207. El sistema debe enviar al cliente, de inmediato, un mensaje de confirmación con el resumen de la reserva creada, sin avisar al administrador ni al operario. Origen: DEC-212, contexto 3.5 (paso 5).
- RF-208. El sistema debe permitir que el cliente consulte sus reservas activas con el contenido y orden de BR-213. Origen: DEC-211.
- RF-209. El sistema debe, al desactivar un puesto con reservas futuras (SPEC-002), reasignarlas según BR-206 o, si no puede con todas, aplicar el rechazo de SPEC-002 (RF-111, BR-107). Origen: DEC-200.
- RF-210. El sistema debe verificar en el backend el usuario, su rol, el lavadero y su lavadero y rol elegidos en cada operación de esta SPEC, y registrar fecha, hora y responsable de cada reserva creada. Origen: contexto 3.2 y 3.3, SPEC-001 BR-002, BR-009, BR-018.

### 6. Requisitos no funcionales
- RNF-200. Integridad ante concurrencia. Solicitudes simultáneas no producen superposición, sobrecupo, reservas duplicadas ni más reservas activas que el máximo del cliente. Se verifica con: AC-220 a AC-224. Origen: contexto 3.6.
- RNF-201. Seguridad. Ninguna operación se ejecuta si el backend no la autoriza, aunque llegue sin pasar por los menús del bot. Se verifica con: AC-200. Origen: contexto 3.2.
- RNF-202. Usabilidad. Mensajes en español que indican el resultado y, en la creación, muestran el resumen antes de confirmar. Se verifica con: AC-211, AC-213, AC-218 y AC-219. Origen: contexto 1 y 3.3.

### 7. Reglas de negocio
- BR-200. Solo un cliente asociado al lavadero Activo, con ese lavadero y el rol cliente elegidos, puede consultar disponibilidad y reservar en él; cualquier otro usuario o rol queda rechazado con el mensaje de SPEC-001 BR-002. Solo ve sus propias reservas. Origen: SPEC-001 BR-002, BR-003, BR-009, BR-016, DEC-211.
- BR-201. Solo se ofrece un servicio para un tipo de vehículo si el lavadero está Activo, el servicio y el tipo están Activos y la combinación tiene duración y tarifa (SPEC-002 BR-104); la duración y la tarifa usadas son las vigentes. Origen: SPEC-002 BR-104, BR-112, DEC-208.
- BR-202. Una hora de inicio es válida si es apertura del día + k x intervalo (k entero >= 0, intervalo de SPEC-002), el día es de atención y el servicio termina a más tardar a la hora de cierre. Origen: DEC-203, SPEC-002 BR-103.
- BR-203. Una reserva ocupa [inicio, inicio + duración) con el fin excluido y sin tiempo de limpieza. En todo instante, las reservas simultáneas deben ser menos o igual que los puestos Activos, y ninguna reserva se superpone con otra en un puesto. Origen: contexto 3.6, DEC-204, DEC-207.
- BR-204. Al crear, el sistema asigna el primer puesto Activo libre durante todo el servicio, por orden de creación del puesto. El cliente no elige ni ve el puesto y no se le avisa si luego cambia de puesto. Cualquier puesto atiende cualquier tipo de vehículo. Origen: DEC-200, DEC-201, DEC-207.
- BR-205. Si ningún puesto está libre, el sistema puede reacomodar reservas existentes para encajar la nueva solo si: no han empezado, son del mismo lavadero y del mismo día, y el resultado es todo o nada (si reacomodar no alcanza, se rechaza la nueva y no se mueve ninguna). Origen: DEC-207.
- BR-206. Al desactivar un puesto con reservas futuras, el sistema intenta reasignar cada una a otro puesto Activo libre durante todo el servicio; si no puede con todas, rechaza la desactivación e informa cuántas y cuáles reservas hay que mover o cancelar, según SPEC-002 BR-107. Ninguna reserva cambia de puesto si la desactivación se rechaza. Origen: DEC-200, SPEC-002 RF-111. Pendiente de OPEN-Q-211 (si se puede reacomodar otras reservas) y OPEN-Q-210 (reserva en curso).
- BR-207. El inicio debe ser >= ahora + anticipación mínima (borde incluido) y <= ahora + horizonte máximo (borde incluido), con los parámetros de SPEC-002 vigentes al confirmar. Origen: DEC-205, SPEC-002 BR-106. Horizonte inferido, requiere confirmación (OPEN-Q-212).
- BR-208. Un cliente no puede superar el máximo de reservas activas del lavadero (SPEC-002 BR-106), contado por cliente y por lavadero. Activa es una reserva Confirmada que todavía no ha empezado; al dejar de estarlo, deja de contar. Origen: DEC-206.
- BR-209. Una solicitud idéntica a una reserva activa del mismo cliente (mismo lavadero, servicio, tipo de vehículo y hora de inicio) no crea otra reserva. Un cliente sí puede tener reservas activas que se cruzan si hay capacidad y no pasa el máximo. Origen: DEC-210.
- BR-210. La consulta no retiene cupo; la validación definitiva ocurre al confirmar y es atómica frente a solicitudes simultáneas: si dos clientes piden el último cupo a la vez, solo uno lo obtiene y el otro recibe el mensaje de RF-205. Origen: contexto 3.6, DEC-209.
- BR-211. La reserva se crea solo cuando el cliente confirma el resumen; si cancela o no confirma, no se crea. Al crearla guarda la duración y la tarifa vigentes, que no cambian si SPEC-002 las modifica después. Solo se pide el tipo de vehículo. Origen: DEC-208, SPEC-002 BR-112. Pendiente de OPEN-Q-213 (abandono a los 30 minutos).
- BR-212. La reserva nace Confirmada, de forma automática, y el cliente recibe de inmediato el mensaje con el resumen; no se avisa al administrador ni al operario; los recordatorios son de SPEC-005. Origen: SPEC-002 DEC-107, DEC-212.
- BR-213. "Mis reservas activas" muestra lavadero, servicio, tipo de vehículo, fecha, hora de inicio y fin, precio y estado; ordenadas de la más próxima a la más lejana; todas las activas del cliente agrupadas por lavadero. Origen: DEC-211.
- BR-214. Todas las fechas y horas se evalúan y se muestran en la zona horaria America/Bogota. Origen: DEC-202.

Estados
- Reserva: nace Confirmada por la acción del cliente (RF-203) y es activa mientras no empiece. Los demás estados y transiciones (cancelación, en atención, finalizada, entre otros) y sus responsables se definen en SPEC-004. En esta SPEC no hay estado final.

### 8. Flujo principal
1. El cliente, con su lavadero y el rol cliente elegidos, abre reservar; el backend verifica permisos (RF-210, BR-200).
2. Elige tipo de vehículo, servicio y fecha (RF-200, BR-201).
3. El sistema muestra las horas de inicio disponibles (RF-201) sin retener cupo.
4. El cliente elige una hora y el sistema muestra el resumen (RF-202).
5. El cliente confirma; el sistema valida de nuevo todas las reglas (RF-203, BR-210).
6. El sistema asigna puesto, reacomodando si hace falta (RF-204), y crea la reserva Confirmada con duración y tarifa vigentes.
7. El sistema envía el mensaje de confirmación y registra fecha, hora y responsable (RF-207, RF-210).
8. El cliente puede consultar sus reservas activas (RF-208).

### 9. Flujos alternativos y de excepción
- A1. El cliente consulta "Mis reservas activas" (RF-208).
- A2. El administrador desactiva un puesto con reservas futuras: se reasignan o se rechaza (RF-209).
- E1. Usuario o rol no autorizado: se rechaza con el mensaje de SPEC-001 BR-002 (BR-200).
- E2. Cupo agotado al confirmar: no se crea; se informa con horas libres actualizadas o invitación a otra fecha (RF-205).
- E3. Hora fuera de franja, de horario, de anticipación o de horizonte, o servicio o tipo desactivado: se rechaza indicando el motivo (BR-201, BR-202, BR-207).
- E4. Máximo de reservas activas alcanzado: se rechaza indicando el máximo (BR-208).
- E5. Solicitud repetida idéntica: "ya tienes esa reserva" (RF-206).
- E6. El cliente cancela el resumen: no se crea nada (BR-211).

### 10. Casos límite
- CL-200. Dos o más clientes confirman a la vez el último cupo de una hora: solo uno obtiene la reserva y los demás reciben el mensaje con horas alternativas. Origen: contexto 3.6.
- CL-201. Servicio que termina exactamente al cierre, o que empieza exactamente cuando termina otra reserva: se permite; si termina un minuto después del cierre o se cruza un minuto, se rechaza. Origen: DEC-203, DEC-204.
- CL-202. Inicio exactamente en el borde de la anticipación mínima o del horizonte: se permite; un minuto fuera del borde, se rechaza. Origen: DEC-205.
- CL-203. Cupo agotado entre la consulta y la confirmación, o servicio, tipo o parámetros cambiados en ese lapso: se aplica la validación definitiva y se informa con horas actualizadas. Origen: DEC-209.
- CL-204. Dos solicitudes idénticas del mismo cliente al mismo tiempo: se crea una sola reserva. Origen: DEC-210.
- CL-205. Un cliente con una reserva menos que el máximo envía al mismo tiempo dos solicitudes distintas: solo una se acepta. Origen: DEC-206, contexto 3.6.
- CL-206. Dos reservas simultáneas que dependen del mismo reacomodo: el reacomodo no permite que ambas se acepten si en algún instante superarían los puestos Activos. Origen: DEC-207, contexto 3.6.
- CL-207. Desactivar un puesto cuando no se pueden reasignar todas sus reservas: se rechaza, ninguna se mueve y se informa cantidad y lista (fecha y hora). Origen: DEC-200, SPEC-002 DEC-105.

### 11. Criterios de aceptación
Conteo: 30 AC (25 sin concurrencia y 5 de concurrencia, AC-220 a AC-224). Ejemplos agrupados dentro de cada AC. En los ejemplos se supone, salvo que se diga otra cosa, un lavadero Activo con horario de lunes a viernes de 8:00 a 17:00, intervalo de 30 minutos, anticipación de 1 hora, horizonte de 30 días, máximo de 3 reservas, y "ahora" a las 7:00 del lunes 7 de diciembre de 2026, hora de Bogotá.
- AC-200. Rechazo por permisos. Dado el lavadero A, cuando una persona sin rol, un operario de A, un cliente no asociado a A, el administrador de A con el rol administrador elegido o el cliente con otro lavadero elegido intenta consultar disponibilidad o reservar en A (por el bot o directamente en el backend), entonces el sistema lo rechaza con el mensaje de SPEC-001 BR-002 y no crea nada.
- AC-201. Oferta. a) Dado un lavadero En configuración, cuando un cliente intenta reservar, entonces no está disponible. b) Dado un servicio o tipo de vehículo Inactivo, o sin duración y tarifa para esa combinación, entonces no se ofrece. c) Dado un cliente que consultó con el servicio Activo y luego el administrador lo desactiva, cuando confirma, entonces se rechaza y no se crea.
- AC-202. Franjas y horario. Con un servicio de 60 minutos y capacidad libre. a) Lunes 8:00 a 17:00, intervalo 30: las horas válidas son 8:00, 8:30, ... hasta 16:00; 16:30 no es válida. b) Intervalo 60: 8:00, 9:00, ... 16:00; 8:30 no. c) Martes de 8:15 a 17:00, intervalo 30: 8:15, 8:45, ... hasta 15:45; 16:15 no (terminaría a las 17:15). d) Domingo cerrado: sin horas.
- AC-203. Duración real y fin excluido. Dado 1 puesto Activo con una reserva de 60 minutos de 9:00 a 10:00 y un servicio de 60 minutos, entonces 10:00 está disponible, 9:30 no, 8:30 no (terminaría a las 9:30) y 8:00 sí (termina a las 9:00).
- AC-204. Anticipación. a) Con ahora 8:00 y anticipación de 1 hora, las 9:00 están disponibles y las 8:30 no. b) Con ahora 8:10, las 9:00 no y las 9:30 sí.
- AC-205. Horizonte. Con ahora el 7/12/2026 a las 8:00, horizonte de 30 días y el miércoles abierto de 8:00 a 17:00, el inicio el 6/1/2027 a las 8:00 está disponible y a las 8:30 no. Al intentar reservar un día más allá, se rechaza.
- AC-206. Sobrecupo. a) Dado un lavadero con 2 puestos Activos y 2 reservas de 60 minutos que inician a las 9:00, cuando un cliente intenta reservar a las 9:30 un servicio de 30 minutos, entonces se rechaza por falta de capacidad y no se registra. b) Dado un lavadero con 3 puestos y 1 Inactivo, cuando hay 2 reservas simultáneas, entonces el tercer cliente en ese horario no encuentra la hora disponible.
- AC-207. Asignación de puesto. Dados los puestos P1 y P2 (en ese orden de creación) y una reserva en P1 de 9:00 a 10:00, cuando un cliente reserva de 9:30 a 10:30, entonces queda en P2; cuando otro reserva de 10:00 a 11:00, entonces queda en P1; y en ningún mensaje al cliente aparece el puesto.
- AC-208. Reacomodo. Dados P1 con una reserva R1 de 10:00 a 11:00 y P2 con R2 de 11:00 a 12:00 (ambas futuras), cuando un cliente reserva de 10:30 a 11:30, entonces el sistema pasa R2 a P1 y la nueva queda en P2; ninguna se superpone, y al dueño de R2 no se le avisa.
- AC-209. Reacomodo todo o nada. Dados P1 con R1 de 10:00 a 11:00 y P2 con R2 de 10:30 a 11:30, cuando un cliente intenta reservar de 10:45 a 11:15, entonces se rechaza (habría 3 simultáneas con 2 puestos) y R1 y R2 no cambian de puesto.
- AC-210. Reservas iniciadas no se mueven. Dado "ahora" a las 10:30, P2 con R1 ya iniciada de 10:00 a 11:30 y P1 con R3 futura de 11:30 a 12:30, cuando un cliente reserva de 11:00 a 12:00, entonces R3 pasa a P2, la nueva queda en P1 y R1 se mantiene en P2.
- AC-211. Resumen y confirmación. Dado un cliente que elige una hora disponible, cuando el bot muestra el resumen (lavadero, servicio, tipo de vehículo, fecha, hora de inicio y fin, duración, precio) y el cliente cancela o no confirma, entonces no se crea la reserva; cuando confirma, se crea. En ningún paso se pide placa u otro dato además del tipo de vehículo.
- AC-212. Duración y tarifa guardadas. Dada una reserva creada con 45 minutos y 30000 pesos, cuando el administrador cambia el servicio a 60 minutos y 35000, entonces "Mis reservas activas" sigue mostrando 30000 y el fin a los 45 minutos; una reserva nueva usa 60 minutos y 35000.
- AC-213. Confirmación automática. Dado un cliente que confirma el resumen, cuando se crea la reserva, entonces su estado es Confirmada, el cliente recibe de inmediato el mensaje con el resumen, el administrador y el operario no reciben aviso, y se registran fecha, hora y responsable.
- AC-214. Máximo de reservas activas. Dado un máximo de 3 y un cliente con 3 reservas activas en A, cuando intenta una cuarta en A, entonces se rechaza indicando el máximo; cuando reserva en el lavadero B (donde tiene 0), entonces se acepta. Con un máximo de 2 y 2 activas, la tercera se rechaza.
- AC-215. Deja de contar. Dado un cliente con 3 reservas Confirmadas en A de las cuales una ya empezó (ya no es activa), cuando intenta otra, entonces se acepta porque tiene 2 activas.
- AC-216. Solicitud repetida. Dado un cliente con una reserva activa del lavadero A, servicio S, tipo T, el 9/12/2026 a las 9:00, cuando confirma de nuevo esa misma solicitud, entonces recibe "ya tienes esa reserva" y sigue con una sola reserva; con otra hora, otro servicio u otro tipo, se trata como reserva distinta.
- AC-217. Reservas cruzadas del mismo cliente. Dado un cliente con una reserva activa de 9:00 a 10:00 (servicio S, tipo T) y capacidad libre, cuando reserva de 9:30 a 10:30 otro servicio o tipo, entonces se acepta mientras no pase el máximo.
- AC-218. Cupo agotado con horas libres. Dado un cliente que consultó y vio las 9:00 disponibles, cuando otro cliente toma el último cupo y luego el primero confirma, entonces no se crea su reserva y recibe un mensaje claro con las horas libres actualizadas de esa fecha y servicio (por ejemplo 9:30, 10:00 y 10:30); la consulta no retuvo el cupo.
- AC-219. Cupo agotado sin horas. Dado el mismo caso, pero sin ninguna hora libre ese día para ese servicio, cuando el cliente confirma, entonces recibe el mensaje claro y la invitación a elegir otra fecha.
- AC-220. Concurrencia, último cupo. Dado 1 puesto Activo sin reservas, cuando dos clientes confirman al mismo tiempo la hora de las 9:00 (servicio de 60 minutos), entonces solo una reserva se crea; el otro cliente recibe el mensaje de AC-218 y puede elegir otra hora.
- AC-221. Concurrencia, varios solicitantes. Dados 2 puestos Activos, cuando tres clientes confirman al mismo tiempo 9:00 a 10:00, entonces se crean exactamente 2 reservas y la tercera se rechaza; y con 2 puestos y 1 reserva de 9:00 a 10:00, cuando tres piden a la vez la misma hora, entonces se crea 1.
- AC-222. Concurrencia, máximo por cliente. Dado un máximo de 3 y un cliente con 2 reservas activas, cuando envía al mismo tiempo dos solicitudes distintas con capacidad libre, entonces solo una se acepta y queda con 3.
- AC-223. Concurrencia, solicitud idéntica. Cuando un cliente envía al mismo tiempo dos solicitudes idénticas, entonces existe una sola reserva y la otra recibe "ya tienes esa reserva".
- AC-224. Concurrencia con reacomodo. Dados P1 con R1 de 10:00 a 11:00 y P2 con R2 de 11:00 a 12:00, cuando dos clientes piden al mismo tiempo 10:30 a 11:30, entonces solo uno se acepta (con ambos habría 3 simultáneas de 10:30 a 11:00) y el otro recibe el mensaje de cupo agotado.
- AC-225. Mis reservas activas. Dado un cliente con reservas en los lavaderos A y B, una ya iniciada y otra cancelada, cuando consulta, entonces ve solo las activas, agrupadas por lavadero, de la más próxima a la más lejana, cada una con lavadero, servicio, tipo de vehículo, fecha, hora de inicio y fin, precio y estado.
- AC-226. Solo las propias y separación. Dados dos clientes con reservas en A, cuando el primero consulta "Mis reservas activas", entonces ve solo las suyas; ni el cliente ni las consultas revelan reservas ni puestos de otro lavadero.
- AC-227. Reasignación al desactivar un puesto. Dados P1 con una reserva futura de 9:00 a 10:00 y P2 con una de 10:00 a 11:00, ambas el mismo día, cuando el administrador desactiva P1 y confirma, entonces la reserva de P1 pasa a P2, P1 queda Inactivo, nadie se superpone y a su cliente no se le avisa.
- AC-228. Reasignación imposible. Dado un lavadero con 2 puestos y 2 reservas futuras que se cruzan (7/12/2026 de 9:00 a 10:00 y de 9:30 a 10:30), cuando el administrador desactiva un puesto y confirma, entonces el sistema rechaza el cambio, informa que 1 reserva tendría que cancelarse o moverse y lista las 2 (7/12/2026 9:00 y 9:30); los 2 puestos siguen Activos y ninguna reserva cambia de puesto.
- AC-229. Zona horaria. Dado un cliente que reserva para las 16:00 de Bogotá, entonces la reserva, el resumen y "Mis reservas activas" muestran 16:00, y la anticipación, el horizonte y el vencimiento de las reservas se calculan con "ahora" en hora de Bogotá.

### 12. Dependencias
- Identificación, lavaderos, roles y permisos (SPEC-001 aprobada).
- Configuración del lavadero (SPEC-002 aprobada): horario, puestos, tipos de vehículo, servicios, duraciones, tarifas y parámetros de reserva.
- Gestión de reservas y atención (SPEC-004): estados posteriores, cancelación, modificación y agenda.
- Notificaciones y recordatorios (SPEC-005).

### 13. Restricciones
- Regla crítica de disponibilidad, incluida la concurrencia (contexto 3.6).
- El backend verifica usuario, rol y lavadero en cada operación (contexto 3.2 y 3.3).
- Separación de la información por lavadero (contexto 3.3).
- Zona horaria America/Bogota (DEC-202).
- Plazo del proyecto: se prioriza lo esencial (contexto 3.8).

### 14. Fuera de alcance
- Modificar y cancelar reservas, cambios de estado, agenda del operario e historial (SPEC-004).
- Recordatorios y avisos de cambios (SPEC-005). Reportes (SPEC-006).
- Reservas en curso en un puesto que se desactiva (pendiente OPEN-Q-210).
- Elección de puesto por el cliente, placa y otros datos del vehículo.
- Tiempo de limpieza entre reservas, retención de cupo durante la consulta, pagos y confirmación manual por el lavadero (contexto 3.9, SPEC-002 DEC-107).
- Estructura de datos, mecanismo técnico de control de concurrencia y tecnología (tema de arquitectura).

### 15. Preguntas abiertas
- OPEN-Q-200: Respondida (DEC-203).
- OPEN-Q-201: Respondida (DEC-204).
- OPEN-Q-202: Respondida (DEC-205).
- OPEN-Q-203: Respondida (DEC-206).
- OPEN-Q-204: Respondida (DEC-207).
- OPEN-Q-205: Respondida (DEC-208).
- OPEN-Q-206: Respondida (DEC-209).
- OPEN-Q-207: Respondida (DEC-210).
- OPEN-Q-208: Respondida (DEC-211).
- OPEN-Q-209: Respondida (DEC-212).
- OPEN-Q-210: Pendiente (no crítica).
- OPEN-Q-211: Pendiente (no crítica).
- OPEN-Q-212: Pendiente (no crítica).
- OPEN-Q-213: Pendiente (no crítica).

### 16. Trazabilidad
- HU-200: RF-200, RF-201; BR-200, BR-201, BR-202, BR-203, BR-207, BR-214; CL-201, CL-202; AC-200 a AC-206, AC-229.
- HU-201: RF-202, RF-203, RF-204, RF-207, RF-210; BR-204, BR-205, BR-211, BR-212; CL-206; AC-207 a AC-213.
- HU-202: RF-205; BR-210; CL-200, CL-203; AC-218, AC-219, AC-220.
- HU-203: RF-204; BR-203, BR-205, BR-210; CL-200, CL-206; AC-206, AC-208 a AC-210, AC-220, AC-221, AC-224.
- HU-204: RF-206; BR-208, BR-209; CL-204, CL-205; AC-214 a AC-217, AC-222, AC-223.
- HU-205: RF-208; BR-213; AC-225, AC-226.
- HU-206: RF-209; BR-206; CL-207; AC-227, AC-228.
- RF-200: AC-201, AC-202. RF-201: AC-202 a AC-206. RF-202: AC-211. RF-203: AC-201, AC-213. RF-204: AC-207 a AC-210. RF-205: AC-218, AC-219. RF-206: AC-216. RF-207: AC-213. RF-208: AC-225. RF-209: AC-227, AC-228. RF-210: AC-200, AC-213.
- RNF-200: AC-220 a AC-224. RNF-201: AC-200. RNF-202: AC-211, AC-213, AC-218, AC-219.
- BR-200: AC-200, AC-226. BR-201: AC-201, AC-212. BR-202: AC-202. BR-203: AC-203, AC-206. BR-204: AC-207. BR-205: AC-208, AC-209, AC-210. BR-206: AC-227, AC-228. BR-207: AC-204, AC-205. BR-208: AC-214, AC-215, AC-222. BR-209: AC-216, AC-217, AC-223. BR-210: AC-218, AC-220, AC-221. BR-211: AC-211, AC-212. BR-212: AC-213. BR-213: AC-225. BR-214: AC-229.
- CL-200: AC-220, AC-221. CL-201: AC-202, AC-203. CL-202: AC-204, AC-205. CL-203: AC-201 (c), AC-218. CL-204: AC-223. CL-205: AC-222. CL-206: AC-224. CL-207: AC-228.

### 17. Historial de cambios
- Versión 1.0: creación como Candidata a partir de la necesidad y de las decisiones y respuestas del estudiante (DEC-200 a DEC-212, que cierran OPEN-Q-200 a OPEN-Q-209). Se agregan OPEN-Q-210 a OPEN-Q-213, todas no críticas. No se aprobó nada.

## Verificación
- Completitud: cumple. Están las 17 secciones, 7 HU, 11 RF, 3 RNF, 15 BR, 8 CL y 30 AC; las 10 preguntas del estudiante están respondidas; las 4 pendientes no son críticas.
- Consistencia interna: cumple. Comparé BR-203, BR-204, BR-205 y BR-206 con RF-204, RF-209 y AC-207 a AC-210, AC-227 y AC-228 (puesto, reacomodo y reasignación); BR-207 con AC-204 y AC-205; BR-208 con AC-214 y AC-215 (activa); BR-209 con AC-216 y AC-217.
- Consistencia con el contexto: cumple. DEC-200 a DEC-212 contra 3.5, 3.6 (disponibilidad y concurrencia en BR-203, BR-210 y AC-220 a AC-224), 3.7 (parámetros de SPEC-002) y 3.9.
- Consistencia con SPEC-001 y SPEC-002: cumple. AC-228 reproduce el caso de SPEC-002 AC-109a; BR-206 usa SPEC-002 RF-111 y BR-107; BR-211 usa BR-112; BR-212 usa DEC-107; BR-200 usa BR-002, BR-009 y BR-016. Identificadores desde 200, sin repetir los de SPEC-001 (001 a 023) ni SPEC-002 (100 a 128).
- No ambigüedad: cumple. Los bordes (anticipación, horizonte, cierre, fin excluido) y el conteo de reservas activas tienen ejemplos con horas concretas.
- Verificabilidad: cumple. Los 30 AC tienen Dado, Cuando, Entonces con resultado observable; cada CL tiene AC (sección 16).
- Trazabilidad: cumple. 7 HU, 11 RF, 3 RNF, 15 BR y 8 CL aparecen en la sección 16 con al menos un AC.
- No invención: cumple. Todo viene de DEC-200 a DEC-212, del contexto o de SPEC-001 y SPEC-002 citadas. Lo inferido está marcado: horizonte como ahora + días x 24 horas (BR-207, OPEN-Q-212), reasignación sin reacomodo extendido (BR-206, OPEN-Q-211), reserva en curso (OPEN-Q-210) y abandono a 30 minutos (BR-211, OPEN-Q-213). Ninguna es crítica ni define un AC.
- Delimitación: cumple. 7 HU, 15 BR y 30 AC (25 sin concurrencia y 5 de concurrencia); sin tecnologías, modelo de datos ni mecanismos de concurrencia.

## Siguiente paso
La SPEC-003 versión 1.0 está lista para revisión. Confirma el objetivo y el alcance, las reglas de negocio, los criterios de aceptación críticos (disponibilidad, reacomodo y concurrencia), las restricciones y lo que está fuera de alcance, y responde (o acepta las propuestas de) OPEN-Q-210 a OPEN-Q-213. Si la apruebas, queda congelada y lista para el Architecture Agent.
