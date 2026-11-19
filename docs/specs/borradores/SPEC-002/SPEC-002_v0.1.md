# SPEC-002. Configuración del lavadero - Versión 0.1

Estado: Borrador
Modo: Inicial
Necesidad original: "SPEC-002" (el estudiante pide especificar la SPEC-002 del plan de la sección 4 del contexto: Configuración del lavadero - datos, horarios, días, puestos, tipos de vehículo, servicios, tarifas y duraciones).

## Análisis
- Objetivo: que el administrador deje su lavadero listo para operar: datos, días y horarios de atención, puestos (capacidad real), tipos de vehículo, servicios con duración y tarifas por tipo de vehículo, y parámetros de reserva; y que el lavadero pase de En configuración a Activo.
- Alcance inicial: edición de los datos del lavadero, horarios y días de atención, puestos, tipos de vehículo, servicios, duraciones, tarifas, parámetros de reserva del contexto 3.7, condiciones de activación del lavadero y consulta de la configuración por cliente y operario.
- Actores: administrador del lavadero (único que configura), operario y cliente (solo consultan), Telegram como servicio externo.
- Contexto aplicable: 2.3, 2.4, 3.2, 3.3, 3.4 (módulos 1 a 4), 3.6, 3.7, 3.8, 3.9 y 4. SPEC-001 v1.4 aprobada (DEC-009, BR-008, BR-012, BR-016, BR-018, BR-019).

## Modelo de dominio
- Lavadero: ya existe por SPEC-001 con nombre, dirección, ciudad, teléfono y estado (En configuración o Activo). Esta SPEC agrega su configuración. Un lavadero tiene un solo administrador. Origen: SPEC-001 (DEC-007, DEC-009), contexto 2.4.
- Horario de atención: pertenece a un lavadero; define días y horas de atención. Cuántos tramos por día: pendiente de OPEN-Q-101. Origen: contexto 3.4 (módulo 1).
- Puesto: pertenece a un lavadero; un lavadero tiene varios puestos; atiende un vehículo a la vez; el número de puestos activos es la capacidad real. Origen: contexto 2.4 y 3.4 (módulo 4). Cómo se identifican y se activan o desactivan: pendiente de OPEN-Q-102.
- Tipo de vehículo: pertenece a un lavadero y lo define el lavadero; un lavadero tiene varios. Origen: contexto 2.4.
- Servicio: pertenece a un lavadero; un lavadero tiene varios. Origen: contexto 2.4 y 3.4 (módulo 2).
- Tarifa: precio de un servicio para un tipo de vehículo; un servicio puede tener una tarifa por cada tipo de vehículo. Origen: contexto 2.4 y 3.4 (módulo 3). Condiciones particulares: pendiente de OPEN-Q-104.
- Duración: tiempo estimado de un servicio. Si depende solo del servicio o también del tipo de vehículo: pendiente de OPEN-Q-103. Origen: contexto 2.4.
- Parámetros de reserva: confirmación automática o por el lavadero, anticipación mínima, horizonte máximo, plazo para modificar o cancelar, máximo de reservas activas por cliente, intervalo entre franjas y momentos de recordatorio. Pendiente de OPEN-Q-107 y OPEN-Q-108. Origen: contexto 3.7.
- Reserva (solo consulta, la crea SPEC-003): ocupa un puesto durante toda su duración. Origen: contexto 2.4 y 3.6.

## Contradicciones detectadas
- Ninguna. La necesidad coincide con la sección 4 del contexto y no contradice la sección 3. Nota: SPEC-001 deja fuera de alcance desactivar o eliminar un lavadero; esta SPEC lo respeta.

## Análisis de impacto
No aplica.

