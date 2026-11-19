# SPEC-002. Configuración del lavadero - Versión 0.2

Estado: Borrador
Modo: Iteración
Necesidad original: "SPEC-002" (el estudiante pide especificar la SPEC-002 del plan de la sección 4 del contexto: Configuración del lavadero - datos, horarios, días, puestos, tipos de vehículo, servicios, tarifas y duraciones).
Base: SPEC-002 v0.1 (Borrador, se conserva) y SPEC-001 v1.4 (Aprobada y congelada), leída completa (620 líneas).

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
- Combinación servicio y tipo de vehículo: un servicio puede tener, por cada tipo de vehículo, una duración y una tarifa definidas juntas (una duración y una tarifa por combinación). Si no está definida, el servicio no se ofrece para ese tipo. Origen: contexto 2.4, DEC-103, DEC-104.
- Parámetros de reserva del lavadero: anticipación mínima, horizonte máximo, plazo para modificar o cancelar, máximo de reservas activas por cliente e intervalo entre franjas. Origen: DEC-107, DEC-108.
- Reserva (solo se menciona; la crea SPEC-003): ocupa un puesto durante toda su duración. Origen: contexto 2.4 y 3.6.

## Contradicciones detectadas
- Ninguna con el contexto ni con SPEC-001 v1.4. Las respuestas del estudiante no contradicen la sección 3: la confirmación siempre automática resuelve uno de los parámetros de 3.7. Verificación contra SPEC-001 en la sección "Verificación".

## Análisis de impacto
- DEC-100 a DEC-105 (aceptan las propuestas del agente): sin cambio de texto; pasan de Pendiente a decididos. Afectan RF-101, RF-102, RF-105, RF-106, RF-108, RF-111, BR-102 a BR-105, BR-107, CL-100, CL-102, CL-104 y AC-109, AC-113, AC-114, AC-116 a AC-119. Todos reescritos. Las frases "pendiente de OPEN-Q-100 a OPEN-Q-105" se eliminaron de toda la SPEC.
- DEC-103 (duración y tarifa en la misma combinación): afecta RF-105, RF-106, BR-104, CL-104, HU-102 y AC-119. Todos actualizados; se unificaron RF-105 y RF-106 en la misma combinación.
- DEC-106 (cambio frente a la propuesta: solo piden confirmación activar el lavadero, desactivar puesto, servicio o tipo de vehículo, y cambiar horario; cambiar duración o tarifa no la pide): afecta RF-100 (se quitó la confirmación de la edición de datos del lavadero), RF-102, RF-103, RF-104, RF-105, RF-106, RF-107, RNF-102, BR-111, BR-112, A1, E3, CL-103 (doble solicitud en lugar de doble confirmación), AC-102, AC-105, AC-111, AC-117, AC-119, AC-120 y AC-121. Todos actualizados.
- DEC-107 (cambio: la confirmación es siempre automática; configurables solo cuatro parámetros más el intervalo entre 15, 30 o 60): afecta RF-107, BR-106, la sección 14 (confirmación manual fuera de alcance), AC-121 y la dependencia con SPEC-005 (los momentos de recordatorio no se configuran aquí). Todos actualizados.
- DEC-108 (valores iniciales y límites): afecta RF-107, BR-106, AC-121 y CL-104. Todos actualizados.
- DEC-109: afecta RF-109, BR-108, CL-103 y AC-106, AC-115 y AC-123. Todos actualizados.
- Se eliminó de AC-105 el plazo de 30 minutos que v0.1 tomaba de SPEC-001 sin decisión del estudiante (ahora es OPEN-Q-112).

## Preguntas de aclaración
- OPEN-Q-110. Cuando el administrador desactiva un servicio o un tipo de vehículo que tiene reservas futuras activas, ¿qué pasa? (OPEN-Q-105 solo definió el rechazo por puesto u horario.) Además, confirma esta interpretación de DEC-105: "reserva futura activa sin puesto" significa que, en algún instante, habría más reservas activas simultáneas que puestos activos.
  Por qué importa: define RF-111, BR-107, CL-106 y AC-109 y AC-120.
  Crítica: sí
  Propuesta del agente: se permite desactivar; las reservas ya creadas se mantienen y se atienden, y solo se impide crear reservas nuevas con ese servicio o tipo. No genera sobrecupo porque no cambia la ocupación. Y sí, la interpretación es correcta.
  Estado: Pendiente
  Responsable: estudiante

- OPEN-Q-111. ¿Los cambios de parámetros (anticipación, horizonte, plazo, máximo de reservas, intervalo) solo valen para reservas y operaciones nuevas? ¿Se ingresan en horas enteras (anticipación y plazo) y días enteros (horizonte)?
  Por qué importa: define BR-106 y AC-121; SPEC-003 y SPEC-004 los aplican.
  Crítica: no
  Propuesta del agente: sí, solo valen para operaciones nuevas; las reservas ya creadas no se tocan, aunque un cliente quede con más reservas que el nuevo máximo. Horas y días enteros.
  Estado: Pendiente
  Responsable: estudiante

