# SPEC-001. Identificación, lavaderos, roles y permisos - Versión 1.4

Estado: Aprobada y congelada
Modo: Iteración (ajustes pedidos por el estudiante a la v1.3; no hay decisiones de producto nuevas)
Base: SPEC-001 v1.2 (aprobada y congelada el 2026-11-18, se conserva sin cambios) y v1.3 (Candidata, superada por esta versión).
Necesidad original: "Que cualquier persona pueda empezar a usar el bot con /start y quede identificada por su cuenta de Telegram; que un administrador pueda registrar su lavadero y vincular operarios; y que cada operación verifique el rol y el lavadero del usuario."

## Análisis
- Objetivo: que toda persona que use el bot quede identificada por su cuenta de Telegram, que los lavaderos puedan darse de alta con su administrador y sus operarios, y que ninguna operación se ejecute sin verificar quién la pide, con qué rol y sobre qué lavadero.
- Alcance inicial: registro e identificación con /start y aviso de tratamiento de datos, asociación del cliente con lavaderos en estado Activo, registro de un lavadero por su único administrador, códigos de invitación para operarios, consulta y desvinculación de operarios, elección del lavadero y rol con que se trabaja, permisos por operación y separación entre lavaderos.
- Actores: persona sin registrar, persona sin rol, cliente, administrador del lavadero, operario, Telegram como servicio externo que identifica la cuenta.
- Contexto aplicable: 1, 2.1, 2.3, 2.4, 3.1, 3.2, 3.3, 3.8, 3.9 y 4.

## Modelo de dominio
- Usuario: persona identificada por una cuenta de Telegram; una cuenta corresponde a un solo usuario y un usuario a una sola cuenta. Guarda identificador de la cuenta, nombre, alias, la fecha y hora de aceptación del aviso con su versión y, si lo da, un teléfono de exactamente 10 dígitos. Origen: necesidad, contexto 2.3 y 3.3, DEC-005, DEC-020, DEC-021.
- Lavadero: unidad de separación de la información; la plataforma tiene varios lavaderos. Tiene nombre, dirección, ciudad y teléfono de contacto obligatorios; un estado (En configuración o Activo) y un enlace o código propio para clientes. Origen: contexto 2.1 y 2.4, DEC-004, DEC-006, DEC-009, DEC-018.
- Rol: administrador, operario o cliente, con las responsabilidades de la sección 2.3. Origen: contexto 2.3 y 3.3.
- Vinculación (rol de trabajo de un usuario en un lavadero): pertenece a un usuario y a un lavadero. Un lavadero tiene exactamente un administrador, quien lo registró, y cero o varios operarios. Un usuario tiene como máximo un rol de trabajo (administrador u operario) por lavadero y puede tener roles de trabajo en varios lavaderos. Origen: DEC-001, DEC-003, DEC-007.
- Asociación de cliente: pertenece a un usuario y a un lavadero en estado Activo. Un usuario puede ser cliente de varios lavaderos, incluso de uno donde tiene rol de trabajo, y conserva sus asociaciones anteriores. Como máximo una asociación por usuario y lavadero. Origen: contexto 3.3, DEC-003, DEC-004, DEC-009, DEC-013.
- Elección de trabajo: cada usuario tiene en cada momento un lavadero y un rol elegidos entre los suyos; la guarda y la valida el backend. Origen: contexto 3.2, DEC-003, DEC-015.
- Código de invitación de operario: lo genera el administrador para su lavadero; es aleatorio, de 8 caracteres, de un solo uso y vence exactamente a las 24 horas de generado. Un lavadero puede tener varios códigos. Origen: DEC-002, DEC-017.
- Registro de trazabilidad: guarda fecha, hora y responsable de cada alta de usuario, aceptación del aviso, registro de lavadero, generación, uso y anulación de código, vinculación y desvinculación. No se consulta desde el bot. Origen: contexto 3.3, DEC-019, DEC-020.

## Contradicciones detectadas
- Ninguna. La v1.4 solo reorganiza y agrupa la v1.2 según los ajustes del estudiante; no cambia ninguna decisión DEC-001 a DEC-023 ni la sección 3 del contexto.

## Análisis de impacto
Esta versión no registra decisiones de producto nuevas. Los ajustes del estudiante a la v1.3 y su impacto:
- Concurrencia separada: AC-003 deja de agrupar cinco pruebas; nacen AC-079 (doble confirmación de lavadero), AC-080 (mismo código), AC-081 (lavaderos duplicados) y AC-082 (doble asociación). Afecta RF-004, RF-006, RNF-004, BR-009, HU-002, HU-003, HU-005, CL-006, CL-008, CL-020, CL-023 y la trazabilidad; todos actualizados.
- Caso positivo de límite: sale de AC-011 y pasa a AC-083. Afecta RF-006, BR-012, HU-003, CL-032; actualizados.
- Mensaje sin datos ajenos: nace AC-084 (antes AC-024). Afecta RF-010, BR-002, HU-007; actualizados. AC-016 d ya no lleva esa verificación.
- Limitaciones aceptadas: salen de AC-010 y pasan a AC-085. Afecta RF-006, BR-012, CL-018, HU-003 y la sección 13 (limitaciones conocidas); actualizados.
- BR-015 no cambia; se anota el pendiente para SPEC-004 en dependencias y fuera de alcance.
- RF-010, E3, E4, E9 y los AC remiten a BR-002 (aceptado, sin cambios).
- Conteos: HU 8, BR 13, AC 35 (30 no relacionados con concurrencia y 5 de concurrencia, que son excepción de la regla 12).

## Preguntas de aclaración
No hay preguntas pendientes.

## Especificación

### 1. Objetivo
Identificar a cada persona por su cuenta de Telegram, permitir el alta de lavaderos con su administrador y sus operarios, y garantizar que cada operación se ejecute solo si el usuario tiene el rol y el lavadero que la autorizan.

### 2. Contexto
ReservaLavadero es una plataforma multi-negocio que se usa por Telegram (contexto 2.1 y 3.1). Varios lavaderos comparten la plataforma y la información de cada uno debe estar separada (contexto 2.1 y 3.3). Los actores son administrador, operario y cliente (contexto 2.3), y Telegram identifica la cuenta del usuario (contexto 2.3). El backend concentra la autenticación, la autorización y las validaciones; el bot no decide controles críticos y cada operación verifica usuario, rol, lavadero y permisos (contexto 3.2). Aplican los criterios comunes de diseño: prevención de duplicados, trazabilidad con fechas y responsables, confirmación de operaciones importantes, manejo de errores y cancelaciones y protección de datos personales (contexto 3.3). Esta SPEC es requisito de todas las demás (contexto 4).

Términos de esta SPEC:
- Persona sin registrar: cuenta de Telegram que todavía no aceptó el aviso de tratamiento de datos.
- Persona sin rol: usuario registrado que no tiene vinculación ni asociación con ningún lavadero (DEC-016).
- Lavadero y rol elegidos: la elección de trabajo del usuario (RF-011). No se confunde con el estado Activo del lavadero (DEC-009).
- Al mismo tiempo: dos o más solicitudes que llegan antes de que el sistema termine de procesar la primera.

Decisiones del estudiante:
- DEC-001. Cualquier usuario registrado puede registrar un lavadero y queda automáticamente como su administrador, sin aprobación previa y sin administrador de plataforma. Responde a OPEN-Q-001.
- DEC-002. El administrador vincula operarios con un código de invitación de un solo uso, generado para su lavadero, que el operario ingresa en el bot después de hacer /start. El código es válido por 24 horas desde que se genera (precisado en DEC-017). El administrador puede anularlo antes de que se use y recibe un aviso cuando el operario completa la vinculación. Responde a OPEN-Q-002.
- DEC-003. Un usuario puede tener roles en varios lavaderos, con un solo rol de trabajo (administrador u operario) por lavadero, y puede ser cliente de cualquier lavadero. Cuando tiene más de una opción, el bot le pide elegir el lavadero y el rol, y cada operación se verifica contra esa elección (precisado en DEC-015). Responde a OPEN-Q-003.
- DEC-004. El cliente entra con el enlace o código propio del lavadero; si inicia el bot sin él, ve la lista de lavaderos en estado Activo y elige uno. Puede cambiar de lavadero después, en los términos de DEC-013. Responde a OPEN-Q-004.
- DEC-005. Se guarda solo lo que entrega Telegram (identificador de la cuenta, nombre y alias) y se pide el teléfono como dato opcional. Antes de guardar cualquier dato se muestra un aviso de aceptación del tratamiento de datos. El nombre se actualiza cada vez que la persona usa el bot. Responde a OPEN-Q-005.
- DEC-006. Para registrar un lavadero son obligatorios el nombre, la dirección, la ciudad y el teléfono de contacto. Un lavadero es duplicado si coinciden el nombre, la dirección y la ciudad, comparados según DEC-011. Responde a OPEN-Q-006; la ciudad se agregó por DEC-018.
- DEC-007. Hay un solo administrador por lavadero, el usuario que lo registró. Tener varios administradores o transferir la administración queda fuera de alcance. Responde a OPEN-Q-007.
- DEC-008. La desvinculación entra en esta SPEC. El administrador ve la lista de operarios de su lavadero y desvincula a uno con confirmación; el operario pierde el acceso de inmediato; lo que registró antes se conserva con su nombre como responsable. La reasignación de reservas, si existe, se trata en SPEC-004. Responde a OPEN-Q-008.
- DEC-009. El lavadero recién registrado queda en estado "En configuración" y no es visible para los clientes; pasa a "Activo" cuando el administrador lo activa. Las condiciones mínimas para activarlo se definen en SPEC-002. Responde a OPEN-Q-009.
- DEC-010. El operario ve el nombre del cliente, el tipo de vehículo, el servicio y la hora de las reservas de su lavadero; el teléfono del cliente solo lo ve el administrador; el operario nunca ve datos de clientes de otro lavadero. Responde a OPEN-Q-010.
- DEC-011. Para detectar un lavadero duplicado, el nombre, la dirección y la ciudad se comparan sin distinguir mayúsculas de minúsculas, sin tener en cuenta tildes y sin tener en cuenta los espacios repetidos, los espacios al inicio o al final ni los espacios alrededor de "#", "-" y ".". No se reconocen abreviaturas. La ñ es distinta de la n. Responde a OPEN-Q-011; se amplió por DEC-018 y DEC-021.
- DEC-012. El teléfono de contacto del lavadero debe tener solo dígitos, exactamente 10. Si no cumple, se rechaza indicando el formato esperado. Responde a OPEN-Q-012.
- DEC-013. Al asociarse a un lavadero nuevo, el cliente conserva sus asociaciones anteriores y elige con qué lavadero trabaja. Responde a OPEN-Q-013.
- DEC-014. El estudiante confirma RF-009 (desvincular operario), RF-012 (lista de operarios) y RF-015 (aviso al administrador cuando un operario se vincula), que había propuesto el agente.
- DEC-015. Si el usuario tiene elegido el rol cliente en el lavadero A y también es administrador de A, una operación de administrador sobre A se rechaza hasta que cambie al rol de administrador. Responde a la pregunta 1 del informe de revisión de la v1.0.
- DEC-016. Se acepta "persona sin rol" (hizo /start, aceptó el aviso y aún no tiene rol) como actor documentado de esta SPEC. Responde a la pregunta 2 del informe de revisión.
- DEC-017. El código de invitación vence exactamente a las 24 horas de generado: desde ese instante se rechaza y se muestra como Vencido. El código es aleatorio, de 8 caracteres. El límite de intentos fallidos al ingresar códigos queda fuera de alcance. Responde a la pregunta 3 del informe de revisión.
- DEC-018. Se amplía la comparación de duplicados para ignorar también los espacios alrededor de "#", "-" y ".". Se agrega la ciudad como dato obligatorio del registro del lavadero, y el duplicado se determina por nombre, dirección y ciudad con la misma comparación. Las limitaciones que quedan (abreviaturas, registro indebido sin recurso) se documentan como limitaciones conocidas. Responde a la pregunta 4 del informe de revisión.
- DEC-019. El registro de trazabilidad no se consulta desde el bot; solo se revisa técnicamente para soporte y auditoría. La consulta desde el bot queda fuera de alcance. Responde a la pregunta 5 del informe de revisión.
- DEC-020. El aviso de tratamiento de datos, versión 1, tiene este texto literal: "Para usar ReservaLavadero guardamos tu identificador, nombre y usuario de Telegram, y tu teléfono si decides darlo, solo para gestionar tus reservas y la operación de los lavaderos que uses. No compartimos tus datos con terceros. Al continuar aceptas este tratamiento conforme a la Ley 1581 de 2012." Se guarda la fecha de aceptación y la versión del texto. La solicitud de borrar los datos queda fuera de alcance. Un formulario abierto se considera abandonado a los 30 minutos sin respuesta. Responde a la pregunta 6 del informe de revisión.
- DEC-021. El nombre y la dirección del lavadero tienen máximo 100 caracteres. Un valor con solo espacios cuenta como vacío. La ñ es distinta de la n ("peña" y "pena" no son iguales). El teléfono opcional del usuario tiene el mismo formato del teléfono del lavadero: solo dígitos, exactamente 10. Responde a la pregunta 7 del informe de revisión.
- DEC-022. La ciudad del lavadero tiene máximo 100 caracteres, igual que el nombre y la dirección. Responde a OPEN-Q-014.
- DEC-023. Si el aviso al administrador de que un operario se vinculó no se puede entregar, no se reintenta; el operario aparece de todas formas en la lista de operarios (RF-012). Responde a OPEN-Q-015.

