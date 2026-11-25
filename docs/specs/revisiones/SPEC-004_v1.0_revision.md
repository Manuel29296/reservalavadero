# Informe de revisión de SPEC-004 v1.0

## 1. Resumen
- SPEC revisada: SPEC-004 v1.0, Gestión y atención de reservas (Candidata). Archivo: docs/specs/borradores/SPEC-004/SPEC-004_v1.0.md. No se modificó.
- Conteo real (comprobado uno por uno): 7 HU (HU-300 a HU-306), 11 RF, 4 RNF, 15 BR, 13 CL, 31 AC (AC-300 a AC-330, consecutivos), 10 DEC y 1 pregunta abierta no crítica (OPEN-Q-310). Coincide con lo que declara la SPEC.
- Leído para contrastar: contexto (completo), SPEC-001 v1.4 (BR-002, BR-009, BR-015, BR-018, BR-019, DEC-005, DEC-008, DEC-010, AC-027), SPEC-002 v1.1 (DEC-105, DEC-108, DEC-110, DEC-111, RF-100, RF-111, BR-106, BR-107, BR-109, BR-112, BR-113) y SPEC-003 v1.2 (DEC-213, BR-203, BR-205, BR-206, BR-208, BR-209, BR-213, DEC-216).
- Veredicto: **requiere correcciones**. La SPEC está bien construida: permisos, separación por lavadero, regla crítica y herencias de SPEC-001/002/003 están bien resueltos. Hay 3 hallazgos críticos, todos de corrección corta: un AC sin formato Dado/Cuando/Entonces, una cifra (30 minutos) aplicada sin decisión del estudiante para esta SPEC y un hueco de concurrencia entre la modificación y el cambio de horario.

### Verificaciones pedidas (resultado)
| Verificación | Resultado |
|---|---|
| Conteo y regla 12 (máx. 8 HU, 15 BR, 30 AC; concurrencia de 3.6 como excepción) | Cumple. 7 HU y 15 BR. Contar AC-325 y AC-326 dentro del límite y AC-327 a AC-330 como excepción es válido y más estricto que lo que se hizo antes: SPEC-001 contó como excepción toda la concurrencia (también duplicados) y SPEC-003 contó AC-222 (máximo) y AC-223 (idéntica), que tampoco son de capacidad. Aun si AC-325 y AC-326 se contaran como excepción, quedarían 25 dentro. Con cualquiera de los dos criterios cabe 1 AC más (ver C3). |
| AC-316 cubre SPEC-001 AC-027 (a) | Cumple. El operario de A ve nombre, tipo de vehículo, servicio y hora (y además fin, puesto y estado), no ve el teléfono de Carlos y no ve nada de B. Observación menor m8. |
| AC-322 cubre SPEC-001 AC-027 (b) | Cumple. Beto registra cambios, Ana lo desvincula y los registros lo conservan como responsable. También resuelve lo que BR-015 dejó abierto (nombre vigente, DEC-307, ejemplo b). Faltan horas concretas en R2 (m6). |
| Coherencia con SPEC-002 v1.1 (plazo) | Cumple. Plazo inicial de 2 h y rango de 0 a 48 h (BR-106, DEC-108); los AC usan 0, 1, 2 y 4 h. Aplicar el plazo vigente al confirmar (DEC-303) es decisión del estudiante y AC-304 lo prueba en ambos sentidos. Efecto aceptado: si el administrador sube el plazo, un cliente puede perder la opción de cancelar una reserva ya creada (AC-304 a). |
| DEC-105/RF-111 cubiertos solo con cancelación | Cumple y está declarado (Contradicciones, BR-305, Fuera de alcance, AC-315). Nota m12: el mensaje congelado de SPEC-002 dice "cancelarse o moverse", y el administrador no puede mover. |
| SPEC-003 BR-203 y DEC-213 ("en curso" como condición de tiempo) | Cumple. BR-306 y BR-308 mantienen "en curso" como condición de tiempo, sin reabrir BR-203. Ninguna reserva no Cancelada libera capacidad antes del fin (AC-319). En atención solo existe desde el inicio, así que no choca con "activa = Confirmada no iniciada" (SPEC-003 BR-208). Sin AC para BR-206 de SPEC-003 con una reserva Finalizada antes del fin (m9). |
| SPEC-003 BR-209 (orden y repetida) | Cumple el orden 1 a 5. Agrega el plazo al paso 1 (derivación a) y deja de contar el máximo (paso 4, DEC-304). "Incluida la misma reserva" es una derivación no anotada (m3). |
| Derivaciones de "No invención" (a a e) | Las cinco son razonables y coherentes con las DEC. La e) cambia "momento de la solicitud" (texto de DEC-303) por "al confirmar": el estudiante debe confirmarlo de forma explícita. Faltan derivaciones sin anotar: la más importante es la del abandono a 30 minutos (C2); las otras están en m3. |
| OPEN-Q-310 (En atención con fin pasado) | Bien formulada y bien marcada como no crítica. La propuesta del agente es razonable. Recomiendo responderla antes de aprobar: si no, esa reserva desaparece de toda vista del cliente (no está en "Mis reservas activas" ni en el historial) y cambiarlo después exige una versión nueva que toca BR-312 y AC-323. |
| Rechazos por rol | Cumple. BR-300 dice quién ejecuta cada operación y qué pasa con cualquier otro, incluidos el operario desvinculado y el administrador con otro rol (AC-300 a a g, AC-322 c). Observación m13 sobre AC-300 f. |
| Separación por lavadero | Cumple. AC-300 b y e, AC-316 (nada de B) y AC-323 (solo las propias, no las de Diana). Refuerzo sugerido en m8. |
| Regla crítica 3.6 en la modificación | Cumple: no superposición (AC-306, AC-312), sobrecupo (AC-308), duración que cruza varias franjas (AC-309, AC-319, AC-329), fin fuera del horario (AC-310 b) y concurrencia (AC-327 a AC-330). Falta la concurrencia con el cambio de horario (C3). |