- OPEN-Q-112. ¿El abandono de un formulario a los 30 minutos sin respuesta (SPEC-001, BR-005) también aplica a los formularios de configuración?
  Por qué importa: define AC-105 y E3.
  Crítica: no
  Propuesta del agente: sí, la misma regla de 30 minutos.
  Estado: Pendiente
  Responsable: estudiante

- OPEN-Q-113. Con el lavadero ya Activo, ¿se puede dejar sin ningún puesto activo, sin ningún servicio o tipo de vehículo activo con combinación definida, o sin ningún día de atención?
  Por qué importa: define BR-105, CL-107 y las transiciones de los estados (SPEC-001 no permite desactivar el lavadero).
  Crítica: sí
  Propuesta del agente: no; con el lavadero Activo, se rechaza desactivar el último puesto activo, el último servicio o tipo de vehículo con combinación definida o cerrar el último día de atención, e indica el motivo.
  Estado: Pendiente
  Responsable: estudiante

## Especificación

### 1. Objetivo
Permitir que el administrador configure su lavadero (datos, horario, puestos, tipos de vehículo, servicios con duración y tarifa, y parámetros de reserva) y lo active, de modo que SPEC-003 pueda calcular disponibilidad sin superposición ni sobrecupo.

### 2. Contexto
Esta SPEC cubre los módulos 1 a 4 del contexto 3.4 y es núcleo del proyecto junto con SPEC-003 (contexto 4). El backend verifica usuario, rol y lavadero en cada operación (contexto 3.2 y 3.3). SPEC-001 aprobada dejó a esta SPEC las condiciones de activación (DEC-009 de SPEC-001) y las opciones de configuración del administrador (BR-019 de SPEC-001). La configuración es la base de la regla crítica de disponibilidad (contexto 3.6): la capacidad es el número de puestos activos y la ocupación depende de la duración.
Decisiones del estudiante (la numeración DEC-100 a DEC-109 sigue a OPEN-Q-100 a OPEN-Q-109, respuestas 1 a 10 del estudiante):
- DEC-100. Para activar el lavadero se necesita: al menos un puesto activo, un horario con al menos un día de atención, un tipo de vehículo y un servicio con duración y tarifa para al menos un tipo de vehículo. El administrador activa con confirmación explícita. Responde a OPEN-Q-100.
- DEC-101. El horario se define por día de la semana: el administrador marca si atiende y define hora de apertura y de cierre, un solo tramo por día y sin pausas; los días sin marcar son días cerrados. Festivos y excepciones por fecha quedan fuera de alcance. Un servicio debe terminar a más tardar a la hora de cierre. Responde a OPEN-Q-101.
- DEC-102. Los puestos son individuales, con nombre, en estado Activo o Inactivo; la capacidad es el número de puestos Activos, sin máximo definido. Responde a OPEN-Q-102.
- DEC-103. Hay una duración por servicio y tipo de vehículo, en minutos y mayor que cero, en la misma combinación que la tarifa. Responde a OPEN-Q-103.
- DEC-104. La tarifa es un precio en pesos colombianos, entero y mayor que cero, uno por servicio y tipo de vehículo; no hay condiciones particulares en esta versión; un servicio sin tarifa para un tipo de vehículo no se ofrece para ese tipo. Responde a OPEN-Q-104.
- DEC-105. Si un cambio de configuración afecta reservas futuras ya creadas, el sistema rechaza el cambio que deje alguna reserva futura activa sin puesto o fuera del horario e informa cuántas reservas lo impiden, hasta que se cancelen o muevan (SPEC-004). Los cambios de duración y tarifa solo valen para reservas nuevas; las ya creadas conservan su duración y su precio. Responde a OPEN-Q-105. Interpretación de "sin puesto": pendiente de confirmar en OPEN-Q-110.
- DEC-106. Puestos, servicios y tipos de vehículo solo se desactivan y se pueden reactivar; no se eliminan. Piden confirmación únicamente: activar el lavadero, desactivar un puesto, servicio o tipo de vehículo y cambiar el horario. Cambiar duración o tarifa no pide confirmación porque solo afecta reservas nuevas. Responde a OPEN-Q-106 (cambio del estudiante frente a la propuesta del agente).
- DEC-107. La confirmación de reservas es siempre automática; la confirmación manual por el lavadero queda fuera de alcance. Son configurables por cada lavadero: anticipación mínima, horizonte máximo, plazo para modificar o cancelar y máximo de reservas activas por cliente. El intervalo entre franjas se elige entre 15, 30 o 60 minutos. Responde a OPEN-Q-107 (cambio frente a la propuesta). Los momentos de recordatorio no están entre los parámetros configurables aquí; se tratan en SPEC-005.
- DEC-108. Valores iniciales y límites permitidos: intervalo entre franjas 30 minutos; anticipación mínima 1 hora (de 0 a 24 horas); horizonte máximo 30 días (de 1 a 90); plazo para modificar o cancelar 2 horas antes del inicio (de 0 a 48 horas); máximo de reservas activas por cliente 3 (de 1 a 10). Responde a OPEN-Q-108.
- DEC-109. No se permiten nombres duplicados de puesto, servicio ni tipo de vehículo dentro del mismo lavadero, comparados como en DEC-011 de SPEC-001, con máximo 100 caracteres. El operario puede consultar servicios, duraciones, horario y puestos activos, pero no modificarlos. El cliente consulta servicios, tipos de vehículo, tarifas y duraciones solo de lavaderos Activos. Responde a OPEN-Q-109.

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
- HU-105. Como cliente u operario, quiero consultar los servicios, tipos de vehículo, duraciones y (el cliente) tarifas del lavadero, para saber qué se ofrece y cuánto tarda.
- HU-106. Como administrador, quiero que mis cambios de configuración no dejen reservas futuras en sobrecupo, superpuestas o fuera de horario, para no tener cruces en la agenda.

