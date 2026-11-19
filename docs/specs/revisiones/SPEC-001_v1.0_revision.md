# Revisión de SPEC-001 versión 1.0 (Candidata)

Revisor: user-story-reviewer. Fecha: 2026-11-18. La SPEC no fue modificada.

## 1. Resumen

- SPEC revisada: SPEC-001, versión 1.0, ruta docs/specs/borradores/SPEC-001/SPEC-001_v1.0.md.
- Total: 8 HU, 18 RF, 5 RNF, 17 BR, 19 CL y 36 AC.
- Veredicto: **requiere correcciones**.
- Hallazgos: 3 bloqueantes, 11 importantes y 7 menores.
- Lo que está bien: toda RF, BR y CL tiene al menos un AC en la sección 16. Los DEC-001 a DEC-014 son coherentes entre sí y con el contexto. La regla 3.6 de reservas no aplica a esta SPEC, porque no crea ni mueve reservas. Los ejemplos de teléfono (AC-035) y de duplicados (AC-010) son concretos.
- Lo que falla: la cobertura de la regla más crítica (verificar rol y lavadero en cada operación) es más débil de lo que dice la autoverificación de la SPEC. Dos AC clave no se pueden verificar tal como están escritos (AC-020 y AC-021).

## 2. Hallazgos críticos (bloqueantes)

### H-01. Bloqueante. HU-007, RF-010, RNF-001, BR-002, BR-003, AC-016, AC-017, AC-024, AC-032
Problema: RNF-001 exige pruebas con "usuario sin rol, rol insuficiente y usuario de otro lavadero" sobre cada operación. Los AC no cubren eso.
- No hay AC para una persona sin rol (ni registrada ni sin vinculación) que intente generar o anular un código, desvincular, ver la lista de operarios (RF-012) o pedir el enlace (RF-017).
- AC-016 junta tres operaciones y dos roles en un solo AC. Si falla una combinación, no se sabe cuál.
- AC-017 prueba solo al administrador de A contra B, y solo en una operación sin nombrar. No prueba a un operario o cliente de A sobre B, ni la lista de operarios de B (RF-012), ni el código de B, ni desvincular a un operario de B.
- AC-018 y AC-022 prueban lo mismo ("solo ve su lavadero") sin precisar qué información. En esta SPEC solo existen operarios y códigos.
- AC-032 dice "el sistema no lo trata como una operación de administrador permitida". No es un resultado observable.
- AC-024 dice "una operación reservada al administrador" sin indicar cuál.
- Falta un AC para la regla que BR-003 ya fija: un usuario con rol solo en A y asociado como cliente en B no ve datos de trabajo de B.

Corrección propuesta:
- Agregar una tabla de permisos operación por rol. Las operaciones son registrar lavadero, generar código, anular código, ingresar código, desvincular, listar operarios, ver enlace y asociarse. Los roles son persona sin registrar, usuario sin rol, cliente, operario del mismo lavadero, administrador de otro lavadero y administrador del lavadero.
- Escribir un AC por cada celda "rechazada" relevante, con datos concretos y con el resultado "no cambia nada y el mensaje no revela datos del otro lavadero".
- Reescribir AC-032 con un resultado observable (rechazo con mensaje, sin entregar el enlace).

### H-02. Bloqueante. HU-008, RF-011, BR-009, CL-013, AC-021, AC-034
Problema: la regla del "rol activo" no está definida y AC-021 no la prueba.
- AC-021 dice que, estando como cliente en B, se rechaza una operación de administrador sobre B. Pero ese usuario nunca fue administrador de B, así que se rechaza con o sin "rol activo". El AC pasa aunque RF-011 no se implemente.
- No está definido qué pasa cuando el usuario es administrador y cliente del mismo lavadero (el modelo lo permite). Si el rol activo es "cliente" en A, ¿se rechaza una operación de administrador sobre A? DEC-003 dice "cada operación se verifica contra esa elección", pero no queda claro.
- Tampoco se define dónde se guarda la elección. Por el contexto 3.2 no puede confiarse al bot.
- AC-034 dice "las operaciones se verifican contra el lavadero elegido". Ese resultado no es observable.