## 2. Hallazgos críticos (impiden aprobar)

**C1. AC-305 no tiene formato Dado/Cuando/Entonces ni datos completos.**
- AC-305 es una lista de ejemplos ("a) Carlos ve el resumen de cancelación y cancela: R sigue Confirmada; ...") sin Dado, Cuando ni Entonces. El ejemplo c) usa "a las 10:00" sin fecha. Con el "ahora" por defecto (7/12/2026 7:00) no se sabe en qué día ocurre ni qué reserva es.
- La sección "Verificación" afirma que los 31 AC tienen Dado, Cuando y Entonces, y no es cierto. En la revisión de SPEC-003 este mismo defecto (C4) se trató como crítico.
- Corrección: reescribirlo, por ejemplo: "Dada R de Carlos el 9/12/2026 de 10:00 a 11:00 en P1, cuando el usuario del ejemplo ve el resumen y no confirma, cancela o deja pasar el tiempo, entonces nada cambia. Ejemplos: a) Carlos cancela el resumen de cancelación: R sigue Confirmada; b) Carlos no confirma el resumen de modificación: R conserva 10:00 y P1; c) el bot mostró a Carlos un resumen el 7/12/2026 a las 10:00: si confirma a las 10:29 se aplica; si confirma a las 10:30 se descarta y R no cambia; d) Ana no confirma la cancelación: R sigue Confirmada; e) con ahora 9/12/2026 10:30, Beto pide Finalizada o No asistió y no confirma: el estado no cambia". Corregir la frase de "Verificación".