### 5. Requisitos funcionales
- RF-100. El sistema debe permitir que el administrador edite el nombre, la dirección, la ciudad y el teléfono de su lavadero, aplicando BR-109, sin pedir confirmación. Origen: contexto 3.4 (módulo 1) y 4, SPEC-001 BR-012, DEC-106.
- RF-101. El sistema debe permitir que el administrador defina, por día de la semana, si el lavadero atiende y su hora de apertura y de cierre (un tramo por día), y exigir confirmación explícita al cambiar el horario. Origen: DEC-101, DEC-106.
- RF-102. El sistema debe permitir que el administrador cree puestos con nombre, los desactive con confirmación explícita y los reactive sin confirmación, y calcular la capacidad real como el número de puestos Activos. Origen: DEC-102, DEC-106.
- RF-103. El sistema debe permitir que el administrador cree y modifique tipos de vehículo, los desactive con confirmación explícita y los reactive sin confirmación; no existe la operación de eliminar. Origen: contexto 2.4 y 3.4, DEC-106.
- RF-104. El sistema debe permitir que el administrador cree y modifique servicios, los desactive con confirmación explícita y los reactive sin confirmación; no existe la operación de eliminar. Origen: contexto 3.4 (módulo 2), DEC-106.
- RF-105. El sistema debe permitir que el administrador defina, para cada combinación de servicio y tipo de vehículo, la duración en minutos (mayor que cero) y la tarifa, y modificarlas sin pedir confirmación. Origen: DEC-103, DEC-106.
- RF-106. El sistema debe aceptar como tarifa solo un precio en pesos colombianos, entero y mayor que cero, y ofrecer un servicio para un tipo de vehículo solo si la combinación tiene duración y tarifa definidas. Origen: DEC-104.
- RF-107. El sistema debe permitir que el administrador consulte y cambie, sin pedir confirmación, la anticipación mínima, el horizonte máximo, el plazo para modificar o cancelar, el máximo de reservas activas por cliente y el intervalo entre franjas (15, 30 o 60 minutos), dentro de los límites de DEC-108, y asignar los valores iniciales de DEC-108 a un lavadero nuevo. Pendiente de OPEN-Q-111 en cuanto a unidades enteras y efecto sobre lo ya creado. Origen: DEC-107, DEC-108.
- RF-108. El sistema debe permitir que el administrador active su lavadero (de En configuración a Activo), con confirmación explícita, solo cuando se cumplan las condiciones de BR-105, e indicar qué falta si no se cumplen. Origen: DEC-100, SPEC-001 DEC-009.
- RF-109. El sistema debe permitir que el cliente, con el lavadero y el rol cliente elegidos, consulte los servicios, tipos de vehículo, tarifas y duraciones de un lavadero Activo; que el operario, con su lavadero y rol elegidos, consulte servicios, duraciones, horario y puestos activos sin poder modificarlos; y que el administrador consulte toda la configuración de su lavadero. Origen: DEC-109, contexto 2.3, SPEC-001 BR-009 y BR-016.
- RF-110. El sistema debe verificar en el backend el usuario, su rol, el lavadero sobre el que actúa y su lavadero y rol elegidos en cada operación de configuración, y rechazar con el mensaje de SPEC-001 BR-002 la que no esté autorizada, sin cambios. Origen: contexto 3.2 y 3.3, SPEC-001 BR-002, BR-009, BR-018.
- RF-111. El sistema debe rechazar el cambio de configuración (desactivar un puesto, cambiar el horario o cerrar un día) que deje alguna reserva futura activa sin puesto o fuera del horario, e informar cuántas reservas lo impiden; los cambios de duración y tarifa solo aplican a reservas nuevas. Efecto de desactivar un servicio o tipo de vehículo con reservas futuras: pendiente de OPEN-Q-110. Origen: contexto 3.6, DEC-105.
- RF-112. El sistema debe registrar fecha, hora y responsable de cada cambio de configuración; ese registro no se consulta desde el bot. Origen: contexto 3.3, SPEC-001 DEC-019.

