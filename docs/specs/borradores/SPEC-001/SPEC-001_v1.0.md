# SPEC-001. Identificación, lavaderos, roles y permisos - Versión 1.0

Estado: Candidata
Modo: Iteración
Necesidad original: "Que cualquier persona pueda empezar a usar el bot con /start y quede identificada por su cuenta de Telegram; que un administrador pueda registrar su lavadero y vincular operarios; y que cada operación verifique el rol y el lavadero del usuario."

## Análisis
- Objetivo: que toda persona que use el bot quede identificada por su cuenta de Telegram, que los lavaderos puedan darse de alta con su administrador y sus operarios, y que ninguna operación se ejecute sin verificar quién la pide, con qué rol y sobre qué lavadero.
- Alcance inicial: registro e identificación con /start y aviso de tratamiento de datos, asociación del cliente con lavaderos activos, registro de un lavadero por su único administrador, vinculación de operarios con código de invitación, desvinculación y consulta de operarios, selección del lavadero y rol activo, y verificación de usuario, rol, lavadero y permisos en cada operación.
- Actores: persona sin rol que inicia el bot, cliente, administrador del lavadero, operario, Telegram como servicio externo que identifica la cuenta.
- Contexto aplicable: 1, 2.1, 2.3, 2.4, 3.1, 3.2, 3.3, 3.8, 3.9 y 4.

## Modelo de dominio
- Usuario: persona identificada por una cuenta de Telegram; una cuenta corresponde a un solo usuario y un usuario a una sola cuenta. Guarda identificador de la cuenta, nombre, alias y, si lo da, teléfono. Origen: necesidad, contexto 2.3 y 3.3, DEC-005.
- Lavadero: unidad de separación de la información; la plataforma tiene varios lavaderos. Tiene nombre, dirección y teléfono de contacto de exactamente 10 dígitos, todos obligatorios; un estado (En configuración o Activo) y un enlace o código propio para clientes. Origen: contexto 2.1 y 2.4, DEC-004, DEC-006, DEC-009, DEC-012.
- Rol: administrador, operario o cliente, con las responsabilidades de la sección 2.3. Origen: contexto 2.3 y 3.3.
- Vinculación (rol de trabajo de un usuario en un lavadero): pertenece a un usuario y a un lavadero. Un lavadero tiene exactamente un administrador, quien lo registró, y cero o varios operarios. Un usuario tiene como máximo un rol de trabajo (administrador u operario) por lavadero y puede tener roles de trabajo en varios lavaderos. Origen: DEC-001, DEC-003, DEC-007.
- Asociación de cliente: pertenece a un usuario y a un lavadero activo. Un usuario puede ser cliente de varios lavaderos a la vez, incluso de uno donde tiene rol de trabajo, y conserva sus asociaciones anteriores al asociarse a uno nuevo. Origen: DEC-003, DEC-004, DEC-009, DEC-013.
- Código de invitación de operario: lo genera el administrador para su lavadero; es de un solo uso y vale 24 horas desde que se genera. Un lavadero puede tener varios códigos. Origen: DEC-002.
- Registro de trazabilidad: cada alta de usuario, registro de lavadero, generación, uso o anulación de código, vinculación y desvinculación guarda fecha, hora y responsable. Origen: contexto 3.3.

## Contradicciones detectadas
- Ninguna. Revisé DEC-011 a DEC-014 contra la sección 3 del contexto y contra DEC-001 a DEC-010. DEC-011 precisa DEC-006 sin cambiarla; DEC-012 completa DEC-006; DEC-013 es coherente con DEC-003 ("puede ser cliente de cualquier lavadero"); DEC-014 confirma requisitos ya respaldados por DEC-002 y DEC-008.

## Análisis de impacto
- DEC-011: afecta el modelo de dominio, DEC-006, BR-012, RF-006, paso 8 del flujo principal, E3, CL-009, el nuevo CL-018, AC-010 y el nuevo AC-036. Todos actualizados.
- DEC-012: afecta el modelo de dominio, BR-012, RF-006, paso 6 del flujo principal, E2, el nuevo CL-019, AC-007, AC-011 y el nuevo AC-035. Todos actualizados.
- DEC-013: afecta el modelo de dominio, DEC-004, BR-009, RF-004, RF-011, A6, CL-013 y AC-034. Todos actualizados.
- DEC-014: afecta RF-009, RF-012 y RF-015 (origen), HU-004 y HU-006. Todos actualizados.
- Busqué en toda la SPEC menciones a "pendiente de OPEN-Q-011", "OPEN-Q-012" y "OPEN-Q-013" y las reemplacé por la decisión correspondiente.

## Preguntas de aclaración
No hay preguntas pendientes.

## Especificación

### 1. Objetivo
Identificar a cada persona por su cuenta de Telegram, permitir el alta de lavaderos con su administrador y sus operarios, y garantizar que cada operación se ejecute solo si el usuario tiene el rol y el lavadero que la autorizan.

