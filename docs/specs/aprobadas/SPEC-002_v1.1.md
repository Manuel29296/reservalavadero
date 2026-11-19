# SPEC-002. Configuración del lavadero - Versión 1.1

Estado: Aprobada y congelada
Aprobada por: el estudiante Juan Manuel Carmona Villegas, el 2026-11-19, sin cambios de contenido funcional.
Modo: Aprobación
Necesidad original: "SPEC-002" (el estudiante pide especificar la SPEC-002 del plan de la sección 4 del contexto: Configuración del lavadero - datos, horarios, días, puestos, tipos de vehículo, servicios, tarifas y duraciones).
Base: SPEC-002 v1.0 (Candidata, se conserva) y SPEC-001 v1.4 (Aprobada y congelada).

## Análisis
- Objetivo: que el administrador deje su lavadero listo para operar: datos, días y horarios de atención, puestos (capacidad real), tipos de vehículo, servicios con duración y tarifa por tipo de vehículo y parámetros de reserva; y que el lavadero pase de En configuración a Activo.
- Alcance inicial: edición de los datos del lavadero, horario y días de atención, puestos, tipos de vehículo, servicios, duraciones, tarifas, parámetros de reserva, condiciones y operación de activación del lavadero y consulta de la configuración según el rol.
- Actores: administrador del lavadero (único que configura), operario y cliente (solo consultan), Telegram como servicio externo.
- Contexto aplicable: 2.3, 2.4, 3.2, 3.3, 3.4 (módulos 1 a 4), 3.6, 3.7, 3.8, 3.9 y 4. SPEC-001 v1.4 aprobada (DEC-009, BR-002, BR-005, BR-009, BR-012, BR-016, BR-018, BR-019).

## Modelo de dominio
- Lavadero: existe por SPEC-001 con nombre, dirección, ciudad, teléfono y estado (En configuración o Activo). Tiene un solo administrador. Origen: SPEC-001 (DEC-007, DEC-009), contexto 2.4.
- Horario de atención: pertenece a un lavadero; a lo sumo un tramo por día de la semana, con hora de apertura y de cierre; los días sin tramo son días cerrados. Origen: DEC-101.
- Puesto: pertenece a un lavadero; un lavadero tiene varios; tiene un nombre y un estado (Activo o Inactivo); atiende un vehículo a la vez. La capacidad real es el número de puestos Activos. Origen: contexto 2.4, DEC-102, DEC-106.
- Tipo de vehículo: pertenece a un lavadero y lo define el lavadero; un lavadero tiene varios; estado Activo o Inactivo. Origen: contexto 2.4, DEC-106.
- Servicio: pertenece a un lavadero; un lavadero tiene varios; estado Activo o Inactivo. Origen: contexto 2.4 y 3.4 (módulo 2), DEC-106.
- Combinación servicio y tipo de vehículo: un servicio puede tener, por cada tipo de vehículo, una duración y una tarifa definidas juntas. Si no está definida, el servicio no se ofrece para ese tipo. Origen: contexto 2.4, DEC-103, DEC-104.
- Parámetros de reserva del lavadero: anticipación mínima, horizonte máximo, plazo para modificar o cancelar, máximo de reservas activas por cliente e intervalo entre franjas. Origen: DEC-107, DEC-108, DEC-111.
- Reserva (solo se menciona; la crea SPEC-003): ocupa un puesto durante toda su duración. Origen: contexto 2.4 y 3.6.

## Contradicciones detectadas
- Ninguna con el contexto ni con SPEC-001 v1.4 (ver "Verificación").

## Análisis de impacto
- DEC-109 (modificada: el cliente también consulta días y horario de atención): afecta HU-100, HU-105, RF-109, AC-106. Todos actualizados; HU-105 se divide en HU-105 (cliente) y HU-107 (operario).
- DEC-100 (modificada: puesto, tipo de vehículo y servicio deben estar Activos): afecta RF-108, BR-105, BR-104 (sin cambio de contenido), CL-102, AC-113, AC-114 y AC-127 (nuevo). Todos actualizados.
- DEC-105 (modificada: se informa cantidad y lista con fecha y hora; en capacidad solo cuentan las que sobran): afecta RF-111, BR-107 (regla de conteo), CL-100, E5, AC-109, AC-117. Todos actualizados, con números exactos en AC-109 y AC-117.
- DEC-114 (nueva: el cambio de horario que corta una reserva se rechaza siempre): afecta RF-101, RF-111, BR-103, BR-107, CL-109 (nuevo), AC-128 (nuevo). Todos actualizados.
- Buscado en toda la SPEC cualquier texto que asumiera "1 o más reservas", que el cliente no ve el horario o que bastara con que los elementos existan: no quedan.
- Cambios editoriales sin decisión nueva: división de HU-105, reescritura de AC-120b y AC-121h.
- Aprobación (2026-11-19): DEC-115 y DEC-116 solo confirman las interpretaciones (a) y (b) ya aplicadas en BR-107 y BR-103; no cambian ningún RF, BR, CL ni AC.

## Preguntas de aclaración
No hay preguntas pendientes.

## Especificación

### 1. Objetivo
Permitir que el administrador configure su lavadero (datos, horario, puestos, tipos de vehículo, servicios con duración y tarifa, y parámetros de reserva) y lo active, de modo que SPEC-003 pueda calcular disponibilidad sin superposición ni sobrecupo.