Corrección propuesta:
- Preguntar al estudiante (OPEN-Q nueva): con rol activo cliente en A, siendo también administrador de A, ¿se permite una operación de administrador sobre A o se rechaza?
- Con la respuesta, reescribir AC-021 con un caso discriminante. Ejemplo: "Dado un usuario administrador de A con rol activo cliente en A, cuando ejecuta generar código para A, entonces se rechaza, o se permite, según la decisión".
- Reescribir AC-034 con un resultado concreto (por ejemplo, tras elegir C, una consulta de datos de cliente devuelve solo datos de C).
- Indicar que la elección activa la guarda y la valida el backend.

### H-03. Bloqueante. BR-011, CL-011, AC-020, HU-003
Problema: AC-020 no se puede ejecutar. Dice "cuando intenta desvincularse, quitarse el rol, vincular a otro administrador o transferir la administración", pero la SPEC no define ninguna operación para eso. No hay RF, flujo ni comando.
- Mezcla cuatro acciones en un solo AC.
- No dice cómo se "intenta" cada una. La única operación real que podría atacar BR-011 es RF-009 (desvincular) con el administrador como objetivo. Otra es ingresar un código de operario de su propio lavadero (ya cubierto por AC-028).
- BR-011 está trazada a HU-003 (registrar lavadero), y el único AC que lo prueba está en esa HU sin que HU-003 tenga operación alguna que lo ataque.

Corrección propuesta:
- Dividir AC-020 en AC separados, cada uno con la operación concreta. Ejemplo: "Dado el administrador de A, cuando envía al backend la desvinculación con su propio usuario como objetivo, entonces se rechaza y la vinculación sigue Activa".
- Agregar un AC en que otro usuario (operario o administrador de otro lavadero) intenta quitarle el rol al administrador de A.
- Si "transferir" y "vincular otro administrador" no tienen operación, indicar que el AC es solo de rechazo de solicitud directa al backend, o quitarlos del AC y dejarlos en "fuera de alcance".

## 3. Hallazgos importantes

### H-04. Importante. HU-007
- El rol "administrador de un lavadero" no se ajusta a lo que la HU promete. La verificación aplica a todos los roles.
- La HU es transversal y no cabe en un día de trabajo ni se puede estimar. Hoy agrupa RF-010, cinco BR y cinco AC.
- "Verifique el usuario, su rol y su lavadero" describe la solución, no un objetivo negociable.

Corrección: dividir en dos HU. Una para permisos por rol ("Como administrador, quiero que solo yo pueda generar códigos, anularlos y desvincular operarios en mi lavadero, para que nadie más cambie quién trabaja allí"). Otra para la separación entre lavaderos ("Como administrador, quiero que ningún usuario de otro lavadero vea ni cambie mis datos, para proteger mi negocio"). Cada una con los AC de H-01.

### H-05. Importante. AC-027, BR-015, DEC-010, HU-007
AC-027 exige que un operario "consulte las reservas de su lavadero", pero la SPEC dice que no crea ni gestiona reservas (sección 14, SPEC-003 y SPEC-004). Con solo SPEC-001 implementada, ese AC no se puede ejecutar.

Corrección: mover AC-027 a SPEC-004 y dejar en SPEC-001 solo BR-015 como regla heredada. Otra opción es marcarlo expresamente como "se verifica en SPEC-004". Hay que quitarlo de la traza de HU-007 para que SPEC-001 pueda cerrar.