### 3. Alcance
- Registro e identificación de cualquier persona con /start a partir de su cuenta de Telegram, con aviso previo de tratamiento de datos, versión 1.
- Reconocimiento de un usuario ya registrado que vuelve a usar /start y actualización de su nombre.
- Asociación de un cliente con uno o varios lavaderos en estado Activo mediante el enlace o código del lavadero o la lista de lavaderos.
- Registro de un lavadero con nombre, dirección, ciudad y teléfono, con validación de datos y de duplicados; su creador queda como único administrador y el lavadero queda en estado En configuración.
- Generación, consulta, anulación y uso de códigos de invitación para vincular operarios.
- Consulta de la lista de operarios y desvinculación de operarios.
- Consulta del enlace o código del lavadero para compartirlo con clientes.
- Elección del lavadero y rol con que se trabaja.
- Permisos por operación y separación de la información entre lavaderos, verificados en el backend.
- Registro técnico de fechas, horas y responsables.

### 4. Actores e historias de usuario
Actores: persona sin registrar, persona sin rol (DEC-016), cliente, administrador del lavadero, operario, Telegram (servicio externo).
- HU-001. Como persona sin rol, quiero empezar con /start y quedar identificada por mi cuenta de Telegram, para usar el servicio sin crear usuario ni contraseña.
- HU-002. Como cliente, quiero asociarme a uno o varios lavaderos con su enlace o código, o eligiéndolos de la lista de lavaderos disponibles, y conservar mis asociaciones anteriores, para poder reservar en cualquiera sin volver a asociarme.
- HU-003. Como administrador, quiero registrar mi lavadero en la plataforma, para empezar a configurarlo y recibir reservas.
- HU-004. Como administrador, quiero generar, consultar y anular códigos de invitación para mi lavadero y recibir un aviso cuando un operario se vincula, para controlar quién puede vincularse como operario y saber quién entró.
- HU-005. Como operario, quiero ingresar el código de invitación que me dio el administrador, para acceder a las funciones de operario de ese lavadero.
- HU-006. Como administrador, quiero ver y desvincular a los operarios de mi lavadero, para que quien ya no trabaja allí pierda el acceso.
- HU-007. Como administrador, quiero obtener el enlace o código de mi lavadero para compartirlo con mis clientes, que solo yo pueda generar, consultar y anular códigos, ver y desvincular operarios y ver ese enlace, y que ningún usuario de otro lavadero vea ni cambie la información de mi lavadero, para que nadie más cambie quién trabaja allí y para proteger mi negocio.
- HU-008. Como administrador u operario de un lavadero que también es cliente, o como cliente de varios lavaderos, quiero elegir con qué lavadero y rol trabajo, para que mis acciones se apliquen con el rol correcto.

### 5. Requisitos funcionales
- RF-001. El sistema debe, cuando una cuenta de Telegram envía /start por primera vez, mostrar el aviso de tratamiento de datos, versión 1, con el texto de DEC-020, y solo si la persona lo acepta, registrarla como usuario identificado por su cuenta de Telegram, guardar la fecha y hora de aceptación y la versión del aviso, y darle la bienvenida. Origen: necesidad, contexto 2.3, DEC-005, DEC-020.
- RF-002. El sistema debe reconocer a un usuario ya registrado que envía /start de nuevo, sin crear otro usuario, conservando sus roles y mostrándole las opciones de BR-019 para su lavadero y rol elegidos. Origen: contexto 3.1 y 3.3, DEC-003.
- RF-003. El sistema debe guardar del usuario solo el identificador de la cuenta, el nombre y el alias que entrega Telegram; pedirle el teléfono como dato opcional, aceptarlo solo si tiene exactamente 10 dígitos y rechazarlo indicando el formato esperado; y actualizar el nombre cada vez que la persona usa el bot. Origen: DEC-005, DEC-021.
- RF-004. El sistema debe permitir que un usuario quede asociado como cliente a uno o varios lavaderos en estado Activo, entrando con el enlace o código propio del lavadero o eligiéndolo de la lista cuando inicia sin enlace. Debe conservar sus asociaciones anteriores, no crear asociaciones repetidas, rechazar un enlace o código de lavadero que no corresponda a ningún lavadero y no darle permisos de administrador u operario. Origen: contexto 3.3, DEC-004, DEC-009, DEC-013.
- RF-005. El sistema debe permitir que cualquier usuario registrado registre un lavadero, mostrar un resumen con los datos ingresados, pedir confirmación explícita y, al confirmar, dejar a ese usuario como único administrador del lavadero, sin cambiar los roles que ya tenga en otros lavaderos. Origen: necesidad, contexto 3.3, DEC-001, DEC-003, DEC-007.
- RF-006. El sistema debe validar los datos del lavadero según BR-012, indicar qué dato tiene el problema y rechazar el registro si ya existe un lavadero con el mismo nombre, dirección y ciudad según la comparación de BR-012. Origen: contexto 3.3, DEC-006, DEC-011, DEC-012, DEC-018, DEC-021.
- RF-007. El sistema debe permitir que el administrador de un lavadero, con ese lavadero y el rol administrador elegidos, genere con confirmación explícita un código de invitación aleatorio de 8 caracteres, de un solo uso, para ese lavadero, que vence exactamente a las 24 horas de generado, y mostrárselo con su hora de vencimiento para que lo comparta. Esto aplica también cuando el lavadero está En configuración. Origen: necesidad, contexto 3.3, DEC-002, DEC-017.
- RF-008. El sistema debe asignar el rol de operario en el lavadero del código, y solo en ese lavadero, al usuario registrado sin rol de trabajo en ese lavadero que ingresa un código Pendiente antes de su vencimiento, y marcar el código como Usado. Origen: necesidad, DEC-002, DEC-003, DEC-017.
- RF-009. El sistema debe permitir que el administrador desvincule a un operario de su lavadero, con confirmación explícita, retirándole el acceso de operario en ese lavadero desde ese momento. Origen: DEC-008, DEC-014.
- RF-010. El sistema debe verificar, en cada operación y en el backend, el usuario, su rol, el lavadero sobre el que actúa, su lavadero y rol elegidos y sus permisos según BR-018, y rechazar con el mensaje de BR-002 la operación que no esté autorizada, sin ejecutar ningún cambio. Origen: necesidad, contexto 3.2 y 3.3, DEC-015.
- RF-011. El sistema debe permitir que el usuario elija, entre sus vinculaciones y asociaciones, el lavadero y el rol con que trabaja, pedirle que elija cuando tiene más de una opción y guardar y validar esa elección en el backend. Las operaciones propias de un rol en un lavadero solo se permiten con ese lavadero y ese rol elegidos. Si tiene una sola opción, esa queda elegida. Origen: contexto 3.2, DEC-003, DEC-013, DEC-015.
- RF-012. El sistema debe permitir que el administrador consulte la lista de operarios de su lavadero con su estado de vinculación. Origen: DEC-008, DEC-014.
- RF-013. El sistema debe registrar la fecha, la hora y el responsable de cada registro de usuario, aceptación del aviso (con su versión), registro de lavadero, generación, uso y anulación de código, vinculación y desvinculación. Ese registro no se consulta desde el bot; se revisa técnicamente para soporte y auditoría. Origen: contexto 3.3, DEC-019, DEC-020.
- RF-014. El sistema debe permitir cancelar en cualquier paso los formularios conversacionales de esta SPEC, incluido el ingreso de un código de invitación, sin guardar datos parciales, y descartar del mismo modo el formulario que lleve 30 minutos sin respuesta. Origen: contexto 3.3, DEC-020.
- RF-015. El sistema debe avisar al administrador cuando un operario completa su vinculación con un código. Si el aviso no se puede entregar, no se reintenta, la vinculación ya hecha se mantiene y el operario aparece en la lista de operarios (RF-012). Origen: DEC-002, DEC-014, DEC-023.
- RF-016. El sistema debe dejar el lavadero recién registrado en estado En configuración y no mostrarlo ni permitir asociarse a él como cliente hasta que esté en estado Activo. Origen: DEC-009.
- RF-017. El sistema debe permitir que el administrador, con su lavadero y el rol administrador elegidos, consulte el enlace o código propio de su lavadero para compartirlo con sus clientes. Origen: DEC-004.
- RF-018. El sistema debe permitir que el administrador anule, con confirmación, un código de invitación en estado Pendiente, de modo que ya no sirva para vincularse, y rechazar la anulación de un código Usado, Anulado o Vencido. Origen: DEC-002, DEC-017.
- RF-019. El sistema debe permitir que el administrador consulte los códigos de invitación de su lavadero con su estado (Pendiente, Usado, Anulado o Vencido) y su hora de vencimiento; un código aparece como Vencido desde el instante en que cumple 24 horas, aunque nadie haya intentado usarlo. Origen: DEC-002, DEC-017.