## Preguntas de aclaración
- OPEN-Q-100. ¿Qué condiciones mínimas debe cumplir el lavadero para pasar de En configuración a Activo (DEC-009 de SPEC-001 lo dejó a esta SPEC)?
  Por qué importa: define RF-108, BR-105, CL-102 y los AC de activación.
  Crítica: sí
  Propuesta del agente: al menos un puesto activo, un horario con al menos un día de atención, un tipo de vehículo y un servicio con duración y tarifa para al menos un tipo de vehículo. El administrador activa con confirmación explícita.
  Estado: Pendiente
  Responsable: estudiante

- OPEN-Q-101. ¿Cómo se define el horario de atención?
  Por qué importa: define RF-101, BR-103 y los AC de horario; SPEC-003 calcula las franjas con él.
  Crítica: sí
  Propuesta del agente: por cada día de la semana, el administrador marca si atiende y define una hora de apertura y una de cierre (un solo tramo por día, sin pausas); los días sin marcar son días cerrados. Festivos y excepciones por fecha quedan fuera de alcance. Un servicio debe terminar a más tardar a la hora de cierre.
  Estado: Pendiente
  Responsable: estudiante

- OPEN-Q-102. ¿Cómo se configuran los puestos?
  Por qué importa: define RF-102, BR-102, los estados del puesto y los AC de capacidad.
  Crítica: sí
  Propuesta del agente: el administrador crea puestos individuales con un nombre (por ejemplo "Bahía 1"), cada uno en estado Activo o Inactivo; la capacidad es el número de puestos Activos. Sin máximo definido salvo que el estudiante indique uno.
  Estado: Pendiente
  Responsable: estudiante

- OPEN-Q-103. ¿La duración depende solo del servicio o del servicio y el tipo de vehículo? ¿En qué unidad y con qué reglas (por ejemplo, mayor que cero)?
  Por qué importa: define RF-105, BR-104, CL-104 y el cálculo de ocupación de SPEC-003 (contexto 3.6).
  Crítica: sí
  Propuesta del agente: una duración por servicio y tipo de vehículo, en minutos, mayor que cero. Si prefieres simplicidad, una sola duración por servicio.
  Estado: Pendiente
  Responsable: estudiante

- OPEN-Q-104. ¿Cómo es la tarifa? ¿Moneda, formato, y se incluyen "condiciones particulares" (contexto 3.4, módulo 3)? ¿Qué pasa si un servicio no tiene tarifa para un tipo de vehículo?
  Por qué importa: define RF-106, BR-104 y los AC de tarifas.
  Crítica: sí
  Propuesta del agente: precio en pesos colombianos, número entero mayor que cero, un precio por servicio y tipo de vehículo; sin condiciones particulares en esta versión; un servicio sin tarifa para un tipo de vehículo no se ofrece para ese tipo.
  Estado: Pendiente
  Responsable: estudiante

- OPEN-Q-105. ¿Qué pasa cuando un cambio de configuración (desactivar o quitar un puesto, cambiar horario o días, cambiar duración, desactivar un servicio o tipo de vehículo) afecta reservas futuras ya creadas?
  Por qué importa: define RF-111, BR-107, CL-100, CL-101 y la regla crítica 3.6 (no puede quedar sobrecupo ni superposición).
  Crítica: sí
  Propuesta del agente: el sistema rechaza el cambio que deje alguna reserva futura activa sin puesto o fuera del horario, e informa cuántas reservas lo impiden, hasta que se cancelen o muevan (SPEC-004). Los cambios de duración y tarifa solo valen para reservas nuevas; las ya creadas conservan su duración y precio.
  Estado: Pendiente
  Responsable: estudiante

- OPEN-Q-106. ¿Los puestos, servicios y tipos de vehículo se pueden eliminar o solo desactivar? ¿Qué operaciones de configuración piden confirmación explícita?
  Por qué importa: define estados de cada entidad, RF-102, RF-103, RF-104 y BR-110 (historial conserva referencias).
  Crítica: sí
  Propuesta del agente: solo se desactivan (se pueden reactivar), no se eliminan, para conservar el historial. Piden confirmación: activar el lavadero, desactivar o reactivar un puesto, servicio o tipo de vehículo, y cambiar horario, duración o tarifa.
  Estado: Pendiente
  Responsable: estudiante