### 2. Contexto
ReservaLavadero es una plataforma multi-negocio que se usa por Telegram (contexto 2.1 y 3.1). Varios lavaderos comparten la plataforma y la información de cada uno debe estar separada (contexto 2.1 y 3.3). Los actores son administrador, operario y cliente (contexto 2.3), y Telegram identifica la cuenta del usuario (contexto 2.3). El backend concentra la autenticación, la autorización y las validaciones; el bot no decide controles críticos y cada operación verifica usuario, rol, lavadero y permisos (contexto 3.2). Aplican los criterios comunes de diseño: prevención de duplicados, trazabilidad con fechas y responsables, confirmación de operaciones importantes, manejo de errores y cancelaciones y protección de datos personales (contexto 3.3). Esta SPEC es requisito de todas las demás (contexto 4).
Decisiones del estudiante:
- DEC-001. Cualquier usuario registrado puede registrar un lavadero y queda automáticamente como su administrador, sin aprobación previa y sin administrador de plataforma. Responde a OPEN-Q-001.
- DEC-002. El administrador vincula operarios con un código de invitación de un solo uso, generado para su lavadero, que el operario ingresa en el bot después de hacer /start. El código es válido por 24 horas desde que se genera. El administrador puede anularlo antes de que se use y recibe un aviso cuando el operario completa la vinculación. Responde a OPEN-Q-002.
- DEC-003. Un usuario puede tener roles en varios lavaderos, con un solo rol de trabajo (administrador u operario) por lavadero, y puede ser cliente de cualquier lavadero. Cuando tiene más de una opción, el bot le pide elegir el lavadero y el rol activo, y cada operación se verifica contra esa elección. Responde a OPEN-Q-003.
- DEC-004. El cliente entra con el enlace o código propio del lavadero; si inicia el bot sin él, ve la lista de lavaderos activos y elige uno. Puede cambiar de lavadero después, en los términos de DEC-013. Responde a OPEN-Q-004.
- DEC-005. Se guarda solo lo que entrega Telegram (identificador de la cuenta, nombre y alias) y se pide el teléfono como dato opcional. Antes de guardar cualquier dato se muestra un aviso de aceptación del tratamiento de datos. El nombre se actualiza cada vez que la persona usa el bot. Responde a OPEN-Q-005.
- DEC-006. Para registrar un lavadero son obligatorios el nombre, la dirección y el teléfono de contacto. Un lavadero es duplicado si coinciden el nombre y la dirección, comparados según DEC-011. Responde a OPEN-Q-006.
- DEC-007. Hay un solo administrador por lavadero, el usuario que lo registró. Tener varios administradores o transferir la administración queda fuera de alcance. Responde a OPEN-Q-007.
- DEC-008. La desvinculación entra en esta SPEC. El administrador ve la lista de operarios de su lavadero y desvincula a uno con confirmación; el operario pierde el acceso de inmediato; lo que registró antes se conserva con su nombre como responsable. La reasignación de reservas, si existe, se trata en SPEC-004. Responde a OPEN-Q-008.
- DEC-009. El lavadero recién registrado queda en estado "En configuración" y no es visible para los clientes; pasa a "Activo" cuando el administrador lo activa. Las condiciones mínimas para activarlo se definen en SPEC-002. Responde a OPEN-Q-009.
- DEC-010. El operario ve el nombre del cliente, el tipo de vehículo, el servicio y la hora de las reservas de su lavadero; el teléfono del cliente solo lo ve el administrador; el operario nunca ve datos de clientes de otro lavadero. Responde a OPEN-Q-010.
- DEC-011. Para detectar un lavadero duplicado, el nombre y la dirección se comparan sin distinguir mayúsculas de minúsculas, sin tener en cuenta tildes y sin tener en cuenta espacios repetidos, al inicio o al final. No se reconocen abreviaturas. Responde a OPEN-Q-011.
- DEC-012. El teléfono de contacto del lavadero debe tener solo dígitos, exactamente 10. Si no cumple, se rechaza indicando el formato esperado. Responde a OPEN-Q-012.
- DEC-013. Al asociarse a un lavadero nuevo, el cliente conserva sus asociaciones anteriores y elige con qué lavadero trabaja. Responde a OPEN-Q-013.
- DEC-014. El estudiante confirma RF-009 (desvincular operario), RF-012 (lista de operarios) y RF-015 (aviso al administrador cuando un operario se vincula), que había propuesto el agente.

### 3. Alcance
- Registro e identificación de cualquier persona con /start a partir de su cuenta de Telegram, con aviso previo de tratamiento de datos.
- Reconocimiento de un usuario ya registrado que vuelve a usar /start y actualización de su nombre.
- Asociación de un cliente con uno o varios lavaderos activos mediante el enlace o código del lavadero o la lista de lavaderos activos.
- Registro de un lavadero con nombre, dirección y teléfono, con validación de formato del teléfono y de duplicados, quedando su creador como único administrador y el lavadero en estado En configuración.
- Generación, anulación y uso de códigos de invitación para vincular operarios.
- Consulta de la lista de operarios y desvinculación de operarios.
- Selección del lavadero y rol activo cuando un usuario tiene varias opciones.
- Verificación de usuario, rol, lavadero y permisos en cada operación del sistema, incluida la de las SPEC siguientes.
- Registro de fechas, horas y responsables.

### 4. Actores e historias de usuario
Actores: persona sin rol que inicia el bot, cliente, administrador del lavadero, operario, Telegram (servicio externo).
- HU-001. Como persona que llega al bot, quiero empezar con /start y quedar identificada por mi cuenta de Telegram, para usar el servicio sin crear usuario ni contraseña.
- HU-002. Como cliente, quiero asociarme a los lavaderos donde quiero reservar, con su enlace o código o eligiéndolos de una lista, para ver y usar solo la información de esos lavaderos.
- HU-003. Como administrador, quiero registrar mi lavadero en la plataforma, para empezar a configurarlo y recibir reservas.
- HU-004. Como administrador, quiero generar códigos de invitación para mis operarios, anularlos si hace falta y enterarme cuando alguien se vincula, para controlar quién trabaja en mi lavadero.
- HU-005. Como operario, quiero ingresar el código de invitación que me dio el administrador, para acceder a las funciones de operario de ese lavadero.
- HU-006. Como administrador, quiero ver y desvincular a los operarios de mi lavadero, para que quien ya no trabaja allí pierda el acceso.
- HU-007. Como administrador de un lavadero, quiero que cada operación verifique el usuario, su rol y su lavadero, para que nadie acceda ni modifique información que no le corresponde.
- HU-008. Como usuario con roles o asociaciones en varios lavaderos, quiero elegir con qué lavadero y rol estoy trabajando, para que mis acciones se apliquen al lavadero correcto.

