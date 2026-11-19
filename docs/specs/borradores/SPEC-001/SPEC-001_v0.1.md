# SPEC-001. Identificación, lavaderos, roles y permisos - Versión 0.1

Estado: Borrador
Modo: Inicial
Necesidad original: "Que cualquier persona pueda empezar a usar el bot con /start y quede identificada por su cuenta de Telegram; que un administrador pueda registrar su lavadero y vincular operarios; y que cada operación verifique el rol y el lavadero del usuario."

## Análisis
- Objetivo: que toda persona que use el bot quede identificada por su cuenta de Telegram, que los lavaderos puedan darse de alta con su administrador y sus operarios, y que ninguna operación se ejecute sin verificar quién la pide, con qué rol y sobre qué lavadero.
- Alcance inicial: registro e identificación con /start, asociación del cliente con un lavadero, registro de un lavadero por su administrador, vinculación (y, si se confirma, desvinculación) de operarios, selección del lavadero y rol con el que se trabaja cuando el usuario tiene varios, y la verificación de usuario, rol, lavadero y permisos en cada operación.
- Actores: persona que inicia el bot (todavía sin rol), cliente, administrador del lavadero, operario, Telegram como servicio externo que identifica la cuenta.
- Contexto aplicable: 1 (reglas de trabajo), 2.1 (multi-negocio), 2.3 (actores), 2.4 (glosario), 3.1 (canales), 3.2 (responsabilidades del backend), 3.3 (criterios comunes de diseño), 3.8 (restricciones), 3.9 (fuera de alcance), 4 (plan de especificaciones: SPEC-001 es requisito de todas).

## Modelo de dominio
- Usuario: persona identificada por una cuenta de Telegram; una cuenta de Telegram corresponde a un solo usuario y un usuario a una sola cuenta. Origen: necesidad, contexto 2.3 y 3.3.
- Lavadero: unidad de separación de la información; la plataforma tiene varios lavaderos. Origen: contexto 2.1 y 2.4.
- Rol: administrador, operario o cliente, con las responsabilidades de la sección 2.3. Origen: contexto 2.3 y 3.3.
- Vinculación (rol de un usuario en un lavadero): pertenece a un usuario y a un lavadero. Un lavadero tiene uno o varios administradores (cantidad pendiente de OPEN-Q-007) y cero o varios operarios. Si un usuario puede tener roles en varios lavaderos está pendiente de OPEN-Q-003. Origen: contexto 2.1 y 2.3; cardinalidades pendientes de OPEN-Q-003 y OPEN-Q-007.
- Cliente de un lavadero: un usuario con rol cliente; si el cliente pertenece a un lavadero concreto o puede reservar en cualquiera está pendiente de OPEN-Q-004. Origen: contexto 2.3; relación pendiente de OPEN-Q-004.
- Solicitud de vinculación de operario: la crea un administrador para un lavadero y la completa un usuario; su forma, vigencia y número de usos están pendientes de OPEN-Q-002. Origen: necesidad; detalle pendiente de OPEN-Q-002.
- Registro de trazabilidad: cada alta de usuario, registro de lavadero, vinculación y desvinculación guarda fecha y responsable. Origen: contexto 3.3.

## Contradicciones detectadas
- Ninguna.

## Análisis de impacto
No aplica.

## Preguntas de aclaración
- OPEN-Q-001. ¿Quién puede registrar un lavadero nuevo en la plataforma? ¿Cualquier usuario que haya hecho /start, o se necesita una aprobación previa de alguien que administre la plataforma completa?
  Por qué importa: define BR-008, RF-005, el paso 6 del flujo principal y AC-007. El contexto (2.3) no menciona un administrador de plataforma, por eso no se puede suponer que existe.
  Crítica: sí
  Propuesta del agente: cualquier usuario registrado puede registrar un lavadero y queda automáticamente como su administrador, sin aprobación previa ni administrador de plataforma, porque el contexto no define ese actor y el proyecto se demuestra en un entorno de prueba (contexto 3.8).
  Estado: Pendiente
  Responsable: estudiante

- OPEN-Q-002. ¿Cómo vincula el administrador a un operario? Por ejemplo: (a) el administrador genera un código o enlace de invitación que el operario usa en el bot, o (b) el administrador indica la cuenta de Telegram del operario. Si es por código, ¿es de un solo uso y cuánto tiempo es válido?
  Por qué importa: define BR-010, RF-007, RF-008, RF-015, los pasos 9 a 13 del flujo principal, los estados de la vinculación, CL-006, AC-012, AC-013 y AC-014.
  Crítica: sí
  Propuesta del agente: opción (a), un código de invitación de un solo uso, generado por el administrador para su lavadero, que el operario ingresa en el bot después de hacer /start; el administrador puede anularlo antes de que se use y recibe un aviso cuando el operario completa la vinculación. La vigencia del código la debe definir el estudiante (no se propone una cifra).
  Estado: Pendiente
  Responsable: estudiante

- OPEN-Q-003. ¿Un mismo usuario puede tener roles en varios lavaderos o varios roles a la vez (por ejemplo, ser administrador del lavadero A y cliente del lavadero B)? Si sí, ¿cómo elige con qué lavadero y rol está trabajando en cada momento?
  Por qué importa: define BR-009, RF-011, el modelo de dominio, CL-013 y AC-021, y condiciona cómo se verifica el lavadero en cada operación (BR-002).
  Crítica: sí
  Propuesta del agente: sí. Un usuario puede tener roles en varios lavaderos, pero solo un rol de trabajo (administrador u operario) por lavadero, y puede ser cliente de cualquier lavadero. Cuando tiene más de una opción, el bot le pide elegir el lavadero y el rol activo, y cada operación se verifica contra esa elección.
  Estado: Pendiente
  Responsable: estudiante