### 6. Requisitos no funcionales
- RNF-001. Seguridad. Ninguna operación de administrador u operario se ejecuta si la verificación del backend no la autoriza, aunque la solicitud llegue sin pasar por los menús del bot. Se verifica con: pruebas que envían cada operación de BR-018 directamente al backend con usuarios sin rol, con rol insuficiente, con rol elegido distinto y de otro lavadero, y comprueban que no hay cambios. Origen: contexto 3.2, DEC-015.
- RNF-002. Privacidad. Un usuario no puede ver ni modificar datos de un lavadero en el que no tiene rol, y no se guarda ningún dato personal antes de que la persona acepte el aviso de tratamiento de datos. Se verifica con: pruebas con dos lavaderos de datos ficticios que intentan consultar y modificar información cruzada, y pruebas de rechazo y de falta de respuesta al aviso. Origen: contexto 2.1 y 3.3, DEC-005.
- RNF-003. Usabilidad. Los mensajes del bot están en español, indican el resultado de cada operación y, en registrar lavadero, generar código, anular código y desvincular operario, muestran un resumen con los datos de la operación y piden confirmación antes de ejecutar. Se verifica con: AC-007 y AC-008 y revisión de los textos contra esta SPEC. Origen: contexto 1 y 3.3.
- RNF-004. Integridad ante concurrencia. Solicitudes que llegan al mismo tiempo (término de la sección 2) no generan usuarios, lavaderos, vinculaciones ni asociaciones duplicadas, ni permiten usar dos veces un mismo código. Se verifica con: pruebas que envían en paralelo dos solicitudes iguales de /start (AC-003), de confirmación de registro de lavadero con el mismo usuario (AC-079) y con dos usuarios distintos (AC-081), de ingreso del mismo código (AC-080) y de asociación al mismo lavadero (AC-082). Origen: contexto 3.3, DEC-002.
- RNF-005. Trazabilidad. Los registros de RF-013 se pueden revisar técnicamente con fecha, hora y responsable; no hay ninguna opción del bot que los muestre. Se verifica con: revisión técnica del registro después de una vinculación (AC-023) y revisión de las opciones de BR-019. Origen: contexto 3.3, DEC-019.

### 7. Reglas de negocio
- BR-001. Identidad, aviso y datos del usuario. Origen: necesidad, contexto 2.3 y 3.3, DEC-005, DEC-020, DEC-021.
  - La identidad de un usuario es su cuenta de Telegram: una cuenta corresponde a un único usuario, y el cambio de nombre o alias en Telegram no crea un usuario nuevo.
  - No se guarda ningún dato de la persona antes de que acepte el aviso de tratamiento de datos; mientras no lo acepte, o si lo rechaza, no se crea el usuario ni se ejecuta ninguna operación. Al aceptarlo se guarda la fecha y hora de aceptación y la versión del aviso.
  - El teléfono opcional del usuario tiene solo dígitos, exactamente 10. Si no cumple, se rechaza indicando el formato esperado y la persona puede escribirlo de nuevo u omitirlo.
- BR-002. Verificación de permisos y mensaje de rechazo. Origen: necesidad, contexto 3.2 y 3.3, DEC-015.
  - Cada operación verifica en el backend el usuario, su rol, el lavadero sobre el que actúa, su lavadero y rol elegidos y sus permisos; el bot no toma decisiones de autorización.
  - El mensaje de rechazo por falta de permisos indica que el usuario no tiene permiso para esa operación. No incluye el nombre ni otros datos de otro lavadero o de otros usuarios. En el caso de BR-009, indica además que la operación requiere elegir el rol administrador.
- BR-003. Separación por lavadero y roles. Origen: contexto 2.1, 2.3 y 3.3.
  - La información de cada lavadero está separada: un usuario solo accede a los lavaderos en los que tiene un rol y solo a la información que ese rol permite.
  - Los roles y sus responsabilidades son: administrador (configura el lavadero, sus servicios, precios, horarios, capacidad, empleados y reglas de reserva), operario (consulta la agenda y actualiza el estado de los servicios que atiende) y cliente (consulta servicios y gestiona sus propias reservas). Un rol no puede ejecutar operaciones de otro.
- BR-005. Confirmación, cancelación y abandono. Origen: contexto 3.3, DEC-002, DEC-008, DEC-020.
  - Registrar un lavadero, generar un código, anular un código y desvincular un operario requieren confirmación explícita. Antes de confirmar, el bot muestra un resumen con los datos de la operación: los cuatro datos ingresados (registrar lavadero), el nombre del lavadero (generar código), el código elegido (anular) o el nombre del operario y del lavadero (desvincular). Si el usuario no confirma o cancela, la operación no se ejecuta.
  - Un formulario conversacional de esta SPEC se considera abandonado cuando pasan 30 minutos sin que la persona responda al último mensaje del bot en ese formulario. Se descarta como si se hubiera cancelado, sin guardar datos parciales, y una respuesta posterior no lo continúa.
- BR-006. Se registra fecha, hora y responsable de cada registro de usuario, aceptación del aviso (con su versión), registro de lavadero, generación, uso y anulación de código, vinculación y desvinculación. Origen: contexto 3.3, DEC-020.
- BR-008. Registro de lavaderos y administrador único. Origen: DEC-001, DEC-003, DEC-007.
  - Cualquier usuario registrado puede registrar un lavadero, sin aprobación previa, y queda como su administrador. No existe un administrador de plataforma.
  - Cada lavadero tiene exactamente un administrador, el usuario que lo registró. No existe operación para vincular a otro administrador ni para transferir la administración. La desvinculación con el administrador como objetivo se rechaza, venga de quien venga, y el administrador no puede vincularse como operario de su propio lavadero.
- BR-009. Roles múltiples sin duplicados y elección de trabajo. Origen: contexto 3.2 y 3.3, DEC-003, DEC-013, DEC-015.
  - Un usuario no puede tener dos vinculaciones activas en el mismo lavadero ni dos asociaciones de cliente con el mismo lavadero.
  - Un usuario puede tener roles en varios lavaderos, con un solo rol de trabajo (administrador u operario) por lavadero, y puede ser cliente de varios lavaderos a la vez, conservando sus asociaciones anteriores. Trabaja siempre con un lavadero y un rol elegidos, que el backend guarda y valida. Una operación propia de un rol en un lavadero se rechaza si ese lavadero y ese rol no son los elegidos, aunque el usuario tenga ese rol (por ejemplo, el administrador de A con el rol cliente de A elegido no puede generar códigos de A hasta que elija el rol administrador de A).
- BR-010. Un operario se vincula solo con un código de invitación generado por el administrador del lavadero. El código es aleatorio, de 8 caracteres y de un solo uso. Vence exactamente a las 24 horas de generado: a partir de ese instante se rechaza y aparece como Vencido. Un código usado, anulado o vencido no sirve para vincularse. Origen: DEC-002, DEC-017.
- BR-012. Datos del lavadero:
  - Son obligatorios el nombre, la dirección, la ciudad y el teléfono de contacto. Un valor vacío o con solo espacios cuenta como faltante.
  - El nombre, la dirección y la ciudad tienen máximo 100 caracteres.
  - El teléfono tiene solo dígitos, exactamente 10.
  - No se permite registrar un lavadero cuyo nombre, dirección y ciudad coincidan con los de otro ya registrado.
  - Para comparar no se distinguen mayúsculas de minúsculas, no se tienen en cuenta las tildes (á, é, í, ó, ú) y no se tienen en cuenta los espacios repetidos, al inicio o al final, ni los espacios alrededor de "#", "-" y ".".
  - La ñ es distinta de la n.
  - No se reconocen abreviaturas: "Cl." y "Calle" son distintos.
  Origen: DEC-006, DEC-011, DEC-012, DEC-018, DEC-021, DEC-022.
- BR-015. Reglas heredadas por SPEC-004, que se verifican allí. Origen: DEC-008, DEC-010.
  - El operario ve, de las reservas de su lavadero, el nombre del cliente, el tipo de vehículo, el servicio y la hora; el teléfono del cliente solo lo ve el administrador; el operario nunca ve datos de clientes de otro lavadero.
  - Cuando un operario se desvincula, lo que registró antes se conserva con su nombre como responsable. Como en esta SPEC el operario todavía no registra nada, se verifica en SPEC-004, que también define si se muestra el nombre vigente o el nombre que tenía al momento del registro.
  - Pendiente para SPEC-004 (agenda): lo que ve el operario se cubrirá con historias de usuario propias allí.
- BR-016. Solo los lavaderos en estado Activo aparecen en la lista para clientes y admiten nuevas asociaciones de clientes, también cuando el cliente entra con el enlace o código del lavadero. Origen: DEC-004, DEC-009.
- BR-018. Permisos por operación, con un lavadero A como ejemplo. Solo el administrador de un lavadero, con ese lavadero y el rol administrador elegidos, puede generar, consultar y anular códigos, ver y desvincular operarios y ver el enlace de ese lavadero.
  - Registrar un lavadero: permitido a todo usuario registrado, tenga o no rol y sin importar su lavadero y rol elegidos. Una persona sin registrar recibe primero el aviso de BR-001.
  - Generar código, consultar códigos, anular código, ver operarios, desvincular operario y ver el enlace de A: permitidos solo al administrador de A con A y el rol administrador elegidos. Se rechazan para la persona sin rol, el cliente de A, el operario de A, cualquier usuario sin rol de administrador en A (incluido el administrador u operario de otro lavadero) y el administrador de A con otro rol o lavadero elegido. Una persona sin registrar recibe primero el aviso de BR-001.
  - Ingresar un código de A: permitido a todo usuario registrado sin rol de trabajo en A (persona sin rol, cliente de A, usuarios con roles en otros lavaderos), sin importar su lavadero y rol elegidos. Se rechaza para el operario de A y el administrador de A. Una persona sin registrar recibe primero el aviso de BR-001.
  - Asociarse como cliente a A: permitido a todo usuario registrado si A está en estado Activo, incluidos el operario y el administrador de A, sin importar su lavadero y rol elegidos. Se rechaza si A está En configuración o si el enlace o código no corresponde a ningún lavadero. Una persona sin registrar recibe primero el aviso de BR-001.
  - Elegir lavadero y rol: cada usuario solo entre sus propias vinculaciones y asociaciones.
  Origen: contexto 2.3, 3.2 y 3.3, DEC-001 a DEC-004, DEC-007, DEC-009, DEC-015, DEC-016.
- BR-019. Opciones que el bot muestra según el lavadero y rol elegidos. El bot indica siempre cuáles son el lavadero y el rol elegidos.
  - Persona sin rol: asociarse a un lavadero como cliente, registrar un lavadero e ingresar un código de invitación.
  - Cliente: asociarse a otro lavadero, registrar un lavadero e ingresar un código de invitación. Las opciones de reservas se agregan en SPEC-003 y SPEC-004.
  - Operario: asociarse a un lavadero como cliente, registrar un lavadero e ingresar un código de invitación. Las opciones de agenda se agregan en SPEC-004.
  - Administrador: generar código, consultar códigos, anular código, ver operarios, desvincular operario, ver el enlace del lavadero, asociarse a un lavadero como cliente, registrar un lavadero e ingresar un código de invitación de otro lavadero. Las opciones de configuración se agregan en SPEC-002.
  - Con más de una opción de lavadero y rol: además, cambiar de lavadero o rol.
  - Ningún rol tiene una opción para consultar el registro de trazabilidad.
  Origen: BR-018, DEC-003, DEC-016, DEC-019.

