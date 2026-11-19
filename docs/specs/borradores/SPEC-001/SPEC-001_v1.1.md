# SPEC-001. Identificación, lavaderos, roles y permisos - Versión 1.1

Estado: Candidata
Modo: Iteración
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
- Ninguna. Comparé DEC-015 a DEC-021 con la sección 3 del contexto y con DEC-001 a DEC-014.
- DEC-015 precisa DEC-003 ("cada operación se verifica contra esa elección") y no la contradice.
- DEC-016 agrega "persona sin rol" como actor de transición, sin permisos propios. No contradice el contexto 2.3, porque no crea un rol nuevo.
- DEC-018 modifica DEC-006 (agrega la ciudad) y DEC-011 (amplía la comparación). Por la regla de iteración, DEC-006 y DEC-011 conservan su identificador y se actualizó su texto.
- DEC-020 trae un texto de aviso que cita la Ley 1581 de 2012. Ese texto lo definió el estudiante; el agente no valida si es suficiente desde el punto de vista legal.

## Análisis de impacto
Correcciones del informe de revisión de la versión 1.0 (docs/specs/revisiones/SPEC-001_v1.0_revision.md) y decisiones DEC-015 a DEC-021.
- DEC-015: afecta el modelo de dominio, BR-009, BR-018, RF-011, HU-008, CL-013, AC-016, AC-021, nuevo AC-076 y los ejemplos d de AC-064 a AC-067 y AC-069. Todos actualizados.
- DEC-016: afecta los actores, HU-001, BR-018 y BR-019. Todos actualizados.
- DEC-017: afecta el modelo de dominio, BR-010, RF-007, nuevo RF-019, los estados del código, CL-015, AC-012, AC-029, nuevos AC-046 a AC-048 y AC-068, y fuera de alcance (límite de intentos). Todos actualizados.
- DEC-018 (modifica DEC-006 y DEC-011): afecta el modelo de dominio, BR-012, RF-006, pasos 6 y 8, E2, E3, CL-009, CL-018, nuevos CL-020 y CL-022, AC-007, AC-010, AC-011, AC-025, AC-036, nuevos AC-050 a AC-052, y la nueva lista de limitaciones conocidas de la sección 13. Todos actualizados.
- DEC-019: afecta RF-013, RNF-005, AC-023 y fuera de alcance. Todos actualizados.
- DEC-020: afecta el modelo de dominio, RF-001, RF-014, BR-006, BR-017, nueva BR-021, CL-010, nuevo CL-026, AC-005, nuevos AC-037, AC-059, AC-077 y AC-078, y fuera de alcance (borrado de datos). Todos actualizados.
- DEC-021: afecta el modelo de dominio, RF-003, RF-006, BR-012, nueva BR-022, nuevos CL-032 a CL-034, AC-011, nuevos AC-039, AC-040, AC-053 y AC-054. Todos actualizados.
- Hallazgos del informe sin decisión nueva (H-01, H-03 a H-05, H-07, H-09 a H-14, M-15, M-16, M-19 a M-21): se agregaron BR-018, BR-019 y BR-020, RF-019, HU-009 a HU-012, CL-020 a CL-035 y AC-037 a AC-078. Se reescribieron AC-002, AC-016 a AC-021, AC-024, AC-025, AC-027, AC-029, AC-032, AC-034 a AC-036 y el paso 14. Detalle en el historial.
- Revisé toda la SPEC: el término "lavadero activo" se cambió por "lavadero elegido" cuando se refiere a la elección del usuario, y "Activo" quedó solo para el estado del lavadero.

## Preguntas de aclaración
- OPEN-Q-014. ¿Cuál es la longitud máxima del nombre de la ciudad del lavadero?
  Por qué importa: DEC-021 fija 100 caracteres para el nombre y la dirección, pero la ciudad se agregó después (DEC-018) y no tiene límite. Mientras no se responda, la SPEC exige que no esté vacía y no le pone límite.
  Crítica: no
  Propuesta del agente: máximo 100 caracteres, igual que el nombre y la dirección.
  Estado: Pendiente
  Responsable: estudiante

- OPEN-Q-015. Si el aviso al administrador de que un operario se vinculó no se puede entregar, ¿el sistema debe volver a intentarlo?
  Por qué importa: completa RF-015 y CL-027. La SPEC ya define que la vinculación se mantiene aunque el aviso falle, porque ocurre antes (paso 12) y el administrador la ve en la lista de operarios. Solo queda por decidir si se reintenta.
  Crítica: no
  Propuesta del agente: no se reintenta; el administrador ve al operario en la lista de operarios (RF-012).
  Estado: Pendiente
  Responsable: estudiante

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
- HU-002. Como cliente, quiero asociarme a un lavadero con su enlace o código, o eligiéndolo de la lista de lavaderos disponibles, para poder reservar allí.
- HU-003. Como administrador, quiero registrar mi lavadero en la plataforma, para empezar a configurarlo y recibir reservas.
- HU-004. Como administrador, quiero generar, consultar y anular códigos de invitación para mi lavadero, para controlar quién puede vincularse como operario.
- HU-005. Como operario, quiero ingresar el código de invitación que me dio el administrador, para acceder a las funciones de operario de ese lavadero.
- HU-006. Como administrador, quiero ver y desvincular a los operarios de mi lavadero, para que quien ya no trabaja allí pierda el acceso.
- HU-007. Como administrador, quiero que solo yo pueda generar, consultar y anular códigos, ver y desvincular operarios y ver el enlace de mi lavadero, para que nadie más cambie quién trabaja allí.
- HU-008. Como administrador u operario de un lavadero que también es cliente, quiero elegir con qué lavadero y rol trabajo, para que mis acciones se apliquen con el rol correcto.
- HU-009. Como administrador, quiero que ningún usuario de otro lavadero vea ni cambie la información de mi lavadero, para proteger mi negocio.
- HU-010. Como administrador, quiero recibir un aviso cuando un operario se vincula a mi lavadero, para saber quién entró.
- HU-011. Como administrador, quiero obtener el enlace o código de mi lavadero, para compartirlo con mis clientes.
- HU-012. Como cliente de varios lavaderos, quiero conservar mis asociaciones y elegir con cuál trabajo, para reservar en cualquiera sin volver a asociarme.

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
- RF-010. El sistema debe verificar, en cada operación y en el backend, el usuario, su rol, el lavadero sobre el que actúa, su lavadero y rol elegidos y sus permisos según BR-018, y rechazar con el mensaje de BR-014 la operación que no esté autorizada, sin ejecutar ningún cambio. Origen: necesidad, contexto 3.2 y 3.3, DEC-015.
- RF-011. El sistema debe permitir que el usuario elija, entre sus vinculaciones y asociaciones, el lavadero y el rol con que trabaja, pedirle que elija cuando tiene más de una opción y guardar y validar esa elección en el backend. Las operaciones propias de un rol en un lavadero solo se permiten con ese lavadero y ese rol elegidos. Si tiene una sola opción, esa queda elegida. Origen: contexto 3.2, DEC-003, DEC-013, DEC-015.
- RF-012. El sistema debe permitir que el administrador consulte la lista de operarios de su lavadero con su estado de vinculación. Origen: DEC-008, DEC-014.
- RF-013. El sistema debe registrar la fecha, la hora y el responsable de cada registro de usuario, aceptación del aviso (con su versión), registro de lavadero, generación, uso y anulación de código, vinculación y desvinculación. Ese registro no se consulta desde el bot; se revisa técnicamente para soporte y auditoría. Origen: contexto 3.3, DEC-019, DEC-020.
- RF-014. El sistema debe permitir cancelar en cualquier paso los formularios conversacionales de esta SPEC, incluido el ingreso de un código de invitación, sin guardar datos parciales, y descartar del mismo modo el formulario que lleve 30 minutos sin respuesta. Origen: contexto 3.3, DEC-020.
- RF-015. El sistema debe avisar al administrador cuando un operario completa su vinculación con un código. Si el aviso no se puede entregar, la vinculación ya hecha se mantiene. Origen: DEC-002, DEC-014; el reintento queda pendiente de OPEN-Q-015 (no crítica).
- RF-016. El sistema debe dejar el lavadero recién registrado en estado En configuración y no mostrarlo ni permitir asociarse a él como cliente hasta que esté en estado Activo. Origen: DEC-009.
- RF-017. El sistema debe permitir que el administrador, con su lavadero y el rol administrador elegidos, consulte el enlace o código propio de su lavadero para compartirlo con sus clientes. Origen: DEC-004.
- RF-018. El sistema debe permitir que el administrador anule, con confirmación, un código de invitación en estado Pendiente, de modo que ya no sirva para vincularse, y rechazar la anulación de un código Usado, Anulado o Vencido. Origen: DEC-002, DEC-017.
- RF-019. El sistema debe permitir que el administrador consulte los códigos de invitación de su lavadero con su estado (Pendiente, Usado, Anulado o Vencido) y su hora de vencimiento; un código aparece como Vencido desde el instante en que cumple 24 horas, aunque nadie haya intentado usarlo. Origen: DEC-002, DEC-017.