### 2. Contexto
Esta SPEC cubre los módulos 1 a 4 del contexto 3.4 y es núcleo del proyecto junto con SPEC-003 (contexto 4). El backend verifica usuario, rol y lavadero en cada operación (contexto 3.2 y 3.3). SPEC-001 aprobada dejó a esta SPEC las condiciones de activación (DEC-009 de SPEC-001) y las opciones de configuración del administrador (BR-019 de SPEC-001). La configuración es la base de la regla crítica de disponibilidad (contexto 3.6): la capacidad es el número de puestos activos y la ocupación depende de la duración.
Decisiones del estudiante (DEC-100 a DEC-113 responden a OPEN-Q-100 a OPEN-Q-113; DEC-114 es una corrección del estudiante a la v1.0; DEC-115 y DEC-116 son confirmaciones del estudiante al aprobar):
- DEC-100. Para activar el lavadero se necesita: al menos un puesto Activo, un horario con al menos un día de atención, un tipo de vehículo Activo y un servicio Activo con duración y tarifa para al menos un tipo de vehículo Activo (no basta con que existan). El administrador activa con confirmación explícita. Responde a OPEN-Q-100; precisada en la v1.1 por corrección del estudiante.
- DEC-101. El horario se define por día de la semana: el administrador marca si atiende y define hora de apertura y de cierre, un solo tramo por día y sin pausas; los días sin marcar son días cerrados. Festivos y excepciones por fecha quedan fuera de alcance. Un servicio debe terminar a más tardar a la hora de cierre. Responde a OPEN-Q-101.
- DEC-102. Los puestos son individuales, con nombre, en estado Activo o Inactivo; la capacidad es el número de puestos Activos, sin máximo definido. Responde a OPEN-Q-102.
- DEC-103. Hay una duración por servicio y tipo de vehículo, en minutos y mayor que cero, en la misma combinación que la tarifa. Responde a OPEN-Q-103.
- DEC-104. La tarifa es un precio en pesos colombianos, entero y mayor que cero, uno por servicio y tipo de vehículo; no hay condiciones particulares en esta versión; un servicio sin tarifa para un tipo de vehículo no se ofrece para ese tipo. Responde a OPEN-Q-104.
- DEC-105. Si un cambio de configuración afecta reservas futuras ya creadas, el sistema rechaza el cambio que deje alguna reserva futura activa sin puesto o fuera del horario e informa la cantidad y la lista (fecha y hora) de las reservas que tendrían que cancelarse o moverse (SPEC-004) para que el cambio sea válido. En capacidad solo cuentan las que sobran respecto a los puestos. Los cambios de duración y tarifa solo valen para reservas nuevas; las ya creadas conservan su duración y su precio. Responde a OPEN-Q-105; precisada en la v1.1 por corrección del estudiante.
- DEC-106. Puestos, servicios y tipos de vehículo solo se desactivan y se pueden reactivar; no se eliminan. Piden confirmación únicamente: activar el lavadero, desactivar un puesto, servicio o tipo de vehículo y cambiar el horario. Cambiar duración o tarifa no pide confirmación porque solo afecta reservas nuevas. Responde a OPEN-Q-106 (cambio del estudiante frente a la propuesta).
- DEC-107. La confirmación de reservas es siempre automática; la confirmación manual por el lavadero queda fuera de alcance. Son configurables por cada lavadero: anticipación mínima, horizonte máximo, plazo para modificar o cancelar y máximo de reservas activas por cliente. El intervalo entre franjas se elige entre 15, 30 o 60 minutos. Los momentos de recordatorio no se configuran aquí; se tratan en SPEC-005. Responde a OPEN-Q-107 (cambio frente a la propuesta).
- DEC-108. Valores iniciales y límites: intervalo entre franjas 30 minutos; anticipación mínima 1 hora (de 0 a 24); horizonte máximo 30 días (de 1 a 90); plazo para modificar o cancelar 2 horas antes del inicio (de 0 a 48); máximo de reservas activas por cliente 3 (de 1 a 10). Responde a OPEN-Q-108.
- DEC-109. No se permiten nombres duplicados de puesto, servicio ni tipo de vehículo dentro del mismo lavadero, comparados como en DEC-011 de SPEC-001, con máximo 100 caracteres. El operario puede consultar servicios, duraciones, horario y puestos activos, pero no modificarlos. El cliente consulta servicios, tipos de vehículo, tarifas, duraciones y los días y el horario de atención solo de lavaderos Activos. Responde a OPEN-Q-109; precisada en la v1.1 por corrección del estudiante.
- DEC-110. Desactivar un servicio o un tipo de vehículo que tiene reservas futuras activas está permitido: las reservas ya creadas se mantienen y se atienden, y solo se impide crear reservas nuevas con ese servicio o tipo. Se confirma que "reserva futura activa sin puesto" (DEC-105) significa que en algún instante habría más reservas activas simultáneas que puestos Activos. Responde a OPEN-Q-110.
- DEC-111. Los cambios de parámetros solo valen para operaciones nuevas; las reservas ya creadas no se tocan, aunque un cliente quede con más reservas que el nuevo máximo. La anticipación mínima y el plazo se ingresan en horas enteras y el horizonte máximo en días enteros. Responde a OPEN-Q-111.
- DEC-112. La regla de abandono de formularios a los 30 minutos sin respuesta (SPEC-001, BR-005) también aplica a los formularios de configuración. Responde a OPEN-Q-112.
- DEC-113. Con el lavadero Activo, se rechaza desactivar el último puesto activo, el último servicio o tipo de vehículo con combinación definida, o cerrar el último día de atención, indicando el motivo. Responde a OPEN-Q-113.
- DEC-114. Un cambio de horario que deje una reserva futura activa total o parcialmente fuera del horario se rechaza siempre, aunque haya puestos libres. Ejemplo del estudiante: reserva de 16:00 a 17:00 y nuevo cierre a las 16:30, se rechaza. Corrección del estudiante a la v1.0; precisa DEC-101 y DEC-105.
- DEC-115. El estudiante confirma, el 2026-11-19, la interpretación (a) de la v1.1: en capacidad, la "cantidad" informada es el mínimo de reservas futuras activas que habría que cancelar o mover, y la "lista" muestra las reservas en conflicto entre las que se escoge. Ya está aplicada en BR-107 (regla de conteo, literal a). Precisa DEC-105; confirmación al aprobar, sin cambio de contenido.
- DEC-116. El estudiante confirma, el 2026-11-19, la interpretación (b) de la v1.1: una reserva parcialmente fuera del horario cuenta como fuera del horario. Ya está aplicada en BR-103 y BR-107 (literal b). Precisa DEC-101 y DEC-114; confirmación al aprobar, sin cambio de contenido.

### 3. Alcance
- Edición de los datos del lavadero (nombre, dirección, ciudad, teléfono) con las reglas de BR-109.
- Horario y días de atención.
- Puestos y capacidad.
- Tipos de vehículo, servicios, duraciones y tarifas.
- Parámetros de reserva configurables y sus límites.
- Condiciones y operación de activación del lavadero.
- Consulta de la configuración según el rol.

### 4. Actores e historias de usuario
Actores: administrador, operario, cliente, Telegram.
- HU-100. Como administrador, quiero editar los datos y definir los días y horarios de atención de mi lavadero, para que los clientes sepan cuándo atiendo.
- HU-101. Como administrador, quiero definir mis puestos y cuáles están activos, para que el sistema conozca mi capacidad real.
- HU-102. Como administrador, quiero definir los tipos de vehículo y los servicios con su duración y tarifa por tipo de vehículo, para ofrecer un catálogo con precios y tiempos.
- HU-103. Como administrador, quiero configurar los parámetros de reserva de mi lavadero dentro de los límites permitidos, para que las reservas sigan mis reglas.
- HU-104. Como administrador, quiero activar mi lavadero cuando esté configurado, para que los clientes puedan encontrarlo y reservar.
- HU-105. Como cliente, quiero consultar los servicios, tipos de vehículo, tarifas, duraciones y los días y horario de atención de un lavadero Activo, para saber qué se ofrece, cuánto cuesta, cuánto tarda y cuándo atienden.
- HU-106. Como administrador, quiero que mis cambios de configuración no dejen reservas futuras en sobrecupo, superpuestas o fuera de horario, para no tener cruces en la agenda.
- HU-107. Como operario, quiero consultar los servicios, duraciones, horario y puestos activos de mi lavadero sin poder modificarlos, para organizar mi trabajo.