- OPEN-Q-107. De los parámetros del contexto 3.7, ¿cuáles son fijos para toda la plataforma y cuáles configurables por cada lavadero?
  Por qué importa: define RF-107 y BR-106; SPEC-003, SPEC-004 y SPEC-005 los usan.
  Crítica: sí
  Propuesta del agente: configurables por el administrador de cada lavadero: confirmación automática o manual, anticipación mínima, horizonte máximo, plazo para modificar o cancelar, máximo de reservas activas por cliente e intervalo entre franjas. Los momentos de recordatorio se definen en SPEC-005.
  Estado: Pendiente
  Responsable: estudiante

- OPEN-Q-108. ¿Qué valor inicial tiene cada parámetro configurable y qué límites permitidos?
  Por qué importa: sin valor inicial el lavadero no puede activarse (OPEN-Q-100) y SPEC-003 no puede calcular franjas.
  Crítica: sí
  Propuesta del agente (solo para que la aceptes o cambies): confirmación automática, intervalo entre franjas de 30 minutos, anticipación mínima de 2 horas, horizonte máximo de 30 días, plazo para modificar o cancelar de 2 horas antes del inicio, máximo de 3 reservas activas por cliente. Los límites permitidos los defines tú.
  Estado: Pendiente
  Responsable: estudiante

- OPEN-Q-109. ¿Se rechazan nombres duplicados de puesto, servicio y tipo de vehículo dentro del mismo lavadero, y con qué longitud máxima? ¿El operario puede consultar la configuración (servicios, duraciones, horario) o solo el administrador y el cliente?
  Por qué importa: define BR-108, RF-109, CL-103 y los AC de duplicados y de consulta.
  Crítica: no
  Propuesta del agente: duplicado si coincide el nombre con la comparación de DEC-011 de SPEC-001 (sin mayúsculas, tildes ni espacios sobrantes), máximo 100 caracteres, igual que SPEC-001; el operario puede consultar servicios, duraciones, horario y puestos activos, pero no modificarlos; el cliente consulta servicios, tipos de vehículo, tarifas y duraciones solo de lavaderos Activos.
  Estado: Pendiente
  Responsable: estudiante

## Especificación

### 1. Objetivo
Permitir que el administrador configure su lavadero (datos, horarios, puestos, tipos de vehículo, servicios, duraciones, tarifas y parámetros de reserva) y lo active, de modo que SPEC-003 pueda calcular disponibilidad sin superposición ni sobrecupo.

### 2. Contexto
Esta SPEC cubre los módulos 1 a 4 del contexto 3.4 y es núcleo del proyecto junto con SPEC-003 (contexto 4). El backend verifica usuario, rol y lavadero en cada operación (contexto 3.2 y 3.3). SPEC-001 aprobada deja a esta SPEC las condiciones de activación (DEC-009 de SPEC-001) y las opciones de configuración del administrador (BR-019 de SPEC-001). Los valores de la configuración son la base de la regla crítica de disponibilidad (contexto 3.6): la capacidad es el número de puestos activos y la ocupación depende de la duración del servicio.
Decisiones del estudiante:
- Ninguna todavía. Todas las preguntas están pendientes.

### 3. Alcance
- Edición de los datos del lavadero (nombre, dirección, ciudad, teléfono) con las reglas de BR-109.
- Horario y días de atención.
- Puestos y capacidad.
- Tipos de vehículo, servicios, duraciones y tarifas.
- Parámetros de reserva del contexto 3.7.
- Condiciones y operación de activación del lavadero.
- Consulta de la configuración según el rol.