**C2. Se aplica el abandono a los 30 minutos sin una decisión del estudiante para esta SPEC.**
- BR-313, E6 y AC-305 c) descartan los formularios de SPEC-004 a los 30 minutos (a los 29 continúa). Las fuentes que cita no alcanzan: SPEC-001 BR-005 habla de "un formulario conversacional de esta SPEC", y SPEC-003 DEC-216 se refiere al formulario de reserva. SPEC-002 necesitó su propia decisión (DEC-112) para extender esa regla a la configuración.
- La sección "No invención" no lo anota como derivación y afirma que "ninguna agrega cifras ni comportamientos nuevos". Esto va contra la regla 3 del contexto.
- Corrección: anotarlo como derivación f) ("el abandono a los 30 minutos de SPEC-001 BR-005, SPEC-002 DEC-112 y SPEC-003 DEC-216 se extiende a los formularios de SPEC-004") y pedir al estudiante que lo confirme (registrarlo como DEC) antes de aprobar. Si no lo confirma, abrir una OPEN-Q y quitar el ejemplo c) de AC-305.

**C3. No se cubre la concurrencia entre una modificación y un cambio de horario o el cierre de un día.**
- SPEC-002 BR-107 exige que ningún cambio de configuración deje reservas fuera del horario "también cuando el cambio y una reserva llegan al mismo tiempo". La modificación crea una ocupación nueva, igual que una reserva.
- BR-314 y CL-311 solo nombran reservas nuevas, otras modificaciones y la desactivación de un puesto, y ningún AC lo prueba.
- Ejemplo del hueco: Carlos confirma mover R al jueves 10/12/2026 de 16:00 a 17:00 mientras Ana confirma cambiar el cierre del jueves a 16:30. Si pasan ambas, R queda fuera del horario.
- Corrección: agregar "cambio de horario o cierre de un día" a BR-314 y a CL-311, y un AC (AC-331, de concurrencia de disponibilidad): "Dado el jueves 10/12/2026 sin reservas de 16:00 a 17:00, cuando Carlos confirma modificar R a las 16:00 (60 minutos) y Ana confirma cambiar el cierre del jueves a las 16:30 al mismo tiempo, entonces solo una operación se acepta: si va primero el horario, la modificación se rechaza por terminar después del cierre y R conserva su hora y su puesto; si va primero la modificación, el cambio de horario se rechaza informando 1 reserva (SPEC-002 RF-111); nunca queda una reserva fuera del horario". Con esto quedan 27 AC dentro del límite y 5 de excepción (o 28 dentro si se cuenta como general), así que se sigue cumpliendo la regla 12.

## 3. Hallazgos menores

**m1. Ejemplos con letra.** La lista de "Limitaciones aceptadas" deja por fuera AC-302, AC-304, AC-314, AC-316 y AC-318, que también agrupan ejemplos con letra. Completar la lista.

**m2. Tamaño e independencia de las HU.**
- HU-301 (modificación) reúne validación en 5 pasos, reacomodo, todo o nada y concurrencia (AC-303, AC-305 a AC-312 y AC-327 a AC-330), así que difícilmente cabe en un día.
- HU-304 junta dos roles, tres transiciones y la conservación del responsable.
- HU-305 depende de HU-303 (es la misma agenda con datos adicionales).
- No conviene dividirlas: quedan 8 HU como máximo. Basta anotarlo en "Limitaciones aceptadas" ("se estimarán por AC"), como en SPEC-003.

**m3. Derivaciones sin anotar en "No invención".**
- a) BR-303 paso 3, CL-306 y AC-310 g: "incluida la misma reserva". Que modificar a la misma hora dé "ya tienes esa reserva" se infiere de SPEC-003 BR-209, pero DEC-304 no lo dice.
- b) BR-310: el administrador ve también la fecha y la hora de cada cambio de estado, y DEC-306 solo dice "responsable". Se apoya en el contexto 3.3.
- Agregar las dos como derivaciones g) y h).