Estados
- Usuario: Registrado. Se llega a él cuando la persona acepta el aviso (RF-001). No se identifican otros estados.
- Lavadero:
  - En configuración: estado inicial al confirmar el registro (RF-005, RF-016). No es visible para clientes; su administrador sí puede operar sobre él.
  - En configuración a Activo: lo provoca el administrador cuando se cumplan las condiciones que defina SPEC-002 (DEC-009).
  - No hay estados finales en esta SPEC; desactivar o eliminar un lavadero está fuera de alcance.
- Código de invitación:
  - Pendiente: el administrador lo genera (RF-007).
  - Pendiente a Usado: un usuario lo ingresa antes de su vencimiento y queda vinculado (RF-008). Estado final.
  - Pendiente a Anulado: el administrador lo anula (RF-018). Estado final.
  - Pendiente a Vencido: ocurre exactamente a las 24 horas de generado, sin que nadie actúe; desde ese instante se rechaza y aparece como Vencido (DEC-017). Estado final.
- Vinculación de operario:
  - Activa: se crea cuando el usuario usa un código Pendiente antes de su vencimiento (RF-008).
  - Activa a Desvinculada: la provoca el administrador (RF-009). Estado final; para volver, el usuario necesita un código nuevo, que crea una vinculación nueva.
- Vinculación de administrador:
  - Activa: se crea al confirmar el registro del lavadero (RF-005). No tiene transiciones (BR-008).

### 8. Flujo principal
Identificación del usuario:
1. La persona abre el bot y envía /start.
2. Si la cuenta no está registrada, el sistema muestra el aviso, versión 1. Al aceptarlo, el sistema crea el usuario con identificador, nombre y alias, guarda la fecha y hora de aceptación y la versión, le pide el teléfono como dato opcional y da la bienvenida (RF-001, RF-003, RF-013). Si ya está registrada, actualiza el nombre (RF-003).
3. El sistema le pide elegir lavadero y rol si tiene más de una opción, y muestra las opciones de BR-019 para el lavadero y rol elegidos (RF-002, RF-011).
4. Si la persona llegó con el enlace o código de un lavadero en estado Activo, queda asociada como cliente de ese lavadero; si no, puede elegir uno de la lista. Las asociaciones anteriores se conservan (RF-004, BR-009, BR-016).
Registro del lavadero:
5. El usuario registrado elige registrar un lavadero (BR-008, BR-018).
6. El sistema pide nombre, dirección, ciudad y teléfono de contacto y valida cada dato según BR-012 (RF-006).
7. El sistema muestra un resumen con los cuatro datos y pide confirmación explícita (BR-005).
8. Al confirmar, el sistema verifica con la comparación de BR-012 que no exista otro lavadero con el mismo nombre, dirección y ciudad. Luego crea el lavadero en estado En configuración, deja al usuario como su único administrador y registra fecha, hora y responsable (RF-005, RF-006, RF-013, RF-016).
Vinculación de un operario:
9. El administrador, con su lavadero y el rol administrador elegidos, pide generar un código; el backend verifica sus permisos (RF-010, BR-018).
10. El sistema muestra el resumen, pide confirmación, genera el código aleatorio de 8 caracteres y registra fecha, hora y administrador. Luego le muestra el código con su hora de vencimiento, 24 horas después (RF-007, RF-013).
11. La persona que será operario hace /start (pasos 1 y 2 si no estaba registrada) e ingresa el código.
12. El sistema verifica que el código esté Pendiente y no haya vencido, y que el usuario no tenga ya un rol de trabajo en ese lavadero. Le asigna el rol de operario solo en ese lavadero y marca el código como Usado (RF-008, BR-009, BR-010).
13. El sistema confirma al operario y avisa al administrador; si el aviso no se puede entregar, la vinculación del paso 12 se mantiene (RF-015).
Verificación en cada operación:
14. Ante cualquier operación, el backend verifica usuario, rol, lavadero sobre el que actúa, lavadero y rol elegidos y permisos según BR-018 antes de ejecutarla (RF-010, BR-002). El estado En configuración del lavadero no impide que su administrador opere sobre él.

### 9. Flujos alternativos y de excepción
- A1. Usuario ya registrado envía /start: el sistema lo reconoce, no crea otro usuario, actualiza su nombre y le muestra sus opciones (RF-002, RF-003).
- A2. El usuario cambia de lavadero o rol: elige entre sus propias vinculaciones y asociaciones, y el backend guarda la nueva elección (RF-011).
- A3. El administrador consulta sus operarios y desvincula uno: el sistema muestra el resumen, pide confirmación, cambia la vinculación a Desvinculada y registra fecha, hora y responsable (RF-009, RF-012).
- A4. El administrador consulta sus códigos y anula uno Pendiente: el sistema muestra el resumen, pide confirmación, lo marca como Anulado y registra fecha, hora y responsable (RF-018, RF-019).
- A5. El administrador consulta el enlace o código de su lavadero para compartirlo con clientes (RF-017).
- A6. Un cliente ya asociado a un lavadero se asocia a otro en estado Activo: queda como cliente de ambos y elige con cuál trabaja (RF-004, RF-011).
- A7. Un usuario con rol en un lavadero registra otro lavadero: queda como administrador del nuevo sin perder sus otros roles (RF-005).
- A8. Un operario desvinculado ingresa un código nuevo y Pendiente del mismo lavadero: se crea una vinculación nueva Activa (RF-008).
- E1. El usuario cancela un formulario, incluido el ingreso de un código, o no confirma: no se guarda nada y el sistema informa que la operación se canceló (RF-014, BR-005).
- E2. Un dato del lavadero falta, tiene solo espacios, excede 100 caracteres (nombre, dirección o ciudad) o el teléfono no tiene exactamente 10 dígitos: el sistema indica el dato con problema y la regla que no cumple, y lo vuelve a pedir (RF-006, BR-012).
- E3. Lavadero duplicado según BR-012: el sistema rechaza el registro y explica el motivo sin mostrar datos del otro lavadero (RF-006, BR-002).
- E4. Operación no autorizada: el sistema rechaza, no hace cambios y muestra el mensaje de BR-002 (RF-010).
- E5. Código inexistente, Usado, Anulado o Vencido: el sistema rechaza y no asigna el rol (BR-010).
- E6. Usuario con rol de trabajo en el lavadero ingresa un código de ese lavadero: el sistema informa que ya tiene un rol en ese lavadero, no crea una vinculación y el código sigue Pendiente (BR-009, BR-008).
- E7. La persona no acepta el aviso: no se guarda ningún dato, no se crea el usuario y el bot le informa que sin aceptarlo no puede usar el servicio (BR-001).
- E8. Un cliente entra con el enlace o código de un lavadero En configuración: el sistema le informa que el lavadero no está disponible y no lo asocia (BR-016).
- E9. Un enlace o código de lavadero no corresponde a ningún lavadero: el sistema informa que el enlace o código no es válido, sin mostrar otros lavaderos (RF-004, BR-002).
- E10. Un formulario lleva 30 minutos sin respuesta: se descarta sin guardar datos parciales (BR-005).
- E11. El administrador intenta anular un código que no está Pendiente: el sistema lo rechaza y el código no cambia (RF-018).

### 10. Casos límite
- CL-001. Un usuario registrado envía /start varias veces: sigue existiendo un solo usuario con los mismos roles. Origen: contexto 3.3.
- CL-002. Llegan al mismo tiempo dos aceptaciones del aviso desde una cuenta no registrada: se crea un solo usuario. Origen: contexto 3.3.
- CL-003. Un operario, un cliente o una persona sin rol intenta una operación de administrador de un lavadero: se rechaza sin cambios. Origen: contexto 2.3 y 3.2.
- CL-004. Un usuario de un lavadero A intenta una operación sobre un lavadero B donde no tiene rol, incluso enviando la solicitud directamente al backend: se rechaza sin cambios y sin revelar datos de B. Origen: contexto 3.2 y 3.3.
- CL-005. Un operario desvinculado intenta una operación de operario en ese lavadero: se rechaza desde el momento de la desvinculación. Origen: contexto 3.2, DEC-008.
- CL-006. Dos usuarios ingresan al mismo tiempo el mismo código Pendiente: solo uno queda vinculado y el otro recibe un mensaje de código no válido. Origen: DEC-002, contexto 3.3.
- CL-007. Un operario activo de un lavadero ingresa otro código de ese mismo lavadero: no se crea una vinculación duplicada, se informa y el código sigue Pendiente. Origen: contexto 3.3, DEC-003.
- CL-008. El mismo usuario confirma dos veces el mismo registro de lavadero: se crea un solo lavadero. Origen: contexto 3.3.
- CL-009. Se intenta registrar un lavadero cuyo nombre, dirección y ciudad solo difieren de los de uno existente en mayúsculas, tildes, espacios repetidos, espacios al inicio o al final o espacios alrededor de "#", "-" y ".": se rechaza por duplicado. Origen: DEC-011, DEC-018.
- CL-010. El usuario cancela el registro del lavadero a mitad o lo deja 30 minutos sin respuesta: no se crea el lavadero ni se guardan datos parciales. Origen: contexto 3.3, DEC-020.
- CL-011. El administrador envía al backend una desvinculación con él mismo como objetivo: se rechaza y su vinculación sigue Activa. No existen operaciones para vincular otro administrador ni para transferir la administración. Origen: DEC-007.
- CL-012. Un usuario cambia su nombre o alias en Telegram y vuelve a usar el bot: se reconoce como el mismo usuario con sus roles y se actualiza su nombre. Origen: necesidad, contexto 2.3, DEC-005.
- CL-013. Un usuario es administrador y cliente del lavadero A y tiene elegido el rol cliente en A: sus operaciones de administrador sobre A se rechazan hasta que elija el rol administrador en A. Origen: DEC-015.
- CL-014. El administrador del lavadero A ingresa un código de operario del lavadero A: se rechaza y el código sigue Pendiente. Origen: DEC-003, DEC-007.
- CL-015. Un código se ingresa un instante antes, exactamente en o después del momento en que cumple 24 horas: antes se acepta; desde ese instante se rechaza y aparece como Vencido. Origen: DEC-017.
- CL-016. Un cliente entra con el enlace o código de un lavadero En configuración: no queda asociado y se le informa que el lavadero no está disponible. Origen: DEC-004, DEC-009.
- CL-017. La persona no acepta el aviso de tratamiento de datos: no se guarda ningún dato ni se crea el usuario. Origen: DEC-005.
- CL-018. Limitación aceptada: un lavadero con el mismo nombre y ciudad que uno existente, con una dirección que solo difiere por una abreviatura ("Cl." frente a "Calle") o porque omite un símbolo ("Calle 10 5-20" frente a "Calle 10 # 5-20"), no se considera duplicado y se permite. Origen: DEC-011, DEC-018.
- CL-019. El teléfono del lavadero tiene 9 u 11 dígitos, o caracteres distintos de dígitos (espacios, guiones, signo + o letras): se rechaza indicando que debe tener solo dígitos, exactamente 10. Origen: DEC-012.
- CL-020. Dos usuarios distintos confirman al mismo tiempo el registro de lavaderos que son duplicados según BR-012: se crea un solo lavadero y el otro usuario recibe el rechazo por duplicado. Origen: contexto 3.3, DEC-011, DEC-018.
- CL-021. Una persona entra con un enlace o código de lavadero que no corresponde a ningún lavadero: no queda asociada y se le informa que no es válido, sin mostrar otros lavaderos. Origen: contexto 3.3, DEC-004.
- CL-022. Se registra un lavadero con el mismo nombre y dirección que uno existente, pero en otra ciudad: no es duplicado y se permite. Origen: DEC-018.
- CL-023. Un cliente se asocia de nuevo a un lavadero al que ya está asociado, o envía dos asociaciones al mismo tiempo: queda una sola asociación. Origen: contexto 3.3.
- CL-024. Un usuario ingresa un código que no existe: se rechaza y no se asigna ningún rol. Origen: DEC-002.
- CL-025. El administrador intenta anular un código Usado, Anulado o Vencido: se rechaza y el código no cambia de estado. Origen: DEC-002, DEC-017.
- CL-026. Un formulario queda 30 minutos sin respuesta: se descarta; una respuesta a los 29 minutos todavía lo continúa. Origen: DEC-020.
- CL-027. El aviso al administrador de una vinculación no se puede entregar: la vinculación se mantiene, el aviso no se reintenta y el operario aparece en la lista de operarios. Origen: flujo principal pasos 12 y 13, RF-012, DEC-023.
- CL-028. Una persona sin registrar intenta registrar un lavadero, ingresar un código o asociarse con un enlace: se le muestra el aviso y no se ejecuta la operación ni se guarda nada. Origen: DEC-005, DEC-020.
- CL-029. Un operario desvinculado ingresa un código nuevo y Pendiente del mismo lavadero: queda con una vinculación nueva Activa y la anterior sigue Desvinculada. Origen: DEC-002, DEC-008.
- CL-030. El administrador u operario del lavadero A registra el lavadero B: queda como administrador de B y sus roles en A no cambian. Origen: DEC-001, DEC-003.
- CL-031. El administrador opera sobre su lavadero en estado En configuración: se permite, porque ese estado solo limita a los clientes. Origen: DEC-009.
- CL-032. El nombre, la dirección o la ciudad del lavadero tienen 101 caracteres o solo espacios: se rechaza; con 100 caracteres se acepta. Origen: DEC-021, DEC-022.
- CL-033. Un lavadero se llama "Lavadero La Peña" y otro intenta registrarse como "Lavadero La Pena" con la misma dirección y ciudad: no es duplicado, porque la ñ es distinta de la n. Origen: DEC-021.
- CL-034. El teléfono opcional del usuario no tiene exactamente 10 dígitos: se rechaza indicando el formato y la persona puede escribirlo de nuevo u omitirlo. Origen: DEC-021.
- CL-035. Un operario del lavadero A o el administrador del lavadero B envían al backend la desvinculación del administrador de A: se rechaza y el administrador de A sigue Activo. Origen: DEC-007, contexto 3.2.