### 4. Actores e historias de usuario
Actores: administrador, operario, cliente, Telegram.
- HU-100. Como administrador, quiero editar los datos y definir los días y horarios de atención de mi lavadero, para que los clientes sepan cuándo atiendo.
- HU-101. Como administrador, quiero definir los puestos de mi lavadero y cuáles están activos, para que el sistema conozca mi capacidad real.
- HU-102. Como administrador, quiero definir los tipos de vehículo y los servicios con su duración y su tarifa por tipo de vehículo, para ofrecer un catálogo con precios y tiempos.
- HU-103. Como administrador, quiero configurar los parámetros de reserva de mi lavadero, para que las reservas sigan mis reglas.
- HU-104. Como administrador, quiero activar mi lavadero cuando esté configurado, para que los clientes puedan encontrarlo y reservar.
- HU-105. Como cliente u operario, quiero consultar los servicios, tipos de vehículo, tarifas y duraciones del lavadero, para saber qué se ofrece y cuánto tarda.
- HU-106. Como administrador, quiero que mis cambios de configuración no dejen reservas futuras en sobrecupo ni superpuestas, para no tener cruces en la agenda.

### 5. Requisitos funcionales
- RF-100. El sistema debe permitir que el administrador edite el nombre, la dirección, la ciudad y el teléfono de su lavadero, con resumen y confirmación explícita, aplicando BR-109. Origen: contexto 3.4 (módulo 1), 3.3 y 4; SPEC-001 BR-012.
- RF-101. El sistema debe permitir que el administrador defina los días de atención y el horario de atención. Pendiente de OPEN-Q-101.
- RF-102. El sistema debe permitir que el administrador cree puestos y cambie su estado, y calcular la capacidad real como el número de puestos activos. Pendiente de OPEN-Q-102 y OPEN-Q-106.
- RF-103. El sistema debe permitir que el administrador cree y modifique tipos de vehículo de su lavadero. Origen: contexto 2.4 y 3.4 (módulo 3). Si se desactivan o eliminan: pendiente de OPEN-Q-106.
- RF-104. El sistema debe permitir que el administrador cree y modifique servicios de su lavadero (lavado básico, especializado, limpieza interior, polichado u otros). Origen: contexto 3.4 (módulo 2). Si se desactivan o eliminan: pendiente de OPEN-Q-106.
- RF-105. El sistema debe permitir que el administrador defina la duración de cada servicio. Pendiente de OPEN-Q-103.
- RF-106. El sistema debe permitir que el administrador defina la tarifa de cada servicio para cada tipo de vehículo. Origen parcial: contexto 2.4 y 3.4 (módulo 3). Formato y condiciones particulares: pendiente de OPEN-Q-104.
- RF-107. El sistema debe permitir que el administrador consulte y cambie los parámetros de reserva que resulten configurables. Pendiente de OPEN-Q-107 y OPEN-Q-108.
- RF-108. El sistema debe permitir que el administrador active su lavadero (de En configuración a Activo) solo cuando se cumplan las condiciones mínimas, indicando qué falta si no se cumplen. Pendiente de OPEN-Q-100. Origen del estado: SPEC-001 DEC-009.
- RF-109. El sistema debe permitir que el cliente consulte los servicios, tipos de vehículo, tarifas y duraciones de lavaderos Activos, y que el administrador consulte toda la configuración de su lavadero. Origen: contexto 2.3 y SPEC-001 BR-016. Consulta del operario: pendiente de OPEN-Q-109.
- RF-110. El sistema debe verificar en el backend el usuario, su rol, su lavadero y su lavadero y rol elegidos en cada operación de configuración, y rechazar con el mensaje de SPEC-001 BR-002 la que no esté autorizada, sin cambios. Origen: contexto 3.2 y 3.3; SPEC-001 BR-002, BR-009, BR-018.
- RF-111. El sistema debe impedir que un cambio de configuración deje reservas futuras activas superpuestas o por encima de los puestos activos en cualquier instante. Origen: contexto 3.6. Mecanismo concreto: pendiente de OPEN-Q-105.
- RF-112. El sistema debe registrar fecha, hora y responsable de cada cambio de configuración. Origen: contexto 3.3.