- OPEN-Q-004. ¿Cómo queda asociado un cliente a un lavadero? Por ejemplo: (a) cada lavadero comparte un enlace o código propio y el cliente entra por ahí, (b) el cliente elige de una lista de lavaderos activos, o (c) ambas.
  Por qué importa: define RF-004, el paso 4 del flujo principal, AC-006 y si un cliente ve información de varios lavaderos (contexto 3.3, separación de la información).
  Crítica: sí
  Propuesta del agente: opción (c). El cliente entra con el enlace o código del lavadero; si inicia el bot sin él, ve la lista de lavaderos activos y elige uno. Puede cambiar de lavadero después.
  Estado: Pendiente
  Responsable: estudiante

- OPEN-Q-005. ¿Qué datos personales se piden o guardan al registrarse con /start (por ejemplo, nombre tomado de Telegram, teléfono, aceptación del tratamiento de datos)? ¿El nombre se actualiza si la persona lo cambia en Telegram?
  Por qué importa: define RF-003, el paso 2 del flujo principal, AC-005 y el cumplimiento de la protección de datos personales (contexto 3.3).
  Crítica: sí
  Propuesta del agente: guardar solo lo que Telegram entrega (identificador de la cuenta, nombre y alias) y pedir el teléfono como dato opcional, con un mensaje de aceptación del tratamiento de datos antes de guardar nada. El nombre se actualiza cada vez que la persona usa el bot.
  Estado: Pendiente
  Responsable: estudiante

- OPEN-Q-006. ¿Qué datos mínimos se piden al registrar el lavadero en esta SPEC, y cuándo se considera que un lavadero está duplicado (por ejemplo, mismo nombre, mismo nombre y misma dirección, mismo NIT)?
  Por qué importa: define BR-012, RF-006, CL-009, AC-010 y AC-011. Los demás datos del establecimiento (horarios, puestos, servicios) pertenecen a SPEC-002 (contexto 4).
  Crítica: sí
  Propuesta del agente: en SPEC-001 pedir solo nombre del lavadero y dirección; el resto se completa en SPEC-002. Se considera duplicado si ya existe un lavadero con el mismo nombre y la misma dirección.
  Estado: Pendiente
  Responsable: estudiante

- OPEN-Q-007. ¿Un lavadero puede tener más de un administrador? Si sí, ¿cómo se agrega un segundo administrador y qué pasa si el único administrador intenta quitarse el rol?
  Por qué importa: define BR-011, el modelo de dominio, CL-011 y AC-020.
  Crítica: sí
  Propuesta del agente: sí, con el mismo mecanismo de vinculación de operarios (OPEN-Q-002) pero indicando rol administrador; solo un administrador puede vincular a otro. El sistema no permite que el lavadero quede sin administrador.
  Estado: Pendiente
  Responsable: estudiante

- OPEN-Q-008. ¿Desvincular operarios entra en esta SPEC? Si sí, ¿qué pasa con lo que ese operario registró antes (estados de servicios que atendió, historial)?
  Por qué importa: la necesidad solo dice "vincular"; la desvinculación se infirió. Define HU-006, RF-009, RF-012, el estado Desvinculada, CL-005 y AC-019 y AC-022.
  Crítica: sí
  Propuesta del agente: sí. El administrador puede ver la lista de operarios de su lavadero y desvincular a uno con confirmación. El operario pierde el acceso desde ese momento; lo que registró antes se conserva con su nombre como responsable (contexto 3.3, trazabilidad). La reasignación de reservas, si existe, se trata en SPEC-004.
  Estado: Pendiente
  Responsable: estudiante

- OPEN-Q-009. Después de registrar el lavadero, ¿los clientes lo pueden ver y usar de inmediato, o solo cuando el administrador termine la configuración de SPEC-002 y lo active?
  Por qué importa: define RF-016, los estados del lavadero (sección 7), AC-026 y la dependencia con SPEC-002.
  Crítica: sí
  Propuesta del agente: el lavadero queda en estado "En configuración" y no es visible para clientes; pasa a "Activo" cuando el administrador lo activa. Las condiciones mínimas para activarlo (por ejemplo, tener al menos un puesto y un servicio) se definen en SPEC-002.
  Estado: Pendiente
  Responsable: estudiante

- OPEN-Q-010. ¿Qué datos del cliente puede ver un operario de su lavadero (por ejemplo, nombre, teléfono, vehículo)?
  Por qué importa: define BR-015 y AC-027 y la matriz de permisos por rol (contexto 3.3, protección de datos). El detalle de la agenda del operario es de SPEC-004.
  Crítica: no
  Propuesta del agente: el operario ve nombre del cliente, tipo de vehículo, servicio y hora de las reservas de su lavadero; el teléfono solo lo ve el administrador. El operario nunca ve datos de clientes de otro lavadero.
  Estado: Pendiente
  Responsable: estudiante

## Especificación

### 1. Objetivo
Identificar a cada persona por su cuenta de Telegram, permitir el alta de lavaderos con su administrador y sus operarios, y garantizar que cada operación se ejecute solo si el usuario tiene el rol y el lavadero que la autorizan.