### 6. Requisitos no funcionales
- RNF-100. Seguridad. Ninguna operación de configuración se ejecuta si el backend no la autoriza, aunque la solicitud llegue sin pasar por los menús del bot. Se verifica con: AC-100, con solicitudes directas al backend de usuarios sin rol, con otro rol y de otro lavadero. Origen: contexto 3.2.
- RNF-101. Integridad ante concurrencia. Un cambio de configuración y una reserva que llegan al mismo tiempo no pueden producir sobrecupo ni superposición, y dos solicitudes iguales de creación no generan elementos duplicados. Se verifica con: AC-110 y AC-111. Origen: contexto 3.6 y 3.3.
- RNF-102. Usabilidad. Los mensajes están en español, indican el resultado y, en las operaciones que piden confirmación (DEC-106), muestran un resumen antes de ejecutar. Se verifica con: AC-105 y AC-117 a AC-120. Origen: contexto 1 y 3.3, DEC-106.

### 7. Reglas de negocio
- BR-100. Solo el administrador de un lavadero, con ese lavadero y el rol administrador elegidos, puede ejecutar operaciones de configuración sobre él; las opciones de configuración se muestran solo en ese caso (completa BR-019 de SPEC-001). Operario, cliente y cualquier usuario de otro lavadero quedan rechazados. Origen: contexto 2.3 y 3.2, SPEC-001 BR-009, BR-018, BR-019.
- BR-101. La configuración de cada lavadero está separada de la de los demás. Origen: contexto 2.1 y 3.3.
- BR-102. La capacidad real del lavadero es el número de puestos Activos; un puesto Inactivo no cuenta. Origen: contexto 2.4 y 3.4, DEC-102.
- BR-103. El horario tiene a lo sumo un tramo por día, con la apertura antes del cierre; los días sin tramo son cerrados; un servicio solo puede reservarse dentro del horario y debe terminar a más tardar a la hora de cierre. Festivos y excepciones por fecha no existen. Origen: DEC-101.
- BR-104. Un servicio se ofrece para un tipo de vehículo solo si la combinación tiene duración (minutos, mayor que cero) y tarifa (pesos, entero, mayor que cero), definidas juntas; el servicio y el tipo deben estar Activos. Origen: contexto 3.5 (paso 2), DEC-103, DEC-104, DEC-106.
- BR-105. El lavadero pasa de En configuración a Activo solo si tiene al menos un puesto Activo, un horario con al menos un día de atención, un tipo de vehículo y un servicio con duración y tarifa para al menos un tipo de vehículo, y el administrador lo confirma. Desactivar o eliminar el lavadero está fuera de alcance (SPEC-001). Si un lavadero Activo puede quedarse sin esos elementos: pendiente de OPEN-Q-113. Origen: DEC-100, SPEC-001 DEC-009.
- BR-106. Los parámetros configurables y sus límites son: intervalo entre franjas 15, 30 o 60 minutos (inicial 30); anticipación mínima de 0 a 24 horas (inicial 1); horizonte máximo de 1 a 90 días (inicial 30); plazo para modificar o cancelar de 0 a 48 horas antes del inicio (inicial 2); máximo de reservas activas por cliente de 1 a 10 (inicial 3). Un valor fuera de los límites se rechaza. La confirmación de reservas es siempre automática y no es configurable. Origen: DEC-107, DEC-108.
- BR-107. Ningún cambio de configuración puede dejar, en ningún instante, más reservas activas simultáneas que puestos Activos, reservas superpuestas en un puesto ni reservas fuera del horario. Se cumple rechazando el cambio (RF-111) y también cuando el cambio y una reserva llegan al mismo tiempo. Origen: contexto 3.6, DEC-105.
- BR-108. Dentro de un lavadero no hay dos puestos, servicios ni tipos de vehículo con el mismo nombre (comparados como en DEC-011 de SPEC-001), y el nombre tiene máximo 100 caracteres y no puede estar vacío ni tener solo espacios. Origen: contexto 3.3, DEC-109.
- BR-109. Los datos del lavadero siguen BR-012 de SPEC-001 (obligatorios, máximo 100 caracteres, teléfono de exactamente 10 dígitos y rechazo si coinciden nombre, dirección y ciudad con otro lavadero ya registrado, con la comparación definida allí). Al editar, el propio lavadero no cuenta como otro. Origen: SPEC-001 BR-012.
- BR-110. Se registra fecha, hora y responsable de cada cambio de configuración. Origen: contexto 3.3.
- BR-111. Los puestos, servicios y tipos de vehículo no se eliminan: se desactivan y se pueden reactivar. Piden confirmación explícita únicamente activar el lavadero, desactivar un puesto, servicio o tipo de vehículo y cambiar el horario. Origen: DEC-106.
- BR-112. Un cambio de duración o de tarifa solo afecta reservas nuevas; las reservas ya creadas conservan su duración y su precio. Origen: DEC-105, DEC-106.

Estados
- Lavadero: En configuración a Activo, lo provoca el administrador con confirmación (RF-108). No hay estado final ni transición de regreso en esta SPEC (SPEC-001). El administrador puede configurar en ambos estados (SPEC-001, paso 14 del flujo principal y CL-031).
- Puesto, servicio y tipo de vehículo: Activo a Inactivo, lo provoca el administrador con confirmación; Inactivo a Activo, lo provoca el administrador sin confirmación. No hay estados finales. Condiciones con reservas futuras: BR-107 y OPEN-Q-110; con el lavadero Activo y el último elemento activo: OPEN-Q-113.