**m4. Mensaje del rechazo de una reserva ya iniciada.** RF-302 y E2 dicen que el rechazo de una reserva "ya iniciada" indica el plazo, la hora límite y el teléfono. AC-303 d) y AC-313 solo piden "la reserva ya empezó". Además, AC-313 (En atención: "ya empezó") y AC-320 e) (En atención a Cancelada: "indicando el estado actual") piden mensajes distintos para el mismo intento. Corrección: definir un solo contenido para cada caso, por ejemplo: ya iniciada = "ya empezó" más el teléfono del lavadero; y una reserva En atención responde con su estado actual. Ajustar RF-302, AC-303 d), AC-313 y AC-320 e).

**m5. AC-314, "las 10:00 quedan libres" no se puede observar.** Con ahora a las 9:30 y anticipación de 1 hora, ningún cliente puede ver ni reservar las 10:00 (el mínimo es 10:30). Corrección: declarar anticipación 0 en ese AC ("un cliente que consulta a las 9:30 ve las 10:00 disponibles"), o comprobarlo con la agenda (R ya no aparece) y con una reserva de las 10:00 que ahora sí cabe en el puesto.

**m6. Datos concretos que faltan.**
- AC-317: no dice "ahora" (debe ser el 9/12/2026 a las 9:00 o después).
- AC-322: no da las horas de R1 ni de R2 ni el momento en que Beto pasa R2 a En atención y Carla la finaliza.
- AC-323: sin fechas no se puede comprobar el orden "de la más reciente a la más antigua".
- AC-325 y AC-326: R sin fecha ni hora.
- AC-310 g: no dice cuál es la otra reserva idéntica.
- AC-321: no dice quién consulta a las 10:30.
- Corrección: agregar fecha, hora y actor a cada uno.

**m7. Historial: agrupación, orden y paginación.** BR-312 agrupa por lavadero, ordena de la más reciente a la más antigua y pagina de a 10, pero no dice cómo se combinan. Por ejemplo, ¿la página 1 trae las 10 más recientes de todos los lavaderos agrupadas, o recorre el lavadero A completo y luego el B? Precisarlo en BR-312 y reflejarlo en AC-324 (por ejemplo, 12 reservas repartidas en A y B).

**m8. Privacidad: casos más exigentes.**
- AC-300: agregar el caso del operario que pide directamente al backend la agenda con los datos del administrador (teléfonos y responsables). Se rechaza o se responde sin esos datos.
- AC-316: que alguna de las reservas de B sea de Carlos (cliente de A y de B), para probar que el operario de A no ve la reserva de B de un cliente compartido, como exige SPEC-001 AC-027 a ("no ve datos de clientes de otros lavaderos").

**m9. SPEC-003 BR-206 con reservas finalizadas antes del fin.** BR-308 dice que una reserva Finalizada o No asistió sigue "en curso" para SPEC-003 BR-206 hasta su fin, pero ningún AC lo prueba. Agregar un ejemplo f) a AC-319 (no suma AC): "R Finalizada a las 10:40; Ana pide desactivar ese puesto a las 10:45: se rechaza informando que termina a las 11:00".

**m10. Concurrencia con la desactivación de un servicio o tipo.** Una modificación que llega al mismo tiempo que la desactivación del servicio de R no está descrita. Basta una frase en BR-314: "si el servicio o el tipo quedan Inactivos antes de confirmar la modificación, se rechaza según BR-302".

**m11. Contenido del aviso de cancelación del administrador (derivación d).** El cliente puede tener reservas en varios lavaderos. Sugerencia: que el aviso identifique también el lavadero y el servicio, y no solo la fecha y la hora (AC-314). Debe confirmarlo el estudiante.

**m12. El mensaje de SPEC-002 RF-111 dice "cancelarse o moverse".** Ese texto está congelado, pero el administrador no puede mover reservas. Anotarlo en "Limitaciones aceptadas": el administrador solo puede cancelar, y mover lo hace el cliente.

**m13. AC-300 f) necesita una condición previa.** Para que Ana tenga "el rol cliente elegido" en A, debe estar asociada como cliente de A (SPEC-001 BR-018). Agregar "Ana, asociada también como cliente de A".