### 2. Contexto
ReservaLavadero es una plataforma multi-negocio que se usa por Telegram (contexto 2.1 y 3.1). Varios lavaderos comparten la plataforma y la información de cada uno debe estar separada (contexto 2.1 y 3.3). Los actores son administrador, operario y cliente (contexto 2.3), y Telegram identifica la cuenta del usuario (contexto 2.3). El backend concentra la autenticación, la autorización y las validaciones; el bot no decide controles críticos y cada operación verifica usuario, rol, lavadero y permisos (contexto 3.2). Aplican los criterios comunes de diseño: prevención de duplicados, trazabilidad con fechas y responsables, confirmación de operaciones importantes, manejo de errores y cancelaciones y protección de datos personales (contexto 3.3). Esta SPEC es requisito de todas las demás (contexto 4).
Decisiones del estudiante:
- Todavía no hay decisiones registradas.

### 3. Alcance
- Registro e identificación de cualquier persona con /start a partir de su cuenta de Telegram.
- Reconocimiento de un usuario ya registrado que vuelve a usar /start.
- Asociación de un cliente con un lavadero (mecanismo pendiente de OPEN-Q-004).
- Registro de un lavadero nuevo con sus datos mínimos, quedando su creador como administrador (datos pendientes de OPEN-Q-006; quién puede hacerlo pendiente de OPEN-Q-001).
- Vinculación de operarios a un lavadero por parte de su administrador (mecanismo pendiente de OPEN-Q-002).
- Desvinculación de operarios y consulta de la lista de operarios (inferido, pendiente de OPEN-Q-008).
- Selección del lavadero y rol activo cuando un usuario tiene varios (pendiente de OPEN-Q-003).
- Verificación de usuario, rol, lavadero y permisos en cada operación del sistema, incluida la de las SPEC siguientes.
- Registro de fechas y responsables de las altas, vinculaciones y desvinculaciones.

### 4. Actores e historias de usuario
Actores: persona sin rol que inicia el bot, cliente, administrador del lavadero, operario, Telegram (servicio externo).
- HU-001. Como persona que llega al bot, quiero empezar con /start y quedar identificada por mi cuenta de Telegram, para usar el servicio sin crear usuario ni contraseña.
- HU-002. Como cliente, quiero quedar asociado al lavadero donde quiero reservar, para ver y usar solo la información de ese lavadero. (Pendiente de OPEN-Q-004.)
- HU-003. Como administrador, quiero registrar mi lavadero en la plataforma, para empezar a configurarlo y recibir reservas.
- HU-004. Como administrador, quiero vincular operarios a mi lavadero, para que puedan consultar la agenda y actualizar el estado de los servicios.
- HU-005. Como operario, quiero completar mi vinculación con el lavadero donde trabajo, para acceder a las funciones de operario de ese lavadero. (Mecanismo pendiente de OPEN-Q-002.)
- HU-006. Como administrador, quiero ver y desvincular a los operarios de mi lavadero, para que quien ya no trabaja allí pierda el acceso. (Inferido, pendiente de OPEN-Q-008.)
- HU-007. Como administrador de un lavadero, quiero que cada operación verifique el usuario, su rol y su lavadero, para que nadie acceda ni modifique información que no le corresponde.
- HU-008. Como usuario con roles en varios lavaderos, quiero elegir con qué lavadero y rol estoy trabajando, para que mis acciones se apliquen al lavadero correcto. (Pendiente de OPEN-Q-003.)

### 5. Requisitos funcionales
- RF-001. El sistema debe registrar como usuario nuevo a toda cuenta de Telegram que envíe /start por primera vez, identificándola por su cuenta de Telegram, y darle un mensaje de bienvenida. Origen: necesidad, contexto 2.3.
- RF-002. El sistema debe reconocer a un usuario ya registrado que envía /start de nuevo, sin crear otro usuario, conservando sus roles y mostrándole las opciones que corresponden a sus roles. Origen: contexto 3.1 y 3.3.
- RF-003. El sistema debe pedir o guardar del usuario únicamente los datos personales que se definan, con el aviso de tratamiento de datos que se defina. Pendiente de OPEN-Q-005.
- RF-004. El sistema debe permitir que un cliente quede asociado a un lavadero activo, sin que eso le dé permisos de administrador u operario. Mecanismo pendiente de OPEN-Q-004.
- RF-005. El sistema debe permitir registrar un lavadero nuevo, mostrar un resumen de los datos, pedir confirmación explícita y, al confirmar, dejar al usuario que lo registró como administrador de ese lavadero. Origen: necesidad, contexto 3.3; quién puede registrarlo pendiente de OPEN-Q-001.
- RF-006. El sistema debe validar los datos del lavadero, indicar qué dato es inválido o falta, y rechazar el registro de un lavadero duplicado. Origen: contexto 3.3; datos y criterio de duplicado pendientes de OPEN-Q-006.
- RF-007. El sistema debe permitir que el administrador de un lavadero inicie la vinculación de un operario para ese lavadero, con confirmación explícita. Origen: necesidad, contexto 2.3 y 3.3; mecanismo pendiente de OPEN-Q-002.
- RF-008. El sistema debe asignar el rol de operario en el lavadero correspondiente al usuario que completa una vinculación válida, y solo en ese lavadero. Origen: necesidad, contexto 3.3; mecanismo pendiente de OPEN-Q-002.
- RF-009. El sistema debe permitir que el administrador desvincule a un operario de su lavadero, con confirmación explícita, retirándole el acceso desde ese momento. Origen: inferido, requiere confirmación (OPEN-Q-008).
- RF-010. El sistema debe verificar, en cada operación y en el backend, el usuario, su rol, el lavadero sobre el que actúa y sus permisos, y rechazar con un mensaje claro la operación que no esté autorizada, sin ejecutar ningún cambio. Origen: necesidad, contexto 3.2 y 3.3.
- RF-011. El sistema debe permitir que el usuario con roles en varios lavaderos elija el lavadero y el rol con el que trabaja, y verificar cada operación contra esa elección. Pendiente de OPEN-Q-003.
- RF-012. El sistema debe permitir que el administrador consulte la lista de operarios de su lavadero con su estado de vinculación. Origen: inferido, requiere confirmación (OPEN-Q-008).
- RF-013. El sistema debe registrar la fecha, la hora y el responsable de cada registro de usuario, registro de lavadero, vinculación y desvinculación. Origen: contexto 3.3.
- RF-014. El sistema debe permitir cancelar en cualquier paso los formularios conversacionales de esta SPEC sin guardar datos parciales. Origen: contexto 3.3.
- RF-015. El sistema debe informar al administrador cuando un operario completa su vinculación. Origen: inferido, requiere confirmación (OPEN-Q-002).
- RF-016. El sistema debe dejar el lavadero recién registrado en el estado inicial que se defina y mostrarlo a los clientes solo cuando ese estado lo permita. Pendiente de OPEN-Q-009.