### 5. Requisitos funcionales
- RF-001. El sistema debe, cuando una cuenta de Telegram envía /start por primera vez, mostrar el aviso de tratamiento de datos y, solo si la persona lo acepta, registrarla como usuario nuevo identificado por su cuenta de Telegram y darle la bienvenida. Origen: necesidad, contexto 2.3, DEC-005.
- RF-002. El sistema debe reconocer a un usuario ya registrado que envía /start de nuevo, sin crear otro usuario, conservando sus roles y mostrándole las opciones que corresponden a sus roles. Origen: contexto 3.1 y 3.3.
- RF-003. El sistema debe guardar del usuario solo el identificador de la cuenta, el nombre y el alias que entrega Telegram, pedirle el teléfono como dato opcional y actualizar el nombre cada vez que la persona usa el bot. Origen: DEC-005.
- RF-004. El sistema debe permitir que un usuario quede asociado como cliente a uno o varios lavaderos activos, entrando con el enlace o código propio del lavadero o eligiéndolo de la lista de lavaderos activos cuando inicia sin enlace, conservando sus asociaciones anteriores y sin que eso le dé permisos de administrador u operario. Origen: DEC-004, DEC-009, DEC-013.
- RF-005. El sistema debe permitir que cualquier usuario registrado registre un lavadero, mostrar un resumen de los datos, pedir confirmación explícita y, al confirmar, dejar a ese usuario como único administrador del lavadero. Origen: necesidad, contexto 3.3, DEC-001, DEC-007.
- RF-006. El sistema debe exigir nombre, dirección y teléfono de contacto del lavadero; indicar qué dato falta; rechazar el teléfono que no tenga solo dígitos y exactamente 10, indicando el formato esperado; y rechazar el registro si ya existe un lavadero con el mismo nombre y la misma dirección según la comparación de BR-012. Origen: contexto 3.3, DEC-006, DEC-011, DEC-012.
- RF-007. El sistema debe permitir que el administrador de un lavadero genere, con confirmación explícita, un código de invitación de un solo uso para ese lavadero, válido por 24 horas desde que se genera, y mostrárselo para que lo comparta. Origen: necesidad, contexto 3.3, DEC-002.
- RF-008. El sistema debe asignar el rol de operario en el lavadero del código, y solo en ese lavadero, al usuario registrado que ingresa un código vigente, y marcar el código como usado. Origen: necesidad, DEC-002.
- RF-009. El sistema debe permitir que el administrador desvincule a un operario de su lavadero, con confirmación explícita, retirándole el acceso de operario desde ese momento y conservando con su nombre como responsable lo que registró antes. Origen: DEC-008, DEC-014.
- RF-010. El sistema debe verificar, en cada operación y en el backend, el usuario, su rol, el lavadero sobre el que actúa y sus permisos, y rechazar con un mensaje claro la operación que no esté autorizada, sin ejecutar ningún cambio. Origen: necesidad, contexto 3.2 y 3.3.
- RF-011. El sistema debe pedir al usuario que tiene más de una opción de lavadero y rol (de trabajo o de cliente) que elija el lavadero y el rol activo, y verificar cada operación contra esa elección. Origen: DEC-003, DEC-013.
- RF-012. El sistema debe permitir que el administrador consulte la lista de operarios de su lavadero con su estado de vinculación. Origen: DEC-008, DEC-014.
- RF-013. El sistema debe registrar la fecha, la hora y el responsable de cada registro de usuario, registro de lavadero, generación, uso y anulación de código, vinculación y desvinculación. Origen: contexto 3.3.
- RF-014. El sistema debe permitir cancelar en cualquier paso los formularios conversacionales de esta SPEC sin guardar datos parciales. Origen: contexto 3.3.
- RF-015. El sistema debe avisar al administrador cuando un operario completa su vinculación con un código. Origen: DEC-002, DEC-014.
- RF-016. El sistema debe dejar el lavadero recién registrado en estado En configuración y no mostrarlo ni permitir asociarse a él como cliente hasta que esté en estado Activo. Origen: DEC-009.
- RF-017. El sistema debe permitir que el administrador consulte el enlace o código propio de su lavadero para compartirlo con sus clientes. Origen: DEC-004.
- RF-018. El sistema debe permitir que el administrador anule, con confirmación, un código de invitación que todavía no se ha usado, de modo que ya no sirva para vincularse. Origen: DEC-002.

### 6. Requisitos no funcionales
- RNF-001. Seguridad. Ninguna operación de administrador u operario se ejecuta si la verificación del backend no la autoriza, aunque la solicitud llegue sin pasar por los menús del bot. Se verifica con: pruebas que envían operaciones directamente con un usuario sin rol, con un rol insuficiente y con un usuario de otro lavadero, y comprueban que no hay cambios. Origen: contexto 3.2.
- RNF-002. Privacidad. Un usuario no puede ver ni modificar datos de un lavadero en el que no tiene rol, y no se guarda ningún dato personal antes de que la persona acepte el aviso de tratamiento de datos. Se verifica con: pruebas con dos lavaderos de datos ficticios que intentan consultar y modificar información cruzada, y prueba de rechazo del aviso. Origen: contexto 2.1 y 3.3, DEC-005.
- RNF-003. Usabilidad. Los mensajes del bot están en español, indican el resultado de cada operación y, en las operaciones importantes, muestran un resumen y piden confirmación antes de ejecutar. Se verifica con: revisión de los mensajes de registrar lavadero, generar y anular código y desvincular operario contra esta SPEC. Origen: contexto 1 y 3.3.
- RNF-004. Integridad ante concurrencia. Solicitudes simultáneas no generan usuarios, lavaderos ni vinculaciones duplicadas, ni permiten usar dos veces un mismo código. Se verifica con: pruebas que envían en paralelo el mismo /start, la misma confirmación de registro de lavadero y el mismo código desde dos usuarios. Origen: contexto 3.3, DEC-002.
- RNF-005. Trazabilidad. Los registros de alta, códigos, vinculación y desvinculación se pueden consultar con fecha, hora y responsable. Se verifica con: prueba que realiza una vinculación y consulta su registro. Origen: contexto 3.3.