### H-06. Importante. Código de invitación: BR-010, RF-007, RF-008, RF-018, AC-012, AC-013, AC-014, AC-029, AC-033, E5
Los puntos de un solo uso y de las 24 horas están bien cubiertos (AC-013, AC-014, AC-029, AC-033, AC-015, AC-028), pero hay huecos.
- El límite exacto no está definido. AC-013 dice "menos de 24 horas" y AC-029 "más de 24 horas". ¿Qué pasa a las 24:00:00 exactas o un segundo después? Un probador no puede decidir.
- AC-029 dice que "el código queda Vencido" al ingresarlo. Los estados dicen que pasa a Vencido cuando pasan 24 horas. No está claro si es un cambio al vencer o al intentar usarlo. Tampoco queda claro qué ve el administrador (¿Vencido o Pendiente?) si nadie lo intenta.
- No hay AC para anular un código ya Usado, Anulado o Vencido (RF-018 dice "que todavía no se ha usado").
- No hay AC para ingresar un código inexistente (E5 lo menciona, sin AC).
- Falta una regla sobre intentos fallidos o adivinar códigos. Es un riesgo de seguridad del que la SPEC no dice nada.
- AC-012 no da valores. Debería dar una hora de generación y la hora de vencimiento esperada.

Corrección:
- Fijar el límite (por ejemplo, "válido hasta el instante 24 horas después de generarlo; después, no") y pedirle al estudiante que lo confirme.
- Agregar AC con horas concretas: generado a las 10:00, ingresado a las 09:59 del día siguiente (vale) y a las 10:01 (no vale).
- Definir cuándo se ve Vencido.
- Agregar AC para código inexistente y para anular un código no Pendiente.
- Preguntar al estudiante si habrá límite de intentos fallidos al ingresar códigos.

### H-07. Importante. RNF-004, AC-009, CL-008, BR-012
La concurrencia de duplicados solo se cubre para la misma confirmación repetida por el mismo usuario (AC-009). No hay AC ni CL para dos usuarios distintos que registran al mismo tiempo lavaderos con el mismo nombre y dirección (o variantes de BR-012). Es justo el caso donde la comprobación "al confirmar" puede fallar por carrera. RNF-004 anuncia pruebas en paralelo de "la misma confirmación" y "el mismo código desde dos usuarios", pero no el caso del lavadero.

Corrección: agregar CL y AC: "Dado dos usuarios que confirman al mismo tiempo el registro de 'Lavadero El Sol' con 'Calle 10 # 5-20' y 'LAVADERO EL SOL' con 'calle 10  # 5-20', entonces se crea un solo lavadero y el otro usuario recibe el rechazo por duplicado".

### H-08. Importante. DEC-011, BR-012, AC-036, CL-018 (punto ya conocido), más falta de ciudad
Opinión sobre "Calle 10 #5-20" frente a "Calle 10 # 5-20": **sí es un riesgo, pero moderado y aceptable para esta entrega si el estudiante lo asume de forma explícita**.
- La SPEC es coherente con DEC-011. El espacio que falta no es un espacio repetido, y el estudiante decidió no reconocer abreviaturas. No es un error de la SPEC.
- El riesgo es real. La variante "#5-20" y "# 5-20" es el error de escritura más común en direcciones colombianas. Con la misma persona y el mismo lavadero, el control antiduplicados se burla con un espacio. Resultado: dos lavaderos casi idénticos en la lista de clientes (BR-016), con clientes dispersos y confusión.
- AC-036 convierte esa debilidad en un caso de prueba "correcto". Eso es legítimo, pero debe quedar etiquetado como limitación aceptada, no como comportamiento deseable.
- Hay un riesgo contrario que la SPEC no ve. No existe ciudad ni otro dato en la dirección. Dos negocios distintos en ciudades distintas, con el mismo nombre y la misma dirección escrita (por ejemplo, una cadena), se rechazarían como duplicado y quedarían bloqueados sin recurso. Además, sin administrador de plataforma ni aprobación (DEC-001) y sin transferencia (DEC-007), alguien puede registrar el nombre y la dirección de otro negocio y el dueño real no puede recuperarlo. Eso no es solo un riesgo teórico: es consecuencia directa de las reglas de duplicado más el registro abierto.

Corrección propuesta (decide el estudiante):
- Opción A (recomendada por costo): mantener DEC-011 y registrar en la SPEC una sección "Limitaciones conocidas" con tres puntos. Los espacios alrededor de "#" y "-" cuentan como diferencia. No hay ciudad. No hay recurso ante registro indebido. Luego dejar AC-036 etiquetado como "limitación aceptada".
- Opción B: ampliar DEC-011 para ignorar también los espacios alrededor de "#", "-" y "." en la dirección. No conviene quitar todos los espacios, porque "Calle 1 05-20" y "Calle 10 5-20" colisionarían. Cambiaría DEC-011, BR-012, AC-036, CL-018 y los ejemplos de AC-010.
- En ambos casos, preguntar si se agrega ciudad o barrio al registro.
- Separar los casos de AC-036. "Carrera 8 # 3-15" es una dirección distinta y no prueba nada sobre DEC-011.