### 6. Requisitos no funcionales
- RNF-001. Seguridad. Ninguna operación de administrador u operario se ejecuta si la verificación del backend no la autoriza, aunque la solicitud llegue sin pasar por los menús del bot. Se verifica con: pruebas que envían operaciones directamente con un usuario sin rol, con un rol insuficiente y con un usuario de otro lavadero, y comprueban que no hay cambios. Origen: contexto 3.2.
- RNF-002. Privacidad. Un usuario no puede ver ni modificar datos de un lavadero en el que no tiene rol. Se verifica con: pruebas con dos lavaderos de datos ficticios que intentan consultar y modificar información cruzada. Origen: contexto 2.1 y 3.3.
- RNF-003. Usabilidad. Los mensajes del bot están en español, indican el resultado de cada operación y, en las operaciones importantes, muestran un resumen y piden confirmación antes de ejecutar. Se verifica con: revisión de los mensajes de registrar lavadero, vincular y desvincular operario contra esta SPEC. Origen: contexto 1 y 3.3.
- RNF-004. Integridad ante concurrencia. Solicitudes simultáneas iguales no generan usuarios, lavaderos ni vinculaciones duplicadas. Se verifica con: pruebas que envían en paralelo el mismo /start, la misma confirmación de registro de lavadero y la misma vinculación. Origen: contexto 3.3.
- RNF-005. Trazabilidad. Los registros de alta, vinculación y desvinculación se pueden consultar con fecha, hora y responsable. Se verifica con: prueba que realiza una vinculación y consulta su registro. Origen: contexto 3.3.

### 7. Reglas de negocio
- BR-001. La identidad de un usuario es su cuenta de Telegram: una cuenta corresponde a un único usuario, y el cambio de nombre o alias en Telegram no crea un usuario nuevo. Origen: necesidad, contexto 2.3 y 3.3.
- BR-002. Cada operación verifica en el backend el usuario, su rol, el lavadero sobre el que actúa y sus permisos; el bot no toma decisiones de autorización. Origen: necesidad, contexto 3.2.
- BR-003. La información de cada lavadero está separada: un usuario solo accede a los lavaderos en los que tiene un rol y solo a la información que ese rol permite. Origen: contexto 2.1 y 3.3.
- BR-004. Los roles y sus responsabilidades son: administrador (configura el lavadero, sus servicios, precios, horarios, capacidad, empleados y reglas de reserva), operario (consulta la agenda y actualiza el estado de los servicios que atiende) y cliente (consulta servicios y gestiona sus propias reservas). Un rol no puede ejecutar operaciones de otro. Origen: contexto 2.3 y 3.3.
- BR-005. Registrar un lavadero, vincular un operario y desvincular un operario requieren confirmación explícita del usuario antes de ejecutarse. Origen: contexto 3.3.
- BR-006. Se registra fecha, hora y responsable de cada registro de usuario, registro de lavadero, vinculación y desvinculación. Origen: contexto 3.3.
- BR-007. Un usuario no puede tener dos vinculaciones activas con el mismo rol en el mismo lavadero. Origen: contexto 3.3.
- BR-008. Quién puede registrar un lavadero. Pendiente de OPEN-Q-001: falta decidir si cualquier usuario registrado puede hacerlo o si se necesita aprobación previa.
- BR-009. Roles por usuario. Pendiente de OPEN-Q-003: falta decidir si un usuario puede tener roles en varios lavaderos o varios roles, y cómo elige el activo.
- BR-010. Forma de vinculación de operarios. Pendiente de OPEN-Q-002: falta decidir el mecanismo, su vigencia y su número de usos.
- BR-011. Administradores por lavadero. Pendiente de OPEN-Q-007: falta decidir si puede haber más de uno y cómo se evita que el lavadero quede sin administrador.
- BR-012. Datos mínimos y unicidad del lavadero. Pendiente de OPEN-Q-006: falta decidir qué datos se piden en esta SPEC y qué hace que un lavadero sea duplicado.
- BR-013. Solo un administrador de un lavadero puede vincular o desvincular operarios de ese lavadero. Origen: contexto 2.3 (el administrador configura los empleados) y 3.2.
- BR-014. Cuando el sistema rechaza una operación por falta de permisos, el mensaje no revela datos de otro lavadero ni de otros usuarios. Origen: contexto 3.3 (acceso solo a la información autorizada).
- BR-015. Datos del cliente visibles para el operario. Pendiente de OPEN-Q-010.