### 5. Requisitos funcionales
- RF-100. El sistema debe permitir que el administrador edite el nombre, la dirección, la ciudad y el teléfono de su lavadero, aplicando BR-109, sin pedir confirmación. Origen: contexto 3.4 (módulo 1) y 4, SPEC-001 BR-012, DEC-106.
- RF-101. El sistema debe permitir que el administrador defina, por día de la semana, si el lavadero atiende y su hora de apertura y de cierre (un tramo por día), exigir confirmación explícita al cambiar el horario, rechazar el cambio que deje reservas futuras activas fuera del horario (RF-111) y, con el lavadero Activo, rechazar cerrar el último día de atención. Origen: DEC-101, DEC-106, DEC-113, DEC-114.
- RF-102. El sistema debe permitir que el administrador cree puestos con nombre, los desactive con confirmación explícita y los reactive sin confirmación, calcular la capacidad real como el número de puestos Activos y, con el lavadero Activo, rechazar desactivar el último puesto activo. Origen: DEC-102, DEC-106, DEC-113.
- RF-103. El sistema debe permitir que el administrador cree y modifique tipos de vehículo, los desactive con confirmación explícita (permitido aunque tengan reservas futuras, según BR-113) y los reactive sin confirmación; no existe la operación de eliminar; con el lavadero Activo, rechaza desactivar el último tipo con combinación definida. Origen: contexto 2.4 y 3.4, DEC-106, DEC-110, DEC-113.
- RF-104. El sistema debe permitir que el administrador cree y modifique servicios, los desactive con confirmación explícita (permitido aunque tengan reservas futuras, según BR-113) y los reactive sin confirmación; no existe la operación de eliminar; con el lavadero Activo, rechaza desactivar el último servicio con combinación definida. Origen: contexto 3.4 (módulo 2), DEC-106, DEC-110, DEC-113.
- RF-105. El sistema debe permitir que el administrador defina, para cada combinación de servicio y tipo de vehículo, la duración en minutos (mayor que cero) y la tarifa, y modificarlas sin pedir confirmación. Origen: DEC-103, DEC-106.
- RF-106. El sistema debe aceptar como tarifa solo un precio en pesos colombianos, entero y mayor que cero, y ofrecer un servicio para un tipo de vehículo solo si la combinación tiene duración y tarifa definidas. Origen: DEC-104.
- RF-107. El sistema debe permitir que el administrador consulte y cambie, sin pedir confirmación, la anticipación mínima y el plazo (horas enteras), el horizonte máximo (días enteros), el máximo de reservas activas por cliente y el intervalo entre franjas (15, 30 o 60 minutos), dentro de los límites de DEC-108, asignar los valores iniciales de DEC-108 a un lavadero nuevo y aplicar los cambios solo a operaciones nuevas. Origen: DEC-107, DEC-108, DEC-111.
- RF-108. El sistema debe permitir que el administrador active su lavadero (de En configuración a Activo), con confirmación explícita, solo cuando se cumplan las condiciones de BR-105 (puesto, tipo de vehículo y servicio en estado Activo, no solo existentes), e indicar qué falta si no se cumplen. Origen: DEC-100, SPEC-001 DEC-009.
- RF-109. El sistema debe permitir que el cliente, con el lavadero y el rol cliente elegidos, consulte los servicios, tipos de vehículo, tarifas, duraciones y los días y el horario de atención de un lavadero Activo; que el operario, con su lavadero y rol elegidos, consulte servicios, duraciones, horario y puestos activos sin poder modificarlos; y que el administrador consulte toda la configuración de su lavadero. Origen: DEC-109, contexto 2.3, SPEC-001 BR-009 y BR-016.
- RF-110. El sistema debe verificar en el backend el usuario, su rol, el lavadero sobre el que actúa y su lavadero y rol elegidos en cada operación de configuración, y rechazar con el mensaje de SPEC-001 BR-002 la que no esté autorizada, sin cambios. Origen: contexto 3.2 y 3.3, SPEC-001 BR-002, BR-009, BR-018.
- RF-111. El sistema debe rechazar el cambio de configuración (desactivar un puesto, cambiar el horario o cerrar un día) que deje, en algún instante, más reservas futuras activas simultáneas que puestos Activos, o reservas futuras activas total o parcialmente fuera del horario, e informar la cantidad y la lista (fecha y hora) de las reservas que tendrían que cancelarse o moverse, calculadas con la regla de conteo de BR-107; los cambios de duración y tarifa solo aplican a reservas nuevas. Origen: contexto 3.6, DEC-105, DEC-110, DEC-114.
- RF-112. El sistema debe registrar fecha, hora y responsable de cada cambio de configuración; ese registro no se consulta desde el bot. Origen: contexto 3.3, SPEC-001 DEC-019.

### 6. Requisitos no funcionales
- RNF-100. Seguridad. Ninguna operación de configuración se ejecuta si el backend no la autoriza, aunque la solicitud llegue sin pasar por los menús del bot. Se verifica con: AC-100, con solicitudes directas al backend de usuarios sin rol, con otro rol y de otro lavadero. Origen: contexto 3.2.
- RNF-101. Integridad ante concurrencia. Un cambio de configuración y una reserva que llegan al mismo tiempo no pueden producir sobrecupo ni superposición, y dos solicitudes iguales de creación no generan elementos duplicados. Se verifica con: AC-110 y AC-111. Origen: contexto 3.6 y 3.3.
- RNF-102. Usabilidad. Los mensajes están en español, indican el resultado y, en las operaciones que piden confirmación (DEC-106), muestran un resumen antes de ejecutar; un formulario sin respuesta por 30 minutos se descarta (DEC-112). Se verifica con: AC-105, AC-117 a AC-120 y AC-124. Origen: contexto 1 y 3.3, DEC-106, DEC-112.