### 8. Flujo principal
1. El administrador, con su lavadero y el rol administrador elegidos, abre las opciones de configuración; el backend verifica sus permisos (RF-110, BR-100).
2. Edita los datos del lavadero (RF-100) y define días y horario, confirmando el cambio de horario (RF-101).
3. Crea los puestos (RF-102) y los tipos de vehículo (RF-103).
4. Crea los servicios y define la duración y la tarifa de cada combinación servicio y tipo de vehículo (RF-104, RF-105, RF-106).
5. Revisa o cambia los parámetros de reserva, que parten de los valores iniciales (RF-107).
6. Pide activar el lavadero; el sistema verifica las condiciones de BR-105, muestra el resumen, pide confirmación y lo pasa a Activo (RF-108).
7. El sistema registra fecha, hora y responsable de cada cambio (RF-112).

### 9. Flujos alternativos y de excepción
- A1. El administrador cambia la configuración de un lavadero Activo: se aplican BR-107 y RF-111, y la confirmación solo donde lo indica BR-111.
- A2. Un cliente u operario consulta la configuración permitida (RF-109).
- A3. El administrador reactiva un puesto, servicio o tipo de vehículo: se reactiva sin confirmación (RF-102 a RF-104).
- E1. Operación no autorizada: se rechaza con el mensaje de SPEC-001 BR-002 y sin cambios (RF-110).
- E2. Dato inválido, faltante, duplicado o fuera de los límites: se indica el dato con problema y la regla, y no cambia nada (BR-103, BR-104, BR-106, BR-108, BR-109).
- E3. El administrador cancela o no confirma una operación que pide confirmación: no se guarda nada. Abandono por tiempo: pendiente de OPEN-Q-112.
- E4. Activación sin las condiciones mínimas: se rechaza indicando qué falta (RF-108).
- E5. Un cambio dejaría reservas futuras sin puesto o fuera del horario: se rechaza e informa cuántas reservas lo impiden (RF-111).

### 10. Casos límite
- CL-100. Desactivar un puesto, cambiar el horario o cerrar un día cuando hay reservas futuras que quedarían sin puesto o fuera del horario: se rechaza, se informa cuántas reservas lo impiden y no queda sobrecupo ni superposición. Origen: contexto 3.6, DEC-105.
- CL-101. Un cambio de configuración que reduce capacidad y una reserva nueva llegan al mismo tiempo: en ningún instante hay más reservas simultáneas que puestos Activos; se acepta uno de los dos y se rechaza el otro. Origen: contexto 3.6.
- CL-102. Se intenta activar el lavadero sin cumplir las condiciones: se rechaza e indica qué falta. Origen: DEC-100.
- CL-103. El administrador envía dos solicitudes iguales al mismo tiempo para crear el mismo puesto, servicio o tipo de vehículo: se crea uno solo. Origen: contexto 3.3, DEC-109.
- CL-104. Duración o tarifa en cero, negativa, con decimales o no numérica, o un parámetro fuera de sus límites (por ejemplo, anticipación de 25 horas o intervalo de 20 minutos): se rechaza. Origen: DEC-103, DEC-104, DEC-108.
- CL-105. Un administrador de otro lavadero intenta configurar el lavadero A, incluso con la solicitud directa al backend: se rechaza sin cambios y sin revelar datos de A. Origen: contexto 3.2 y 3.3.
- CL-106. Desactivar un servicio o tipo de vehículo que tiene reservas futuras activas: pendiente de OPEN-Q-110.
- CL-107. Con el lavadero Activo, desactivar el último puesto activo, el último servicio o tipo con combinación definida o cerrar el último día: pendiente de OPEN-Q-113.