### 11. Criterios de aceptación
Cada AC agrupa casos equivalentes de la v1.2. Cada ejemplo con letra es un caso que debe probarse por separado y tiene su propio Dado, Cuando, Entonces. La tabla final indica de qué AC de la v1.2 viene cada ejemplo.
Conteo y excepción de la regla 12: hay 35 AC, de los cuales 30 no son de concurrencia (dentro del límite de 30) y 5 son de concurrencia (AC-003, AC-079, AC-080, AC-081 y AC-082), que son excepción a ese límite por decisión del estudiante.
- AC-001. Aviso y registro del usuario. Ejemplos: a) Dado una cuenta de Telegram que nunca ha usado el bot, cuando envía /start y acepta el aviso de tratamiento de datos, entonces el sistema crea exactamente un usuario asociado a esa cuenta, registra la fecha y le muestra un mensaje de bienvenida. b) Dado una persona nueva que ve el aviso, cuando lo acepta el 2026-11-20 a las 09:00, entonces se guardan solo su identificador, nombre y alias de Telegram, la fecha y hora de aceptación (2026-11-20 09:00) y la versión 1 del aviso. c) Dado una cuenta que envía /start por primera vez, cuando el bot muestra el aviso, entonces el texto coincide exactamente con el texto de DEC-020 y corresponde a la versión 1. d) Dado una persona nueva a la que se le mostró el aviso, cuando todavía no lo ha aceptado ni rechazado, entonces no existe ningún dato guardado de ella.
- AC-002. Reconocimiento de un usuario registrado. Ejemplos: a) Dado un usuario registrado cuyo único rol es operario del lavadero A, cuando envía /start de nuevo, entonces el sistema no crea otro usuario, conserva su rol, indica que trabaja como operario en A y muestra exactamente las opciones de operario de BR-019, sin opciones de administrador. b) Dado un usuario registrado que cambió su nombre o alias en Telegram, cuando vuelve a usar el bot, entonces el sistema lo reconoce como el mismo usuario, conserva sus roles y guarda el nombre nuevo.
- AC-003. Concurrencia: aceptación del aviso. Dado una cuenta de Telegram no registrada, cuando llegan al mismo tiempo dos aceptaciones del aviso desde esa cuenta, entonces existe exactamente un usuario para esa cuenta.
- AC-006. Asociación del cliente a un lavadero Activo. Ejemplos: a) Dado el lavadero A en estado Activo, cuando un usuario registrado entra con el enlace o código del lavadero A, entonces queda asociado como cliente del lavadero A y no obtiene permisos de administrador ni de operario. b) Dado un cliente ya asociado al lavadero A en estado Activo, cuando vuelve a entrar con el enlace de A, entonces sigue teniendo una sola asociación con A y el bot le informa que ya está asociado. c) Dado Beto, operario del lavadero A en estado Activo, cuando entra con el enlace de A, entonces queda asociado como cliente de A y su vinculación de operario sigue Activa.
- AC-007. Registro exitoso del lavadero. Ejemplos: a) Dado un usuario registrado sin ningún rol, cuando ingresa el nombre "Lavadero El Sol", la dirección "Calle 10 # 5-20", la ciudad "Manizales" y el teléfono "3001234567" y confirma, entonces el sistema crea el lavadero en estado En configuración, deja a ese usuario como su único administrador y registra fecha, hora y responsable. b) Dado un usuario que ingresó nombre, dirección, ciudad y teléfono válidos para un lavadero, cuando el bot pide la confirmación, entonces el resumen muestra esos cuatro datos y todavía no existe el lavadero. c) Dado un usuario administrador del lavadero A, cuando registra y confirma el lavadero B con datos válidos y no duplicados, entonces queda como administrador de B, B queda En configuración y su vinculación de administrador en A sigue Activa.
- AC-008. Cancelación o falta de confirmación. Ejemplos: a) Dado un usuario en medio del registro de un lavadero, cuando cancela o responde que no confirma el resumen, entonces el sistema no crea el lavadero, no guarda datos parciales e informa que la operación se canceló. b) Dado el administrador de A que pidió generar un código y ve el resumen con el nombre del lavadero A, cuando responde que no confirma o cancela, entonces no se genera ningún código. c) Dado el administrador de A que eligió anular el código Pendiente X y ve el resumen con el código X, cuando responde que no confirma o cancela, entonces X sigue Pendiente. d) Dado el administrador de A que eligió desvincular a Beto y ve el resumen con el nombre de Beto y del lavadero A, cuando responde que no confirma o cancela, entonces la vinculación de Beto sigue Activa. e) Dado un usuario que eligió ingresar un código de invitación, cuando cancela antes de enviarlo, entonces no se crea ninguna vinculación y los códigos del lavadero no cambian.
- AC-010. Detección de lavaderos duplicados y casos que no lo son. Ejemplos: a) Dado un lavadero registrado como "Lavadero El Sol", "Calle 10 # 5-20", "Manizales", cuando otro usuario intenta registrar "  lavadero  el sól ", "CALLE 10#5 - 20", "manizales", entonces el sistema rechaza el registro por duplicado y explica el motivo sin mostrar datos del lavadero existente. b) Dado ese mismo lavadero, cuando otro usuario registra "Lavadero El Sol", "Calle 10 # 5-20", "Pereira", entonces el sistema permite el registro. c) Dado un lavadero registrado como "Lavadero La Peña", "Calle 10 # 5-20", "Manizales", cuando otro usuario registra "Lavadero La Pena", "Calle 10 # 5-20", "Manizales", entonces el sistema permite el registro.
- AC-011. Validación de los datos del lavadero. Dado un usuario registrando un lavadero, cuando ingresa el dato del ejemplo, entonces el sistema lo rechaza indicando cuál dato tiene el problema y la regla que no cumple, y no avanza a la confirmación. Ejemplos: a) nombre vacío: indica que falta el nombre. b) dirección "   " (solo espacios): indica que falta la dirección. c) ciudad vacía: indica que falta la ciudad. d) teléfono vacío: indica que falta el teléfono. e) teléfono "300123456" (9 dígitos): indica que debe tener solo dígitos, exactamente 10. f) teléfono "30012345678" (11 dígitos): mismo mensaje que e). g) teléfono "300 123 4567": mismo mensaje que e). h) teléfono "300-123-4567": mismo mensaje que e). i) teléfono "+573001234567": mismo mensaje que e). j) teléfono "300123456A": mismo mensaje que e). k) nombre de 101 caracteres: indica el máximo de 100. l) dirección de 101 caracteres: indica el máximo de 100. m) ciudad de 101 caracteres: indica el máximo de 100.
- AC-012. Generación de código de invitación. Ejemplos: a) Dado el administrador del lavadero A con A y el rol administrador elegidos, cuando confirma la generación de un código el 2026-11-20 a las 10:00, entonces el sistema genera un código Pendiente aleatorio de 8 caracteres para A, le muestra el código con vencimiento el 2026-11-21 a las 10:00 y registra fecha, hora y administrador. b) Dado el lavadero A en estado En configuración y su administrador con A y el rol administrador elegidos, cuando confirma la generación de un código, entonces el sistema genera el código Pendiente para A.
- AC-013. Vinculación exitosa de un operario. Ejemplos: a) Dado un código Pendiente del lavadero A que no ha vencido, cuando un usuario registrado sin rol de trabajo en A lo ingresa, entonces el usuario queda con rol de operario solo en el lavadero A y el código queda Usado. b) Dado un código del lavadero A generado el 2026-11-20 a las 10:00:00, cuando un usuario sin rol de trabajo en A lo ingresa el 2026-11-21 a las 09:59:59, entonces queda como operario de A y el código queda Usado. c) Dado Beto, operario desvinculado del lavadero A, cuando ingresa un código nuevo Pendiente de A que no ha vencido, entonces queda con una vinculación nueva Activa en A y su vinculación anterior sigue Desvinculada. d) Dado un cliente del lavadero A sin rol de trabajo en A, cuando ingresa un código Pendiente de A que no ha vencido, entonces queda como operario de A y conserva su asociación de cliente con A.
- AC-015. Código rechazado porque el usuario ya tiene rol en el lavadero. Ejemplos: a) Dado un usuario que ya es operario activo del lavadero A, cuando ingresa otro código Pendiente del lavadero A, entonces el sistema no crea una vinculación duplicada, informa que ya está vinculado y el código sigue Pendiente. b) Dado el administrador del lavadero A y un código Pendiente del lavadero A, cuando el administrador ingresa ese código, entonces el sistema lo rechaza, no le asigna el rol de operario y el código sigue Pendiente.
- AC-016. Operaciones de administrador rechazadas por falta de permiso. Dado el lavadero A con administradora Ana y el operario Beto, cuando un usuario sin permiso pide la operación del ejemplo, entonces el sistema la rechaza con el mensaje de BR-002, no la ejecuta y no entrega ningún dato. Los usuarios sin permiso que se prueban en cada ejemplo son: i) persona sin rol; ii) cliente de A con el rol cliente de A elegido; iii) operario de A con el rol operario de A elegido; iv) Ana con el rol cliente de A elegido. Ejemplos: a) generar un código para A: no se crea ningún código. b) anular el código Pendiente X: X sigue Pendiente. c) desvincular a Beto: Beto sigue Activo. d) ver los operarios de A: no se muestra ningún operario. e) consultar los códigos de A: no se muestra ningún código. f) pedir el enlace o código de A para clientes: no se entrega el enlace ni el código.
- AC-017. Separación entre lavaderos. Dado el lavadero B con la operaria Carla y el código Pendiente Z, cuando un usuario sin rol en B envía directamente al backend una operación sobre B, entonces el backend la rechaza, B no cambia y el mensaje no incluye el nombre ni datos de B. Ejemplos: a) el administrador del lavadero A (sin rol en B) intenta: generar código para B; anular Z; desvincular a Carla; ver operarios de B; consultar códigos de B; ver el enlace de B. b) un usuario con rol solo en A intenta: que el operario de A pida ver los operarios de B; que el cliente de A pida generar un código para B; que el operario de A pida desvincular a Carla.
- AC-018. Lista de operarios. Ejemplos: a) Dado el lavadero A con los operarios Ana y Beto y el lavadero B con la operaria Carla, cuando el administrador de A consulta los operarios de A, entonces ve a Ana y a Beto y no ve a Carla. b) Dado el administrador del lavadero A con dos operarios activos y uno desvinculado, cuando consulta la lista de operarios, entonces ve los tres con su estado de vinculación (Activa o Desvinculada).
- AC-019. Desvinculación de un operario. Dado Beto, operario activo del lavadero A, cuando el administrador de A lo desvincula y confirma, entonces la vinculación de Beto queda Desvinculada con fecha, hora y responsable, y la siguiente operación de operario de Beto en A es rechazada.
- AC-020. El administrador no puede ser desvinculado. Ejemplos: a) Dado el administrador del lavadero A, cuando envía directamente al backend una desvinculación con él mismo como objetivo, entonces el sistema la rechaza y su vinculación de administrador sigue Activa. b) Dado Ana, administradora del lavadero A, cuando otro usuario envía al backend la desvinculación de Ana, entonces el sistema la rechaza y la vinculación de Ana sigue Activa; se prueba con Beto, operario de A, y con el administrador del lavadero B.
- AC-021. Elección de lavadero y rol. Ejemplos: a) Dado un cliente asociado a los lavaderos A y C, con A elegido, cuando elige trabajar con C, entonces el bot indica que trabaja como cliente en C y las asociaciones con A y con C siguen existiendo. b) Dado un usuario que es administrador y cliente del lavadero A y tiene elegido el rol cliente en A, cuando pide generar un código para A, entonces el sistema lo rechaza, indica que la operación requiere elegir el rol administrador y no crea ningún código. c) Dado ese mismo usuario, cuando elige el rol administrador en A y luego pide y confirma generar un código, entonces el sistema genera el código Pendiente para A.
- AC-023. Dado una vinculación completada con un código generado por el administrador de A el 2026-11-20 a las 10:00 y usado por Beto a las 11:00, cuando se revisa técnicamente el registro de trazabilidad, entonces aparecen la generación (10:00, administrador de A) y el uso con la vinculación (11:00, Beto).
- AC-026. Lavaderos no disponibles para clientes. Ejemplos: a) Dado el lavadero A en estado Activo y el lavadero B en estado En configuración, cuando un usuario sin enlace pide la lista de lavaderos, entonces ve el lavadero A y no ve el lavadero B. b) Dado el lavadero B en estado En configuración, cuando un usuario entra con el enlace o código del lavadero B, entonces no queda asociado como cliente y el bot le informa que el lavadero no está disponible. c) Dado que no existe ningún lavadero con el enlace o código "LAV-NOEXISTE", cuando un usuario entra con ese enlace o código, entonces no queda asociado y el bot informa que el enlace o código no es válido, sin mostrar otros lavaderos.
- AC-027. Se verifica en SPEC-004 (BR-015). Ejemplos: a) Dado un operario del lavadero A, cuando consulta las reservas de su lavadero, entonces ve el nombre del cliente, el tipo de vehículo, el servicio y la hora, no ve el teléfono del cliente y no ve datos de clientes de otros lavaderos. b) Dado un operario del lavadero A que registró cambios de estado de servicios, cuando el administrador lo desvincula, entonces esos registros conservan al operario como responsable.
- AC-029. Código no válido para vincularse. Ejemplos: a) Dado un código del lavadero A generado el 2026-11-20 a las 10:00:00 y nunca usado, cuando un usuario lo ingresa el 2026-11-21 a las 10:00:00, entonces el sistema lo rechaza, no asigna ningún rol y el código está Vencido. b) Dado un código del lavadero A generado el 2026-11-20 a las 10:00:00 y nunca usado, cuando un usuario lo ingresa el 2026-11-21 a las 10:01, entonces el sistema lo rechaza y no asigna ningún rol. c) Dado que no existe ningún código "ABCD1234", cuando un usuario lo ingresa, entonces el sistema lo rechaza como código no válido y no asigna ningún rol.
- AC-031. Persona sin registrar. Ejemplos: a) Dado una persona que envía /start por primera vez, cuando no acepta el aviso de tratamiento de datos, entonces no se guarda ningún dato, no se crea el usuario y el bot le informa que sin aceptarlo no puede usar el servicio. b) Dado una persona sin registrar, cuando intenta una operación, entonces el bot le muestra el aviso, no ejecuta la operación y no guarda ningún dato; se prueba registrar un lavadero, ingresar un código Pendiente del lavadero A (que sigue Pendiente) y entrar con el enlace del lavadero A en estado Activo (sin quedar asociada).
- AC-032. Dado el administrador del lavadero A con A y el rol administrador elegidos, cuando pide el enlace o código de su lavadero para clientes, entonces el bot se lo muestra.
- AC-033. Anulación de códigos. Ejemplos: a) Dado un código Pendiente del lavadero A, cuando el administrador de A lo anula y confirma, entonces el código queda Anulado con fecha, hora y responsable, y si un usuario lo ingresa después, el sistema lo rechaza. b) Dado el administrador del lavadero A, cuando intenta anular un código que no está Pendiente (código Usado, Anulado o Vencido, cada uno por separado), entonces el sistema lo rechaza y el código conserva su estado.
- AC-038. Teléfono opcional del usuario. Ejemplos: a) Dado una persona que acaba de aceptar el aviso, cuando el bot le pide el teléfono opcional y ella lo omite, entonces el registro se completa sin teléfono. b) Dado una persona que acaba de aceptar el aviso, cuando escribe el teléfono "3001234567", entonces el sistema lo guarda. c) Dado una persona que acaba de aceptar el aviso, cuando escribe el teléfono "300 123 4567", entonces el sistema lo rechaza indicando que debe tener solo dígitos, exactamente 10, no lo guarda y le permite escribirlo de nuevo u omitirlo.
- AC-041. Aviso al administrador por una vinculación. Ejemplos: a) Dado un código Pendiente del lavadero A que no ha vencido, cuando Beto lo ingresa y queda vinculado, entonces el administrador de A recibe un aviso con el nombre de Beto. b) Dado un código Pendiente del lavadero A y un aviso al administrador que no se puede entregar, cuando Beto ingresa el código, entonces Beto queda como operario de A, el código queda Usado y Beto aparece Activo en la lista de operarios de A.
- AC-048. Consulta de códigos y estado Vencido. Ejemplos: a) Dado un código del lavadero A generado el 2026-11-20 a las 10:00:00 que nadie ha intentado usar, cuando el administrador de A consulta sus códigos el 2026-11-21 a las 10:00:00, entonces el código aparece como Vencido. b) Dado el lavadero A con los códigos X (Pendiente), Y (Usado), W (Anulado) y V (Vencido), y el lavadero B con el código Z, cuando el administrador de A consulta sus códigos, entonces ve X, Y, W y V con su estado y su hora de vencimiento, y no ve Z.
- AC-059. Abandono de un formulario. Ejemplos: a) Dado un registro de lavadero en curso en el que el bot pidió la dirección a las 10:00, cuando la persona no responde hasta las 10:30, entonces el formulario se descarta sin crear el lavadero ni guardar datos parciales, y una respuesta enviada a las 10:31 no continúa ese formulario. b) Dado un registro de lavadero en curso en el que el bot pidió la dirección a las 10:00, cuando la persona responde a las 10:29, entonces el formulario continúa con el siguiente dato.
- AC-079. Concurrencia: doble confirmación del registro de un lavadero. Dado un usuario que confirma el registro de un lavadero, cuando su confirmación llega dos veces al mismo tiempo, entonces existe un solo lavadero creado.
- AC-080. Concurrencia: mismo código. Dado un código Pendiente del lavadero A que no ha vencido, cuando dos usuarios lo ingresan al mismo tiempo, entonces solo uno queda como operario de A, el código queda Usado y el otro usuario recibe un mensaje de código no válido.
- AC-081. Concurrencia: lavaderos duplicados. Dado que no existe ningún lavadero "Lavadero El Sol" en "Calle 10 # 5-20", "Manizales", cuando dos usuarios distintos confirman al mismo tiempo el registro de "Lavadero El Sol", "Calle 10 # 5-20", "Manizales" y de "LAVADERO EL SOL", "calle 10  # 5-20", "Manizales", entonces se crea un solo lavadero y el otro usuario recibe el rechazo por duplicado.
- AC-082. Concurrencia: doble asociación. Dado un usuario no asociado al lavadero A en estado Activo, cuando llegan al mismo tiempo dos solicitudes suyas de asociarse a A, entonces queda una sola asociación.
- AC-083. Límite positivo de longitud. Dado un usuario registrando un lavadero, cuando ingresa un nombre de 100 caracteres, entonces el sistema lo acepta y continúa.
- AC-084. Mensaje de rechazo sin datos ajenos. Dado el lavadero A con los operarios Ana y Beto y otros lavaderos con datos propios, cuando un operario de A con el rol operario de A elegido pide ver los operarios de A, entonces el sistema lo rechaza con un mensaje que indica que no tiene permiso para esa operación y que no contiene nombres de operarios ni datos de otros lavaderos (BR-002).
- AC-085. Limitaciones aceptadas de la detección de duplicados (DEC-018). Ejemplos: a) Dado un lavadero registrado como "Lavadero El Sol", "Calle 10 # 5-20", "Manizales", cuando otro usuario registra "Lavadero El Sol", "Cl. 10 # 5-20", "Manizales", entonces el sistema no lo considera duplicado y permite el registro. b) Dado ese mismo lavadero, cuando otro usuario registra "Lavadero El Sol", "Calle 10 5-20", "Manizales", entonces el sistema no lo considera duplicado y permite el registro.