### 6. Requisitos no funcionales
- RNF-001. Seguridad. Ninguna operación de administrador u operario se ejecuta si la verificación del backend no la autoriza, aunque la solicitud llegue sin pasar por los menús del bot. Se verifica con: pruebas que envían cada operación de BR-018 directamente al backend con usuarios sin rol, con rol insuficiente, con rol elegido distinto y de otro lavadero, y comprueban que no hay cambios. Origen: contexto 3.2, DEC-015.
- RNF-002. Privacidad. Un usuario no puede ver ni modificar datos de un lavadero en el que no tiene rol, y no se guarda ningún dato personal antes de que la persona acepte el aviso de tratamiento de datos. Se verifica con: pruebas con dos lavaderos de datos ficticios que intentan consultar y modificar información cruzada, y pruebas de rechazo y de falta de respuesta al aviso. Origen: contexto 2.1 y 3.3, DEC-005.
- RNF-003. Usabilidad. Los mensajes del bot están en español, indican el resultado de cada operación y, en registrar lavadero, generar código, anular código y desvincular operario, muestran un resumen con los datos de la operación y piden confirmación antes de ejecutar. Se verifica con: AC-025 y AC-042 a AC-044 y revisión de los textos contra esta SPEC. Origen: contexto 1 y 3.3.
- RNF-004. Integridad ante concurrencia. Solicitudes que llegan al mismo tiempo (término de la sección 2) no generan usuarios, lavaderos, vinculaciones ni asociaciones duplicadas, ni permiten usar dos veces un mismo código. Se verifica con: pruebas que envían en paralelo dos solicitudes iguales de /start, de confirmación de registro de lavadero (mismo usuario y dos usuarios distintos), de ingreso del mismo código y de asociación al mismo lavadero. Origen: contexto 3.3, DEC-002.
- RNF-005. Trazabilidad. Los registros de RF-013 se pueden revisar técnicamente con fecha, hora y responsable; no hay ninguna opción del bot que los muestre. Se verifica con: revisión técnica del registro después de una vinculación (AC-023) y revisión de las opciones de BR-019. Origen: contexto 3.3, DEC-019.

### 7. Reglas de negocio
- BR-001. La identidad de un usuario es su cuenta de Telegram: una cuenta corresponde a un único usuario, y el cambio de nombre o alias en Telegram no crea un usuario nuevo. Origen: necesidad, contexto 2.3 y 3.3.
- BR-002. Cada operación verifica en el backend el usuario, su rol, el lavadero sobre el que actúa, su lavadero y rol elegidos y sus permisos; el bot no toma decisiones de autorización. Origen: necesidad, contexto 3.2, DEC-015.
- BR-003. La información de cada lavadero está separada: un usuario solo accede a los lavaderos en los que tiene un rol y solo a la información que ese rol permite. Origen: contexto 2.1 y 3.3.
- BR-004. Los roles y sus responsabilidades son: administrador (configura el lavadero, sus servicios, precios, horarios, capacidad, empleados y reglas de reserva), operario (consulta la agenda y actualiza el estado de los servicios que atiende) y cliente (consulta servicios y gestiona sus propias reservas). Un rol no puede ejecutar operaciones de otro. Origen: contexto 2.3 y 3.3.
- BR-005. Registrar un lavadero, generar un código, anular un código y desvincular un operario requieren confirmación explícita. Antes de confirmar, el bot muestra un resumen con los datos de la operación: los cuatro datos ingresados (registrar lavadero), el nombre del lavadero (generar código), el código elegido (anular) o el nombre del operario y del lavadero (desvincular). Si el usuario no confirma o cancela, la operación no se ejecuta. Origen: contexto 3.3, DEC-002, DEC-008.
- BR-006. Se registra fecha, hora y responsable de cada registro de usuario, aceptación del aviso (con su versión), registro de lavadero, generación, uso y anulación de código, vinculación y desvinculación. Origen: contexto 3.3, DEC-020.
- BR-007. Un usuario no puede tener dos vinculaciones activas en el mismo lavadero ni dos asociaciones de cliente con el mismo lavadero. Origen: contexto 3.3, DEC-003.
- BR-008. Cualquier usuario registrado puede registrar un lavadero, sin aprobación previa, y queda como su administrador. No existe un administrador de plataforma. Origen: DEC-001.
- BR-009. Un usuario puede tener roles en varios lavaderos, con un solo rol de trabajo (administrador u operario) por lavadero, y puede ser cliente de varios lavaderos a la vez, conservando sus asociaciones anteriores. Trabaja siempre con un lavadero y un rol elegidos, que el backend guarda y valida. Una operación propia de un rol en un lavadero se rechaza si ese lavadero y ese rol no son los elegidos, aunque el usuario tenga ese rol (por ejemplo, el administrador de A con el rol cliente de A elegido no puede generar códigos de A hasta que elija el rol administrador de A). Origen: contexto 3.2, DEC-003, DEC-013, DEC-015.
- BR-010. Un operario se vincula solo con un código de invitación generado por el administrador del lavadero. El código es aleatorio, de 8 caracteres y de un solo uso. Vence exactamente a las 24 horas de generado: a partir de ese instante se rechaza y aparece como Vencido. Un código usado, anulado o vencido no sirve para vincularse. Origen: DEC-002, DEC-017.
- BR-011. Cada lavadero tiene exactamente un administrador, el usuario que lo registró. No existe operación para vincular a otro administrador ni para transferir la administración. La desvinculación con el administrador como objetivo se rechaza, venga de quien venga, y el administrador no puede vincularse como operario de su propio lavadero. Origen: DEC-003, DEC-007.
- BR-012. Datos del lavadero:
  - Son obligatorios el nombre, la dirección, la ciudad y el teléfono de contacto. Un valor vacío o con solo espacios cuenta como faltante.
  - El nombre y la dirección tienen máximo 100 caracteres. La ciudad no tiene límite definido (OPEN-Q-014, no crítica).
  - El teléfono tiene solo dígitos, exactamente 10.
  - No se permite registrar un lavadero cuyo nombre, dirección y ciudad coincidan con los de otro ya registrado.
  - Para comparar no se distinguen mayúsculas de minúsculas, no se tienen en cuenta las tildes (á, é, í, ó, ú) y no se tienen en cuenta los espacios repetidos, al inicio o al final, ni los espacios alrededor de "#", "-" y ".".
  - La ñ es distinta de la n.
  - No se reconocen abreviaturas: "Cl." y "Calle" son distintos.
  Origen: DEC-006, DEC-011, DEC-012, DEC-018, DEC-021.