### 11. Criterios de aceptación
Conteo: 24 AC (22 sin concurrencia, dentro del límite de 30; 2 de concurrencia, AC-110 y AC-111, excepción de la regla 12).
- AC-100. Rechazo por falta de permiso. Dado el lavadero A, cuando una persona sin rol, un cliente de A, un operario de A, un administrador de otro lavadero o el administrador de A con otro lavadero o rol elegido envía al backend (por el bot o directamente) cualquier operación de configuración de A (editar datos, cambiar horario, crear o desactivar puesto, servicio o tipo de vehículo, cambiar duración o tarifa, cambiar parámetros, activar el lavadero), entonces el sistema la rechaza con el mensaje de SPEC-001 BR-002, no cambia nada y no muestra datos de A.
- AC-101. Separación entre lavaderos. Dados los lavaderos A y B con configuración distinta, cuando el administrador de A consulta su configuración, entonces solo ve la de A.
- AC-102. Edición de datos. Dado el administrador de A con A y el rol administrador elegidos, cuando cambia el teléfono a "3001234567", entonces el teléfono queda actualizado sin pedir confirmación y se registra fecha, hora y responsable.
- AC-103. Duplicado al editar. Ejemplos: a) Dado el lavadero B registrado como "Lavadero El Sol", "Calle 10 # 5-20", "Manizales", cuando el administrador de A cambia sus datos a "  lavadero el sól ", "CALLE 10#5 - 20", "manizales", entonces el sistema rechaza el cambio y no revela datos de B. b) Dado el lavadero A, cuando su administrador cambia solo el teléfono manteniendo nombre, dirección y ciudad, entonces el cambio se acepta (no se compara contra sí mismo).
- AC-104. Validación de datos del lavadero. Dado el administrador de A, cuando edita con un valor vacío o de solo espacios (nombre, dirección, ciudad o teléfono), un nombre, dirección o ciudad de 101 caracteres, o un teléfono de 9 u 11 dígitos o con caracteres que no son dígitos, entonces el sistema lo rechaza indicando el dato y la regla, y no cambia nada.
- AC-105. Cancelar o no confirmar. Ejemplos, cada uno por separado: a) el administrador pide activar el lavadero, ve el resumen y cancela: sigue En configuración. b) pide desactivar el puesto P y no confirma: P sigue Activo. c) pide desactivar un servicio y cancela: sigue Activo. d) pide desactivar un tipo de vehículo y cancela: sigue Activo. e) pide cambiar el horario y cancela: el horario no cambia. (El abandono por 30 minutos depende de OPEN-Q-112.)
- AC-106. Consulta del cliente. Dado un lavadero Activo A con servicios, tarifas y duraciones y otro lavadero B, cuando un cliente con A y el rol cliente elegidos consulta, entonces ve los servicios, tipos de vehículo, tarifas y duraciones de A, solo de las combinaciones ofrecidas, y no los de B.
- AC-107. Lavadero En configuración. Dado el lavadero A En configuración, cuando un cliente intenta consultarlo o asociarse, entonces el sistema le informa que no está disponible (SPEC-001 BR-016).
- AC-108. Trazabilidad. Dado un cambio de configuración completado por el administrador de A, cuando se revisa técnicamente el registro, entonces aparecen la fecha, la hora y el administrador responsable, y ninguna opción del bot muestra ese registro.
- AC-109. Capacidad y reservas futuras. Ejemplos: a) Dado un lavadero con 2 puestos Activos y 2 reservas futuras que se cruzan de 9:00 a 10:00, cuando el administrador pide desactivar un puesto y confirma, entonces el sistema rechaza el cambio, informa que 1 o más reservas lo impiden y los 2 puestos siguen Activos. b) Dado un lavadero con 2 puestos Activos y 1 reserva futura de 9:00 a 10:00, cuando el administrador desactiva un puesto y confirma, entonces el puesto queda Inactivo y no hay sobrecupo.
- AC-110. Concurrencia: cambio y reserva. Dado un lavadero con 2 puestos Activos y 1 reserva activa de 9:00 a 10:00, cuando al mismo tiempo el administrador confirma desactivar un puesto y un cliente intenta una segunda reserva de 9:00 a 10:00, entonces en ningún instante hay más de una reserva simultánea por puesto Activo: se acepta uno de los dos y se rechaza el otro.
- AC-111. Concurrencia: solicitudes duplicadas. Dado el administrador de A, cuando llegan al mismo tiempo dos solicitudes iguales de crear el servicio "Lavado básico", entonces existe un solo servicio con ese nombre.
- AC-112. Configurar En configuración. Dado el lavadero A En configuración, cuando su administrador cambia su configuración, entonces el cambio se aplica (SPEC-001 CL-031).
- AC-113. Activación rechazada. Dado un lavadero En configuración, cuando el administrador pide activarlo faltando, por separado, a) puestos Activos, b) un día de atención, c) un tipo de vehículo o d) un servicio con duración y tarifa para algún tipo, entonces el sistema lo rechaza e indica lo que falta, y sigue En configuración.
- AC-114. Activación exitosa. Dado un lavadero En configuración con un puesto Activo, un día de atención, un tipo de vehículo y un servicio con duración y tarifa, cuando el administrador confirma la activación, entonces pasa a Activo, aparece en la lista de lavaderos para clientes (SPEC-001 AC-026) y se registra fecha, hora y responsable.
- AC-115. Nombres duplicados y longitud. Dado el administrador de A con el servicio "Lavado Básico", cuando crea otro servicio llamado "  lavado basico " (o un puesto o tipo de vehículo repetido), entonces lo rechaza por duplicado; con un nombre de 101 caracteres o solo espacios lo rechaza; con un nombre de 100 caracteres lo acepta.
- AC-116. Horario. Ejemplos: a) Dado el administrador de A, cuando define lunes de 8:00 a 17:00 y deja el domingo sin marcar, entonces el lunes atiende en ese tramo y el domingo es día cerrado. b) cuando define un día con apertura 17:00 y cierre 8:00 o igual a la apertura, entonces el sistema lo rechaza. c) Dado un servicio de 60 minutos en un horario que cierra a las 17:00, entonces solo puede iniciar a las 16:00 o antes (verifica la regla; las franjas las calcula SPEC-003).
- AC-117. Cambio de horario. Ejemplos: a) Dado un lavadero sin reservas futuras fuera del nuevo horario, cuando el administrador cambia el horario y confirma el resumen, entonces el nuevo horario queda guardado. b) Dado un lavadero con una reserva futura el viernes a las 16:00, cuando el administrador pide cerrar los viernes y confirma, entonces el sistema rechaza el cambio, informa que 1 reserva lo impide y el horario no cambia.
- AC-118. Capacidad por puestos activos. Dado un lavadero con 3 puestos de los cuales 2 están Activos, cuando se consulta la capacidad, entonces es 2; al reactivar el tercero sin confirmación, entonces es 3.
- AC-119. Duración y tarifa. Ejemplos: a) Dado el servicio "Lavado básico" y el tipo "Automóvil", cuando el administrador define 45 minutos y 30000 pesos, entonces la combinación queda ofrecida sin pedir confirmación. b) cuando define duración 0, negativa, con decimales o tarifa 0, negativa, con decimales o no numérica, entonces el sistema lo rechaza. c) Dado el tipo "Moto" sin tarifa ni duración para "Lavado básico", entonces el servicio no se ofrece para ese tipo. d) Dada una reserva ya creada con 45 minutos y 30000 pesos, cuando el administrador cambia a 60 minutos y 35000, entonces la reserva conserva 45 minutos y 30000 pesos y las reservas nuevas usan los nuevos valores.
- AC-120. Desactivar servicio o tipo de vehículo. Ejemplos: a) Dado un servicio Activo, cuando el administrador pide desactivarlo y confirma, entonces queda Inactivo, no se ofrece a clientes y puede reactivarse sin confirmación. b) Dado un servicio o tipo de vehículo, entonces no existe ninguna operación de eliminarlo. (Efecto con reservas futuras: OPEN-Q-110.)
- AC-121. Parámetros. Ejemplos: a) Dado un lavadero nuevo, cuando se consultan los parámetros, entonces son intervalo 30 minutos, anticipación 1 hora, horizonte 30 días, plazo 2 horas y máximo 3 reservas. b) Dado el administrador, cuando asigna intervalo 15 o 60, entonces se acepta; con 20, se rechaza. c) cuando asigna anticipación 0 o 24 se acepta; 25, se rechaza. d) horizonte 1 o 90 se acepta; 0 o 91, se rechaza. e) plazo 0 o 48 se acepta; 49, se rechaza. f) máximo 1 o 10 se acepta; 0 u 11, se rechaza. g) El bot no ofrece ninguna opción de confirmación manual de reservas. h) Cambiar un parámetro no pide confirmación.
- AC-122. Reactivar. Dado un puesto, servicio o tipo de vehículo Inactivo, cuando el administrador lo reactiva, entonces queda Activo sin pedir confirmación.
- AC-123. Consulta del operario. Dado un lavadero A con servicios, duraciones, horario y puestos, cuando un operario de A con A y el rol operario elegidos los consulta, entonces los ve; cuando intenta modificarlos, entonces el sistema lo rechaza (AC-100) y no cambia nada.