### 6. Requisitos no funcionales
- RNF-100. Seguridad. Ninguna operación de configuración se ejecuta si el backend no la autoriza, aunque la solicitud llegue sin pasar por los menús del bot. Se verifica con: pruebas que envían cada operación directamente al backend con usuarios sin rol, con otro rol y de otro lavadero. Origen: contexto 3.2.
- RNF-101. Integridad ante concurrencia. Un cambio de configuración y una reserva que llegan al mismo tiempo no pueden producir sobrecupo ni superposición, y dos confirmaciones iguales no crean elementos duplicados. Se verifica con: AC-110 y AC-111. Origen: contexto 3.6 y 3.3.
- RNF-102. Usabilidad. Los mensajes están en español, indican el resultado y, en las operaciones que piden confirmación, muestran un resumen antes de ejecutar. Se verifica con: AC-105 y revisión de textos. Origen: contexto 1 y 3.3. Qué operaciones piden confirmación: pendiente de OPEN-Q-106.

### 7. Reglas de negocio
- BR-100. Solo el administrador de un lavadero, con ese lavadero y el rol administrador elegidos, puede ejecutar operaciones de configuración sobre él. Operario, cliente y cualquier usuario de otro lavadero quedan rechazados. Origen: contexto 2.3 y 3.2; SPEC-001 BR-018, BR-009.
- BR-101. La configuración de cada lavadero está separada de la de los demás. Origen: contexto 2.1 y 3.3.
- BR-102. La capacidad real del lavadero es el número de puestos activos. Origen: contexto 2.4 y 3.4 (módulo 4). Definición de puesto activo: pendiente de OPEN-Q-102.
- BR-103. Un servicio solo puede reservarse dentro de los días y horarios de atención. Origen: contexto 3.4 (módulo 1). Detalle del horario: pendiente de OPEN-Q-101.
- BR-104. Un servicio se ofrece para un tipo de vehículo con una duración y una tarifa. Origen: contexto 2.4, 3.5 (paso 2). Reglas de formato y cuándo no se ofrece: pendiente de OPEN-Q-103 y OPEN-Q-104.
- BR-105. El lavadero pasa de En configuración a Activo solo si cumple las condiciones mínimas. Origen: SPEC-001 DEC-009. Condiciones: pendiente de OPEN-Q-100. Desactivar o eliminar el lavadero está fuera de alcance (SPEC-001).
- BR-106. Los parámetros del contexto 3.7 se configuran según lo decidido. Pendiente de OPEN-Q-107 y OPEN-Q-108.
- BR-107. Ningún cambio de configuración puede dejar en ningún instante más reservas activas simultáneas que puestos activos, ni reservas superpuestas en un puesto, ni reservas fuera del horario. Origen: contexto 3.6. Cómo se resuelve con reservas ya creadas: pendiente de OPEN-Q-105.
- BR-108. No se permiten duplicados dentro del mismo lavadero entre puestos, servicios ni tipos de vehículo, y los datos se validan. Origen: contexto 3.3. Criterio de duplicado y longitud: pendiente de OPEN-Q-109.
- BR-109. Los datos del lavadero siguen BR-012 de SPEC-001 (obligatorios, máximo 100 caracteres, teléfono de 10 dígitos, sin duplicado de nombre, dirección y ciudad con la comparación definida allí; en la edición, el propio lavadero no cuenta como duplicado de sí mismo, inferido, OPEN-Q-109). Origen: SPEC-001 BR-012; contexto 3.3.
- BR-110. Se registra fecha, hora y responsable de cada cambio de configuración. Origen: contexto 3.3.

Estados (pendientes de OPEN-Q-106)
- Lavadero: En configuración a Activo, lo provoca el administrador (RF-108). Origen: SPEC-001 DEC-009. El administrador puede configurar el lavadero en ambos estados (SPEC-001, paso 14 del flujo principal).
- Puesto, servicio y tipo de vehículo: estados Activo e Inactivo propuestos; transiciones, quién las provoca y estados finales: pendiente de OPEN-Q-102 y OPEN-Q-106.