### 12. Dependencias
- Identificación de la cuenta por Telegram (servicio externo, contexto 2.3).
- Activación del lavadero y sus condiciones mínimas: configuración del lavadero (SPEC-002), según DEC-009.
- SPEC-002 a SPEC-006 dependen de esta SPEC para identificar usuarios y verificar roles, lavaderos y elección de trabajo (contexto 4).
- SPEC-004 hereda BR-015 (incluye la conservación de lo registrado por un operario desvinculado) y verifica AC-027. Pendiente para SPEC-004 (agenda): lo que ve el operario se cubrirá con historias de usuario propias allí.

### 13. Restricciones
- Telegram es la interfaz principal; no se usa Mini App en esta SPEC (contexto 3.1 y 3.9).
- La autorización, las validaciones y la elección de trabajo se verifican en el backend; el bot no toma decisiones de control (contexto 3.2).
- Separación de la información por lavadero y protección de datos personales (contexto 3.3).
- Entrega el 3 de diciembre de 2026 con unos 10 días hábiles; identificación y roles es prioridad alta (contexto 3.8).
- Demostración en entorno local o de prueba con datos ficticios (contexto 3.8).

Limitaciones conocidas aceptadas por el estudiante (DEC-018):
- No se reconocen abreviaturas ni variantes de escritura en nombre, dirección o ciudad ("Cl." y "Calle", "Cra." y "Carrera"), así que el mismo negocio podría registrarse dos veces (AC-085, ejemplo a).
- Omitir un símbolo de la dirección cuenta como diferencia ("Calle 10 5-20" y "Calle 10 # 5-20"), aunque los espacios alrededor de "#", "-" y "." se ignoran (AC-085, ejemplo b).
- No hay recurso ante un registro indebido: si alguien registra el nombre, la dirección y la ciudad de otro negocio, el dueño real no puede registrarlo ni recuperarlo, porque no hay administrador de plataforma (DEC-001) ni transferencia (DEC-007).