- BR-013. Solo el administrador de un lavadero, con ese lavadero y el rol administrador elegidos, puede generar, consultar y anular códigos, ver y desvincular operarios y ver el enlace de ese lavadero. Origen: contexto 2.3 y 3.2, DEC-007, DEC-015.
- BR-014. El mensaje de rechazo por falta de permisos indica que el usuario no tiene permiso para esa operación. No incluye el nombre ni otros datos de otro lavadero o de otros usuarios. En el caso de BR-009, indica además que la operación requiere elegir el rol administrador. Origen: contexto 3.3, DEC-015.
- BR-015. El operario ve, de las reservas de su lavadero, el nombre del cliente, el tipo de vehículo, el servicio y la hora; el teléfono del cliente solo lo ve el administrador; el operario nunca ve datos de clientes de otro lavadero. Es una regla heredada por SPEC-004 y se verifica allí. Origen: DEC-010.
- BR-016. Solo los lavaderos en estado Activo aparecen en la lista para clientes y admiten nuevas asociaciones de clientes, también cuando el cliente entra con el enlace o código del lavadero. Origen: DEC-004, DEC-009.
- BR-017. No se guarda ningún dato de la persona antes de que acepte el aviso de tratamiento de datos; mientras no lo acepte, o si lo rechaza, no se crea el usuario ni se ejecuta ninguna operación. Al aceptarlo se guarda la fecha y hora de aceptación y la versión del aviso. Origen: DEC-005, DEC-020.
- BR-018. Permisos por operación, con un lavadero A como ejemplo:
  - Registrar un lavadero: permitido a todo usuario registrado, tenga o no rol y sin importar su lavadero y rol elegidos. Una persona sin registrar recibe primero el aviso de BR-017.
  - Generar código, consultar códigos, anular código, ver operarios, desvincular operario y ver el enlace de A: permitidos solo al administrador de A con A y el rol administrador elegidos. Se rechazan para la persona sin rol, el cliente de A, el operario de A, cualquier usuario sin rol de administrador en A (incluido el administrador u operario de otro lavadero) y el administrador de A con otro rol o lavadero elegido. Una persona sin registrar recibe primero el aviso de BR-017.
  - Ingresar un código de A: permitido a todo usuario registrado sin rol de trabajo en A (persona sin rol, cliente de A, usuarios con roles en otros lavaderos), sin importar su lavadero y rol elegidos. Se rechaza para el operario de A y el administrador de A. Una persona sin registrar recibe primero el aviso de BR-017.
  - Asociarse como cliente a A: permitido a todo usuario registrado si A está en estado Activo, incluidos el operario y el administrador de A, sin importar su lavadero y rol elegidos. Se rechaza si A está En configuración o si el enlace o código no corresponde a ningún lavadero. Una persona sin registrar recibe primero el aviso de BR-017.
  - Elegir lavadero y rol: cada usuario solo entre sus propias vinculaciones y asociaciones.
  Origen: contexto 3.2 y 3.3, DEC-001 a DEC-004, DEC-007, DEC-009, DEC-015, DEC-016.
- BR-019. Opciones que el bot muestra según el lavadero y rol elegidos. El bot indica siempre cuáles son el lavadero y el rol elegidos.
  - Persona sin rol: asociarse a un lavadero como cliente, registrar un lavadero e ingresar un código de invitación.
  - Cliente: asociarse a otro lavadero, registrar un lavadero e ingresar un código de invitación. Las opciones de reservas se agregan en SPEC-003 y SPEC-004.
  - Operario: asociarse a un lavadero como cliente, registrar un lavadero e ingresar un código de invitación. Las opciones de agenda se agregan en SPEC-004.
  - Administrador: generar código, consultar códigos, anular código, ver operarios, desvincular operario, ver el enlace del lavadero, asociarse a un lavadero como cliente, registrar un lavadero e ingresar un código de invitación de otro lavadero. Las opciones de configuración se agregan en SPEC-002.
  - Con más de una opción de lavadero y rol: además, cambiar de lavadero o rol.
  - Ningún rol tiene una opción para consultar el registro de trazabilidad.
  Origen: BR-018, DEC-003, DEC-016, DEC-019.
- BR-020. Cuando un operario se desvincula, lo que registró antes se conserva con su nombre como responsable. Como en esta SPEC el operario todavía no registra nada, se verifica en SPEC-004, que también define si se muestra el nombre vigente o el nombre que tenía al momento del registro. Origen: DEC-008.
- BR-021. Un formulario conversacional de esta SPEC se considera abandonado cuando pasan 30 minutos sin que la persona responda al último mensaje del bot en ese formulario. Se descarta como si se hubiera cancelado, sin guardar datos parciales, y una respuesta posterior no lo continúa. Origen: DEC-020.
- BR-022. El teléfono opcional del usuario tiene solo dígitos, exactamente 10. Si no cumple, se rechaza indicando el formato esperado y la persona puede escribirlo de nuevo u omitirlo. Origen: DEC-005, DEC-021.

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
  - Activa: se crea al confirmar el registro del lavadero (RF-005). No tiene transiciones (BR-011).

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
9. El administrador, con su lavadero y el rol administrador elegidos, pide generar un código; el backend verifica sus permisos (RF-010, BR-013, BR-018).
10. El sistema muestra el resumen, pide confirmación, genera el código aleatorio de 8 caracteres y registra fecha, hora y administrador. Luego le muestra el código con su hora de vencimiento, 24 horas después (RF-007, RF-013).
11. La persona que será operario hace /start (pasos 1 y 2 si no estaba registrada) e ingresa el código.
12. El sistema verifica que el código esté Pendiente y no haya vencido, y que el usuario no tenga ya un rol de trabajo en ese lavadero. Le asigna el rol de operario solo en ese lavadero y marca el código como Usado (RF-008, BR-007, BR-010).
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
- E2. Un dato del lavadero falta, tiene solo espacios, excede 100 caracteres (nombre o dirección) o el teléfono no tiene exactamente 10 dígitos: el sistema indica el dato con problema y la regla que no cumple, y lo vuelve a pedir (RF-006, BR-012).
- E3. Lavadero duplicado según BR-012: el sistema rechaza el registro y explica el motivo sin mostrar datos del otro lavadero (RF-006, BR-014).
- E4. Operación no autorizada: el sistema rechaza, no hace cambios y muestra el mensaje de BR-014 (RF-010).
- E5. Código inexistente, Usado, Anulado o Vencido: el sistema rechaza y no asigna el rol (BR-010).
- E6. Usuario con rol de trabajo en el lavadero ingresa un código de ese lavadero: el sistema informa que ya tiene un rol en ese lavadero, no crea una vinculación y el código sigue Pendiente (BR-007, BR-011).
- E7. La persona no acepta el aviso: no se guarda ningún dato, no se crea el usuario y el bot le informa que sin aceptarlo no puede usar el servicio (BR-017).
- E8. Un cliente entra con el enlace o código de un lavadero En configuración: el sistema le informa que el lavadero no está disponible y no lo asocia (BR-016).
- E9. Un enlace o código de lavadero no corresponde a ningún lavadero: el sistema informa que el enlace o código no es válido, sin mostrar otros lavaderos (RF-004, BR-014).
- E10. Un formulario lleva 30 minutos sin respuesta: se descarta sin guardar datos parciales (BR-021).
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
- CL-027. El aviso al administrador de una vinculación no se puede entregar: la vinculación se mantiene y aparece en la lista de operarios. Origen: flujo principal pasos 12 y 13, RF-012; reintento pendiente de OPEN-Q-015 (no crítica).
- CL-028. Una persona sin registrar intenta registrar un lavadero, ingresar un código o asociarse con un enlace: se le muestra el aviso y no se ejecuta la operación ni se guarda nada. Origen: DEC-005, DEC-020.
- CL-029. Un operario desvinculado ingresa un código nuevo y Pendiente del mismo lavadero: queda con una vinculación nueva Activa y la anterior sigue Desvinculada. Origen: DEC-002, DEC-008.
- CL-030. El administrador u operario del lavadero A registra el lavadero B: queda como administrador de B y sus roles en A no cambian. Origen: DEC-001, DEC-003.
- CL-031. El administrador opera sobre su lavadero en estado En configuración: se permite, porque ese estado solo limita a los clientes. Origen: DEC-009.
- CL-032. El nombre o la dirección del lavadero tienen 101 caracteres o solo espacios: se rechaza; con 100 caracteres se acepta. Origen: DEC-021.
- CL-033. Un lavadero se llama "Lavadero La Peña" y otro intenta registrarse como "Lavadero La Pena" con la misma dirección y ciudad: no es duplicado, porque la ñ es distinta de la n. Origen: DEC-021.
- CL-034. El teléfono opcional del usuario no tiene exactamente 10 dígitos: se rechaza indicando el formato y la persona puede escribirlo de nuevo u omitirlo. Origen: DEC-021.
- CL-035. Un operario del lavadero A o el administrador del lavadero B envían al backend la desvinculación del administrador de A: se rechaza y el administrador de A sigue Activo. Origen: DEC-007, contexto 3.2.