### 7. Reglas de negocio
- BR-100. Solo el administrador de un lavadero, con ese lavadero y el rol administrador elegidos, puede ejecutar operaciones de configuración sobre él; las opciones de configuración se muestran solo en ese caso (completa BR-019 de SPEC-001). Operario, cliente y cualquier usuario de otro lavadero quedan rechazados. Origen: contexto 2.3 y 3.2, SPEC-001 BR-009, BR-018, BR-019.
- BR-101. La configuración de cada lavadero está separada de la de los demás. Origen: contexto 2.1 y 3.3.
- BR-102. La capacidad real del lavadero es el número de puestos Activos; un puesto Inactivo no cuenta. Origen: contexto 2.4 y 3.4, DEC-102.
- BR-103. El horario tiene a lo sumo un tramo por día, de la hora de apertura a la de cierre; los días sin tramo son cerrados; un servicio solo puede reservarse dentro del horario y debe terminar a más tardar a la hora de cierre. Una reserva futura activa que, con un nuevo horario, empiece antes de la apertura, termine después del cierre o caiga en un día cerrado queda fuera del horario (BR-107). Festivos y excepciones por fecha no existen. Origen: DEC-101, DEC-114.
- BR-104. Un servicio se ofrece para un tipo de vehículo solo si la combinación tiene duración (minutos, mayor que cero) y tarifa (pesos, entero, mayor que cero), definidas juntas; el servicio y el tipo deben estar Activos. Origen: contexto 3.5 (paso 2), DEC-103, DEC-104, DEC-106.
- BR-105. El lavadero pasa de En configuración a Activo solo si tiene al menos un puesto Activo, un horario con al menos un día de atención, un tipo de vehículo Activo y un servicio Activo con duración y tarifa para al menos un tipo de vehículo Activo (los elementos Inactivos no cuentan, aunque existan), y el administrador lo confirma. Con el lavadero Activo se rechaza desactivar el último puesto activo, el último servicio o tipo con combinación definida o cerrar el último día de atención. Desactivar o eliminar el lavadero está fuera de alcance (SPEC-001). Origen: DEC-100, DEC-113, SPEC-001 DEC-009.
- BR-106. Los parámetros configurables y sus límites son: intervalo entre franjas 15, 30 o 60 minutos (inicial 30); anticipación mínima de 0 a 24 horas enteras (inicial 1); horizonte máximo de 1 a 90 días enteros (inicial 30); plazo para modificar o cancelar de 0 a 48 horas enteras antes del inicio (inicial 2); máximo de reservas activas por cliente de 1 a 10 (inicial 3). Un valor fuera de los límites o no entero se rechaza. Un cambio solo vale para operaciones nuevas. La confirmación de reservas es siempre automática y no es configurable. Origen: DEC-107, DEC-108, DEC-111.
- BR-107. Ningún cambio de configuración puede dejar, en ningún instante, más reservas activas simultáneas que puestos Activos, reservas superpuestas en un puesto ni reservas fuera del horario. Se cumple rechazando el cambio (RF-111) y también cuando el cambio y una reserva llegan al mismo tiempo. Regla de conteo al rechazar: a) por capacidad, la cantidad es el mínimo de reservas futuras activas que habría que cancelar o mover para que en ningún instante haya más reservas simultáneas que puestos Activos tras el cambio (solo cuentan las que sobran, no todas las reservas del período) y la lista muestra la fecha y la hora de las reservas en conflicto, entre las cuales basta cancelar o mover la cantidad indicada; b) por horario, la cantidad es el número de reservas futuras activas que quedarían total o parcialmente fuera del nuevo horario y la lista muestra la fecha y la hora de cada una. Origen: contexto 3.6, DEC-105, DEC-110, DEC-114, DEC-115, DEC-116.
- BR-108. Dentro de un lavadero no hay dos puestos, servicios ni tipos de vehículo con el mismo nombre (comparados como en DEC-011 de SPEC-001), y el nombre tiene máximo 100 caracteres y no puede estar vacío ni tener solo espacios. Origen: contexto 3.3, DEC-109.
- BR-109. Los datos del lavadero siguen BR-012 de SPEC-001 (obligatorios, máximo 100 caracteres, teléfono de exactamente 10 dígitos y rechazo si coinciden nombre, dirección y ciudad con otro lavadero ya registrado, con la comparación definida allí). Al editar, el propio lavadero no cuenta como otro. Origen: SPEC-001 BR-012.
- BR-110. Se registra fecha, hora y responsable de cada cambio de configuración. Origen: contexto 3.3.
- BR-111. Los puestos, servicios y tipos de vehículo no se eliminan: se desactivan y se pueden reactivar. Piden confirmación explícita únicamente activar el lavadero, desactivar un puesto, servicio o tipo de vehículo y cambiar el horario. Origen: DEC-106.
- BR-112. Un cambio de duración o de tarifa solo afecta reservas nuevas; las reservas ya creadas conservan su duración y su precio. Origen: DEC-105, DEC-106.
- BR-113. Desactivar un servicio o un tipo de vehículo con reservas futuras activas está permitido: esas reservas se mantienen y se atienden, y solo se impide crear reservas nuevas con ese servicio o tipo. Origen: DEC-110.
- BR-114. Un formulario de configuración que lleva 30 minutos sin respuesta se descarta sin guardar datos parciales, como en BR-005 de SPEC-001; una respuesta a los 29 minutos todavía lo continúa. Origen: DEC-112, SPEC-001 BR-005 y CL-026.

Estados
- Lavadero: En configuración a Activo, lo provoca el administrador con confirmación (RF-108). No hay estado final ni transición de regreso en esta SPEC (SPEC-001). El administrador puede configurar en ambos estados (SPEC-001, paso 14 del flujo principal y CL-031).
- Puesto, servicio y tipo de vehículo: Activo a Inactivo, lo provoca el administrador con confirmación; Inactivo a Activo, lo provoca el administrador sin confirmación. No hay estados finales. Desactivar un puesto está sujeto a BR-107 y BR-105; desactivar un servicio o tipo, a BR-113 y BR-105. Para activar el lavadero solo cuentan los elementos en estado Activo (BR-105).

### 8. Flujo principal
1. El administrador, con su lavadero y el rol administrador elegidos, abre las opciones de configuración; el backend verifica sus permisos (RF-110, BR-100).
2. Edita los datos del lavadero (RF-100) y define días y horario, confirmando el cambio de horario (RF-101).
3. Crea los puestos (RF-102) y los tipos de vehículo (RF-103).
4. Crea los servicios y define la duración y la tarifa de cada combinación servicio y tipo de vehículo (RF-104, RF-105, RF-106).
5. Revisa o cambia los parámetros de reserva, que parten de los valores iniciales (RF-107).
6. Pide activar el lavadero; el sistema verifica las condiciones de BR-105 (elementos Activos), muestra el resumen, pide confirmación y lo pasa a Activo (RF-108).
7. El sistema registra fecha, hora y responsable de cada cambio (RF-112).

### 9. Flujos alternativos y de excepción
- A1. El administrador cambia la configuración de un lavadero Activo: se aplican BR-105, BR-107 y RF-111, y la confirmación solo donde lo indica BR-111.
- A2. Un cliente u operario consulta la configuración permitida (RF-109).
- A3. El administrador reactiva un puesto, servicio o tipo de vehículo: se reactiva sin confirmación (RF-102 a RF-104).
- A4. El administrador desactiva un servicio o tipo con reservas futuras: se permite y las reservas se mantienen (BR-113).
- E1. Operación no autorizada: se rechaza con el mensaje de SPEC-001 BR-002 y sin cambios (RF-110).
- E2. Dato inválido, faltante, duplicado o fuera de los límites: se indica el dato con problema y la regla, y no cambia nada (BR-103, BR-104, BR-106, BR-108, BR-109).
- E3. El administrador cancela, no confirma o deja pasar 30 minutos sin responder en una operación de configuración: no se guarda nada (BR-111, BR-114).
- E4. Activación sin las condiciones mínimas, o con elementos que existen pero están Inactivos: se rechaza indicando qué falta (RF-108, BR-105).
- E5. Un cambio dejaría más reservas simultáneas que puestos Activos o reservas fuera del horario: se rechaza e informa la cantidad y la lista (fecha y hora) de las reservas que tendrían que cancelarse o moverse (RF-111, BR-107).
- E6. Con el lavadero Activo, se intenta desactivar el último puesto, servicio o tipo con combinación o cerrar el último día de atención: se rechaza indicando el motivo (BR-105).