Estados
- Usuario: Registrado. No se identifican otros estados en el contexto ni en la necesidad. Lo provoca el propio usuario con /start (RF-001).
- Vinculación de operario (pendiente de OPEN-Q-002 y OPEN-Q-008; propuesta del agente):
  - Pendiente: el administrador inicia la vinculación (RF-007).
  - Pendiente a Activa: el usuario invitado completa la vinculación válida (RF-008).
  - Pendiente a Anulada: el administrador la anula antes de que se use, o vence (vigencia pendiente de OPEN-Q-002). Estado final.
  - Activa a Desvinculada: el administrador desvincula al operario (RF-009). Estado final; para volver se requiere una vinculación nueva.
- Lavadero (pendiente de OPEN-Q-009; propuesta del agente):
  - En configuración: estado inicial al confirmar el registro (RF-005). No visible para clientes.
  - En configuración a Activo: lo provoca el administrador cuando se cumplan las condiciones que defina SPEC-002.
  - No se identifican estados finales en esta SPEC (la desactivación o eliminación de lavaderos está fuera de alcance).

### 8. Flujo principal
Identificación del usuario:
1. La persona abre el bot y envía /start.
2. El sistema verifica si la cuenta de Telegram ya está registrada. Si no lo está, crea el usuario con los datos que se definan en OPEN-Q-005, registra la fecha y da la bienvenida (RF-001, RF-003, RF-013).
3. El sistema muestra las opciones según los roles del usuario: si no tiene ninguno, le ofrece asociarse a un lavadero como cliente o registrar un lavadero (RF-002).
4. Si elige ser cliente, queda asociado a un lavadero activo por el mecanismo que se defina en OPEN-Q-004 (RF-004).
Registro del lavadero:
5. El usuario elige registrar un lavadero; el sistema verifica que está autorizado según OPEN-Q-001 (BR-008).
6. El sistema pide los datos mínimos que se definan en OPEN-Q-006 y valida cada uno (RF-006).
7. El sistema muestra un resumen y pide confirmación explícita (BR-005).
8. Al confirmar, el sistema verifica que no sea un duplicado, crea el lavadero en su estado inicial (OPEN-Q-009), deja al usuario como administrador y registra fecha y responsable (RF-005, RF-013, RF-016).
Vinculación de un operario:
9. El administrador elige vincular un operario; el sistema verifica que es administrador de ese lavadero (RF-010, BR-013).
10. El sistema pide confirmación explícita y crea la vinculación pendiente según el mecanismo de OPEN-Q-002, registrando fecha y administrador (RF-007, RF-013).
11. La persona que será operario hace /start (paso 1 y 2 si no estaba registrada) y completa la vinculación.
12. El sistema valida que la vinculación esté vigente y que el usuario no tenga ya ese rol en el lavadero, y le asigna el rol de operario solo en ese lavadero (RF-008, BR-007).
13. El sistema confirma al operario e informa al administrador (RF-015).
Verificación en cada operación:
14. Ante cualquier operación, el backend verifica usuario, rol, lavadero activo y permisos antes de ejecutarla (RF-010, BR-002).

### 9. Flujos alternativos y de excepción
- A1. Usuario ya registrado envía /start: el sistema lo reconoce, no crea otro usuario y le muestra sus opciones (RF-002).
- A2. Usuario con roles en varios lavaderos: el sistema le pide elegir el lavadero y el rol activo antes de continuar (RF-011, pendiente de OPEN-Q-003).
- A3. El administrador consulta sus operarios y desvincula uno: el sistema pide confirmación, cambia la vinculación a Desvinculada y registra fecha y responsable (RF-009, RF-012, pendiente de OPEN-Q-008).
- A4. El administrador anula una vinculación pendiente antes de que se use (pendiente de OPEN-Q-002).
- E1. El usuario cancela un formulario o no confirma: no se guarda nada y el sistema informa que la operación se canceló (RF-014).
- E2. Datos del lavadero inválidos o incompletos: el sistema indica el dato con problema y lo vuelve a pedir (RF-006).
- E3. Lavadero duplicado: el sistema rechaza el registro y explica el motivo sin mostrar datos del otro lavadero (RF-006, BR-014).
- E4. Operación no autorizada (sin rol, rol insuficiente u otro lavadero): el sistema rechaza, no hace cambios y muestra un mensaje claro (RF-010, BR-014).
- E5. Vinculación inválida, vencida, ya usada o anulada: el sistema rechaza y no asigna el rol (pendiente de OPEN-Q-002).
- E6. Usuario que ya es operario activo del lavadero intenta vincularse de nuevo: el sistema informa que ya está vinculado y no crea un duplicado (BR-007).