### 11. Criterios de aceptación
- AC-001. Dado una cuenta de Telegram que nunca ha usado el bot, cuando envía /start y acepta el aviso de tratamiento de datos, entonces el sistema crea exactamente un usuario asociado a esa cuenta, registra la fecha y le muestra un mensaje de bienvenida.
- AC-002. Dado un usuario registrado cuyo único rol es operario del lavadero A, cuando envía /start de nuevo, entonces el sistema no crea otro usuario, conserva su rol, indica que trabaja como operario en A y muestra exactamente las opciones de operario de BR-019, sin opciones de administrador.
- AC-003. Dado una cuenta de Telegram no registrada, cuando llegan al mismo tiempo dos aceptaciones del aviso desde esa cuenta, entonces existe exactamente un usuario para esa cuenta.
- AC-004. Dado un usuario registrado que cambió su nombre o alias en Telegram, cuando vuelve a usar el bot, entonces el sistema lo reconoce como el mismo usuario, conserva sus roles y guarda el nombre nuevo.
- AC-005. Dado una persona nueva que ve el aviso, cuando lo acepta el 2026-11-20 a las 09:00, entonces se guardan solo su identificador, nombre y alias de Telegram, la fecha y hora de aceptación (2026-11-20 09:00) y la versión 1 del aviso.
- AC-006. Dado el lavadero A en estado Activo, cuando un usuario registrado entra con el enlace o código del lavadero A, entonces queda asociado como cliente del lavadero A y no obtiene permisos de administrador ni de operario.
- AC-007. Dado un usuario registrado sin ningún rol, cuando ingresa el nombre "Lavadero El Sol", la dirección "Calle 10 # 5-20", la ciudad "Manizales" y el teléfono "3001234567" y confirma, entonces el sistema crea el lavadero en estado En configuración, deja a ese usuario como su único administrador y registra fecha, hora y responsable.
- AC-008. Dado un usuario en medio del registro de un lavadero, cuando cancela o responde que no confirma el resumen, entonces el sistema no crea el lavadero, no guarda datos parciales e informa que la operación se canceló.
- AC-009. Dado un usuario que confirma el registro de un lavadero, cuando su confirmación llega dos veces al mismo tiempo, entonces existe un solo lavadero creado.
- AC-010. Dado un lavadero registrado como "Lavadero El Sol", "Calle 10 # 5-20", "Manizales", cuando otro usuario intenta registrar "  lavadero  el sól ", "CALLE 10#5 - 20", "manizales", entonces el sistema rechaza el registro por duplicado y explica el motivo sin mostrar datos del lavadero existente.
- AC-011. Dado un usuario registrando un lavadero, cuando deja un dato obligatorio vacío o con solo espacios, entonces el sistema indica cuál dato falta y no avanza a la confirmación. Ejemplos: a) nombre vacío; b) dirección "   "; c) ciudad vacía; d) teléfono vacío.
- AC-012. Dado el administrador del lavadero A con A y el rol administrador elegidos, cuando confirma la generación de un código el 2026-11-20 a las 10:00, entonces el sistema genera un código Pendiente aleatorio de 8 caracteres para A, le muestra el código con vencimiento el 2026-11-21 a las 10:00 y registra fecha, hora y administrador.
- AC-013. Dado un código Pendiente del lavadero A que no ha vencido, cuando un usuario registrado sin rol de trabajo en A lo ingresa, entonces el usuario queda con rol de operario solo en el lavadero A y el código queda Usado.
- AC-014. Dado un código Pendiente del lavadero A que no ha vencido, cuando dos usuarios lo ingresan al mismo tiempo, entonces solo uno queda como operario de A, el código queda Usado y el otro usuario recibe un mensaje de código no válido.
- AC-015. Dado un usuario que ya es operario activo del lavadero A, cuando ingresa otro código Pendiente del lavadero A, entonces el sistema no crea una vinculación duplicada, informa que ya está vinculado y el código sigue Pendiente.
- AC-016. Dado el lavadero A con administrador Ana, cuando un usuario sin permiso pide generar un código para A, entonces el sistema lo rechaza con el mensaje de BR-014 y no crea ningún código. Ejemplos: a) persona sin rol; b) cliente de A con el rol cliente de A elegido; c) operario de A con el rol operario de A elegido; d) Ana con el rol cliente de A elegido.
- AC-017. Dado el administrador del lavadero A, sin rol en el lavadero B, y el lavadero B con la operaria Carla y el código Pendiente Z, cuando envía directamente al backend una operación sobre B, entonces el backend la rechaza, B no cambia y el mensaje no incluye el nombre ni datos de B. Ejemplos: a) generar código para B; b) anular Z; c) desvincular a Carla; d) ver operarios de B; e) consultar códigos de B; f) ver el enlace de B.
- AC-018. Dado el lavadero A con los operarios Ana y Beto y el lavadero B con la operaria Carla, cuando el administrador de A consulta los operarios de A, entonces ve a Ana y a Beto y no ve a Carla.
- AC-019. Dado Beto, operario activo del lavadero A, cuando el administrador de A lo desvincula y confirma, entonces la vinculación de Beto queda Desvinculada con fecha, hora y responsable, y la siguiente operación de operario de Beto en A es rechazada.
- AC-020. Dado el administrador del lavadero A, cuando envía directamente al backend una desvinculación con él mismo como objetivo, entonces el sistema la rechaza y su vinculación de administrador sigue Activa.
- AC-021. Dado un usuario que es administrador y cliente del lavadero A y tiene elegido el rol cliente en A, cuando pide generar un código para A, entonces el sistema lo rechaza, indica que la operación requiere elegir el rol administrador y no crea ningún código.
- AC-022. Dado el administrador del lavadero A con dos operarios activos y uno desvinculado, cuando consulta la lista de operarios, entonces ve los tres con su estado de vinculación (Activa o Desvinculada).
- AC-023. Dado una vinculación completada con un código generado por el administrador de A el 2026-11-20 a las 10:00 y usado por Beto a las 11:00, cuando se revisa técnicamente el registro de trazabilidad, entonces aparecen la generación (10:00, administrador de A) y el uso con la vinculación (11:00, Beto).
- AC-024. Dado un operario del lavadero A con el rol operario de A elegido, cuando pide ver los operarios de A, entonces el sistema lo rechaza con un mensaje que indica que no tiene permiso para esa operación y que no contiene nombres de operarios ni datos de otros lavaderos.
- AC-025. Dado un usuario que ingresó nombre, dirección, ciudad y teléfono válidos para un lavadero, cuando el bot pide la confirmación, entonces el resumen muestra esos cuatro datos y todavía no existe el lavadero.
- AC-026. Dado el lavadero A en estado Activo y el lavadero B en estado En configuración, cuando un usuario sin enlace pide la lista de lavaderos, entonces ve el lavadero A y no ve el lavadero B.
- AC-027. Se verifica en SPEC-004. Dado un operario del lavadero A, cuando consulta las reservas de su lavadero, entonces ve el nombre del cliente, el tipo de vehículo, el servicio y la hora, no ve el teléfono del cliente y no ve datos de clientes de otros lavaderos.
- AC-028. Dado el administrador del lavadero A y un código Pendiente del lavadero A, cuando el administrador ingresa ese código, entonces el sistema lo rechaza, no le asigna el rol de operario y el código sigue Pendiente.
- AC-029. Dado un código del lavadero A generado el 2026-11-20 a las 10:00:00 y nunca usado, cuando un usuario lo ingresa el 2026-11-21 a las 10:00:00, entonces el sistema lo rechaza, no asigna ningún rol y el código está Vencido.
- AC-030. Dado el lavadero B en estado En configuración, cuando un usuario entra con el enlace o código del lavadero B, entonces no queda asociado como cliente y el bot le informa que el lavadero no está disponible.
- AC-031. Dado una persona que envía /start por primera vez, cuando no acepta el aviso de tratamiento de datos, entonces no se guarda ningún dato, no se crea el usuario y el bot le informa que sin aceptarlo no puede usar el servicio.
- AC-032. Dado el administrador del lavadero A con A y el rol administrador elegidos, cuando pide el enlace o código de su lavadero para clientes, entonces el bot se lo muestra.
- AC-033. Dado un código Pendiente del lavadero A, cuando el administrador de A lo anula y confirma, entonces el código queda Anulado con fecha, hora y responsable, y si un usuario lo ingresa después, el sistema lo rechaza.
- AC-034. Dado un cliente asociado a los lavaderos A y C, con A elegido, cuando elige trabajar con C, entonces el bot indica que trabaja como cliente en C y las asociaciones con A y con C siguen existiendo.
- AC-035. Dado un usuario registrando un lavadero, cuando ingresa un teléfono con una cantidad de dígitos distinta de 10, entonces el sistema lo rechaza indicando que debe tener solo dígitos, exactamente 10, y no avanza a la confirmación. Ejemplos: a) "300123456" (9 dígitos); b) "30012345678" (11 dígitos).
- AC-036. Limitación aceptada (DEC-018). Dado un lavadero registrado como "Lavadero El Sol", "Calle 10 # 5-20", "Manizales", cuando otro usuario registra "Lavadero El Sol", "Cl. 10 # 5-20", "Manizales", entonces el sistema no lo considera duplicado y permite el registro.
- AC-037. Dado una cuenta que envía /start por primera vez, cuando el bot muestra el aviso, entonces el texto coincide exactamente con el texto de DEC-020 y corresponde a la versión 1.
- AC-038. Dado una persona que acaba de aceptar el aviso, cuando el bot le pide el teléfono opcional y ella lo omite, entonces el registro se completa sin teléfono.
- AC-039. Dado una persona que acaba de aceptar el aviso, cuando escribe el teléfono "3001234567", entonces el sistema lo guarda.
- AC-040. Dado una persona que acaba de aceptar el aviso, cuando escribe el teléfono "300 123 4567", entonces el sistema lo rechaza indicando que debe tener solo dígitos, exactamente 10, no lo guarda y le permite escribirlo de nuevo u omitirlo.
- AC-041. Dado un código Pendiente del lavadero A que no ha vencido, cuando Beto lo ingresa y queda vinculado, entonces el administrador de A recibe un aviso con el nombre de Beto.
- AC-042. Dado el administrador de A que pidió generar un código y ve el resumen con el nombre del lavadero A, cuando responde que no confirma o cancela, entonces no se genera ningún código.
- AC-043. Dado el administrador de A que eligió anular el código Pendiente X y ve el resumen con el código X, cuando responde que no confirma o cancela, entonces X sigue Pendiente.
- AC-044. Dado el administrador de A que eligió desvincular a Beto y ve el resumen con el nombre de Beto y del lavadero A, cuando responde que no confirma o cancela, entonces la vinculación de Beto sigue Activa.
- AC-045. Dado un usuario que eligió ingresar un código de invitación, cuando cancela antes de enviarlo, entonces no se crea ninguna vinculación y los códigos del lavadero no cambian.
- AC-046. Dado un código del lavadero A generado el 2026-11-20 a las 10:00:00, cuando un usuario sin rol de trabajo en A lo ingresa el 2026-11-21 a las 09:59:59, entonces queda como operario de A y el código queda Usado.
- AC-047. Dado un código del lavadero A generado el 2026-11-20 a las 10:00:00 y nunca usado, cuando un usuario lo ingresa el 2026-11-21 a las 10:01, entonces el sistema lo rechaza y no asigna ningún rol.
- AC-048. Dado un código del lavadero A generado el 2026-11-20 a las 10:00:00 que nadie ha intentado usar, cuando el administrador de A consulta sus códigos el 2026-11-21 a las 10:00:00, entonces el código aparece como Vencido.
- AC-049. Dado un usuario registrando un lavadero, cuando ingresa un teléfono con caracteres distintos de dígitos, entonces el sistema lo rechaza indicando que debe tener solo dígitos, exactamente 10. Ejemplos: a) "300 123 4567"; b) "300-123-4567"; c) "+573001234567"; d) "300123456A".
- AC-050. Dado que no existe ningún lavadero "Lavadero El Sol" en "Calle 10 # 5-20", "Manizales", cuando dos usuarios distintos confirman al mismo tiempo el registro de "Lavadero El Sol", "Calle 10 # 5-20", "Manizales" y de "LAVADERO EL SOL", "calle 10  # 5-20", "Manizales", entonces se crea un solo lavadero y el otro usuario recibe el rechazo por duplicado.
- AC-051. Limitación aceptada (DEC-018). Dado un lavadero registrado como "Lavadero El Sol", "Calle 10 # 5-20", "Manizales", cuando otro usuario registra "Lavadero El Sol", "Calle 10 5-20", "Manizales", entonces el sistema no lo considera duplicado y permite el registro.
- AC-052. Dado un lavadero registrado como "Lavadero El Sol", "Calle 10 # 5-20", "Manizales", cuando otro usuario registra "Lavadero El Sol", "Calle 10 # 5-20", "Pereira", entonces el sistema permite el registro.
- AC-053. Dado un usuario registrando un lavadero, cuando ingresa un nombre o una dirección según el ejemplo, entonces el sistema actúa así. Ejemplos: a) nombre de 101 caracteres: rechazo indicando el máximo de 100; b) dirección de 101 caracteres: rechazo indicando el máximo de 100; c) nombre de 100 caracteres: aceptado.
- AC-054. Dado un lavadero registrado como "Lavadero La Peña", "Calle 10 # 5-20", "Manizales", cuando otro usuario registra "Lavadero La Pena", "Calle 10 # 5-20", "Manizales", entonces el sistema permite el registro.
- AC-055. Dado que no existe ningún lavadero con el enlace o código "LAV-NOEXISTE", cuando un usuario entra con ese enlace o código, entonces no queda asociado y el bot informa que el enlace o código no es válido, sin mostrar otros lavaderos.
- AC-056. Dado un cliente ya asociado al lavadero A en estado Activo, cuando vuelve a entrar con el enlace de A, entonces sigue teniendo una sola asociación con A y el bot le informa que ya está asociado; y dado un usuario no asociado a A, cuando llegan al mismo tiempo dos solicitudes suyas de asociarse a A, entonces queda una sola asociación.
- AC-057. Dado que no existe ningún código "ABCD1234", cuando un usuario lo ingresa, entonces el sistema lo rechaza como código no válido y no asigna ningún rol.
- AC-058. Dado el administrador del lavadero A, cuando intenta anular un código que no está Pendiente, entonces el sistema lo rechaza y el código conserva su estado. Ejemplos: a) código Usado; b) código Anulado; c) código Vencido.
- AC-059. Dado un registro de lavadero en curso en el que el bot pidió la dirección a las 10:00, cuando la persona no responde hasta las 10:30, entonces el formulario se descarta sin crear el lavadero ni guardar datos parciales, y una respuesta enviada a las 10:31 no continúa ese formulario.
- AC-060. Dado una persona sin registrar, cuando intenta una operación, entonces el bot le muestra el aviso, no ejecuta la operación y no guarda ningún dato. Ejemplos: a) registrar un lavadero; b) ingresar un código Pendiente del lavadero A, que sigue Pendiente; c) entrar con el enlace del lavadero A en estado Activo, sin quedar asociada.
- AC-061. Dado Beto, operario desvinculado del lavadero A, cuando ingresa un código nuevo Pendiente de A que no ha vencido, entonces queda con una vinculación nueva Activa en A y su vinculación anterior sigue Desvinculada.
- AC-062. Dado un usuario administrador del lavadero A, cuando registra y confirma el lavadero B con datos válidos y no duplicados, entonces queda como administrador de B, B queda En configuración y su vinculación de administrador en A sigue Activa.
- AC-063. Dado el lavadero A en estado En configuración y su administrador con A y el rol administrador elegidos, cuando confirma la generación de un código, entonces el sistema genera el código Pendiente para A.
- AC-064. Dado el lavadero A con administradora Ana y el código Pendiente X, cuando un usuario sin permiso pide anular X, entonces el sistema lo rechaza con el mensaje de BR-014 y X sigue Pendiente. Ejemplos: a) persona sin rol; b) cliente de A; c) operario de A; d) Ana con el rol cliente de A elegido.
- AC-065. Dado el lavadero A con administradora Ana y Beto como operario activo, cuando un usuario sin permiso pide desvincular a Beto, entonces el sistema lo rechaza con el mensaje de BR-014 y Beto sigue Activo. Ejemplos: a) persona sin rol; b) cliente de A; c) operario de A; d) Ana con el rol cliente de A elegido.
- AC-066. Dado el lavadero A con administradora Ana y operarios vinculados, cuando un usuario sin permiso pide ver los operarios de A, entonces el sistema lo rechaza con el mensaje de BR-014 y no muestra ningún operario. Ejemplos: a) persona sin rol; b) cliente de A; c) operario de A; d) Ana con el rol cliente de A elegido.
- AC-067. Dado el lavadero A con administradora Ana y códigos generados, cuando un usuario sin permiso pide consultar los códigos de A, entonces el sistema lo rechaza con el mensaje de BR-014 y no muestra ningún código. Ejemplos: a) persona sin rol; b) cliente de A; c) operario de A; d) Ana con el rol cliente de A elegido.
- AC-068. Dado el lavadero A con los códigos X (Pendiente), Y (Usado), W (Anulado) y V (Vencido), y el lavadero B con el código Z, cuando el administrador de A consulta sus códigos, entonces ve X, Y, W y V con su estado y su hora de vencimiento, y no ve Z.
- AC-069. Dado el lavadero A con administradora Ana, cuando un usuario sin permiso pide el enlace o código de A para clientes, entonces el sistema lo rechaza con el mensaje de BR-014 y no entrega el enlace ni el código. Ejemplos: a) persona sin rol; b) cliente de A; c) operario de A; d) Ana con el rol cliente de A elegido.
- AC-070. Dado el lavadero B con la operaria Carla y un usuario con rol solo en el lavadero A, cuando envía directamente al backend una operación sobre B, entonces el backend la rechaza, B no cambia y el mensaje no incluye datos de B. Ejemplos: a) operario de A pide ver los operarios de B; b) cliente de A pide generar un código para B; c) operario de A pide desvincular a Carla.
- AC-071. Dado Ana, administradora del lavadero A, cuando otro usuario envía al backend la desvinculación de Ana, entonces el sistema la rechaza y la vinculación de Ana sigue Activa. Ejemplos: a) Beto, operario de A; b) el administrador del lavadero B.
- AC-072. Se verifica en SPEC-004. Dado un operario del lavadero A que registró cambios de estado de servicios, cuando el administrador lo desvincula, entonces esos registros conservan al operario como responsable.
- AC-073. Dado un código Pendiente del lavadero A y un aviso al administrador que no se puede entregar, cuando Beto ingresa el código, entonces Beto queda como operario de A, el código queda Usado y Beto aparece Activo en la lista de operarios de A.
- AC-074. Dado Beto, operario del lavadero A en estado Activo, cuando entra con el enlace de A, entonces queda asociado como cliente de A y su vinculación de operario sigue Activa.
- AC-075. Dado un cliente del lavadero A sin rol de trabajo en A, cuando ingresa un código Pendiente de A que no ha vencido, entonces queda como operario de A y conserva su asociación de cliente con A.
- AC-076. Dado un usuario que es administrador y cliente del lavadero A y tiene elegido el rol cliente en A, cuando elige el rol administrador en A y luego pide y confirma generar un código, entonces el sistema genera el código Pendiente para A.
- AC-077. Dado un registro de lavadero en curso en el que el bot pidió la dirección a las 10:00, cuando la persona responde a las 10:29, entonces el formulario continúa con el siguiente dato.
- AC-078. Dado una persona nueva a la que se le mostró el aviso, cuando todavía no lo ha aceptado ni rechazado, entonces no existe ningún dato guardado de ella.