### 10. Casos límite
- CL-100. Desactivar un puesto, cambiar el horario o cerrar un día cuando hay reservas futuras que dejarían más reservas simultáneas que puestos Activos o fuera del horario: se rechaza, se informa la cantidad y la lista (fecha y hora) según BR-107 y no queda sobrecupo ni superposición. Origen: contexto 3.6, DEC-105, DEC-110.
- CL-101. Un cambio de configuración que reduce capacidad y una reserva nueva llegan al mismo tiempo: en ningún instante hay más reservas simultáneas que puestos Activos; se acepta uno de los dos y se rechaza el otro. Origen: contexto 3.6.
- CL-102. Se intenta activar el lavadero sin cumplir las condiciones, incluso cuando el puesto, el tipo de vehículo o el servicio existen pero están Inactivos: se rechaza e indica qué falta. Origen: DEC-100.
- CL-103. El administrador envía dos solicitudes iguales al mismo tiempo para crear el mismo puesto, servicio o tipo de vehículo: se crea uno solo. Origen: contexto 3.3, DEC-109.
- CL-104. Duración o tarifa en cero, negativa, con decimales o no numérica, o un parámetro fuera de sus límites o no entero (por ejemplo, anticipación de 25 horas, de 1,5 horas o intervalo de 20 minutos): se rechaza. Origen: DEC-103, DEC-104, DEC-108, DEC-111.
- CL-105. Un administrador de otro lavadero intenta configurar el lavadero A, incluso con la solicitud directa al backend: se rechaza sin cambios y sin revelar datos de A. Origen: contexto 3.2 y 3.3.
- CL-106. Desactivar un servicio o tipo de vehículo que tiene reservas futuras activas: se permite; las reservas se mantienen y solo se impiden las nuevas. Origen: DEC-110.
- CL-107. Con el lavadero Activo, desactivar el último puesto activo, el último servicio o tipo con combinación definida o cerrar el último día de atención: se rechaza indicando el motivo. Origen: DEC-113.
- CL-108. Un parámetro se cambia a un valor menor que el uso actual (por ejemplo, máximo de 2 reservas cuando un cliente ya tiene 3): el cambio se acepta y las reservas existentes no se tocan. Origen: DEC-111.
- CL-109. Un cambio de horario corta una reserva (reserva de 16:00 a 17:00 y nuevo cierre a las 16:30): se rechaza siempre, aunque haya puestos libres, e informa la reserva afectada. Si el nuevo cierre es igual o posterior al fin de la reserva (17:00), se acepta. Origen: DEC-114, DEC-116, RF-111.