### 14. Fuera de alcance
- Varios administradores por lavadero y transferencia de la administración (DEC-007).
- Administrador de toda la plataforma y aprobación previa de lavaderos (DEC-001).
- Límite de intentos fallidos al ingresar códigos de invitación (DEC-017).
- Reintento del aviso al administrador cuando no se puede entregar (DEC-023).
- Consulta del registro de trazabilidad desde el bot (DEC-019).
- Solicitud de borrado de los datos personales (DEC-020).
- Reconocimiento de abreviaturas o variantes de escritura al detectar duplicados (DEC-011, DEC-018).
- La operación de activar el lavadero y sus condiciones mínimas: SPEC-002 (DEC-009).
- Reasignación de reservas de un operario desvinculado y la forma de mostrar al responsable de lo que registró (nombre vigente o histórico): SPEC-004 (DEC-008, BR-015).
- Historias de usuario sobre lo que ve el operario en la agenda: pendiente para SPEC-004 (BR-015).
- Datos adicionales del establecimiento, horarios, días de atención, puestos, tipos de vehículo, servicios, tarifas y duraciones: SPEC-002 (contexto 4).
- Disponibilidad, creación, gestión y atención de reservas, agenda del operario e historial: SPEC-003 y SPEC-004 (contexto 4).
- Notificaciones de reservas y recordatorios: SPEC-005; aquí solo se incluyen los mensajes propios de registro y vinculación.
- Reportes: SPEC-006.
- Nómina de empleados, pagos, facturación y contabilidad (contexto 3.9).
- Desactivar o eliminar un lavadero: no lo pide la necesidad.
- Tema para arquitectura:
  - cómo se autentica la cuenta de Telegram ante el backend;
  - qué caracteres usa el código de invitación de 8 caracteres y cómo se generan el código y el enlace del lavadero;
  - cómo se guardan usuarios, roles, vinculaciones, asociaciones y la elección de trabajo;
  - cómo se implementa la comparación de duplicados;
  - cómo se garantiza la unicidad ante concurrencia;
  - cómo se revisa técnicamente el registro de trazabilidad.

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
- OPEN-Q-014: Respondida (DEC-022).
- OPEN-Q-015: Respondida (DEC-023).

### 16. Trazabilidad
- HU-001: RF-001, RF-002, RF-003, RF-013, RF-014; BR-001, BR-006, BR-019; RNF-002, RNF-004, RNF-005; AC-001, AC-002, AC-003, AC-031, AC-038; CL-001, CL-002, CL-012, CL-017, CL-028, CL-034.
- HU-002: RF-004, RF-016; BR-009, BR-016, BR-018; RNF-004; AC-006, AC-026, AC-082; CL-016, CL-021, CL-023.
- HU-003: RF-005, RF-006, RF-013, RF-014, RF-016; BR-005, BR-006, BR-008, BR-012; RNF-003, RNF-004; AC-007, AC-008, AC-010, AC-011, AC-059, AC-079, AC-081, AC-083, AC-085; CL-008, CL-009, CL-010, CL-018, CL-019, CL-020, CL-022, CL-026, CL-030, CL-032, CL-033.
- HU-004: RF-007, RF-013, RF-015, RF-018, RF-019; BR-005, BR-006, BR-010; RNF-003, RNF-005; AC-008, AC-012, AC-029, AC-033, AC-041, AC-048; CL-015, CL-025, CL-027, CL-031.
- HU-005: RF-008, RF-014; BR-008, BR-009, BR-010; RNF-004; AC-008, AC-013, AC-015, AC-029, AC-080; CL-006, CL-007, CL-014, CL-024, CL-029.
- HU-006: RF-009, RF-012; BR-005, BR-008, BR-015; RNF-003; AC-008, AC-018, AC-019, AC-020, AC-027; CL-005, CL-011, CL-035.
- HU-007: RF-010, RF-017; BR-002, BR-003, BR-018; RNF-001, RNF-002; AC-016, AC-017, AC-018, AC-032, AC-084; CL-003, CL-004.
- HU-008: RF-011; BR-009; RNF-001; AC-021; CL-013.
- Parte de BR-015 sin HU en esta SPEC (regla heredada por SPEC-004: lo que ve el operario; se cubrirá con HU allí): BR-015 con AC-027.
- RF-001: verificado por AC-001, AC-031.
- RF-002: verificado por AC-002.
- RF-003: verificado por AC-001, AC-002, AC-038.
- RF-004: verificado por AC-006, AC-021, AC-026, AC-082.
- RF-005: verificado por AC-007.
- RF-006: verificado por AC-010, AC-011, AC-079, AC-081, AC-083, AC-085.
- RF-007: verificado por AC-012.
- RF-008: verificado por AC-013.
- RF-009: verificado por AC-019.
- RF-010: verificado por AC-016, AC-017, AC-084.
- RF-011: verificado por AC-021.
- RF-012: verificado por AC-018.
- RF-013: verificado por AC-001, AC-007, AC-012, AC-019, AC-023, AC-033.
- RF-014: verificado por AC-008, AC-059.
- RF-015: verificado por AC-041.
- RF-016: verificado por AC-007, AC-026.
- RF-017: verificado por AC-032.
- RF-018: verificado por AC-033.
- RF-019: verificado por AC-048.
- RNF-001: verificado por AC-017.
- RNF-002: verificado por AC-001, AC-018, AC-031.
- RNF-003: verificado por AC-007, AC-008.
- RNF-004: verificado por AC-003, AC-079, AC-080, AC-081, AC-082.
- RNF-005: verificado por AC-023.
- BR-001: verificado por AC-001, AC-002, AC-031, AC-038.
- BR-002: verificado por AC-016, AC-017, AC-026, AC-084.
- BR-003: verificado por AC-016, AC-017, AC-018.
- BR-005: verificado por AC-007, AC-008, AC-059.
- BR-006: verificado por AC-001, AC-007, AC-012, AC-019, AC-023, AC-033.
- BR-008: verificado por AC-007, AC-015, AC-020.
- BR-009: verificado por AC-006, AC-015, AC-021, AC-082.
- BR-010: verificado por AC-012, AC-013, AC-029, AC-048.
- BR-012: verificado por AC-010, AC-011, AC-083, AC-085.
- BR-015: verificado por AC-027 (en SPEC-004).
- BR-016: verificado por AC-026.
- BR-018: verificado por AC-006, AC-013, AC-016, AC-031.
- BR-019: verificado por AC-002.
- CL-001: verificado por AC-002.
- CL-002: verificado por AC-003.
- CL-003: verificado por AC-016.
- CL-004: verificado por AC-017.
- CL-005: verificado por AC-019.
- CL-006: verificado por AC-080.
- CL-007: verificado por AC-015.
- CL-008: verificado por AC-079.
- CL-009: verificado por AC-010.
- CL-010: verificado por AC-008, AC-059.
- CL-011: verificado por AC-020.
- CL-012: verificado por AC-002.
- CL-013: verificado por AC-021.
- CL-014: verificado por AC-015.
- CL-015: verificado por AC-013, AC-029, AC-048.
- CL-016: verificado por AC-026.
- CL-017: verificado por AC-031.
- CL-018: verificado por AC-085.
- CL-019: verificado por AC-011.
- CL-020: verificado por AC-081.
- CL-021: verificado por AC-026.
- CL-022: verificado por AC-010.
- CL-023: verificado por AC-006, AC-082.
- CL-024: verificado por AC-029.
- CL-025: verificado por AC-033.
- CL-026: verificado por AC-059.
- CL-027: verificado por AC-041.
- CL-028: verificado por AC-031.
- CL-029: verificado por AC-013.
- CL-030: verificado por AC-007.
- CL-031: verificado por AC-012.
- CL-032: verificado por AC-011, AC-083.
- CL-033: verificado por AC-010.
- CL-034: verificado por AC-038.
- CL-035: verificado por AC-020.