### 7. Reglas de negocio
- BR-001. La identidad de un usuario es su cuenta de Telegram: una cuenta corresponde a un único usuario, y el cambio de nombre o alias en Telegram no crea un usuario nuevo. Origen: necesidad, contexto 2.3 y 3.3.
- BR-002. Cada operación verifica en el backend el usuario, su rol, el lavadero sobre el que actúa y sus permisos; el bot no toma decisiones de autorización. Origen: necesidad, contexto 3.2.
- BR-003. La información de cada lavadero está separada: un usuario solo accede a los lavaderos en los que tiene un rol y solo a la información que ese rol permite. Origen: contexto 2.1 y 3.3.
- BR-004. Los roles y sus responsabilidades son: administrador (configura el lavadero, sus servicios, precios, horarios, capacidad, empleados y reglas de reserva), operario (consulta la agenda y actualiza el estado de los servicios que atiende) y cliente (consulta servicios y gestiona sus propias reservas). Un rol no puede ejecutar operaciones de otro. Origen: contexto 2.3 y 3.3.
- BR-005. Registrar un lavadero, generar un código de invitación, anular un código y desvincular un operario requieren confirmación explícita del usuario antes de ejecutarse. Origen: contexto 3.3, DEC-002, DEC-008.
- BR-006. Se registra fecha, hora y responsable de cada registro de usuario, registro de lavadero, generación, uso y anulación de código, vinculación y desvinculación. Origen: contexto 3.3.
- BR-007. Un usuario no puede tener dos vinculaciones activas en el mismo lavadero. Origen: contexto 3.3, DEC-003.
- BR-008. Cualquier usuario registrado puede registrar un lavadero, sin aprobación previa, y queda como su administrador. No existe un administrador de plataforma. Origen: DEC-001.
- BR-009. Un usuario puede tener roles en varios lavaderos, con un solo rol de trabajo (administrador u operario) por lavadero, y puede ser cliente de varios lavaderos a la vez, conservando sus asociaciones anteriores. Si tiene más de una opción, elige el lavadero y el rol activo, y cada operación se verifica contra esa elección. Origen: DEC-003, DEC-013.
- BR-010. Un operario se vincula solo con un código de invitación generado por el administrador del lavadero. El código es de un solo uso y vale 24 horas desde que se genera; un código usado, anulado o vencido no sirve para vincularse. Origen: DEC-002.
- BR-011. Cada lavadero tiene exactamente un administrador, el usuario que lo registró. No se puede vincular otro administrador, transferir la administración ni quitarle el rol al administrador. Origen: DEC-007.
- BR-012. Para registrar un lavadero son obligatorios el nombre, la dirección y el teléfono de contacto, y el teléfono debe tener solo dígitos, exactamente 10. No se permite registrar un lavadero cuyo nombre y dirección coincidan con los de otro ya registrado. Para comparar, no se distinguen mayúsculas de minúsculas, no se tienen en cuenta las tildes y no se tienen en cuenta los espacios repetidos ni los espacios al inicio o al final; no se reconocen abreviaturas, de modo que "Cl." y "Calle" se consideran distintos. Origen: DEC-006, DEC-011, DEC-012.
- BR-013. Solo el administrador de un lavadero puede generar o anular códigos de invitación y desvincular operarios de ese lavadero. Origen: contexto 2.3 (el administrador configura los empleados) y 3.2, DEC-007.
- BR-014. Cuando el sistema rechaza una operación por falta de permisos, el mensaje no revela datos de otro lavadero ni de otros usuarios. Origen: contexto 3.3 (acceso solo a la información autorizada).
- BR-015. El operario ve, de las reservas de su lavadero, el nombre del cliente, el tipo de vehículo, el servicio y la hora; el teléfono del cliente solo lo ve el administrador; el operario nunca ve datos de clientes de otro lavadero. Origen: DEC-010.
- BR-016. Solo los lavaderos en estado Activo aparecen en la lista para clientes y admiten nuevas asociaciones de clientes, también cuando el cliente entra con el enlace o código del lavadero. Origen: DEC-004, DEC-009.
- BR-017. No se guarda ningún dato de la persona antes de que acepte el aviso de tratamiento de datos; si no lo acepta, no se crea el usuario. Origen: DEC-005.

Estados
- Usuario: Registrado. Se llega a él cuando la persona acepta el aviso y se crea el usuario (RF-001). No se identifican otros estados.
- Lavadero:
  - En configuración: estado inicial al confirmar el registro (RF-005, RF-016). No visible para clientes.
  - En configuración a Activo: lo provoca el administrador cuando se cumplan las condiciones que defina SPEC-002 (DEC-009).
  - No hay estados finales en esta SPEC; desactivar o eliminar un lavadero está fuera de alcance.
- Código de invitación:
  - Pendiente: el administrador lo genera (RF-007).
  - Pendiente a Usado: un usuario lo ingresa estando vigente y queda vinculado (RF-008). Estado final.
  - Pendiente a Anulado: el administrador lo anula (RF-018). Estado final.
  - Pendiente a Vencido: pasan 24 horas desde que se generó sin usarse (DEC-002). Estado final.
- Vinculación de operario:
  - Activa: se crea cuando el usuario usa un código vigente (RF-008).
  - Activa a Desvinculada: la provoca el administrador (RF-009). Estado final; para volver, el usuario necesita un código nuevo.
- Vinculación de administrador:
  - Activa: se crea al confirmar el registro del lavadero (RF-005). No tiene transiciones en esta SPEC (DEC-007).

### 8. Flujo principal
Identificación del usuario:
1. La persona abre el bot y envía /start.
2. Si la cuenta no está registrada, el sistema muestra el aviso de tratamiento de datos; al aceptarlo, crea el usuario con identificador, nombre y alias, le pide el teléfono como dato opcional, registra la fecha y da la bienvenida (RF-001, RF-003, RF-013). Si ya está registrada, actualiza el nombre (RF-003).
3. El sistema muestra las opciones según los roles del usuario y, si tiene más de una opción de lavadero y rol, le pide elegir el activo (RF-002, RF-011). Si no tiene roles, le ofrece asociarse a un lavadero como cliente o registrar un lavadero.
4. Si la persona llegó con el enlace o código de un lavadero activo, queda asociada como cliente de ese lavadero; si no, elige de la lista de lavaderos activos. Las asociaciones anteriores se conservan (RF-004, BR-009, BR-016).
Registro del lavadero:
5. El usuario registrado elige registrar un lavadero (BR-008).
6. El sistema pide nombre, dirección y teléfono de contacto; verifica que ninguno esté vacío y que el teléfono tenga solo dígitos y exactamente 10 (RF-006, BR-012).
7. El sistema muestra un resumen y pide confirmación explícita (BR-005).
8. Al confirmar, el sistema verifica, con la comparación de BR-012, que no exista otro lavadero con el mismo nombre y la misma dirección; crea el lavadero en estado En configuración, deja al usuario como su único administrador y registra fecha, hora y responsable (RF-005, RF-006, RF-013, RF-016).
Vinculación de un operario:
9. El administrador elige generar un código de invitación; el sistema verifica que es el administrador de ese lavadero (RF-010, BR-013).
10. El sistema pide confirmación explícita, genera el código de un solo uso válido por 24 horas, registra fecha, hora y administrador, y se lo muestra para compartirlo (RF-007, RF-013).
11. La persona que será operario hace /start (pasos 1 y 2 si no estaba registrada) e ingresa el código.
12. El sistema verifica que el código esté Pendiente y vigente y que el usuario no tenga ya un rol de trabajo en ese lavadero; le asigna el rol de operario solo en ese lavadero y marca el código como Usado (RF-008, BR-007, BR-010).
13. El sistema confirma al operario y avisa al administrador (RF-015).
Verificación en cada operación:
14. Ante cualquier operación, el backend verifica usuario, rol, lavadero activo y permisos antes de ejecutarla (RF-010, BR-002).