### 12. Dependencias
- Identificación, lavaderos, roles y permisos (SPEC-001 aprobada): administrador, lavadero y rol elegidos, estados del lavadero, BR-002, BR-009, BR-012, BR-016 y BR-018.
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
- OPEN-Q-105: Respondida (DEC-105; interpretación de "sin puesto" pendiente en OPEN-Q-110).
- OPEN-Q-106: Respondida (DEC-106).
- OPEN-Q-107: Respondida (DEC-107).
- OPEN-Q-108: Respondida (DEC-108).
- OPEN-Q-109: Respondida (DEC-109).
- OPEN-Q-110: Pendiente.
- OPEN-Q-111: Pendiente.
- OPEN-Q-112: Pendiente.
- OPEN-Q-113: Pendiente.

### 16. Trazabilidad
- HU-100: RF-100, RF-101; BR-103, BR-109; AC-102, AC-103, AC-104, AC-116, AC-117.
- HU-101: RF-102; BR-102, BR-111; CL-103; AC-111, AC-118, AC-122.
- HU-102: RF-103, RF-104, RF-105, RF-106; BR-104, BR-108, BR-111, BR-112; CL-103, CL-104; AC-111, AC-115, AC-119, AC-120.
- HU-103: RF-107; BR-106; CL-104; AC-121.
- HU-104: RF-108; BR-105; CL-102, CL-107 (pendiente); AC-105, AC-112, AC-113, AC-114.
- HU-105: RF-109; BR-101; AC-101, AC-106, AC-107, AC-123.
- HU-106: RF-111; BR-107; CL-100, CL-101, CL-106 (pendiente); AC-109, AC-110, AC-117.
- RF-100: AC-102, AC-103, AC-104. RF-101: AC-116, AC-117. RF-102: AC-105, AC-109, AC-118, AC-122. RF-103: AC-105, AC-120. RF-104: AC-105, AC-120. RF-105: AC-119. RF-106: AC-119. RF-107: AC-121. RF-108: AC-105, AC-113, AC-114. RF-109: AC-106, AC-123. RF-110: AC-100. RF-111: AC-109, AC-117. RF-112: AC-108.
- RNF-100: AC-100. RNF-101: AC-110, AC-111. RNF-102: AC-105, AC-117, AC-119, AC-120.
- BR-100: AC-100. BR-101: AC-101. BR-102: AC-118. BR-103: AC-116. BR-104: AC-119. BR-105: AC-113, AC-114. BR-106: AC-121. BR-107: AC-109, AC-110. BR-108: AC-115. BR-109: AC-103, AC-104. BR-110: AC-108. BR-111: AC-105, AC-120. BR-112: AC-119.
- CL-100: AC-109, AC-117. CL-101: AC-110. CL-102: AC-113. CL-103: AC-111. CL-104: AC-119, AC-121. CL-105: AC-100. CL-106 y CL-107: sin AC hasta responder OPEN-Q-110 y OPEN-Q-113.