### 12. Dependencias
- Identificación de la cuenta por Telegram (servicio externo, contexto 2.3).
- Activación del lavadero y sus condiciones mínimas: configuración del lavadero (SPEC-002), según DEC-009.
- SPEC-002 a SPEC-006 dependen de esta SPEC para identificar usuarios y verificar roles, lavaderos y elección de trabajo (contexto 4).
- SPEC-004 hereda BR-015 y BR-020 y verifica AC-027 y AC-072.

### 13. Restricciones
- Telegram es la interfaz principal; no se usa Mini App en esta SPEC (contexto 3.1 y 3.9).
- La autorización, las validaciones y la elección de trabajo se verifican en el backend; el bot no toma decisiones de control (contexto 3.2).
- Separación de la información por lavadero y protección de datos personales (contexto 3.3).
- Entrega el 3 de diciembre de 2026 con unos 10 días hábiles; identificación y roles es prioridad alta (contexto 3.8).
- Demostración en entorno local o de prueba con datos ficticios (contexto 3.8).

Limitaciones conocidas aceptadas por el estudiante (DEC-018):
- No se reconocen abreviaturas ni variantes de escritura en nombre, dirección o ciudad ("Cl." y "Calle", "Cra." y "Carrera"), así que el mismo negocio podría registrarse dos veces (AC-036).
- Omitir un símbolo de la dirección cuenta como diferencia ("Calle 10 5-20" y "Calle 10 # 5-20"), aunque los espacios alrededor de "#", "-" y "." se ignoran (AC-051).
- No hay recurso ante un registro indebido: si alguien registra el nombre, la dirección y la ciudad de otro negocio, el dueño real no puede registrarlo ni recuperarlo, porque no hay administrador de plataforma (DEC-001) ni transferencia (DEC-007).