### 11. Criterios de aceptación
Conteo: 29 AC (27 sin concurrencia, dentro del límite de 30; 2 de concurrencia, AC-110 y AC-111, excepción de la regla 12).
- AC-100. Rechazo por falta de permiso. Dado el lavadero A, cuando una persona sin rol, un cliente de A, un operario de A, un administrador de otro lavadero o el administrador de A con otro lavadero o rol elegido envía al backend (por el bot o directamente) cualquier operación de configuración de A (editar datos, cambiar horario, crear o desactivar puesto, servicio o tipo de vehículo, cambiar duración o tarifa, cambiar parámetros, activar el lavadero), entonces el sistema la rechaza con el mensaje de SPEC-001 BR-002, no cambia nada y no muestra datos de A.
- AC-101. Separación entre lavaderos. Dados los lavaderos A y B con configuración distinta, cuando el administrador de A consulta su configuración, entonces solo ve la de A.
- AC-102. Edición de datos. Dado el administrador de A con A y el rol administrador elegidos, cuando cambia el teléfono a "3001234567", entonces el teléfono queda actualizado sin pedir confirmación y se registra fecha, hora y responsable.
- AC-103. Duplicado al editar. Ejemplos: a) Dado el lavadero B registrado como "Lavadero El Sol", "Calle 10 # 5-20", "Manizales", cuando el administrador de A cambia sus datos a "  lavadero el sól ", "CALLE 10#5 - 20", "manizales", entonces el sistema rechaza el cambio y no revela datos de B. b) Dado el lavadero A, cuando su administrador cambia solo el teléfono manteniendo nombre, dirección y ciudad, entonces el cambio se acepta (no se compara contra sí mismo).
- AC-104. Validación de datos del lavadero. Dado el administrador de A, cuando edita con un valor vacío o de solo espacios (nombre, dirección, ciudad o teléfono), un nombre, dirección o ciudad de 101 caracteres, o un teléfono de 9 u 11 dígitos o con caracteres que no son dígitos, entonces el sistema lo rechaza indicando el dato y la regla, y no cambia nada.
- AC-105. Cancelar o no confirmar. Ejemplos, cada uno por separado: a) el administrador pide activar el lavadero, ve el resumen y cancela: sigue En configuración. b) pide desactivar el puesto P y no confirma: P sigue Activo. c) pide desactivar un servicio y cancela: sigue Activo. d) pide desactivar un tipo de vehículo y cancela: sigue Activo. e) pide cambiar el horario y cancela: el horario no cambia.
- AC-106. Consulta del cliente. Dado un lavadero Activo A con servicios, tarifas, duraciones, días y horario de atención (lunes de 8:00 a 17:00, domingo cerrado) y otro lavadero B, cuando un cliente con A y el rol cliente elegidos consulta, entonces ve los servicios, tipos de vehículo, tarifas y duraciones de A (solo de las combinaciones ofrecidas), ve que A atiende los lunes de 8:00 a 17:00 y que el domingo está cerrado, y no ve nada de B.
- AC-107. Lavadero En configuración. Dado el lavadero A En configuración, cuando un cliente intenta consultarlo o asociarse, entonces el sistema le informa que no está disponible (SPEC-001 BR-016).
- AC-108. Trazabilidad. Dado un cambio de configuración completado por el administrador de A, cuando se revisa técnicamente el registro, entonces aparecen la fecha, la hora y el administrador responsable, y ninguna opción del bot muestra ese registro.
- AC-109. Capacidad y reservas futuras. Ejemplos: a) Dado un lavadero con 2 puestos Activos y 2 reservas futuras que se cruzan (7 de diciembre de 2026 de 9:00 a 10:00 y de 9:30 a 10:30), cuando el administrador pide desactivar un puesto y confirma, entonces el sistema rechaza el cambio, informa que 1 reserva tendría que cancelarse o moverse y lista las 2 reservas en conflicto (7/12/2026 9:00 y 7/12/2026 9:30), y los 2 puestos siguen Activos. b) Dado un lavadero con 2 puestos Activos y 1 reserva futura de 9:00 a 10:00, cuando el administrador desactiva un puesto y confirma, entonces el puesto queda Inactivo y no hay sobrecupo. c) Dado un lavadero con 2 puestos Activos y 2 reservas futuras seguidas (9:00 a 10:00 y 10:00 a 11:00) que no se cruzan, cuando el administrador desactiva un puesto y confirma, entonces el puesto queda Inactivo, porque en ningún instante hay más de una reserva simultánea. d) Dado un lavadero con 2 puestos Activos y 4 reservas futuras, dos que se cruzan el 7/12/2026 (9:00 a 10:00 y 9:30 a 10:30) y otras dos que se cruzan el 8/12/2026 (14:00 a 15:00 y 14:30 a 15:30), cuando el administrador pide desactivar un puesto y confirma, entonces el sistema rechaza el cambio, informa que 2 reservas tendrían que cancelarse o moverse (una por cada cruce) y lista las 4 reservas con fecha y hora.
- AC-110. Concurrencia: cambio y reserva. Dado un lavadero con 2 puestos Activos y 1 reserva activa de 9:00 a 10:00, cuando al mismo tiempo el administrador confirma desactivar un puesto y un cliente intenta una segunda reserva de 9:00 a 10:00, entonces en ningún instante hay más de una reserva simultánea por puesto Activo: se acepta uno de los dos y se rechaza el otro.
- AC-111. Concurrencia: solicitudes duplicadas. Dado el administrador de A, cuando llegan al mismo tiempo dos solicitudes iguales de crear el servicio "Lavado básico", entonces existe un solo servicio con ese nombre.
- AC-112. Configurar En configuración. Dado el lavadero A En configuración, cuando su administrador cambia su configuración, entonces el cambio se aplica (SPEC-001 CL-031).
- AC-113. Activación rechazada por faltantes. Dado un lavadero En configuración, cuando el administrador pide activarlo faltando, por separado, a) puestos (ninguno creado), b) un día de atención, c) tipos de vehículo (ninguno creado), d) servicios (ninguno creado) o e) una duración y tarifa para algún tipo de vehículo Activo, entonces el sistema lo rechaza e indica lo que falta, y sigue En configuración.
- AC-114. Activación exitosa. Dado un lavadero En configuración con un puesto Activo, un día de atención, un tipo de vehículo Activo y un servicio Activo con duración y tarifa para ese tipo, cuando el administrador confirma la activación, entonces pasa a Activo, aparece en la lista de lavaderos para clientes (SPEC-001 AC-026) y se registra fecha, hora y responsable.
- AC-115. Nombres duplicados y longitud. Dado el administrador de A con el servicio "Lavado Básico", cuando crea otro servicio llamado "  lavado basico " (o un puesto o tipo de vehículo repetido), entonces lo rechaza por duplicado; con un nombre de 101 caracteres o solo espacios lo rechaza; con un nombre de 100 caracteres lo acepta.
- AC-116. Horario. Ejemplos: a) Dado el administrador de A, cuando define lunes de 8:00 a 17:00 y deja el domingo sin marcar, entonces el lunes atiende en ese tramo y el domingo es día cerrado. b) Cuando define un día con apertura 17:00 y cierre 8:00 o igual a la apertura, entonces el sistema lo rechaza. c) Dado un servicio de 60 minutos y un horario que cierra a las 17:00, entonces solo puede iniciar a las 16:00 o antes (verifica la regla; las franjas las calcula SPEC-003).
- AC-117. Cambio de horario. Ejemplos: a) Dado un lavadero sin reservas futuras fuera del nuevo horario, cuando el administrador cambia el horario y confirma el resumen, entonces el nuevo horario queda guardado. b) Dado un lavadero con 1 reserva futura el viernes 4 de diciembre de 2026 a las 16:00, cuando el administrador pide cerrar los viernes y confirma, entonces el sistema rechaza el cambio, informa que 1 reserva tendría que cancelarse o moverse, lista esa reserva (4/12/2026 16:00) y el horario no cambia. c) Dado un lavadero con 2 reservas futuras el viernes (4/12/2026 a las 9:00 y a las 16:00), cuando el administrador pide cerrar los viernes y confirma, entonces el sistema rechaza el cambio, informa 2 reservas y lista las dos con fecha y hora.
- AC-118. Capacidad por puestos activos. Dado un lavadero con 3 puestos de los cuales 2 están Activos, cuando se consulta la capacidad, entonces es 2; al reactivar el tercero sin confirmación, entonces es 3.
- AC-119. Duración y tarifa. Ejemplos: a) Dado el servicio "Lavado básico" y el tipo "Automóvil", cuando el administrador define 45 minutos y 30000 pesos, entonces la combinación queda ofrecida sin pedir confirmación. b) Cuando define duración 0, negativa, con decimales o tarifa 0, negativa, con decimales o no numérica, entonces el sistema lo rechaza. c) Dado el tipo "Moto" sin tarifa ni duración para "Lavado básico", entonces el servicio no se ofrece para ese tipo. d) Dada una reserva ya creada con 45 minutos y 30000 pesos, cuando el administrador cambia a 60 minutos y 35000, entonces la reserva conserva 45 minutos y 30000 pesos y las reservas nuevas usan los nuevos valores.
- AC-120. Desactivar servicio o tipo de vehículo, y no eliminar. Ejemplos: a) Dado un servicio Activo, cuando el administrador pide desactivarlo y confirma, entonces queda Inactivo, no se ofrece a clientes para reservas nuevas y puede reactivarse sin confirmación. b) Dado un servicio, tipo de vehículo o puesto existente (Activo o Inactivo), cuando el administrador revisa las opciones del bot y además envía directamente al backend una solicitud de eliminarlo, entonces el bot no muestra ninguna opción de eliminar, el backend rechaza la solicitud sin cambios y el elemento sigue existiendo y consultable.
- AC-121. Parámetros. Ejemplos: a) Dado un lavadero nuevo, cuando se consultan los parámetros, entonces son intervalo 30 minutos, anticipación 1 hora, horizonte 30 días, plazo 2 horas y máximo 3 reservas. b) Dado el administrador, cuando asigna intervalo 15 o 60, entonces se acepta; con 20, se rechaza. c) Anticipación 0 o 24 se acepta; 25, se rechaza. d) Horizonte 1 o 90 se acepta; 0 o 91, se rechaza. e) Plazo 0 o 48 se acepta; 49, se rechaza. f) Máximo 1 o 10 se acepta; 0 u 11, se rechaza. g) Anticipación de 1,5 horas, horizonte de 2,5 días o plazo de 2,5 horas se rechazan por no ser enteros. h) Dado el administrador de A con las opciones de parámetros abiertas, cuando revisa la lista de parámetros que ofrece el bot y envía directamente al backend una solicitud de activar la confirmación manual de reservas, entonces el bot muestra solo los cinco parámetros de BR-106 sin ninguna opción de confirmación manual y el backend rechaza la solicitud sin cambios. i) Cambiar un parámetro no pide confirmación.
- AC-122. Reactivar. Dado un puesto, servicio o tipo de vehículo Inactivo, cuando el administrador lo reactiva, entonces queda Activo sin pedir confirmación.
- AC-123. Consulta del operario. Dado un lavadero A con servicios, duraciones, horario y puestos, cuando un operario de A con A y el rol operario elegidos los consulta, entonces los ve; cuando intenta modificarlos, entonces el sistema lo rechaza (AC-100) y no cambia nada.
- AC-124. Abandono del formulario de configuración. Ejemplos: a) Dado un cambio de horario en curso en el que el bot pidió la hora de cierre a las 10:00, cuando el administrador no responde hasta las 10:30, entonces el formulario se descarta, el horario no cambia y una respuesta a las 10:31 no lo continúa. b) Dado ese mismo formulario, cuando responde a las 10:29, entonces continúa con el siguiente paso.
- AC-125. Desactivar con reservas futuras. Ejemplos: a) Dado el servicio "Polichado" con 2 reservas futuras activas, cuando el administrador lo desactiva y confirma, entonces queda Inactivo, las 2 reservas siguen activas y se atienden, y un cliente nuevo no puede reservarlo. b) Lo mismo para el tipo de vehículo "Moto" con reservas futuras.
- AC-126. Último elemento con el lavadero Activo. Dado un lavadero Activo, cuando el administrador pide desactivar, por separado, a) su único puesto activo, b) su único servicio con combinación definida, c) su único tipo de vehículo con combinación definida o d) cerrar su único día de atención, entonces el sistema lo rechaza indicando el motivo y nada cambia.
- AC-127. Activación con elementos Inactivos. Dado un lavadero En configuración, cuando el administrador pide activarlo estando, por separado, a) su único puesto Inactivo, b) su único tipo de vehículo Inactivo, c) su único servicio Inactivo (aunque tenga duración y tarifa) o d) la única combinación con un servicio o tipo Inactivo (el otro Activo), entonces el sistema lo rechaza e indica qué elemento debe estar Activo, y sigue En configuración; al reactivar el elemento y volver a pedir la activación con todo lo demás cumplido, entonces la activación se acepta.
- AC-128. Cambio de horario que corta una reserva. Ejemplos: a) Dado un lavadero con 3 puestos Activos y una reserva futura el viernes 4 de diciembre de 2026 de 16:00 a 17:00, cuando el administrador cambia la hora de cierre del viernes a las 16:30 y confirma, entonces el sistema rechaza el cambio aunque haya puestos libres, informa que 1 reserva tendría que cancelarse o moverse, lista esa reserva (4/12/2026 16:00) y el horario no cambia. b) Dado el mismo caso, cuando el nuevo cierre es a las 17:00, entonces el cambio se acepta. c) Dado el mismo caso, cuando la nueva apertura del viernes es a las 16:30, entonces el cambio se rechaza por la misma razón.