### 8. Flujo principal
1. El administrador, con su lavadero y el rol administrador elegidos, abre las opciones de configuración; el backend verifica sus permisos (RF-110, BR-100).
2. Edita los datos del lavadero (RF-100) y define días y horarios (RF-101).
3. Crea los puestos (RF-102) y los tipos de vehículo (RF-103).
4. Crea los servicios con su duración y sus tarifas por tipo de vehículo (RF-104, RF-105, RF-106).
5. Configura los parámetros de reserva (RF-107).
6. Pide activar el lavadero; el sistema verifica las condiciones mínimas y, si se cumplen, lo pasa a Activo (RF-108, BR-105).
7. El sistema registra fecha, hora y responsable de cada cambio (RF-112).

### 9. Flujos alternativos y de excepción
- A1. El administrador modifica la configuración de un lavadero ya Activo: se aplican BR-107 y RF-111.
- A2. Un cliente consulta servicios, tarifas y duraciones de un lavadero Activo (RF-109).
- E1. Operación no autorizada: se rechaza con el mensaje de SPEC-001 BR-002 y sin cambios (RF-110).
- E2. Dato inválido, faltante o duplicado: se indica el dato con problema y se vuelve a pedir (BR-108, BR-109).
- E3. El administrador cancela o no confirma: no se guarda nada.
- E4. Activación sin las condiciones mínimas: se rechaza indicando qué falta (RF-108).
- E5. Un cambio dejaría reservas futuras en sobrecupo o superpuestas: se aplica BR-107 (resolución pendiente de OPEN-Q-105).

### 10. Casos límite
- CL-100. Desactivar un puesto, o cambiar el horario, cuando hay reservas futuras que quedarían sin puesto o fuera del horario: no puede quedar sobrecupo ni superposición. Origen: contexto 3.6. Resolución: pendiente de OPEN-Q-105.
- CL-101. Un cambio de configuración que reduce capacidad y una reserva nueva llegan al mismo tiempo: en ningún instante hay más reservas simultáneas que puestos activos. Origen: contexto 3.6.
- CL-102. Se intenta activar el lavadero sin cumplir las condiciones mínimas: se rechaza. Origen: SPEC-001 DEC-009. Condiciones: pendiente de OPEN-Q-100.
- CL-103. El administrador confirma dos veces la creación del mismo puesto, servicio o tipo de vehículo: se crea uno solo. Origen: contexto 3.3.
- CL-104. Duración o tarifa con valor no válido (cero, negativo, no numérico): se rechaza. Pendiente de OPEN-Q-103 y OPEN-Q-104.
- CL-105. Un administrador de otro lavadero intenta configurar el lavadero A, incluso enviando la solicitud directo al backend: se rechaza sin cambios y sin revelar datos de A. Origen: contexto 3.2 y 3.3.