### 10. Casos límite
- CL-001. Un usuario registrado envía /start varias veces: sigue existiendo un solo usuario con los mismos roles. Origen: contexto 3.3.
- CL-002. Llegan al mismo tiempo dos /start de una cuenta no registrada: se crea un solo usuario. Origen: contexto 3.3.
- CL-003. Un operario o cliente de un lavadero intenta una operación de administrador de ese lavadero: se rechaza sin cambios. Origen: contexto 2.3 y 3.2.
- CL-004. El administrador del lavadero A intenta una operación sobre el lavadero B donde no tiene rol, incluso enviando la solicitud sin pasar por los menús: se rechaza sin cambios y sin revelar datos de B. Origen: contexto 3.2 y 3.3.
- CL-005. Un operario desvinculado intenta una operación de operario: se rechaza desde el momento de la desvinculación. Origen: contexto 3.2; la existencia de la desvinculación es inferida, requiere confirmación (OPEN-Q-008).
- CL-006. Dos usuarios intentan completar al mismo tiempo la misma vinculación de un solo uso: solo uno queda vinculado y el otro recibe un mensaje de vinculación no válida. Pendiente de OPEN-Q-002.
- CL-007. El administrador intenta vincular a un usuario que ya es operario activo de su lavadero: no se crea una vinculación duplicada y se informa. Origen: contexto 3.3.
- CL-008. El administrador confirma dos veces el mismo registro de lavadero (doble toque o reintento): se crea un solo lavadero. Origen: contexto 3.3.
- CL-009. Se intenta registrar un lavadero que coincide con uno existente según el criterio de duplicado: se rechaza. Pendiente de OPEN-Q-006.
- CL-010. El usuario abandona o cancela el registro del lavadero a mitad: no se crea el lavadero ni se guardan datos parciales. Origen: contexto 3.3.
- CL-011. El único administrador de un lavadero intenta quitarse el rol: comportamiento pendiente de OPEN-Q-007.
- CL-012. Un usuario cambia su nombre o alias en Telegram y vuelve a usar el bot: se reconoce como el mismo usuario con sus roles. Origen: necesidad, contexto 2.3.
- CL-013. Un usuario es administrador del lavadero A y cliente del lavadero B: sus operaciones de cliente en B no le dan permisos de administrador en B, y viceversa. Pendiente de OPEN-Q-003.

### 11. Criterios de aceptación
- AC-001. Dado una cuenta de Telegram que nunca ha usado el bot, cuando envía /start, entonces el sistema crea exactamente un usuario asociado a esa cuenta, registra la fecha y le muestra un mensaje de bienvenida.
- AC-002. Dado un usuario registrado con rol de operario en el lavadero A, cuando envía /start de nuevo, entonces el sistema no crea otro usuario, conserva su rol y le muestra las opciones de operario del lavadero A.
- AC-003. Dado una cuenta de Telegram no registrada, cuando llegan al mismo tiempo dos /start de esa cuenta, entonces existe exactamente un usuario para esa cuenta.
- AC-004. Dado un usuario registrado que cambió su nombre o alias en Telegram, cuando envía /start, entonces el sistema lo reconoce como el mismo usuario y conserva sus roles.
- AC-005. Dado una persona que se registra con /start, cuando completa el registro, entonces el sistema guarda solo los datos definidos en OPEN-Q-005 y muestra el aviso de tratamiento de datos definido. (Pendiente de OPEN-Q-005.)
- AC-006. Dado un usuario registrado y un lavadero activo, cuando el usuario se asocia a ese lavadero por el mecanismo definido en OPEN-Q-004, entonces queda como cliente de ese lavadero y no obtiene permisos de administrador ni de operario. (Pendiente de OPEN-Q-004.)
- AC-007. Dado un usuario autorizado para registrar lavaderos según OPEN-Q-001, cuando ingresa datos válidos, revisa el resumen y confirma, entonces el sistema crea el lavadero, deja a ese usuario como su administrador y registra fecha, hora y responsable.
- AC-008. Dado un usuario en medio del registro de un lavadero, cuando cancela o no confirma el resumen, entonces el sistema no crea el lavadero, no guarda datos parciales e informa que la operación se canceló.
- AC-009. Dado un usuario que confirma el registro de un lavadero, cuando la confirmación llega dos veces seguidas o al mismo tiempo, entonces existe un solo lavadero creado.
- AC-010. Dado un lavadero existente, cuando otro usuario intenta registrar un lavadero que coincide según el criterio de OPEN-Q-006, entonces el sistema rechaza el registro y explica el motivo sin mostrar datos del lavadero existente. (Pendiente de OPEN-Q-006.)
- AC-011. Dado un usuario registrando un lavadero, cuando deja vacío o ingresa inválido un dato obligatorio definido en OPEN-Q-006, entonces el sistema indica cuál dato tiene el problema y no avanza a la confirmación.
- AC-012. Dado el administrador del lavadero A, cuando inicia la vinculación de un operario y la confirma, entonces el sistema crea la vinculación pendiente para el lavadero A según el mecanismo de OPEN-Q-002 y registra fecha, hora y administrador responsable.
- AC-013. Dado una vinculación pendiente y válida para el lavadero A, cuando un usuario registrado la completa, entonces el usuario queda con rol de operario solo en el lavadero A y el administrador recibe un aviso. (Mecanismo y aviso pendientes de OPEN-Q-002.)
- AC-014. Dado una vinculación de un solo uso para el lavadero A, cuando dos usuarios intentan completarla al mismo tiempo, entonces solo uno queda como operario y el otro recibe un mensaje de vinculación no válida. (Pendiente de OPEN-Q-002.)
- AC-015. Dado un usuario que ya es operario activo del lavadero A, cuando se intenta vincularlo de nuevo al lavadero A, entonces el sistema no crea una vinculación duplicada e informa que ya está vinculado.
- AC-016. Dado un usuario con rol de operario o de cliente en el lavadero A, cuando intenta vincular a otro usuario como operario del lavadero A, entonces el sistema rechaza la operación y no crea ninguna vinculación.
- AC-017. Dado el administrador del lavadero A que no tiene rol en el lavadero B, cuando envía una operación sobre el lavadero B, incluso sin pasar por los menús del bot, entonces el backend la rechaza, no se registra ningún cambio en B y el mensaje no revela datos del lavadero B.
- AC-018. Dado los lavaderos A y B, cada uno con operarios vinculados, cuando el administrador de A consulta información de su lavadero, entonces solo ve información y operarios del lavadero A.
- AC-019. Dado un operario activo del lavadero A, cuando el administrador de A lo desvincula y confirma, entonces la vinculación queda Desvinculada con fecha y responsable, y la siguiente operación de operario de ese usuario en A es rechazada. (Pendiente de OPEN-Q-008.)
- AC-020. Dado un lavadero con un único administrador, cuando ese administrador intenta quitarse el rol, entonces el sistema actúa según lo que se defina en OPEN-Q-007. (Pendiente de OPEN-Q-007.)
- AC-021. Dado un usuario administrador del lavadero A y cliente del lavadero B, cuando usa el bot, entonces elige con qué lavadero y rol trabajar y, estando como cliente en B, el sistema rechaza cualquier operación de administrador sobre B. (Pendiente de OPEN-Q-003.)
- AC-022. Dado el administrador del lavadero A con dos operarios activos y uno desvinculado, cuando consulta la lista de operarios, entonces ve los tres con su estado de vinculación y no ve operarios de otros lavaderos. (Pendiente de OPEN-Q-008.)
- AC-023. Dado una vinculación de operario completada, cuando se consulta su registro, entonces muestra la fecha, la hora, el administrador que la creó y el usuario vinculado.
- AC-024. Dado un operario del lavadero A, cuando intenta una operación reservada al administrador (por ejemplo, vincular operarios), entonces el sistema la rechaza con un mensaje claro y no hace cambios.
- AC-025. Dado un usuario que solicita registrar un lavadero, vincular un operario o desvincular un operario, cuando termina de ingresar los datos, entonces el bot muestra en español un resumen y pide confirmación explícita, y la operación no se ejecuta hasta que el usuario confirma.
- AC-026. Dado un lavadero recién registrado, cuando un cliente busca o intenta asociarse a ese lavadero, entonces el sistema lo muestra o no según el estado inicial definido en OPEN-Q-009. (Pendiente de OPEN-Q-009.)
- AC-027. Dado un operario del lavadero A, cuando consulta información de un cliente de su lavadero, entonces solo ve los datos definidos en OPEN-Q-010 y nunca datos de clientes de otro lavadero. (Pendiente de OPEN-Q-010.)