### 12. Dependencias
- Identificación, lavaderos, roles y permisos (SPEC-001 aprobada): administrador, lavadero y rol elegidos, estados del lavadero, BR-002, BR-005, BR-009, BR-012, BR-016 y BR-018.
- Disponibilidad y creación de reservas (SPEC-003): consume horarios, puestos, duraciones, tarifas y parámetros.
- Gestión de reservas (SPEC-004): cancelar o mover las reservas que impiden un cambio (DEC-105).
- Notificaciones y recordatorios (SPEC-005): momentos de recordatorio, que no se configuran aquí.

### 13. Restricciones
- El backend verifica usuario, rol y lavadero en cada operación (contexto 3.2 y 3.3).
- Separación de la información por lavadero (contexto 3.3).
- Regla crítica de disponibilidad (contexto 3.6).
- Plazo del proyecto: se prioriza lo esencial (contexto 3.8).

### 14. Fuera de alcance
- Pagos en línea, facturación electrónica y contabilidad (contexto 3.9).
- Inventario de insumos y nómina de empleados (contexto 3.9).
- Desactivar o eliminar el lavadero, transferir la administración y varios administradores (SPEC-001).
- Eliminar puestos, servicios o tipos de vehículo (DEC-106).
- Confirmación manual de reservas por el lavadero (DEC-107).
- Condiciones particulares de tarifa (DEC-104) y festivos o excepciones de horario por fecha (DEC-101).
- Momentos de recordatorio: SPEC-005.
- Cálculo de franjas y creación de reservas: SPEC-003.
- Cancelación o movimiento de reservas: SPEC-004. Reportes: SPEC-006.
- Estructura de datos, interfaz técnica y tecnología (tema de arquitectura).

### 15. Preguntas abiertas
- OPEN-Q-100: Respondida (DEC-100).
- OPEN-Q-101: Respondida (DEC-101).
- OPEN-Q-102: Respondida (DEC-102).
- OPEN-Q-103: Respondida (DEC-103).
- OPEN-Q-104: Respondida (DEC-104).
- OPEN-Q-105: Respondida (DEC-105).
- OPEN-Q-106: Respondida (DEC-106).
- OPEN-Q-107: Respondida (DEC-107).
- OPEN-Q-108: Respondida (DEC-108).
- OPEN-Q-109: Respondida (DEC-109).
- OPEN-Q-110: Respondida (DEC-110).
- OPEN-Q-111: Respondida (DEC-111).
- OPEN-Q-112: Respondida (DEC-112).
- OPEN-Q-113: Respondida (DEC-113).

### 16. Trazabilidad
- HU-100: RF-100, RF-101; BR-103, BR-109, BR-114; CL-109; AC-102, AC-103, AC-104, AC-116, AC-117, AC-124, AC-128.
- HU-101: RF-102; BR-102, BR-111; CL-103, CL-107; AC-111, AC-118, AC-122, AC-126.
- HU-102: RF-103, RF-104, RF-105, RF-106; BR-104, BR-108, BR-111, BR-112, BR-113; CL-103, CL-104, CL-106, CL-107; AC-111, AC-115, AC-119, AC-120, AC-125, AC-126.
- HU-103: RF-107; BR-106; CL-104, CL-108; AC-121.
- HU-104: RF-108; BR-105; CL-102; AC-105, AC-112, AC-113, AC-114, AC-127.
- HU-105 (cliente): RF-109; BR-101; AC-101, AC-106, AC-107.
- HU-106: RF-111; BR-107; CL-100, CL-101, CL-109; AC-109, AC-110, AC-117, AC-128.
- HU-107 (operario): RF-109; BR-100; AC-100, AC-123.
- Total: 8 HU (HU-100 a HU-107), dentro del límite de la regla 12.
- RF-100: AC-102, AC-103, AC-104. RF-101: AC-116, AC-117, AC-126, AC-128. RF-102: AC-105, AC-109, AC-118, AC-122, AC-126. RF-103: AC-105, AC-120, AC-125, AC-126. RF-104: AC-105, AC-120, AC-125, AC-126. RF-105: AC-119. RF-106: AC-119. RF-107: AC-121. RF-108: AC-105, AC-113, AC-114, AC-127. RF-109: AC-106, AC-123. RF-110: AC-100. RF-111: AC-109, AC-117, AC-128. RF-112: AC-108.
- RNF-100: AC-100. RNF-101: AC-110, AC-111. RNF-102: AC-105, AC-117, AC-119, AC-120, AC-124.
- BR-100: AC-100. BR-101: AC-101. BR-102: AC-118. BR-103: AC-116, AC-128. BR-104: AC-119, AC-127. BR-105: AC-113, AC-114, AC-126, AC-127. BR-106: AC-121. BR-107: AC-109, AC-110, AC-128. BR-108: AC-115. BR-109: AC-103, AC-104. BR-110: AC-108. BR-111: AC-105, AC-120. BR-112: AC-119. BR-113: AC-125. BR-114: AC-124.
- CL-100: AC-109, AC-117, AC-128. CL-101: AC-110. CL-102: AC-113, AC-127. CL-103: AC-111. CL-104: AC-119, AC-121. CL-105: AC-100. CL-106: AC-125. CL-107: AC-126. CL-108: AC-121 (i, cambio sin tocar lo existente) y AC-119 d (reservas existentes conservan lo creado). CL-109: AC-128.
- DEC-115: BR-107 (literal a); AC-109. DEC-116: BR-103, BR-107 (literal b), CL-109; AC-117, AC-128.