### 14. Fuera de alcance
- Varios administradores por lavadero y transferencia de la administración (DEC-007).
- Administrador de toda la plataforma y aprobación previa de lavaderos (DEC-001).
- Límite de intentos fallidos al ingresar códigos de invitación (DEC-017).
- Consulta del registro de trazabilidad desde el bot (DEC-019).
- Solicitud de borrado de los datos personales (DEC-020).
- Reconocimiento de abreviaturas o variantes de escritura al detectar duplicados (DEC-011, DEC-018).
- La operación de activar el lavadero y sus condiciones mínimas: SPEC-002 (DEC-009).
- Reasignación de reservas de un operario desvinculado y la forma de mostrar al responsable de lo que registró (nombre vigente o histórico): SPEC-004 (DEC-008, BR-020).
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
- OPEN-Q-014: Pendiente (no crítica).
- OPEN-Q-015: Pendiente (no crítica).

### 16. Trazabilidad
- HU-001: RF-001, RF-002, RF-003, RF-013, RF-014; BR-001, BR-006, BR-017, BR-019, BR-022; RNF-002, RNF-004, RNF-005; AC-001, AC-002, AC-003, AC-004, AC-005, AC-031, AC-037, AC-038, AC-039, AC-040, AC-060, AC-078; CL-001, CL-002, CL-012, CL-017, CL-028, CL-034.
- HU-002: RF-004, RF-016; BR-007, BR-016, BR-018; RNF-004; AC-006, AC-026, AC-030, AC-055, AC-056, AC-074; CL-016, CL-021, CL-023.
- HU-003: RF-005, RF-006, RF-013, RF-014, RF-016; BR-005, BR-006, BR-008, BR-012, BR-021; RNF-003, RNF-004; AC-007, AC-008, AC-009, AC-010, AC-011, AC-025, AC-035, AC-036, AC-049, AC-050, AC-051, AC-052, AC-053, AC-054, AC-059, AC-062, AC-077; CL-008, CL-009, CL-010, CL-018, CL-019, CL-020, CL-022, CL-026, CL-030, CL-032, CL-033.
- HU-004: RF-007, RF-013, RF-018, RF-019; BR-005, BR-006, BR-010; RNF-003, RNF-005; AC-012, AC-029, AC-033, AC-042, AC-043, AC-046, AC-047, AC-048, AC-058, AC-063, AC-068; CL-015, CL-025, CL-031.
- HU-005: RF-008, RF-014; BR-007, BR-009, BR-010, BR-011; RNF-004; AC-013, AC-014, AC-015, AC-028, AC-045, AC-057, AC-061, AC-075; CL-006, CL-007, CL-014, CL-024, CL-029.
- HU-006: RF-009, RF-012; BR-005, BR-011, BR-020; RNF-003; AC-019, AC-020, AC-022, AC-044, AC-071, AC-072; CL-005, CL-011, CL-035.
- HU-007: RF-010; BR-002, BR-004, BR-013, BR-014, BR-018; RNF-001; AC-016, AC-024, AC-064, AC-065, AC-066, AC-067, AC-069; CL-003.
- HU-008: RF-011; BR-009; RNF-001; AC-021, AC-076; CL-013.
- HU-009: RF-010, RF-012; BR-002, BR-003, BR-014; RNF-001, RNF-002; AC-017, AC-018, AC-070; CL-004.
- HU-010: RF-015; AC-041, AC-073; CL-027.
- HU-011: RF-017; BR-013; AC-032, AC-069.
- HU-012: RF-004, RF-011; BR-009; AC-034.
- Sin HU en esta SPEC (regla heredada por SPEC-004): BR-015 con AC-027.
- RF-001: verificado por AC-001, AC-031, AC-037, AC-078.
- RF-002: verificado por AC-002.
- RF-003: verificado por AC-004, AC-005, AC-038, AC-039, AC-040.
- RF-004: verificado por AC-006, AC-034, AC-055, AC-056, AC-074.
- RF-005: verificado por AC-007, AC-062.
- RF-006: verificado por AC-009, AC-010, AC-011, AC-035, AC-036, AC-049, AC-050, AC-051, AC-052, AC-053, AC-054.
- RF-007: verificado por AC-012, AC-063.
- RF-008: verificado por AC-013, AC-046, AC-061, AC-075.
- RF-009: verificado por AC-019.
- RF-010: verificado por AC-016, AC-017, AC-024, AC-064, AC-065, AC-066, AC-067, AC-069, AC-070.
- RF-011: verificado por AC-021, AC-034, AC-076.
- RF-012: verificado por AC-018, AC-022.
- RF-013: verificado por AC-001, AC-005, AC-007, AC-012, AC-019, AC-023, AC-033.
- RF-014: verificado por AC-008, AC-045, AC-059, AC-077.
- RF-015: verificado por AC-041, AC-073.
- RF-016: verificado por AC-007, AC-026, AC-030.
- RF-017: verificado por AC-032.
- RF-018: verificado por AC-033, AC-058.
- RF-019: verificado por AC-048, AC-068.
- RNF-001: verificado por AC-017, AC-070.
- RNF-002: verificado por AC-018, AC-031, AC-078.
- RNF-003: verificado por AC-025, AC-042, AC-043, AC-044.
- RNF-004: verificado por AC-003, AC-009, AC-014, AC-050, AC-056.
- RNF-005: verificado por AC-023.
- BR-001: verificado por AC-001, AC-004.
- BR-002: verificado por AC-017.
- BR-003: verificado por AC-018, AC-070.
- BR-004: verificado por AC-016, AC-065.
- BR-005: verificado por AC-008, AC-025, AC-042, AC-043, AC-044.
- BR-006: verificado por AC-001, AC-005, AC-007, AC-012, AC-019, AC-023, AC-033.
- BR-007: verificado por AC-015, AC-056.
- BR-008: verificado por AC-007, AC-062.
- BR-009: verificado por AC-021, AC-028, AC-034, AC-074, AC-076.
- BR-010: verificado por AC-012, AC-013, AC-029, AC-046, AC-047, AC-048, AC-057.
- BR-011: verificado por AC-020, AC-028, AC-071.
- BR-012: verificado por AC-010, AC-011, AC-035, AC-036, AC-049, AC-051, AC-052, AC-053, AC-054.
- BR-013: verificado por AC-016, AC-064, AC-065, AC-066, AC-067, AC-069.
- BR-014: verificado por AC-017, AC-024, AC-055.
- BR-015: verificado por AC-027 (en SPEC-004).
- BR-016: verificado por AC-026, AC-030.
- BR-017: verificado por AC-005, AC-031, AC-060, AC-078.
- BR-018: verificado por AC-016, AC-060, AC-064, AC-065, AC-066, AC-067, AC-069, AC-074, AC-075.
- BR-019: verificado por AC-002.
- BR-020: verificado por AC-072 (en SPEC-004).
- BR-021: verificado por AC-059, AC-077.
- BR-022: verificado por AC-039, AC-040.
- CL-001: verificado por AC-002.
- CL-002: verificado por AC-003.
- CL-003: verificado por AC-016, AC-065.
- CL-004: verificado por AC-017, AC-070.
- CL-005: verificado por AC-019.
- CL-006: verificado por AC-014.
- CL-007: verificado por AC-015.
- CL-008: verificado por AC-009.
- CL-009: verificado por AC-010.
- CL-010: verificado por AC-008, AC-059.
- CL-011: verificado por AC-020.
- CL-012: verificado por AC-004.
- CL-013: verificado por AC-021, AC-076.
- CL-014: verificado por AC-028.
- CL-015: verificado por AC-029, AC-046, AC-047, AC-048.
- CL-016: verificado por AC-030.
- CL-017: verificado por AC-031.
- CL-018: verificado por AC-036, AC-051.
- CL-019: verificado por AC-035, AC-049.
- CL-020: verificado por AC-050.
- CL-021: verificado por AC-055.
- CL-022: verificado por AC-052.
- CL-023: verificado por AC-056.
- CL-024: verificado por AC-057.
- CL-025: verificado por AC-058.
- CL-026: verificado por AC-059, AC-077.
- CL-027: verificado por AC-073.
- CL-028: verificado por AC-060.
- CL-029: verificado por AC-061.
- CL-030: verificado por AC-062.
- CL-031: verificado por AC-063.
- CL-032: verificado por AC-011, AC-053.
- CL-033: verificado por AC-054.
- CL-034: verificado por AC-040.
- CL-035: verificado por AC-071.