### 12. Dependencias
- Identificación de la cuenta por Telegram (servicio externo, contexto 2.3).
- No depende de otras SPEC. SPEC-002 a SPEC-006 dependen de esta SPEC para identificar usuarios y verificar roles y lavaderos (contexto 4).
- Las condiciones para activar un lavadero dependen de la configuración del lavadero (SPEC-002), si se acepta la propuesta de OPEN-Q-009.

### 13. Restricciones
- Telegram es la interfaz principal; no se usa Mini App en esta SPEC (contexto 3.1 y 3.9).
- La autorización y las validaciones se hacen en el backend; el bot no toma decisiones de control (contexto 3.2).
- Separación de la información por lavadero y protección de datos personales (contexto 3.3).
- Entrega el 3 de diciembre de 2026 con unos 10 días hábiles; identificación y roles es prioridad alta (contexto 3.8).
- Demostración en entorno local o de prueba con datos ficticios (contexto 3.8).

### 14. Fuera de alcance
- Datos completos del establecimiento, horarios, días de atención, puestos, tipos de vehículo, servicios, tarifas y duraciones: SPEC-002 (contexto 4).
- Disponibilidad, creación, gestión y atención de reservas, agenda del operario e historial: SPEC-003 y SPEC-004 (contexto 4).
- Notificaciones de reservas y recordatorios: SPEC-005; en esta SPEC solo se incluyen los mensajes propios de registro y vinculación.
- Reportes: SPEC-006.
- Nómina de empleados, pagos, facturación y contabilidad (contexto 3.9).
- Desactivar o eliminar un lavadero: no lo pide la necesidad.
- Administrador de toda la plataforma: no está en el contexto; solo entra si el estudiante lo decide en OPEN-Q-001.
- Tema para arquitectura: cómo se autentica la cuenta de Telegram ante el backend, cómo se guardan usuarios, roles y vinculaciones, y cómo se garantiza la unicidad ante concurrencia.

### 15. Preguntas abiertas
- OPEN-Q-001: Pendiente.
- OPEN-Q-002: Pendiente.
- OPEN-Q-003: Pendiente.
- OPEN-Q-004: Pendiente.
- OPEN-Q-005: Pendiente.
- OPEN-Q-006: Pendiente.
- OPEN-Q-007: Pendiente.
- OPEN-Q-008: Pendiente.
- OPEN-Q-009: Pendiente.
- OPEN-Q-010: Pendiente.