### 17. Historial de cambios
- Versión 0.1: creación a partir de la necesidad (SPEC-002 del plan, sección 4 del contexto). 10 preguntas abiertas.
- Versión 0.2: se registran DEC-100 a DEC-109 (DEC-106 y DEC-107 son cambios frente a la propuesta del agente). Se reescriben RF-100 a RF-112, RNF-102, BR-102 a BR-109, flujos, CL-100 a CL-105 y todos los AC. Se agregan BR-111, BR-112, A3, CL-106, CL-107, AC-116 a AC-123 y OPEN-Q-110 a OPEN-Q-113.
- Versión 1.0: se registran DEC-110 a DEC-113 (respuestas a OPEN-Q-110 a OPEN-Q-113, todas aceptando la propuesta del agente). Se reescriben RF-101 a RF-104, RF-107, RF-111, RNF-102, BR-105, BR-106, BR-107, E3, CL-100, CL-104, CL-106, CL-107, AC-105, AC-109, AC-120 y AC-121, y los estados. Se agregan BR-113, BR-114, A4, E6, CL-108, AC-124, AC-125 y AC-126. No quedan preguntas abiertas ni contenido inferido; pasa a Candidata.
- Versión 1.1: correcciones por la revisión del user-story-reviewer y respuestas del estudiante. 1) DEC-109 modificada (el cliente consulta días y horario): se corrigen HU-100, RF-109 y AC-106. 2) DEC-100 modificada (puesto, tipo y servicio deben estar Activos): se precisan RF-108, BR-105, CL-102, AC-113 y AC-114; se agrega AC-127. 3) DEC-105 modificada (cantidad y lista con fecha y hora; en capacidad solo cuentan las que sobran): se reescriben RF-111, BR-107 (regla de conteo), CL-100, E5, AC-109 (con ejemplos de 1 y 2 reservas) y AC-117 (con ejemplos de 1 y 2 reservas). 4) DEC-114 nueva (cambio de horario que corta una reserva): se actualizan RF-101, RF-111 y BR-103; se agregan CL-109 y AC-128. 5) HU-105 se divide en HU-105 (cliente) y HU-107 (operario), sin tocar HU-100 ni HU-102; total 8 HU; se ajusta la trazabilidad. 6) AC-120b y AC-121h reescritos en formato Dado, Cuando, Entonces con acción observable (AC-120b ahora incluye también el puesto, por BR-111). No se renumeró ni se eliminó ningún identificador. Sin preguntas abiertas.
- Versión 1.1, aprobación (2026-11-19): el estudiante Juan Manuel Carmona Villegas aprueba la v1.1 y confirma las interpretaciones (a) y (b) de "No invención"; se registran como DEC-115 y DEC-116 y se citan en el origen de BR-107, CL-109 y la trazabilidad. El estado pasa de Candidata a Aprobada y congelada. No cambió ninguna HU, RF, RNF, BR (salvo la cita de origen en BR-107), CL (salvo la cita de origen en CL-109) ni AC.

## Verificación
- Completitud: cumple. Están las 17 secciones, 8 HU, 13 RF, 3 RNF, 15 BR, 10 CL y 29 AC; las 14 preguntas están respondidas y DEC-114 registrada.
- Consistencia interna: cumple. Comparé RF-109 con HU-105, HU-107, AC-106 y AC-123 (el cliente ve días y horario); RF-108, BR-105, CL-102, AC-113, AC-114 y AC-127 (elementos Activos); RF-111, BR-107, CL-100, E5, AC-109 y AC-117 (cantidad y lista con fecha y hora, sin "1 o más"); RF-101, BR-103, CL-109 y AC-128 (reserva cortada); las confirmaciones de BR-111 con RNF-102 y los AC que las mencionan. Busqué restos de "1 o más", "cuántas reservas" y "basta con que existan": no quedan.
- Consistencia con el contexto: cumple. Comparé DEC-100 a DEC-116 con 3.4 (módulos 1 a 4), 3.6, 3.7 y 3.9: sin contradicciones; la regla de conteo y el rechazo de reservas fuera del horario refuerzan 3.6.
- Consistencia con SPEC-001 v1.4: cumple. Sin cambios en los vínculos verificados en la v1.0 (DEC-009, BR-002, BR-005, BR-009, BR-012, BR-016, BR-018, BR-019, AC-026, CL-031); el cliente ve el horario solo de lavaderos Activos, como exige BR-016. Los identificadores (100 en adelante) no repiten los de SPEC-001.
- No ambigüedad: cumple. Los AC modificados traen cifras y fechas concretas (cantidad 1 o 2 según el caso); la regla de conteo está en BR-107.
- Verificabilidad: cumple. Los 29 AC tienen Dado, Cuando, Entonces (AC-120b y AC-121h reescritos con acción observable); cada CL tiene AC (sección 16).
- Trazabilidad: cumple. 8 HU (HU-100 a HU-107), 13 RF, 3 RNF, 15 BR y 10 CL aparecen en la sección 16 con al menos un AC.
- No invención: cumple. Toda cifra y regla viene de DEC-100 a DEC-116, del contexto o de SPEC-001 citada. Interpretaciones de la v1.1: (a) la "cantidad" en capacidad es el mínimo de reservas a cancelar o mover y la "lista" muestra las reservas en conflicto entre las que se escoge: CONFIRMADA por el estudiante el 2026-11-19 (DEC-115); (b) una reserva parcialmente fuera del horario cuenta como fuera del horario: CONFIRMADA por el estudiante el 2026-11-19 (DEC-116); (c) las derivaciones de la v1.0 (apertura anterior al cierre, el propio lavadero no cuenta como duplicado, cliente y operario consultan con su lavadero y rol elegidos) no fueron confirmadas por separado: quedan aprobadas junto con el resto de la SPEC al aprobarla el estudiante.
- Delimitación: cumple. 8 HU, 15 BR y 27 AC sin concurrencia (dentro de los límites de la regla 12); sin tecnologías ni modelo de datos; fuera de alcance según contexto 3.9, SPEC-001 y SPEC-003 a SPEC-006.

## Siguiente paso
La SPEC-002 versión 1.1 quedó aprobada y congelada el 2026-11-19, aprobada por el estudiante.