### 9. Flujos alternativos y de excepción
- A1. Usuario ya registrado envía /start: el sistema lo reconoce, no crea otro usuario, actualiza su nombre y le muestra sus opciones (RF-002, RF-003).
- A2. Usuario con varias opciones de lavadero y rol: el sistema le pide elegir el lavadero y el rol activo antes de continuar (RF-011).
- A3. El administrador consulta sus operarios y desvincula uno: el sistema pide confirmación, cambia la vinculación a Desvinculada y registra fecha, hora y responsable (RF-009, RF-012).
- A4. El administrador anula un código Pendiente: el sistema pide confirmación, lo marca como Anulado y registra fecha, hora y responsable (RF-018).
- A5. El administrador consulta el enlace o código de su lavadero para compartirlo con clientes (RF-017).
- A6. Un cliente ya asociado a un lavadero se asocia a otro lavadero activo: queda como cliente de ambos, conserva la asociación anterior y elige con cuál trabaja (RF-004, RF-011, DEC-013).
- E1. El usuario cancela un formulario o no confirma: no se guarda nada y el sistema informa que la operación se canceló (RF-014).
- E2. Falta el nombre, la dirección o el teléfono del lavadero, o el teléfono no tiene solo dígitos y exactamente 10: el sistema indica el dato con problema, en el caso del teléfono indica el formato esperado, y lo vuelve a pedir (RF-006).
- E3. Lavadero duplicado según la comparación de BR-012: el sistema rechaza el registro y explica el motivo sin mostrar datos del otro lavadero (RF-006, BR-014).
- E4. Operación no autorizada (sin rol, rol insuficiente u otro lavadero): el sistema rechaza, no hace cambios y muestra un mensaje claro (RF-010, BR-014).
- E5. Código inexistente, usado, anulado o vencido: el sistema rechaza y no asigna el rol (BR-010).
- E6. Usuario que ya tiene un rol de trabajo en el lavadero ingresa un código de ese lavadero: el sistema informa que ya tiene un rol en ese lavadero, no crea una vinculación y el código sigue Pendiente (BR-007, BR-009).
- E7. La persona no acepta el aviso de tratamiento de datos: no se guarda ningún dato, no se crea el usuario y el bot le informa que sin aceptarlo no puede usar el servicio (BR-017).
- E8. Un cliente entra con el enlace o código de un lavadero que está En configuración: el sistema le informa que el lavadero no está disponible y no lo asocia (BR-016).

### 10. Casos límite
- CL-001. Un usuario registrado envía /start varias veces: sigue existiendo un solo usuario con los mismos roles. Origen: contexto 3.3.
- CL-002. Llegan al mismo tiempo dos aceptaciones del aviso desde una cuenta no registrada: se crea un solo usuario. Origen: contexto 3.3.
- CL-003. Un operario o cliente de un lavadero intenta una operación de administrador de ese lavadero: se rechaza sin cambios. Origen: contexto 2.3 y 3.2.
- CL-004. El administrador del lavadero A intenta una operación sobre el lavadero B donde no tiene rol, incluso enviando la solicitud sin pasar por los menús: se rechaza sin cambios y sin revelar datos de B. Origen: contexto 3.2 y 3.3.
- CL-005. Un operario desvinculado intenta una operación de operario en ese lavadero: se rechaza desde el momento de la desvinculación. Origen: contexto 3.2, DEC-008.
- CL-006. Dos usuarios ingresan al mismo tiempo el mismo código vigente: solo uno queda vinculado y el otro recibe un mensaje de código no válido. Origen: DEC-002, contexto 3.3.
- CL-007. Un usuario que ya es operario activo de un lavadero ingresa otro código de ese mismo lavadero: no se crea una vinculación duplicada y se informa. Origen: contexto 3.3, DEC-003.
- CL-008. El usuario confirma dos veces el mismo registro de lavadero (doble toque o reintento): se crea un solo lavadero. Origen: contexto 3.3.
- CL-009. Se intenta registrar un lavadero cuyo nombre y dirección solo difieren de los de uno existente en mayúsculas, tildes, espacios repetidos o espacios al inicio o al final: se rechaza por duplicado. Origen: DEC-006, DEC-011.
- CL-010. El usuario abandona o cancela el registro del lavadero a mitad: no se crea el lavadero ni se guardan datos parciales. Origen: contexto 3.3.
- CL-011. El administrador intenta desvincularse, quitarse el rol, vincular a otro administrador o transferir la administración: el sistema no lo permite y el lavadero conserva su único administrador. Origen: DEC-007.
- CL-012. Un usuario cambia su nombre o alias en Telegram y vuelve a usar el bot: se reconoce como el mismo usuario con sus roles y se actualiza su nombre. Origen: necesidad, contexto 2.3, DEC-005.
- CL-013. Un usuario es administrador del lavadero A y cliente del lavadero B: estando como cliente en B no tiene permisos de administrador en B, y sus permisos en A no cambian. Origen: DEC-003, DEC-013.
- CL-014. El administrador del lavadero A ingresa un código de operario del lavadero A: se rechaza porque solo puede tener un rol de trabajo por lavadero, y el código sigue Pendiente. Origen: DEC-003, DEC-007.
- CL-015. Un usuario ingresa un código generado hace más de 24 horas y nunca usado: se rechaza y el código queda Vencido. Origen: DEC-002.
- CL-016. Un cliente entra con el enlace o código de un lavadero En configuración: no queda asociado y se le informa que el lavadero no está disponible. Origen: DEC-004, DEC-009.
- CL-017. La persona no acepta el aviso de tratamiento de datos: no se guarda ningún dato ni se crea el usuario. Origen: DEC-005.
- CL-018. Se intenta registrar un lavadero con el mismo nombre que uno existente y una dirección que solo difiere por una abreviatura ("Cl. 10 # 5-20" frente a "Calle 10 # 5-20") o por un espacio que falta ("Calle 10 #5-20" frente a "Calle 10 # 5-20"): no se considera duplicado y se permite el registro. Origen: DEC-011.
- CL-019. El teléfono del lavadero tiene 9 u 11 dígitos, letras o caracteres distintos de dígitos (por ejemplo, espacios, guiones o el signo +): se rechaza indicando que debe tener solo dígitos, exactamente 10. Origen: DEC-012.