### 16. Trazabilidad
- HU-001: RF-001, RF-002, RF-003, RF-013; BR-001, BR-006; AC-001, AC-002, AC-003, AC-004, AC-005, AC-023; CL-001, CL-002, CL-012.
- HU-002: RF-004, RF-016; BR-003; AC-006, AC-026.
- HU-003: RF-005, RF-006, RF-013, RF-014, RF-016; BR-005, BR-006, BR-008, BR-011, BR-012; AC-007, AC-008, AC-009, AC-010, AC-011, AC-020, AC-025, AC-026; CL-008, CL-009, CL-010, CL-011.
- HU-004: RF-007, RF-013, RF-015; BR-005, BR-007, BR-010, BR-013; AC-012, AC-015, AC-016, AC-023, AC-025; CL-007.
- HU-005: RF-008, RF-015; BR-007, BR-010; AC-013, AC-014, AC-015; CL-006.
- HU-006: RF-009, RF-012; BR-005, BR-013; AC-019, AC-022, AC-025; CL-005.
- HU-007: RF-010; BR-002, BR-003, BR-004, BR-014, BR-015; AC-016, AC-017, AC-018, AC-024, AC-027; CL-003, CL-004.
- HU-008: RF-011; BR-009; AC-021; CL-013.
- RF-001: verificado por AC-001.
- RF-002: verificado por AC-002.
- RF-003: verificado por AC-005.
- RF-004: verificado por AC-006.
- RF-005: verificado por AC-007.
- RF-006: verificado por AC-009, AC-010, AC-011.
- RF-007: verificado por AC-012.
- RF-008: verificado por AC-013.
- RF-009: verificado por AC-019.
- RF-010: verificado por AC-016, AC-017, AC-024.
- RF-011: verificado por AC-021.
- RF-012: verificado por AC-022.
- RF-013: verificado por AC-001, AC-007, AC-012, AC-023.
- RF-014: verificado por AC-008.
- RF-015: verificado por AC-013.
- RF-016: verificado por AC-026.
- RNF-001: verificado por AC-017.
- RNF-002: verificado por AC-018.
- RNF-003: verificado por AC-025.
- RNF-004: verificado por AC-003, AC-009, AC-014.
- RNF-005: verificado por AC-023.
- BR-001: verificado por AC-001, AC-004.
- BR-002: verificado por AC-017.
- BR-003: verificado por AC-018.
- BR-004: verificado por AC-024.
- BR-005: verificado por AC-008, AC-025.
- BR-006: verificado por AC-023.
- BR-007: verificado por AC-015.
- BR-008: verificado por AC-007.
- BR-009: verificado por AC-021.
- BR-010: verificado por AC-012, AC-013.
- BR-011: verificado por AC-020.
- BR-012: verificado por AC-010, AC-011.
- BR-013: verificado por AC-016.
- BR-014: verificado por AC-017.
- BR-015: verificado por AC-027.
- CL-001: verificado por AC-002.
- CL-002: verificado por AC-003.
- CL-003: verificado por AC-016, AC-024.
- CL-004: verificado por AC-017.
- CL-005: verificado por AC-019.
- CL-006: verificado por AC-014.
- CL-007: verificado por AC-015.
- CL-008: verificado por AC-009.
- CL-009: verificado por AC-010.
- CL-010: verificado por AC-008.
- CL-011: verificado por AC-020.
- CL-012: verificado por AC-004.
- CL-013: verificado por AC-021.

### 17. Historial de cambios
- Versión 0.1: creación a partir de la necesidad.

## Verificación
- Completitud: no cumple. Están las 17 secciones, 8 HU, 16 RF, 5 RNF, 15 BR, 13 CL y 27 AC, pero BR-008 a BR-012 y BR-015, RF-003, RF-004, RF-011 y RF-016 dependen de preguntas críticas sin responder (OPEN-Q-001 a OPEN-Q-009), y RF-009, RF-012 y RF-015 son inferidos.
- Consistencia interna: cumple. Comparé RF-005 con BR-005, BR-008, pasos 5 a 8 y AC-007 y AC-025 (todos piden confirmación y dejan al creador como administrador); RF-007 y RF-008 con BR-013, BR-007, pasos 9 a 13, CL-007 y AC-012 a AC-016; RF-010 con BR-002, BR-014, E4, CL-003, CL-004 y AC-017; los estados de la sección 7 con RF-008, RF-009 y A3 y A4. No hay instrucciones distintas para el mismo caso.
- Consistencia con el contexto: cumple. BR-002 y RF-010 siguen 3.2; BR-003, BR-005, BR-006, BR-007 y BR-014 siguen 3.3; BR-004 copia las responsabilidades de 2.3; lo que corresponde a SPEC-002 a SPEC-006 se dejó fuera según la sección 4; no se usa Mini App (3.9). No se incluyen parámetros de 3.7 porque ninguno aplica a esta funcionalidad.
- No ambigüedad: no cumple. RF-003, RF-004, RF-006, RF-011, RF-016 y BR-008 a BR-012 y BR-015 tienen términos sin definir (datos personales, criterio de duplicado, mecanismo de vinculación, estado inicial del lavadero) que dependen de preguntas abiertas.
- Verificabilidad: no cumple. AC-005, AC-006, AC-010, AC-013, AC-014, AC-019 a AC-022, AC-026 y AC-027 no se pueden ejecutar hasta que se respondan sus OPEN-Q; los demás AC tienen condición, acción y resultado observable.
- Trazabilidad: cumple. Revisé que cada RF, RNF, BR y CL aparece en la sección 16 con al menos un AC, y que cada HU enlaza sus RF, BR, AC y CL.
- No invención: cumple. No se incluyeron cifras, plazos ni vigencias; las propuestas del agente están solo en las preguntas, y RF-009, RF-012 y RF-015 están marcados como inferidos con su pregunta.
- Delimitación: cumple. La sección 14 separa lo que corresponde a SPEC-002 a SPEC-006, lo excluido por el contexto 3.9 y los temas para arquitectura; no se mencionan tecnologías, modelo de datos ni endpoints.

## Siguiente paso
Responde las preguntas abiertas y pide al agente "continuar SPEC-001" con las respuestas. Puedes responder "acepto la propuesta" en las que estés de acuerdo.