### 17. Historial de cambios
- Versión 0.1: creación a partir de la necesidad (SPEC-002 del plan, sección 4 del contexto). 10 preguntas abiertas.
- Versión 0.2: se registran DEC-100 a DEC-109 (respuestas del estudiante a OPEN-Q-100 a OPEN-Q-109; DEC-106 y DEC-107 son cambios frente a la propuesta del agente). Se reescriben RF-100 a RF-112 (se quitó la confirmación de RF-100, se unieron duración y tarifa en la misma combinación), RNF-102, BR-102 a BR-109, flujos, CL-100 a CL-105 y todos los AC. Se agregan BR-111 y BR-112, A3, CL-106 y CL-107, AC-116 a AC-123 y OPEN-Q-110 a OPEN-Q-113. Se quitó el plazo de 30 minutos de AC-105 (ahora OPEN-Q-112). Sigue en Borrador porque hay una pregunta crítica pendiente.

## Verificación
- Completitud: no cumple. Faltan las respuestas a OPEN-Q-110 y OPEN-Q-113 (críticas); CL-106 y CL-107 no tienen AC.
- Consistencia interna: cumple. Comparé las confirmaciones de RF-100 a RF-108, BR-111, RNF-102 y AC-102, AC-105, AC-117 a AC-122: todos coinciden con DEC-106. Comparé los límites de BR-106 con DEC-108, RF-107, CL-104 y AC-121: coinciden. Busqué restos de "doble confirmación", "OPEN-Q-100 a OPEN-Q-105" y del plazo de 30 minutos: no quedan.
- Consistencia con el contexto: cumple. Comparé DEC-100 a DEC-109 con 3.4 (módulos 1 a 4), 3.6, 3.7 y 3.9: no hay contradicción; la confirmación automática y los valores resuelven parámetros de 3.7.
- Consistencia con SPEC-001 v1.4 (leída completa, 620 líneas): cumple, no la contradice. Revisé: DEC-009 y RF-016 (estado En configuración y condiciones de activación delegadas a esta SPEC) con DEC-100 y RF-108; BR-012, DEC-011 y DEC-021 (datos, duplicados y 100 caracteres) con BR-109, BR-108 y AC-103 a AC-104; BR-009 y BR-018 (lavadero y rol elegidos, solo el administrador) con BR-100 y RF-110; BR-019 (las opciones de configuración se agregan en SPEC-002) con BR-100; BR-016 y AC-026 (solo lavaderos Activos visibles) con AC-106, AC-107 y AC-114; BR-005 (confirmación y abandono de 30 minutos) con BR-111 y OPEN-Q-112, sin imponer el plazo; DEC-007 y la sección 14 (sin desactivar ni eliminar el lavadero) con BR-105; DEC-019 (registro no consultable) con RF-112 y AC-108; CL-031 (administrador opera en En configuración) con AC-112. La sección 14 de SPEC-001 delega a SPEC-002 horarios, días, puestos, tipos de vehículo, servicios, tarifas y duraciones, que son este alcance. Los identificadores (100 en adelante) no repiten ninguno de SPEC-001 (001 a 085).
- No ambigüedad: cumple. Cada AC trae valores concretos; la única interpretación pendiente ("sin puesto") se pregunta en OPEN-Q-110.
- Verificabilidad: cumple parcialmente. Los 24 AC tienen Dado, Cuando, Entonces; CL-106 y CL-107 no tienen AC hasta responder.
- Trazabilidad: cumple parcialmente. Los 7 HU, 13 RF vigentes (RF-100 a RF-112), 3 RNF y 13 BR tienen AC; CL-106 y CL-107 están marcados como pendientes.
- No invención: cumple. Todas las cifras vienen de DEC-100 a DEC-109; las apariciones de OPEN-Q-110 a OPEN-Q-113 son preguntas con propuesta. La regla de que el abandono de 30 minutos aplique aquí no se asumió.
- Delimitación: cumple. 7 HU, 13 BR y 24 AC (dentro de los límites de la regla 12); sin tecnologías ni modelo de datos; fuera de alcance según contexto 3.9, SPEC-001 y SPEC-003 a SPEC-006.

## Siguiente paso
Responde las preguntas abiertas (OPEN-Q-110 a OPEN-Q-113) y pide al agente "continuar SPEC-002" con las respuestas.