### 17. Historial de cambios
- Versión 0.1: creación a partir de la necesidad.
- Versión 0.2: se registran DEC-001 a DEC-010 (respuestas a OPEN-Q-001 a OPEN-Q-010). DEC-006 y DEC-007 son cambios del estudiante frente a la propuesta del agente: el teléfono del lavadero pasa a ser obligatorio y hay un solo administrador por lavadero. Se reescriben BR-008 a BR-013 y BR-015, RF-001, RF-003 a RF-009, RF-011, RF-012, RF-015 y RF-016, HU-002, HU-004 y HU-005, el flujo principal, los estados, CL-006, CL-009, CL-011 y AC-005 a AC-007, AC-010 a AC-013, AC-016, AC-019 a AC-023, AC-025 a AC-027. RF-009, RF-012 y RF-015 dejan de ser inferidos y quedan respaldados por DEC-008 y DEC-002. Se agregan RF-017, RF-018, BR-016, BR-017, CL-014 a CL-017, AC-028 a AC-034 y los flujos A4 a A6, E7 y E8. Se eliminan las menciones a varios administradores y a vincular administradores. Se agregan OPEN-Q-011 a OPEN-Q-013.
- Versión 1.0: se registran DEC-011 (comparación de duplicados), DEC-012 (teléfono de exactamente 10 dígitos), DEC-013 (el cliente conserva sus asociaciones) y DEC-014 (confirmación de RF-009, RF-012 y RF-015). Se reescriben DEC-004, DEC-006, BR-009, BR-012, RF-004, RF-006, RF-009, RF-011, RF-012, RF-015, HU-002, HU-004, HU-008, los pasos 4, 6 y 8 del flujo principal, A6, E2, E3, CL-009, CL-013, AC-007, AC-010 y AC-034. Se agregan CL-018, CL-019, AC-035 y AC-036. Pasa a estado Candidata sin preguntas abiertas.
- Versión 1.1: correcciones del informe de revisión de la v1.0 (H-01 a H-14 y M-15 a M-21) y decisiones del estudiante.
  - Decisiones: se registran DEC-015 a DEC-021. DEC-006 y DEC-011 conservan su identificador y se actualiza su texto por DEC-018 (ciudad obligatoria y espacios alrededor de "#", "-" y ".") y DEC-021 (ñ distinta de n). DEC-002 y DEC-003 se anotan con su precisión (DEC-017 y DEC-015).
  - HU: se agregan HU-009 (separación entre lavaderos, dividida de HU-007), HU-010 (aviso, dividida de HU-004), HU-011 (enlace del lavadero; RF-017 y AC-032 salen de HU-002) y HU-012 (varias asociaciones, dividida de HU-002 y HU-008). Se reescriben HU-001, HU-004, HU-007 y HU-008.
  - Requisitos y reglas: se agregan RF-019 y BR-018 a BR-022. Se reescriben RF-001 a RF-011, RF-013 a RF-015, RF-017, RF-018, RNF-001, RNF-003 a RNF-005, BR-002, BR-005 a BR-007, BR-009 a BR-015 y BR-017.
  - Casos límite: se agregan CL-020 a CL-035. Se reescriben CL-002 a CL-004, CL-009 a CL-011, CL-013, CL-015 y CL-018.
  - Criterios de aceptación:
    - Se agregan AC-037 a AC-078.
    - AC-016 se divide por operación (generar, con ejemplos por rol) y el resto pasa a AC-064 a AC-067 y AC-069.
    - AC-020 se limita a la desvinculación del propio administrador y el caso de terceros pasa a AC-071; "vincular otro administrador" y "transferir" salen del AC porque no existe operación.
    - AC-013 se divide en vinculación (AC-013) y aviso (AC-041).
    - AC-005 se divide en datos guardados (AC-005), teléfono (AC-038 a AC-040) y aviso sin respuesta (AC-078).
    - AC-025 se limita a registrar lavadero y se agregan AC-042 a AC-044 para las demás operaciones.
    - AC-035 y AC-036 se separan en AC-035, AC-049, AC-036, AC-051 y AC-052; el caso "Carrera 8 # 3-15" se elimina porque no probaba DEC-011.
    - AC-019 deja de verificar la conservación de registros, que pasa a BR-020 y AC-072 (en SPEC-004).
    - AC-027 queda marcado para verificarse en SPEC-004 y sale de la traza de HU-007.
    - Se reescriben AC-002, AC-007, AC-010 a AC-012, AC-017, AC-018, AC-021, AC-023, AC-024, AC-029, AC-032 y AC-034.
  - Otros: se agrega la lista de limitaciones conocidas en la sección 13; "lavadero activo" se reemplaza por "lavadero elegido" en el paso 14 y en las reglas de elección; se agregan los términos de la sección 2, los flujos A2, A7, A8 y E9 a E11, y OPEN-Q-014 y OPEN-Q-015 (no críticas).