### 11. Criterios de aceptación
- AC-100. Dado un operario, un cliente, una persona sin rol, un administrador de otro lavadero o el administrador de A con otro rol o lavadero elegido, cuando envían al backend (por el bot o directamente) cualquier operación de configuración de A, entonces el sistema la rechaza con el mensaje de SPEC-001 BR-002, no cambia nada y no muestra datos de A.
- AC-101. Dados dos lavaderos A y B con configuración distinta, cuando el administrador de A consulta su configuración, entonces solo ve la de A.
- AC-102. Dado el administrador de A con A y el rol administrador elegidos, cuando edita el teléfono con 10 dígitos y confirma el resumen, entonces el teléfono queda actualizado y se registra fecha, hora y responsable.
- AC-103. Dado el administrador de A, cuando edita nombre, dirección y ciudad para que coincidan (según la comparación de SPEC-001 BR-012) con los de otro lavadero B, entonces el sistema rechaza el cambio y no revela datos de B.
- AC-104. Dado el administrador de A, cuando edita un dato con valor vacío, solo espacios, de más de 100 caracteres (nombre, dirección o ciudad) o un teléfono que no tiene exactamente 10 dígitos, entonces el sistema rechaza, indica el dato y no cambia nada.
- AC-105. Dado un resumen de cambio de configuración que pide confirmación, cuando el administrador cancela, no confirma o deja pasar 30 minutos, entonces no se guarda nada (el límite de 30 minutos se confirma en OPEN-Q-106).
- AC-106. Dado un lavadero Activo con servicios y tarifas, cuando un cliente consulta, entonces ve los servicios, tipos de vehículo, tarifas y duraciones de ese lavadero y no los de otro.
- AC-107. Dado un lavadero En configuración, cuando un cliente intenta consultarlo o asociarse, entonces el sistema le informa que no está disponible (SPEC-001 BR-016).
- AC-108. Dado un cambio de configuración confirmado, cuando se completa, entonces el registro técnico guarda fecha, hora y administrador responsable.
- AC-109. Dado un lavadero con 2 puestos activos y 2 reservas futuras que se cruzan de 9:00 a 10:00, cuando el administrador desactiva un puesto, entonces el sistema no deja más reservas activas simultáneas que puestos activos (rechaza o resuelve según OPEN-Q-105) y el estado final no tiene sobrecupo ni superposición.
- AC-110. Dado un lavadero con 2 puestos y 1 reserva activa de 9:00 a 10:00, cuando al mismo tiempo el administrador desactiva un puesto y un cliente intenta una segunda reserva en ese horario, entonces en ningún instante hay más de una reserva simultánea por puesto activo; o se rechaza el cambio o se rechaza la reserva.
- AC-111. Dado el administrador de A, cuando confirma al mismo tiempo dos veces la creación del mismo servicio, entonces existe un solo servicio.
- AC-112. Dado un lavadero En configuración, cuando su administrador cambia su configuración, entonces el cambio se aplica (el estado En configuración no impide que su administrador opere).
- AC-113. Dado un lavadero En configuración que no cumple las condiciones mínimas, cuando el administrador pide activarlo, entonces el sistema lo rechaza e indica qué falta (condiciones: OPEN-Q-100).
- AC-114. Dado un lavadero En configuración que cumple las condiciones mínimas, cuando el administrador confirma la activación, entonces pasa a Activo y aparece en la lista para clientes (condiciones: OPEN-Q-100).
- AC-115. Dado un duplicado de servicio, puesto o tipo de vehículo, o una duración o tarifa no válida, cuando el administrador lo confirma, entonces el sistema lo rechaza y no cambia nada (criterios: OPEN-Q-103, OPEN-Q-104, OPEN-Q-109).
- Criterios pendientes: horario y días (OPEN-Q-101), capacidad por puestos activos (OPEN-Q-102), parámetros y sus valores (OPEN-Q-107, OPEN-Q-108) y consulta del operario (OPEN-Q-109). Se redactan al responder.

### 12. Dependencias
- Identificación, lavaderos, roles y permisos (SPEC-001 aprobada): administrador, lavadero y rol elegidos, estados del lavadero, BR-012 y BR-016.
- Disponibilidad y creación de reservas (SPEC-003): consume horarios, puestos, duraciones, tarifas y parámetros.
- Gestión de reservas (SPEC-004): resolución de reservas futuras afectadas por un cambio (OPEN-Q-105).
- Notificaciones y recordatorios (SPEC-005): momentos de recordatorio (OPEN-Q-107).

### 13. Restricciones
- El backend verifica usuario, rol y lavadero en cada operación (contexto 3.2 y 3.3).
- Separación de la información por lavadero (contexto 3.3).
- Regla crítica de disponibilidad (contexto 3.6).
- Plazo del proyecto: se prioriza lo esencial (contexto 3.8).