### 11. Criterios de aceptación
- AC-001. Dado una cuenta de Telegram que nunca ha usado el bot, cuando envía /start y acepta el aviso de tratamiento de datos, entonces el sistema crea exactamente un usuario asociado a esa cuenta con su identificador, nombre y alias, registra la fecha y le muestra un mensaje de bienvenida.
- AC-002. Dado un usuario registrado con rol de operario en el lavadero A, cuando envía /start de nuevo, entonces el sistema no crea otro usuario, conserva su rol y le muestra las opciones de operario del lavadero A.
- AC-003. Dado una cuenta de Telegram no registrada, cuando llegan al mismo tiempo dos aceptaciones del aviso desde esa cuenta, entonces existe exactamente un usuario para esa cuenta.
- AC-004. Dado un usuario registrado que cambió su nombre o alias en Telegram, cuando vuelve a usar el bot, entonces el sistema lo reconoce como el mismo usuario, conserva sus roles y guarda el nombre nuevo.
- AC-005. Dado una persona nueva que envía /start, cuando el bot le muestra el aviso, entonces todavía no se ha guardado ningún dato; y cuando lo acepta, se guardan solo identificador, nombre y alias, y el bot le pide el teléfono como opcional, de modo que si lo omite el registro se completa igual.
- AC-006. Dado el lavadero A en estado Activo, cuando un usuario registrado entra con el enlace o código del lavadero A, entonces queda asociado como cliente del lavadero A y no obtiene permisos de administrador ni de operario.
- AC-007. Dado un usuario registrado sin ningún rol, cuando ingresa el nombre "Lavadero El Sol", la dirección "Calle 10 # 5-20" y el teléfono "3001234567", revisa el resumen y confirma, entonces el sistema crea el lavadero en estado En configuración, deja a ese usuario como su único administrador y registra fecha, hora y responsable.
- AC-008. Dado un usuario en medio del registro de un lavadero, cuando cancela o no confirma el resumen, entonces el sistema no crea el lavadero, no guarda datos parciales e informa que la operación se canceló.
- AC-009. Dado un usuario que confirma el registro de un lavadero, cuando la confirmación llega dos veces seguidas o al mismo tiempo, entonces existe un solo lavadero creado.
- AC-010. Dado un lavadero registrado con nombre "Lavadero El Sol" y dirección "Calle 10 # 5-20", cuando otro usuario intenta registrar un lavadero con nombre "  lavadero  el sól " y dirección "CALLE 10  # 5-20", entonces el sistema rechaza el registro por duplicado y explica el motivo sin mostrar datos del lavadero existente.
- AC-011. Dado un usuario registrando un lavadero, cuando deja vacío el nombre, la dirección o el teléfono de contacto, entonces el sistema indica cuál dato falta y no avanza a la confirmación.
- AC-012. Dado el administrador del lavadero A, cuando solicita un código de invitación y confirma, entonces el sistema genera un código Pendiente de un solo uso para el lavadero A, válido por 24 horas, registra fecha, hora y administrador, y se lo muestra para compartirlo.
- AC-013. Dado un código Pendiente del lavadero A generado hace menos de 24 horas, cuando un usuario registrado sin rol de trabajo en A lo ingresa, entonces el usuario queda con rol de operario solo en el lavadero A, el código queda Usado y el administrador de A recibe un aviso.
- AC-014. Dado un código Pendiente y vigente del lavadero A, cuando dos usuarios lo ingresan al mismo tiempo, entonces solo uno queda como operario de A, el código queda Usado y el otro usuario recibe un mensaje de código no válido.
- AC-015. Dado un usuario que ya es operario activo del lavadero A, cuando ingresa otro código Pendiente del lavadero A, entonces el sistema no crea una vinculación duplicada, informa que ya está vinculado y el código sigue Pendiente.
- AC-016. Dado un usuario con rol de operario o de cliente en el lavadero A, cuando intenta generar o anular un código de invitación o desvincular un operario del lavadero A, entonces el sistema rechaza la operación y no hace cambios.
- AC-017. Dado el administrador del lavadero A que no tiene rol en el lavadero B, cuando envía una operación sobre el lavadero B, incluso sin pasar por los menús del bot, entonces el backend la rechaza, no se registra ningún cambio en B y el mensaje no revela datos del lavadero B.
- AC-018. Dado los lavaderos A y B, cada uno con operarios vinculados, cuando el administrador de A consulta información de su lavadero, entonces solo ve información y operarios del lavadero A.
- AC-019. Dado un operario activo del lavadero A, cuando el administrador de A lo desvincula y confirma, entonces la vinculación queda Desvinculada con fecha, hora y responsable, la siguiente operación de operario de ese usuario en A es rechazada y lo que registró antes conserva su nombre como responsable.
- AC-020. Dado el administrador del lavadero A, cuando intenta desvincularse, quitarse el rol, vincular a otro administrador o transferir la administración, entonces el sistema no lo permite y el lavadero A sigue con su único administrador.
- AC-021. Dado un usuario administrador del lavadero A y cliente del lavadero B, cuando usa el bot, entonces el sistema le pide elegir el lavadero y el rol activo y, estando como cliente en B, rechaza cualquier operación de administrador sobre B.
- AC-022. Dado el administrador del lavadero A con dos operarios activos y uno desvinculado, cuando consulta la lista de operarios, entonces ve los tres con su estado de vinculación y no ve operarios de otros lavaderos.
- AC-023. Dado una vinculación de operario completada, cuando se consulta su registro, entonces muestra la fecha y hora de generación y de uso del código, el administrador que lo generó y el usuario vinculado.
- AC-024. Dado un operario del lavadero A, cuando intenta una operación reservada al administrador, entonces el sistema la rechaza con un mensaje claro y no hace cambios.
- AC-025. Dado un usuario que solicita registrar un lavadero, generar un código, anular un código o desvincular un operario, cuando termina de ingresar los datos, entonces el bot muestra en español un resumen y pide confirmación explícita, y la operación no se ejecuta hasta que el usuario confirma.
- AC-026. Dado el lavadero A en estado Activo y el lavadero B en estado En configuración, cuando un usuario sin enlace inicia el bot y pide la lista de lavaderos, entonces ve el lavadero A y no ve el lavadero B.
- AC-027. Dado un operario del lavadero A, cuando consulta las reservas de su lavadero, entonces ve el nombre del cliente, el tipo de vehículo, el servicio y la hora, no ve el teléfono del cliente y no ve datos de clientes de otros lavaderos.
- AC-028. Dado el administrador del lavadero A y un código Pendiente del lavadero A, cuando el administrador ingresa ese código, entonces el sistema lo rechaza, no le asigna el rol de operario y el código sigue Pendiente.
- AC-029. Dado un código del lavadero A generado hace más de 24 horas y nunca usado, cuando un usuario lo ingresa, entonces el sistema lo rechaza, no asigna ningún rol y el código queda Vencido.
- AC-030. Dado el lavadero B en estado En configuración, cuando un usuario entra con el enlace o código del lavadero B, entonces no queda asociado como cliente y el bot le informa que el lavadero no está disponible.
- AC-031. Dado una persona que envía /start por primera vez, cuando no acepta el aviso de tratamiento de datos, entonces no se guarda ningún dato, no se crea el usuario y el bot le informa que sin aceptarlo no puede usar el servicio.
- AC-032. Dado el administrador del lavadero A, cuando pide el enlace o código de su lavadero para clientes, entonces el bot se lo muestra; y dado un operario de A, cuando lo pide, entonces el sistema no lo trata como una operación de administrador permitida.
- AC-033. Dado un código Pendiente del lavadero A, cuando el administrador de A lo anula y confirma, entonces el código queda Anulado con fecha, hora y responsable, y cuando un usuario lo ingresa después, el sistema lo rechaza.
- AC-034. Dado un cliente asociado al lavadero A y el lavadero C en estado Activo, cuando el cliente se asocia al lavadero C, entonces queda como cliente de A y de C, el sistema le pide elegir con cuál trabaja y las operaciones se verifican contra el lavadero elegido.
- AC-035. Dado un usuario registrando un lavadero, cuando ingresa como teléfono "300123456" (9 dígitos), "30012345678" (11 dígitos), "300 123 4567", "300-123-4567" o "+573001234567", entonces el sistema rechaza el dato indicando que el teléfono debe tener solo dígitos, exactamente 10, y no avanza a la confirmación; y cuando ingresa "3001234567", lo acepta.
- AC-036. Dado un lavadero registrado con nombre "Lavadero El Sol" y dirección "Calle 10 # 5-20", cuando otro usuario registra un lavadero con nombre "Lavadero El Sol" y dirección "Cl. 10 # 5-20", "Calle 10 #5-20" o "Carrera 8 # 3-15", entonces el sistema no lo considera duplicado y permite el registro.