## Verificación
- Completitud: cumple. Están las 17 secciones con 12 HU, 19 RF, 5 RNF, 22 BR, 35 CL y 78 AC. Los hallazgos H-01 a H-14 y M-15 a M-21 se atendieron (ver historial). No hay preguntas críticas abiertas ni contenido inferido sin confirmar. OPEN-Q-014 y OPEN-Q-015 no son críticas: la SPEC define cómo funciona mientras no se respondan (ciudad sin límite de longitud y aviso sin reintento obligatorio), y ningún AC depende de ellas.
- Consistencia interna: cumple.
  - BR-018 frente a BR-013, BR-019, RF-007, RF-010, RF-017 a RF-019 y AC-016, AC-017, AC-060 y AC-064 a AC-070, AC-074 y AC-075: mismas operaciones y mismos actores permitidos y rechazados.
  - BR-009 y DEC-015 frente a RF-011, CL-013, AC-021 y AC-076: el administrador con rol cliente elegido es rechazado y, tras elegir administrador, se le permite.
  - BR-010 frente a los estados del código, CL-015 y AC-012, AC-029, AC-046 a AC-048: el vencimiento es a las 24:00:00 exactas y Vencido aparece sin intento de uso.
  - BR-012 frente a RF-006, E2, E3, CL-009, CL-018 y CL-022, CL-032, CL-033 y AC-010, AC-011, AC-035, AC-036, AC-049 a AC-054.
  - BR-011 frente a CL-011, CL-035, AC-020, AC-028 y AC-071.
  - BR-021 frente a RF-014, CL-010, CL-026, AC-059 y AC-077.
  - El paso 14 ya no usa "lavadero activo".
- Consistencia con el contexto: cumple. BR-002, BR-009, BR-018 y RF-010 siguen 3.2 (el backend guarda y valida la elección). BR-005, BR-006, BR-007, BR-012, BR-014, BR-017 y BR-021 siguen 3.3. DEC-016 no crea un rol nuevo frente a 2.3. Lo excluido coincide con 3.9 y con la sección 4.
- No ambigüedad: cumple. Están definidos el límite de 24 horas (instante exacto), el abandono de formularios (30 minutos, AC-059 y AC-077), "al mismo tiempo", el contenido del mensaje de rechazo (BR-014), las opciones por rol (BR-019), el contenido de cada resumen (BR-005), las longitudes y los valores con solo espacios (BR-012) y la ñ. La longitud de la ciudad queda expresamente sin límite hasta OPEN-Q-014.
- Verificabilidad: cumple. Los 78 AC tienen condición, acción y resultado observable con datos concretos. Los AC con varios casos usan ejemplos con letra para identificar cuál falla. AC-027 y AC-072 están marcados para verificarse en SPEC-004, porque dependen de reservas.
- Trazabilidad: cumple. Revisé que los 19 RF, 5 RNF, 22 BR y 35 CL aparezcan en la sección 16 con al menos un AC; que cada RNF esté ligado a alguna HU; que HU-004 y HU-006 tengan CL; que RF-012 y RF-017 tengan AC de rechazo (AC-066 y AC-069); y que BR-015 quede anotada como regla heredada sin HU.
- No invención: cumple. Las cifras (24 horas, 8 caracteres, 10 dígitos, 100 caracteres, 30 minutos), el texto del aviso y la cita legal vienen de DEC-002, DEC-012, DEC-017, DEC-020 y DEC-021. El juego de caracteres del código no se fijó y se dejó a arquitectura. El mantenimiento de la vinculación si falla el aviso se deriva del orden de los pasos 12 y 13; el reintento quedó como pregunta.
- Delimitación: cumple. Límite de intentos, consulta de trazabilidad, borrado de datos, abreviaturas, varios administradores, activación del lavadero y lo que depende de reservas están en la sección 14 o marcados para SPEC-004. No se mencionan tecnologías, modelo de datos ni endpoints. Esta SPEC no crea ni mueve reservas, así que la regla 3.6 no le aplica directamente.

## Siguiente paso
La SPEC-001 versión 1.1 está lista para revisión. Confirma el objetivo y el alcance, las reglas de negocio (en especial la matriz de permisos BR-018, la elección de trabajo BR-009, BR-011 y BR-012), los criterios de aceptación críticos (AC-016, AC-017, AC-021, AC-029, AC-046, AC-050 y AC-070), las restricciones con las limitaciones conocidas y lo que está fuera de alcance. Si quieres, responde también OPEN-Q-014 y OPEN-Q-015, que no son críticas. Si la apruebas, queda congelada y lista para el Architecture Agent.