**m14. Trazabilidad de la modificación.** El modelo guarda fecha, hora y responsable de cada cambio, pero no dice si se conserva la hora anterior de una reserva modificada. Es útil para el contexto 3.3 y para SPEC-006. Preguntar al estudiante (OPEN-Q no crítica) o declararlo fuera de alcance.

## 4. Texto listo para el specification-agent

continuar SPEC-004 con estas correcciones:
1. C1. Reescribir AC-305 con Dado, Cuando y Entonces y datos concretos: R de Carlos el 9/12/2026 de 10:00 a 11:00 en P1; el ejemplo c) con un resumen mostrado el 7/12/2026 a las 10:00 (confirma a las 10:29: se aplica; a las 10:30: se descarta); el ejemplo e) con ahora 9/12/2026 10:30. Corregir la frase de "Verificación" que dice que los 31 AC tienen Dado, Cuando y Entonces.
2. C2. En "No invención", anotar como derivación f) que el abandono a los 30 minutos (SPEC-001 BR-005, SPEC-002 DEC-112, SPEC-003 DEC-216) se extiende a los formularios de SPEC-004, y pedir al estudiante que lo confirme como DEC antes de aprobar. Si no lo confirma, abrir una OPEN-Q y quitar el ejemplo c) de AC-305 y la cifra de BR-313 y E6. Corregir la frase "ninguna agrega cifras ni comportamientos nuevos".
3. C3. Agregar a BR-314 y CL-311 la concurrencia entre una modificación y un cambio de horario o el cierre de un día (SPEC-002 BR-107), y crear AC-331: Carlos modifica R al jueves 10/12/2026 a las 16:00 (60 min) mientras Ana cambia el cierre del jueves a las 16:30; solo se acepta una operación y nunca queda una reserva fuera del horario. Actualizar el conteo (27 dentro y 5 de concurrencia de 3.6), RNF-300 y la trazabilidad.
4. Menores:
   - Completar en "Limitaciones aceptadas" la lista de AC con ejemplos (AC-302, AC-304, AC-314, AC-316, AC-318) y anotar el tamaño de HU-301 y HU-304 (se estiman por AC).
   - Anotar como derivaciones "incluida la misma reserva" (BR-303, CL-306) y "fecha y hora" en BR-310.
   - Unificar el mensaje del rechazo de una reserva ya iniciada entre RF-302, E2, AC-303 d), AC-313 y AC-320 e).
   - En AC-314, que "las 10:00 quedan libres" se pueda observar (anticipación 0 o comprobación por la agenda o el puesto).
   - Agregar fecha, hora y actor en AC-317, AC-322, AC-323, AC-325, AC-326, AC-310 g y AC-321.
   - Precisar en BR-312 cómo se combinan la agrupación por lavadero, el orden y las páginas de 10, y reflejarlo en AC-324.
   - En AC-300, agregar al operario que pide al backend la agenda con datos de administrador; en AC-316, que una reserva de B sea de Carlos.
   - Agregar el ejemplo f) a AC-319 (desactivar el puesto de una reserva Finalizada antes del fin: se rechaza hasta las 11:00).
   - En BR-314, decir qué pasa si el servicio o el tipo se desactivan mientras se confirma una modificación.
   - Proponer al estudiante que el aviso de cancelación del administrador nombre el lavadero y el servicio.
   - Anotar en "Limitaciones aceptadas" que el mensaje de SPEC-002 RF-111 dice "moverse" y el administrador solo cancela.
   - En AC-300 f), indicar que Ana está asociada como cliente de A.
   - Preguntar si se conserva la hora anterior de una reserva modificada (OPEN-Q no crítica).
5. Pedir al estudiante que confirme la derivación e) ("momento de la solicitud" = al confirmar) y que responda OPEN-Q-310 antes de aprobar. Se recomienda aceptar la propuesta: incluir en el historial las reservas En atención cuya hora de fin ya pasó.