### 12. Dependencias
- Identificación de la cuenta por Telegram (servicio externo, contexto 2.3).
- Activación del lavadero y sus condiciones mínimas: configuración del lavadero (SPEC-002), según DEC-009.
- SPEC-002 a SPEC-006 dependen de esta SPEC para identificar usuarios y verificar roles y lavaderos (contexto 4).

### 13. Restricciones
- Telegram es la interfaz principal; no se usa Mini App en esta SPEC (contexto 3.1 y 3.9).
- La autorización y las validaciones se hacen en el backend; el bot no toma decisiones de control (contexto 3.2).
- Separación de la información por lavadero y protección de datos personales (contexto 3.3).
- Entrega el 3 de diciembre de 2026 con unos 10 días hábiles; identificación y roles es prioridad alta (contexto 3.8).
- Demostración en entorno local o de prueba con datos ficticios (contexto 3.8).

### 14. Fuera de alcance
- Varios administradores por lavadero y transferencia de la administración (DEC-007).
- Administrador de toda la plataforma y aprobación previa de lavaderos (DEC-001).
- Reconocimiento de abreviaturas o variantes de escritura de direcciones al detectar duplicados (DEC-011).
- La operación de activar el lavadero y sus condiciones mínimas: SPEC-002 (DEC-009).
- Reasignación de reservas de un operario desvinculado, si existe: SPEC-004 (DEC-008).
- Datos adicionales del establecimiento, horarios, días de atención, puestos, tipos de vehículo, servicios, tarifas y duraciones: SPEC-002 (contexto 4).
- Disponibilidad, creación, gestión y atención de reservas, agenda del operario e historial: SPEC-003 y SPEC-004 (contexto 4). Esta SPEC solo fija qué datos del cliente puede ver el operario (BR-015).
- Notificaciones de reservas y recordatorios: SPEC-005; aquí solo se incluyen los mensajes propios de registro y vinculación.
- Reportes: SPEC-006.
- Nómina de empleados, pagos, facturación y contabilidad (contexto 3.9).
- Desactivar o eliminar un lavadero: no lo pide la necesidad.
- Tema para arquitectura: cómo se autentica la cuenta de Telegram ante el backend, cómo se generan el código de invitación y el enlace del lavadero, cómo se guardan usuarios, roles y vinculaciones, cómo se implementa la comparación de duplicados y cómo se garantiza la unicidad ante concurrencia.

### 15. Preguntas abiertas
- OPEN-Q-001: Respondida (DEC-001).
- OPEN-Q-002: Respondida (DEC-002).
- OPEN-Q-003: Respondida (DEC-003).
- OPEN-Q-004: Respondida (DEC-004).
- OPEN-Q-005: Respondida (DEC-005).
- OPEN-Q-006: Respondida (DEC-006).
- OPEN-Q-007: Respondida (DEC-007).
- OPEN-Q-008: Respondida (DEC-008).
- OPEN-Q-009: Respondida (DEC-009).
- OPEN-Q-010: Respondida (DEC-010).
- OPEN-Q-011: Respondida (DEC-011).
- OPEN-Q-012: Respondida (DEC-012).
- OPEN-Q-013: Respondida (DEC-013).

### 16. Trazabilidad
- HU-001: RF-001, RF-002, RF-003, RF-013; BR-001, BR-006, BR-017; AC-001, AC-002, AC-003, AC-004, AC-005, AC-031; CL-001, CL-002, CL-012, CL-017.
- HU-002: RF-004, RF-016, RF-017; BR-003, BR-009, BR-016; AC-006, AC-026, AC-030, AC-032, AC-034; CL-016.
- HU-003: RF-005, RF-006, RF-013, RF-014, RF-016; BR-005, BR-006, BR-008, BR-011, BR-012; AC-007, AC-008, AC-009, AC-010, AC-011, AC-020, AC-025, AC-035, AC-036; CL-008, CL-009, CL-010, CL-011, CL-018, CL-019.
- HU-004: RF-007, RF-013, RF-015, RF-018; BR-005, BR-010, BR-013; AC-012, AC-013, AC-016, AC-023, AC-025, AC-033.
- HU-005: RF-008, RF-015; BR-007, BR-009, BR-010; AC-013, AC-014, AC-015, AC-028, AC-029; CL-006, CL-007, CL-014, CL-015.
- HU-006: RF-009, RF-012; BR-005, BR-013; AC-019, AC-022, AC-025; CL-005.
- HU-007: RF-010; BR-002, BR-003, BR-004, BR-014, BR-015; AC-016, AC-017, AC-018, AC-024, AC-027; CL-003, CL-004.
- HU-008: RF-011; BR-009; AC-021, AC-034; CL-013.
- RF-001: verificado por AC-001, AC-031.
- RF-002: verificado por AC-002.
- RF-003: verificado por AC-004, AC-005.
- RF-004: verificado por AC-006, AC-034.
- RF-005: verificado por AC-007.
- RF-006: verificado por AC-009, AC-010, AC-011, AC-035, AC-036.
- RF-007: verificado por AC-012.
- RF-008: verificado por AC-013.
- RF-009: verificado por AC-019.
- RF-010: verificado por AC-016, AC-017, AC-024.
- RF-011: verificado por AC-021, AC-034.
- RF-012: verificado por AC-022.
- RF-013: verificado por AC-001, AC-007, AC-012, AC-023.
- RF-014: verificado por AC-008.
- RF-015: verificado por AC-013.
- RF-016: verificado por AC-007, AC-026, AC-030.
- RF-017: verificado por AC-032.
- RF-018: verificado por AC-033.
- RNF-001: verificado por AC-017.
- RNF-002: verificado por AC-018, AC-031.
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
- BR-009: verificado por AC-021, AC-028, AC-034.
- BR-010: verificado por AC-013, AC-029, AC-033.
- BR-011: verificado por AC-020.
- BR-012: verificado por AC-010, AC-011, AC-035, AC-036.
- BR-013: verificado por AC-016.
- BR-014: verificado por AC-017.
- BR-015: verificado por AC-027.
- BR-016: verificado por AC-026, AC-030.
- BR-017: verificado por AC-005, AC-031.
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
- CL-014: verificado por AC-028.
- CL-015: verificado por AC-029.
- CL-016: verificado por AC-030.
- CL-017: verificado por AC-031.
- CL-018: verificado por AC-036.
- CL-019: verificado por AC-035.