### 14. Fuera de alcance
- Pagos en línea, facturación electrónica y contabilidad (contexto 3.9).
- Inventario de insumos y nómina de empleados (contexto 3.9).
- Desactivar o eliminar el lavadero, transferir la administración y varios administradores (SPEC-001).
- Cálculo de franjas y creación de reservas (SPEC-003).
- Cancelación o movimiento de reservas afectadas (SPEC-004).
- Recordatorios y notificaciones (SPEC-005) y reportes (SPEC-006).
- Festivos y excepciones de horario por fecha, hasta que el estudiante diga otra cosa (propuesta en OPEN-Q-101).
- Estructura de datos, interfaz técnica y tecnología (tema de arquitectura).

### 15. Preguntas abiertas
- OPEN-Q-100: Pendiente.
- OPEN-Q-101: Pendiente.
- OPEN-Q-102: Pendiente.
- OPEN-Q-103: Pendiente.
- OPEN-Q-104: Pendiente.
- OPEN-Q-105: Pendiente.
- OPEN-Q-106: Pendiente.
- OPEN-Q-107: Pendiente.
- OPEN-Q-108: Pendiente.
- OPEN-Q-109: Pendiente.

### 16. Trazabilidad
- HU-100: RF-100, RF-101; BR-103, BR-109; AC-102, AC-103, AC-104; AC pendientes de OPEN-Q-101.
- HU-101: RF-102; BR-102; CL-103; AC-111; AC pendientes de OPEN-Q-102.
- HU-102: RF-103, RF-104, RF-105, RF-106; BR-104, BR-108; CL-103, CL-104; AC-111, AC-115.
- HU-103: RF-107; BR-106; AC pendientes de OPEN-Q-107 y OPEN-Q-108.
- HU-104: RF-108; BR-105; CL-102; AC-112, AC-113, AC-114.
- HU-105: RF-109; BR-101; AC-101, AC-106, AC-107.
- HU-106: RF-111; BR-107; CL-100, CL-101; AC-109, AC-110.
- RF-110, BR-100, CL-105: verificados por AC-100.
- RF-112, BR-110: verificados por AC-108.
- RNF-100: verificado por AC-100. RNF-101: AC-110, AC-111. RNF-102: AC-105.
- BR-101: AC-101. CL-101: AC-110. CL-103: AC-111.
- Sin AC aún (pendientes): RF-101, RF-102, RF-107, BR-102, BR-103, BR-106.

### 17. Historial de cambios
- Versión 0.1: creación a partir de la necesidad (SPEC-002 del plan, sección 4 del contexto). Sin decisiones del estudiante todavía; 10 preguntas abiertas.

## Verificación
- Completitud: no cumple. Faltan decisiones de las OPEN-Q-100 a OPEN-Q-109; RF-101, RF-102, RF-107, BR-102, BR-103 y BR-106 no tienen AC definitivo.
- Consistencia interna: cumple. Comparé RF-102, RF-111 y BR-107 con CL-100, CL-101, AC-109 y AC-110; todos remiten a OPEN-Q-105 sin dar instrucciones distintas.
- Consistencia con el contexto: cumple. Comparé el alcance con contexto 3.4 (módulos 1 a 4), 3.6, 3.7 y 3.9, y con SPEC-001 v1.4 (DEC-009, BR-012, BR-016, BR-018); no hay contradicción.
- No ambigüedad: no cumple. Términos como horario, puesto activo, duración y tarifa dependen de las OPEN-Q.
- Verificabilidad: cumple parcialmente. Los AC confirmados son verificables; los pendientes están marcados.
- Trazabilidad: cumple. Cada HU, RF y BR tiene AC o está marcado como pendiente (sección 16).
- No invención: cumple. No hay decisiones, cifras ni plazos presentados como decididos; las cifras de OPEN-Q-108 son solo propuesta. La extensión de BR-109 a la edición está marcada como inferida (OPEN-Q-109).
- Delimitación: cumple. Fuera de alcance según contexto 3.9, SPEC-001 y SPEC-003 a SPEC-006; 7 HU, 11 BR, 16 AC (límites de la regla 12 respetados).

## Siguiente paso
Responde las preguntas abiertas y pide al agente "continuar SPEC-002" con las respuestas.