### H-09. Importante. HU-001, HU-008 y el actor "persona sin rol"
HU-001 usa "persona que llega al bot" y HU-008 usa "usuario con roles o asociaciones en varios lavaderos". El contexto 2.3 solo reconoce administrador, operario y cliente, y los roles genéricos no son válidos en una HU.

Corrección: HU-001 como "Como cliente (o futuro operario o administrador)..." no sirve si aún no hay rol. Lo más limpio es preguntar al estudiante si acepta "persona sin rol" como actor documentado de esta SPEC (el Análisis ya lo lista) y dejarlo anotado como decisión (DEC nueva). Si no lo acepta, redactar HU-001 desde el cliente. HU-008 debe quedar desde un rol real ("Como administrador de un lavadero y cliente de otro...").

### H-10. Importante. HU-004, HU-002, HU-003 y RF-017
- HU-004 reúne tres capacidades: generar códigos, anularlos y recibir el aviso de vinculación. Probablemente excede un día. Conviene dividirla (generar y anular por un lado, aviso por otro).
- HU-002 combina entrar con enlace y elegir de lista, más conservar varias asociaciones. Se puede dividir, aunque es menos urgente.
- HU-003 abarca registro, validación de teléfono, duplicados y confirmación. Es grande, pero cohesiva. Se puede mantener si se parte en tareas.
- RF-017 (el administrador consulta el enlace de su lavadero) y AC-032 están trazados a HU-002, que es una HU de cliente. Es incoherente: ese RF es de administrador. Debe pasar a HU-004 o a una HU nueva.

### H-11. Importante. Flujo principal paso 14, RF-010, RF-011
El paso 14 verifica "lavadero activo". El término choca con el estado "Activo" del lavadero (DEC-009) y con el "rol activo" de DEC-003. Un lavadero En configuración (que el administrador necesita para configurar) podría quedar rechazado por error.

Corrección: usar "lavadero elegido" para la selección y "estado Activo" solo para DEC-009. Agregar un AC que diga que el administrador sí puede operar su lavadero En configuración.

### H-12. Importante. RF-004, BR-016, E8, CL-016
- No hay caso para un enlace o código de lavadero inexistente, mal escrito o inválido. Solo se cubre el lavadero En configuración (AC-030).
- No hay caso para un cliente que se asocia dos veces al mismo lavadero (ni concurrentes). BR-007 solo evita duplicar vinculaciones de trabajo, no asociaciones de cliente.

Corrección: agregar CL y AC para enlace inválido (mensaje sin revelar otros lavaderos) y para asociación repetida (una sola asociación).

### H-13. Importante. Confirmación, cancelación y errores: BR-005, RF-014, AC-008, AC-025, RF-015
- AC-008 cubre cancelar solo el registro de lavadero. AC-025 dice que "la operación no se ejecuta hasta que el usuario confirma", pero no hay AC para "no confirma o cancela" en generar código, anular código ni desvincular (RF-014 y E1 lo prometen).
- No hay forma definida de cancelar el ingreso del código (HU-005).
- AC-025 junta cuatro operaciones y la palabra "resumen" sin decir qué debe contener cada uno.
- RF-015 no define qué pasa si el aviso al administrador falla (por ejemplo, si Telegram no lo entrega). ¿La vinculación se mantiene? Debería ser parte del manejo de errores del contexto 3.3.
- CL-010 habla de "abandona" el registro sin definir cuándo se considera abandonado (no hay tiempo máximo).

Corrección: un AC de "no confirma" por operación, un AC de cancelación del ingreso de código, una regla sobre el fallo del aviso y una pregunta sobre el tiempo máximo de un formulario abierto.