### 17. Historial de cambios
- Versión 0.1: creación a partir de la necesidad.
- Versión 0.2: se registran DEC-001 a DEC-010 (respuestas a OPEN-Q-001 a OPEN-Q-010). DEC-006 y DEC-007 son cambios del estudiante frente a la propuesta del agente: el teléfono del lavadero pasa a ser obligatorio y hay un solo administrador por lavadero. Se reescriben BR-008 a BR-013 y BR-015, RF-001, RF-003 a RF-009, RF-011, RF-012, RF-015 y RF-016, HU-002, HU-004 y HU-005, el flujo principal, los estados, CL-006, CL-009, CL-011 y AC-005 a AC-007, AC-010 a AC-013, AC-016, AC-019 a AC-023, AC-025 a AC-027. RF-009, RF-012 y RF-015 dejan de ser inferidos y quedan respaldados por DEC-008 y DEC-002. Se agregan RF-017, RF-018, BR-016, BR-017, CL-014 a CL-017, AC-028 a AC-034 y los flujos A4 a A6, E7 y E8. Se eliminan las menciones a varios administradores y a vincular administradores. Se agregan OPEN-Q-011 a OPEN-Q-013.
- Versión 1.0: se registran DEC-011 (comparación de duplicados), DEC-012 (teléfono de exactamente 10 dígitos), DEC-013 (el cliente conserva sus asociaciones) y DEC-014 (confirmación de RF-009, RF-012 y RF-015). Se reescriben DEC-004, DEC-006, BR-009, BR-012, RF-004, RF-006, RF-009, RF-011, RF-012, RF-015, HU-002, HU-004, HU-008, los pasos 4, 6 y 8 del flujo principal, A6, E2, E3, CL-009, CL-013, AC-007, AC-010 y AC-034. Se agregan CL-018, CL-019, AC-035 y AC-036. Pasa a estado Candidata sin preguntas abiertas.
- Versión 1.1: correcciones del informe de revisión de la v1.0 (H-01 a H-14 y M-15 a M-21) y decisiones del estudiante. Se registran DEC-015 a DEC-021 (DEC-006 y DEC-011 se actualizan por DEC-018 y DEC-021; DEC-002 y DEC-003 se anotan con DEC-017 y DEC-015). Se agregan HU-009 a HU-012, RF-019, BR-018 a BR-022, CL-020 a CL-035, AC-037 a AC-078, la lista de limitaciones conocidas, los términos de la sección 2, los flujos A2, A7, A8 y E9 a E11, y OPEN-Q-014 y OPEN-Q-015. Se reescriben numerosos HU, RF, RNF, BR, CL y AC (detalle en la v1.2 aprobada).
- Versión 1.2: se registran DEC-022 (la ciudad tiene máximo 100 caracteres; responde a OPEN-Q-014) y DEC-023 (el aviso al administrador no se reintenta y el operario aparece en la lista de operarios; responde a OPEN-Q-015). Se reescriben BR-012, E2, CL-032, AC-053 (ejemplo d, ciudad de 101 caracteres), RF-015 y CL-027. Se agrega a fuera de alcance el reintento del aviso. OPEN-Q-014 y OPEN-Q-015 quedan respondidas.
- Versión 1.2 (aprobación): aprobada y congelada por el estudiante Juan Manuel Carmona Villegas el 2026-11-18 ("apruebo la 1.2 como está").
- Versión 1.3: compactación editorial de la v1.2 por la regla 12 (12 a 8 HU, 22 a 13 BR, 78 a 28 AC), sin decisiones nuevas. Candidata; reemplazada por la v1.4 antes de ser aprobada.
  - HU integradas: HU-009 y HU-011 en HU-007; HU-010 en HU-004; HU-012 en HU-002 y HU-008.
  - BR integradas: BR-017 y BR-022 en BR-001; BR-014 en BR-002; BR-004 en BR-003; BR-021 en BR-005; BR-011 en BR-008; BR-007 en BR-009; BR-020 en BR-015; BR-013 en BR-018.
- Versión 1.4: ajustes pedidos por el estudiante a la v1.3, sin decisiones de producto nuevas. Aprobada y congelada el 2026-11-19 (ver aprobación abajo).
  - AC-003 se separa en AC-003 (aceptación del aviso), AC-079 (doble confirmación de lavadero), AC-080 (mismo código), AC-081 (lavaderos duplicados) y AC-082 (doble asociación). Los de concurrencia quedan fuera del límite de 30 AC por la excepción de la regla 12.
  - El caso "nombre de 100 caracteres se acepta" sale de AC-011 y pasa a AC-083.
  - La verificación del mensaje sin nombres ni datos ajenos sale de AC-016 d y pasa a AC-084 (antes AC-024).
  - Las limitaciones aceptadas salen de AC-010 y pasan a AC-085.
  - BR-015 sin cambios; se anota el pendiente para SPEC-004 (lo que ve el operario se cubrirá con HU allí).
  - Se mantienen las referencias a BR-002 en RF-010, E3, E4, E9 y los AC.
  - Conteos finales: 8 HU, 13 BR, 35 AC. Se actualizaron RNF-004, trazabilidad, limitaciones conocidas, dependencias, fuera de alcance y la tabla de correspondencia.
- Versión 1.4 (aprobación): aprobada y congelada por el estudiante Juan Manuel Carmona Villegas el 2026-11-19 ("Apruebo la v1.4"). Sin cambios de contenido. La v1.3 queda como versión superada.

## Verificación
- Completitud: cumple. Están las 17 secciones con 8 HU, 19 RF, 5 RNF, 13 BR, 35 CL y 35 AC (30 sin concurrencia, dentro del límite; 5 de concurrencia, excepción anotada en la sección 11). Las 15 preguntas abiertas siguen respondidas y no hay contenido inferido.
- Consistencia interna: cumple. Se buscaron referencias a los BR y AC integrados o reemplazados; solo aparecen en la tabla de correspondencia y el historial. RNF-004, la trazabilidad y los CL apuntan a los AC nuevos (AC-079 a AC-085). RF-010, E3, E4, E9 y los AC de rechazo remiten a BR-002.
- Consistencia con el contexto: cumple. No se modificó ninguna decisión DEC ni regla; los BR integrados conservan sus orígenes (contexto 2.1, 2.3, 3.2, 3.3).
- No ambigüedad: cumple. Cada caso agrupado tiene letra y datos concretos; los términos de la sección 2 no cambian.
- Verificabilidad: cumple. Cada ejemplo de los 35 AC conserva condición, acción y resultado; AC-027 sigue marcado para SPEC-004.
- Trazabilidad: cumple. Los 19 RF, 5 RNF, 13 BR y 35 CL aparecen en la sección 16 con al menos un AC; la tabla de correspondencia cubre las 12 HU, 22 BR y 78 AC de la v1.2.
- No invención: cumple. Todas las cifras y textos vienen de la v1.2 aprobada; no se agregó ninguna regla.
- Delimitación: cumple. Fuera de alcance solo suma el pendiente de SPEC-004 sobre lo que ve el operario; no se mencionan tecnologías, modelo de datos ni endpoints.

## Siguiente paso
La SPEC-001 versión 1.4 está lista para revisión y pendiente de aprobación del estudiante. Confirma los AC separados (AC-003, AC-079 a AC-085), el pendiente de SPEC-004 sobre BR-015 y las referencias a BR-002. Si la apruebas con un mensaje propio, queda congelada para el Architecture Agent. La v1.2 sigue disponible sin cambios.

## Correspondencia v1.2 → v1.4

Historias de usuario

| v1.2 | v1.4 |
|---|---|
| HU-001 | HU-001 |
| HU-002 | HU-002 |
| HU-003 | HU-003 |
| HU-004 | HU-004 |
| HU-005 | HU-005 |
| HU-006 | HU-006 |
| HU-007 | HU-007 |
| HU-008 | HU-008 |
| HU-009 | HU-007 |
| HU-010 | HU-004 |
| HU-011 | HU-007 |
| HU-012 | HU-002 (conservar asociaciones) y HU-008 (elegir con cuál trabajar) |

Reglas de negocio

| v1.2 | v1.4 |
|---|---|
| BR-001 | BR-001 (viñeta 1) |
| BR-002 | BR-002 (viñeta 1) |
| BR-003 | BR-003 (viñeta 1) |
| BR-004 | BR-003 (viñeta 2) |
| BR-005 | BR-005 (viñeta 1) |
| BR-006 | BR-006 |
| BR-007 | BR-009 (viñeta 1) |
| BR-008 | BR-008 (viñeta 1) |
| BR-009 | BR-009 (viñeta 2) |
| BR-010 | BR-010 |
| BR-011 | BR-008 (viñeta 2) |
| BR-012 | BR-012 |
| BR-013 | BR-018 (frase inicial) |
| BR-014 | BR-002 (viñeta 2) |
| BR-015 | BR-015 (viñeta 1) |
| BR-016 | BR-016 |
| BR-017 | BR-001 (viñeta 2) |
| BR-018 | BR-018 |
| BR-019 | BR-019 |
| BR-020 | BR-015 (viñeta 2) |
| BR-021 | BR-005 (viñeta 2) |
| BR-022 | BR-001 (viñeta 3) |

Criterios de aceptación

| v1.2 | v1.4 |
|---|---|
| AC-001 | AC-001 a |
| AC-002 | AC-002 a |
| AC-003 | AC-003 |
| AC-004 | AC-002 b |
| AC-005 | AC-001 b |
| AC-006 | AC-006 a |
| AC-007 | AC-007 a |
| AC-008 | AC-008 a |
| AC-009 | AC-079 |
| AC-010 | AC-010 a |
| AC-011 | AC-011 a, b, c, d |
| AC-012 | AC-012 a |
| AC-013 | AC-013 a |
| AC-014 | AC-080 |
| AC-015 | AC-015 a |
| AC-016 | AC-016 a (cuatro usuarios i a iv) |
| AC-017 | AC-017 a |
| AC-018 | AC-018 a |
| AC-019 | AC-019 |
| AC-020 | AC-020 a |
| AC-021 | AC-021 b |
| AC-022 | AC-018 b |
| AC-023 | AC-023 |
| AC-024 | AC-084 |
| AC-025 | AC-007 b |
| AC-026 | AC-026 a |
| AC-027 | AC-027 a |
| AC-028 | AC-015 b |
| AC-029 | AC-029 a |
| AC-030 | AC-026 b |
| AC-031 | AC-031 a |
| AC-032 | AC-032 |
| AC-033 | AC-033 a |
| AC-034 | AC-021 a |
| AC-035 | AC-011 e, f |
| AC-036 | AC-085 a |
| AC-037 | AC-001 c |
| AC-038 | AC-038 a |
| AC-039 | AC-038 b |
| AC-040 | AC-038 c |
| AC-041 | AC-041 a |
| AC-042 | AC-008 b |
| AC-043 | AC-008 c |
| AC-044 | AC-008 d |
| AC-045 | AC-008 e |
| AC-046 | AC-013 b |
| AC-047 | AC-029 b |
| AC-048 | AC-048 a |
| AC-049 | AC-011 g, h, i, j |
| AC-050 | AC-081 |
| AC-051 | AC-085 b |
| AC-052 | AC-010 b |
| AC-053 | AC-011 k, l, m (ejemplos a, b, d del original) y AC-083 (ejemplo c del original) |
| AC-054 | AC-010 c |
| AC-055 | AC-026 c |
| AC-056 | AC-006 b (ya asociado) y AC-082 (dos solicitudes al mismo tiempo) |
| AC-057 | AC-029 c |
| AC-058 | AC-033 b |
| AC-059 | AC-059 a |
| AC-060 | AC-031 b |
| AC-061 | AC-013 c |
| AC-062 | AC-007 c |
| AC-063 | AC-012 b |
| AC-064 | AC-016 b |
| AC-065 | AC-016 c |
| AC-066 | AC-016 d |
| AC-067 | AC-016 e |
| AC-068 | AC-048 b |
| AC-069 | AC-016 f |
| AC-070 | AC-017 b |
| AC-071 | AC-020 b |
| AC-072 | AC-027 b |
| AC-073 | AC-041 b |
| AC-074 | AC-006 c |
| AC-075 | AC-013 d |
| AC-076 | AC-021 c |
| AC-077 | AC-059 b |
| AC-078 | AC-001 d |