### 17. Historial de cambios
- Versión 0.1: creación a partir de la necesidad.
- Versión 0.2: se registran DEC-001 a DEC-010 (respuestas a OPEN-Q-001 a OPEN-Q-010). DEC-006 y DEC-007 son cambios del estudiante frente a la propuesta del agente: el teléfono del lavadero pasa a ser obligatorio y hay un solo administrador por lavadero. Se reescriben BR-008 a BR-013 y BR-015, RF-001, RF-003 a RF-009, RF-011, RF-012, RF-015 y RF-016, HU-002, HU-004 y HU-005, el flujo principal, los estados, CL-006, CL-009, CL-011 y AC-005 a AC-007, AC-010 a AC-013, AC-016, AC-019 a AC-023, AC-025 a AC-027. RF-009, RF-012 y RF-015 dejan de ser inferidos y quedan respaldados por DEC-008 y DEC-002. Se agregan RF-017, RF-018, BR-016, BR-017, CL-014 a CL-017, AC-028 a AC-034 y los flujos A4 a A6, E7 y E8. Se eliminan las menciones a varios administradores y a vincular administradores. Se agregan OPEN-Q-011 a OPEN-Q-013.
- Versión 1.0: se registran DEC-011 (comparación de duplicados), DEC-012 (teléfono de exactamente 10 dígitos), DEC-013 (el cliente conserva sus asociaciones) y DEC-014 (confirmación de RF-009, RF-012 y RF-015). Se reescriben DEC-004, DEC-006, BR-009, BR-012, RF-004, RF-006, RF-009, RF-011, RF-012, RF-015, HU-002, HU-004, HU-008, los pasos 4, 6 y 8 del flujo principal, A6, E2, E3, CL-009, CL-013, AC-007, AC-010 y AC-034. Se agregan CL-018, CL-019, AC-035 y AC-036. Pasa a estado Candidata sin preguntas abiertas.

## Verificación
- Completitud: cumple. Están las 17 secciones, 8 HU, 18 RF, 5 RNF, 17 BR, 19 CL y 36 AC. Las 13 preguntas abiertas quedaron respondidas (DEC-001 a DEC-013) y no queda contenido inferido sin confirmar: RF-009, RF-012 y RF-015 quedaron confirmados en DEC-014.
- Consistencia interna: cumple. Comparé BR-012 con RF-006, los pasos 6 y 8, E2, E3, CL-009, CL-018, CL-019, AC-007, AC-010, AC-011, AC-035 y AC-036: todos usan los mismos tres datos obligatorios, el teléfono de solo dígitos y exactamente 10, y la misma comparación (mayúsculas, tildes y espacios repetidos, al inicio o al final, sin abreviaturas). El teléfono de AC-007 ("3001234567") cumple AC-035. Comparé BR-009 con RF-004, RF-011, A6, CL-013, AC-021 y AC-034: todos conservan las asociaciones anteriores y piden elegir el lavadero activo. BR-011 sigue coherente con RF-005, CL-011, CL-014, AC-020 y AC-028.
- Consistencia con el contexto: cumple. DEC-011 y DEC-012 aplican la validación de datos y la prevención de duplicados de 3.3; DEC-013 respeta la separación de información de 3.3, porque cada operación se verifica contra el lavadero elegido (BR-002, BR-009); DEC-001 a DEC-010 ya se habían comparado con 2.3, 3.2, 3.3, 3.9 y 4 en la versión 0.2.
- No ambigüedad: cumple. La comparación de duplicados está definida con ejemplos positivos (AC-010) y negativos (AC-036); el formato del teléfono, con ejemplos aceptados y rechazados (AC-035); la asociación de clientes a varios lavaderos, en BR-009 y AC-034. Los estados de lavadero, código y vinculación tienen transiciones y responsables en la sección 7.
- Verificabilidad: cumple. Los 36 AC tienen condición, acción y resultado observable con datos concretos o estados definidos. No queda ninguno que dependa de preguntas abiertas.
- Trazabilidad: cumple. Revisé que los 18 RF, 5 RNF, 17 BR y 19 CL aparezcan en la sección 16 con al menos un AC (incluidos los nuevos CL-018 y CL-019, con AC-036 y AC-035), y que cada HU enlace sus RF, BR, AC y CL.
- No invención: cumple. Las únicas cifras (24 horas y 10 dígitos) vienen de DEC-002 y DEC-012. Los ejemplos de AC-036 ("Calle 10 #5-20" frente a "Calle 10 # 5-20") son consecuencia literal de DEC-011: un espacio que falta no es un espacio repetido.
- Delimitación: cumple. Varios administradores, administrador de plataforma, abreviaturas en direcciones, activación del lavadero y reasignación de reservas están en la sección 14 con su decisión de origen. No se mencionan tecnologías, modelo de datos ni endpoints. Esta SPEC no crea, modifica ni mueve reservas, así que la regla 3.6 no le aplica directamente.

## Siguiente paso
La SPEC-001 versión 1.0 está lista para revisión. Confirma el objetivo y el alcance, las reglas de negocio (en especial BR-009, BR-011 y BR-012), los criterios de aceptación críticos (AC-017, AC-014, AC-010, AC-035 y AC-036), las restricciones y lo que está fuera de alcance. Revisa en particular que te parezca bien que, según DEC-011, "Calle 10 #5-20" y "Calle 10 # 5-20" no se consideren el mismo lavadero (AC-036). Si la apruebas, queda congelada y lista para el Architecture Agent.