### H-14. Importante. RF-013, BR-006, RNF-005, AC-023
- La traza de BR-006 y RNF-005 solo apunta a AC-023 (vinculación). Registrar fecha, hora y responsable de usuario, lavadero, anulación y desvinculación se comprueba de forma parcial en AC-001, AC-007, AC-019 y AC-033, pero BR-006 no los lista.
- Nadie puede "consultar" el registro. No hay HU, rol ni permiso para verlo. RNF-005 dice "se pueden consultar", AC-023 dice "se consulta su registro". ¿Quién lo consulta y con qué rol? Sin eso no se puede probar ni proteger (contexto 3.3).

Corrección: definir quién consulta el registro (¿solo el administrador de su lavadero?) y agregar un AC de permisos (otro lavadero no ve el registro), o dejar la consulta como verificación técnica y decirlo.

## 4. Hallazgos menores

- **M-15. Términos ambiguos sin medida.** "mensaje claro" (RF-010, E4, AC-024), "las opciones que corresponden a sus roles" (RF-002, AC-002), "información de su lavadero" (AC-018), "al mismo tiempo" (AC-003, AC-009, AC-014; falta decir cuántas solicitudes y con qué tolerancia), "de inmediato" (DEC-008; AC-019 lo precisa con "la siguiente operación"). Definir el contenido mínimo del mensaje de rechazo (indicar que no tiene permiso y no nombrar datos de otro lavadero) y listar las opciones por rol.
- **M-16. AC compuestos.** AC-005 (aviso, datos guardados y teléfono opcional), AC-013 (rol, código usado y aviso), AC-016, AC-025, AC-035 (cinco entradas más una válida) y AC-036 (tres entradas). Separar o convertir en tablas de ejemplos para que un fallo identifique el caso.
- **M-17. Validaciones de datos sin definir.** No hay formato ni longitud máxima del nombre y la dirección; no se dice si un valor solo de espacios cuenta como vacío (AC-011); "sin tener en cuenta tildes" no aclara la letra ñ ("peña" frente a "pena"); el teléfono opcional del usuario (RF-003) no tiene formato ni qué hacer si es inválido. Preguntar al estudiante o dejar la regla explícita.
- **M-18. Aviso de tratamiento de datos.** No se define el contenido, quién lo redacta ni si se guarda la aceptación (fecha y versión del texto). AC-031 dice "no se guarda ningún dato", pero para BR-006 sí debe quedar rastro de la aceptación. Dejarlo como pregunta; no inventar el texto ni citar normas sin que el estudiante lo decida. Tampoco se dice qué pasa si el usuario quiere que se eliminen sus datos (puede declararse fuera de alcance).
- **M-19. Casos sin AC.** Un usuario que ya es administrador u operario de A registra el lavadero B (BR-009 lo permite). Un operario desvinculado que vuelve con un código nuevo (los estados dicen que puede, pero no hay AC). Un código ingresado por una persona que aún no ha hecho /start.
- **M-20. Trazas incompletas.** Los RNF no están ligados a ninguna HU. HU-004 no tiene CL. HU-006 tiene solo CL-005. RF-012 y RF-017 no tienen AC de rechazo por rol.
- **M-21. AC-019 y DEC-008.** "Lo que registró antes conserva su nombre como responsable" no se puede comprobar en SPEC-001, porque el operario todavía no registra nada. Además, no se define si se muestra el nombre vigente o el nombre al momento del registro, dado que el nombre se actualiza (DEC-005). Moverlo a SPEC-004 o precisarlo.

## 5. Texto listo para pegarle al specification-agent

continuar SPEC-001 con estas correcciones:

Bloqueantes:
1. (H-01) Agregar una tabla de permisos operación por rol, con las operaciones registrar lavadero, generar código, anular código, ingresar código, desvincular, listar operarios, ver enlace y asociarse. Escribir un AC de rechazo por cada celda relevante. Cubrir persona sin registrar, usuario sin rol, cliente, operario del mismo lavadero y administrador de otro lavadero, incluyendo las solicitudes directas al backend. Separar AC-016 en AC por operación y reescribir AC-017, AC-018, AC-024 y AC-032 con operación y resultado observable.
2. (H-02) Definir con el estudiante qué ocurre cuando un usuario es administrador y cliente del mismo lavadero con rol activo cliente (nueva OPEN-Q). Reescribir AC-021, AC-034 y CL-013 con un caso que falle si el rol activo no se aplica. Indicar que el backend guarda y valida la elección.
3. (H-03) Dividir AC-020 en AC por operación concreta. La operación atacable es desvincular al administrador o ingresar el código de su propio lavadero. Agregar el caso de un tercero que intenta quitarle el rol. Quitar "transferir" y "vincular otro administrador" del AC o decir que se prueban solo como solicitud directa rechazada.

Importantes:
4. (H-04) Dividir HU-007 en una HU de permisos por rol y otra de separación entre lavaderos, con rol y beneficio claros.
5. (H-05) Mover AC-027 a SPEC-004 o marcarlo como verificado allí. Quitarlo de la traza de HU-007.
6. (H-06) Definir el límite exacto de las 24 horas y cuándo se ve el código como Vencido. Agregar AC con horas concretas, AC para código inexistente y para anular un código ya Usado, Anulado o Vencido. Preguntar si habrá límite de intentos fallidos.
7. (H-07) Agregar CL y AC para dos usuarios que registran al mismo tiempo un lavadero duplicado, y ajustar RNF-004.
8. (H-08) Registrar una sección de limitaciones conocidas para DEC-011 (espacios alrededor de "#" y "-", sin ciudad, sin recurso ante registro indebido) o, si el estudiante lo decide, ampliar DEC-011 a espacios alrededor de "#", "-" y ".". Separar los casos de AC-036 y etiquetarlo como limitación aceptada. Preguntar si se agrega ciudad o barrio.
9. (H-09) Preguntar si "persona sin rol" se acepta como actor y registrar la decisión. Reescribir HU-001 y HU-008 con un rol válido del contexto 2.3.
10. (H-10) Dividir HU-004 (generar y anular, y aviso). Mover RF-017 y AC-032 a una HU de administrador.
11. (H-11) Reemplazar "lavadero activo" del paso 14 por "lavadero elegido" y agregar un AC en que el administrador opera su lavadero En configuración.
12. (H-12) Agregar CL y AC para enlace o código de lavadero inválido y para asociación repetida del cliente.
13. (H-13) Agregar AC de "no confirma o cancela" para generar, anular y desvincular, y para el ingreso del código. Definir el efecto del fallo del aviso (RF-015) y preguntar el tiempo máximo de un formulario abierto.
14. (H-14) Definir quién consulta el registro de trazabilidad (RNF-005) y agregar un AC de permisos. Completar la traza de BR-006 y RF-013.

Menores:
15. (M-15 a M-21) Definir el contenido de los mensajes de rechazo y las opciones por rol, separar los AC compuestos, definir validaciones de nombre, dirección y teléfono opcional (más la ñ y los valores solo de espacios), preguntar por el aviso de tratamiento de datos (contenido, versión y registro de la aceptación), agregar los casos faltantes de M-19, completar las trazas y precisar AC-019.

## 6. Preguntas para el estudiante (no inventar respuestas)

1. Con rol activo cliente en A, siendo también administrador de A, ¿se permite o se rechaza una operación de administrador sobre A?
2. ¿Se acepta "persona sin rol" como actor de la SPEC?
3. ¿Qué pasa exactamente a las 24 horas de un código? ¿Habrá límite de intentos fallidos al ingresar códigos?
4. ¿Se mantiene DEC-011 tal cual (con limitaciones documentadas) o se amplía a espacios alrededor de "#", "-" y "."? ¿Se agrega ciudad o barrio al registro del lavadero?
5. ¿Quién consulta el registro de trazabilidad?
6. ¿Qué dice el aviso de tratamiento de datos y se guarda la aceptación? ¿Cuánto tiempo puede estar abierto un formulario antes de considerarse abandonado?
7. ¿Hay longitud máxima para nombre y dirección, y formato para el teléfono opcional del usuario?
