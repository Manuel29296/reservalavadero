# Revisión de SPEC-005 v1.0 (Notificaciones y reportes)

Revisor: user-story-reviewer
Fecha: 2026-11-25
Archivo revisado: docs/specs/borradores/SPEC-005/SPEC-005_v1.0.md (Candidata)
Referencias consultadas: RESERVALAVADERO_CONTEXTO.md; SPEC-004 v1.1 (aprobada); SPEC-002 v1.1 (DEC-100 a DEC-116, BR-100 a BR-114); SPEC-001 v1.4 (DEC-001 a DEC-023, RF, BR-001 a BR-009).

## 1. Resumen

- SPEC y versión: SPEC-005 v1.0, Candidata.
- Historias de usuario: 5 (HU-400 a HU-404). 9 RF, 4 RNF, 13 BR, 12 CL, 23 AC (los conteos declarados cuadran).
- Veredicto: **requiere correcciones**.

Lo que está bien (confirmado en la revisión):
- Las 5 HU tienen el formato "Como [rol], quiero..., para..." con roles válidos (cliente y administrador) y el "para" no repite el "quiero".
- Todos los RF y BR tienen al menos un AC; la sección 16 de trazabilidad es coherente.
- Permisos y separación por lavadero: AC-400 (a a f) cubre operario, cliente, administrador con rol cliente, administrador de otro lavadero, persona sin rol, solicitud directa al backend y menú; AC-412 excluye la reserva del lavadero B y los datos personales.
- Los cálculos de los AC de reportes son correctos: AC-412 (conteo por estado), AC-413, AC-415 (45000), AC-416 (4 y 2; 1 y 1), AC-417 (6 %, 0 %, cerrado), AC-418 (11 %), AC-419 (13 %). Las fechas coinciden con el calendario de 2026 (9/12 miércoles, 5/12 sábado, 15/12 martes).
- Los AC del recordatorio calculan bien M: AC-401 (7:00), AC-404 (9:00 del 9/12 con plazo 0; 9:00 del 7/12 con plazo 48), AC-406 (11:00 del 10/12; 13:00 ya pasada), AC-411 (6:00 del 11/12).
- Coherencia con SPEC aprobadas: dirección y teléfono del lavadero son obligatorios (SPEC-001 DEC-006), el plazo es configurable de 0 a 48 h (SPEC-002 DEC-108), los cambios de parámetros valen para operaciones nuevas (SPEC-002 DEC-111), el plazo se evalúa al confirmar (SPEC-004 BR-301, DEC-311), estados y "quién canceló" vienen de SPEC-004 BR-304 y BR-306, el precio guardado de SPEC-002 BR-112, la ocupación hasta el fin de SPEC-004 BR-308. Desactivar Polichado con reservas futuras (AC-416) y P2 el 10/12 (AC-418) es válido según SPEC-002 BR-113 y BR-107.
- La regla crítica 3.6 no aplica directamente (esta SPEC no crea ni mueve reservas); la concurrencia propia (recordatorio frente a cancelación o modificación) está en RNF-402, CL-405, AC-410 y AC-411.

## 2. Hallazgos críticos (bloqueantes)

### B1. BR-402 / DEC-403 contradicen la sección "Estados del recordatorio" en el caso No entregado (y no cubren la reserva sin recordatorio que se modifica)
- IDs: BR-402, DEC-403, RF-402, sección 7 "Estados del recordatorio", CL-402, AC-407.
- Problema: BR-402 dice "al confirmarse una modificación: si ya se envió, no se programa otro; si no, se anula y se aplican BR-400 y BR-401". Un recordatorio No entregado no "se envió" con éxito, así que según BR-402 se reprogramaría. Pero la sección de estados dice "Una reserva con recordatorio Enviado o No entregado no vuelve a tener recordatorio". Son dos lecturas incompatibles que el implementador y el qa-tester resolverían distinto. Además, la máquina de estados solo describe transiciones desde Programado y no dice qué pasa cuando una reserva que nunca tuvo recordatorio (se creó después de M, AC-402 b) se modifica a una hora lejana: BR-402 implica que sí se programa uno, pero no hay AC.
- Corrección propuesta: redactar BR-402 en términos de estados: "Al confirmarse una modificación: si la reserva tiene un recordatorio Enviado o No entregado, no se programa otro; si tiene uno Programado, pasa a Anulado; en ambos casos sin recordatorio Enviado o No entregado, se aplican BR-400 y BR-401 a la hora nueva (también si la reserva no tenía recordatorio)". Ajustar DEC-403 y RF-402 con el mismo texto y agregar a AC-407 un ejemplo b) con recordatorio No entregado y a AC-406 un ejemplo c) con una reserva creada después de M que se modifica a una hora con M futuro (resultado esperado explícito). Si el estudiante prefiere otra regla para No entregado, que lo decida; el revisor no la inventa.

## 3. Hallazgos importantes

### I1. Precisión del borde "ahora = M" (DEC-402, BR-401, CL-400, AC-402)
- Problema: M siempre cae en minuto exacto (franjas de 15/30/60 min y plazo en horas enteras), pero "ahora" tiene segundos. No está definido si una confirmación a las 7:00:40 cumple "ahora <= M". AC-402 solo prueba 7:00 y 7:01.
- Corrección: definir que la comparación se hace al minuto (o al segundo), con la misma precisión que SPEC-003 DEC-205 para la anticipación, y agregar a AC-402 el ejemplo del segundo dentro del minuto M.

### I2. OPEN-Q-410 (tolerancia de envío) debe responderse antes de aprobar, y falta qué pasa si el sistema no estaba funcionando a la hora M
- IDs: OPEN-Q-410, RF-401, AC-401, AC-402 a), AC-404, AC-406 a), AC-411.
- Problema: sin tolerancia, "a las 7:00 Carlos recibe" no es verificable de forma estricta; afecta a 5 AC, así que en la práctica sí es crítica para la testabilidad. Tampoco se dice qué pasa con un recordatorio cuya hora M pasó mientras el backend estaba detenido (relevante porque el proyecto corre en entorno local, contexto 3.8): ¿se envía tarde, se envía solo si aún no pasó la hora límite o se descarta?
- Corrección: que el estudiante responda OPEN-Q-410 (la propuesta del agente "nunca antes de M y a más tardar 1 minuto después" es razonable) y abrir OPEN-Q-411 para el recordatorio atrasado, con una regla y un AC.

### I3. DEC-403 (simplificación del agente) se aparta de la decisión 1 del estudiante y no es claramente "la opción más simple"
- IDs: DEC-403, BR-402, CL-402, AC-407, HU-401.
- Problema: la decisión 1 original dice "si la reserva se cancela o modifica, el recordatorio se anula o se reprograma", sin excepción. DEC-403 agrega que, si ya se envió, la hora nueva nunca tiene recordatorio. Consecuencia: un cliente que recibe el recordatorio y mueve la cita a otro día (AC-407: del 9/12 al 10/12) no recibe ningún recordatorio de la hora vigente, que es justo el beneficio de HU-400. Además, la regla "siempre anular y reprogramar al confirmar una modificación" tiene una rama menos que DEC-403, así que el argumento de simplicidad es discutible. La interpretación "un solo recordatorio por reserva" frente a "un solo recordatorio por hora vigente" es una decisión de negocio del estudiante.
- Corrección: pedir al estudiante que confirme explícitamente DEC-403 indicando las dos opciones: (a) la actual (máximo uno por reserva, con la consecuencia de AC-407) o (b) uno por hora vigente (al modificar siempre se anula el pendiente y se aplica BR-400/BR-401 a la hora nueva). Si elige (b), ajustar BR-402, CL-402, AC-407, AC-411, RNF-402 y la sección 14.

### I4. DEC-401 + DEC-404: al subir el plazo, el recordatorio puede llegar cuando ya no sirve
- IDs: DEC-401, DEC-404, BR-400, BR-403, CL-401, AC-403 b).
- Problema: no es una contradicción (está registrado como limitación y el mensaje lo avisa con el teléfono), pero deja sin cumplir el "para" de HU-400 ("poder cambiarla a tiempo") cada vez que el administrador sube el plazo. Es una consecuencia de negocio que el estudiante debe aceptar de forma explícita, no solo como "simplificación del agente".
- Corrección: en la confirmación de DEC-401 y DEC-404, presentar al estudiante el ejemplo de AC-403 b) y anotar la aceptación en "Limitaciones aceptadas" citando HU-400. Anotar también que la hora límite del mensaje es indicativa: si el plazo cambia después del envío, se aplica el vigente al confirmar (SPEC-004 BR-301).

### I5. Rango sin máximo de días frente a "un mensaje de texto" de Telegram
- IDs: DEC-408, BR-407, BR-411, AC-422, RNF-403.
- Problema: el reporte de ocupación lleva una línea por día y no hay máximo de días; un rango de un año produce unas 365 líneas. Telegram limita la longitud de cada mensaje (es una restricción del servicio externo, contexto 2.3), así que AC-422 ("recibe un mensaje de texto") no se puede cumplir para rangos largos y el comportamiento no está definido.
- Corrección: preguntar al estudiante (nueva OPEN-Q) si se pone un máximo de días al rango de ocupación (o a todos los reportes) o si el reporte puede dividirse en varios mensajes; reflejar la respuesta en BR-407/BR-411 y agregar un AC de borde. El revisor no propone la cifra.

### I6. AC-420 tiene un "Dado" imposible con los datos comunes y con SPEC-002
- IDs: AC-420 (también CL-409).
- Problema: los datos comunes de AC-412 a AC-418 dicen que el 1/12 solo está R1, mientras AC-420 supone 2 reservas a las 9:00 ese día. Además, cambiar el 10/12 el horario de los martes a 8:00-9:30 lo rechazaría SPEC-002 (BR-107, DEC-114) por R7 (martes 15/12 a las 11:30, fuera del nuevo horario) y, con un solo puesto, habría que revisar también la capacidad. El caso no se puede montar tal como está escrito.
- Corrección: dar a AC-420 un escenario propio y explícito ("lavadero C, sin reservas futuras los martes...", o fechas de reservas pasadas compatibles) y aclarar al inicio de AC-419 y AC-420 que no usan los datos comunes.

## 4. Hallazgos menores

- m1. AC-409 no se puede distinguir de otros AC: a la hora M la reserva solo puede estar Confirmada o Cancelada (M es anterior al inicio y En atención, Finalizada y No asistió exigen ahora >= inicio, SPEC-004 BR-307), y la Cancelada ya queda cubierta por AC-405 y AC-410. Además su "Dado" remite a "por ejemplo, ... AC-410". Corrección: reescribirlo con datos concretos (cancelación registrada a las 6:59 del 9/12; a las 7:00 no se envía) o fusionarlo con AC-405/AC-410.
- m2. AC-411 mezcla dos escenarios unidos por "o" y no da las horas en que se confirman las dos modificaciones ni los dos resultados posibles del caso simultáneo. Corrección: separar en a) y b), poner horas concretas (p. ej. 8/12 15:00 y 8/12 16:00) y, en b), enumerar los dos resultados válidos como en AC-410.
- m3. AC-421 no dice estado, fecha de la modificación ni conteo esperado, y choca con los datos comunes (que no incluyen esa reserva). Corrección: dar la reserva completa (por ejemplo, Confirmada, modificada el 25/11 del 30/11 9:00 al 2/12 14:00) y las cantidades esperadas en noviembre y diciembre.
- m4. AC-419 no tiene fecha ni nombre de lavadero. Corrección: dar fecha (p. ej. martes 1/12/2026) y lavadero.
- m5. Salidas no definidas (DEC-414): ¿qué muestra "ingresos" si hay reservas en el rango pero ninguna Finalizada (¿0 pesos?) y "servicios" si todas están Canceladas (¿lista vacía o "no hay reservas"?)? ¿Y ocupación con rango sin reservas (¿0 % por día?)? Además, DEC-414 ("no hay reservas en el rango") prevalece sobre BR-408 ("los estados sin reservas aparecen con 0") sin decirlo. Corrección: definir esas salidas y la precedencia, con un ejemplo en AC-414.
- m6. CL-408 y DEC-414: la rama "sin puestos Activos" no ocurre en un lavadero Activo (SPEC-002 DEC-113) y la sección 16 la manda a probar con un lavadero En configuración, pero la SPEC no dice si el administrador puede consultar reportes con el lavadero En configuración. Corrección: decidir si los reportes están disponibles en ese estado; si no, eliminar la rama; si sí, agregar el ejemplo al AC.
- m7. Ocupación de días que hoy están cerrados pero tuvieron reservas: se muestran como "cerrado" y ocultan horas reservadas. Corrección: mencionarlo en la limitación de DEC-411.
- m8. AC-414 c) dice "faltan las dos fechas" cuando se envió una. Corrección: "se requieren dos fechas (inicial y final)".
- m9. HU-403 agrupa dos reportes independientes (valor de finalizados y servicios más pedidos). Se acepta por el límite de 5 HU del estudiante, pero conviene anotarlo para que el implementador pueda partirla en dos entregas.
- m10. HU-402: el beneficio "conocer cómo va la operación" es genérico. Sugerencia: "para detectar cancelaciones y reservas sin atención registrada".

## 5. Sobre las decisiones del agente (DEC-401 a DEC-404 y DEC-414)

- DEC-401: coherente con SPEC-002 DEC-111; consecuencia de negocio en I4. Requiere confirmación explícita.
- DEC-402: coherente con SPEC-003 DEC-205 en el borde incluido; falta la precisión del borde (I1).
- DEC-403: es la más delicada: restringe la decisión 1 del estudiante y la simplicidad es discutible (I3); además genera la contradicción B1.
- DEC-404: coherente con SPEC-004 BR-301 y SPEC-001 DEC-006 (dirección y teléfono obligatorios); consecuencia en I4.
- DEC-414: el redondeo y el texto para rango vacío son razonables; deja salidas sin definir (m5) y una rama que puede ser inalcanzable (m6).
- Condición de aprobación: la SPEC no debe pasar a aprobadas mientras el estudiante no confirme por escrito estas cinco decisiones (la propia SPEC lo pide en "Siguiente paso").

## 6. Texto para el specification-agent

continuar SPEC-005 con estas correcciones:
1. (B1) Reescribir BR-402, DEC-403 y RF-402 en términos de los estados del recordatorio: con recordatorio Enviado o No entregado no se programa otro; con uno Programado, pasa a Anulado y se aplican BR-400 y BR-401 a la hora nueva; si la reserva no tenía recordatorio, también se aplican BR-400 y BR-401. Alinear la sección "Estados del recordatorio" (agregar el caso "sin recordatorio") y agregar AC-407 b) (No entregado y luego modificación) y AC-406 c) (reserva creada después de M que se modifica a una hora con M futuro).
2. (I1) Definir la precisión de la comparación ahora <= M (al minuto o al segundo, como SPEC-003 DEC-205) y agregar el ejemplo a AC-402.
3. (I2) Presentar al estudiante OPEN-Q-410 como necesaria para la verificación de AC-401, AC-402, AC-404, AC-406 y AC-411, y abrir una OPEN-Q nueva sobre el recordatorio cuya hora M pasó con el sistema detenido (enviar tarde, enviar solo antes de la hora límite o descartar), con su BR y AC.
4. (I3) Pedir al estudiante que confirme DEC-403 entre (a) un recordatorio por reserva (actual, con la consecuencia de AC-407) y (b) un recordatorio por hora vigente; si elige (b), ajustar BR-402, CL-402, AC-407, AC-411, RNF-402 y la sección 14.
5. (I4) Al pedir la confirmación de DEC-401 y DEC-404, mostrar el ejemplo de AC-403 b) y registrar la aceptación en "Limitaciones aceptadas" citando HU-400; anotar que la hora límite del mensaje es indicativa.
6. (I5) Abrir una OPEN-Q sobre el límite de longitud de mensajes de Telegram frente al rango sin máximo (máximo de días o varios mensajes) y reflejar la respuesta en BR-407, BR-411 y AC-422 con un AC de borde.
7. (I6) Reescribir AC-420 con un escenario propio, coherente con SPEC-002 BR-107 y DEC-114, y aclarar que AC-419 y AC-420 no usan los datos comunes.
8. (m1 a m4) Reescribir AC-409 con datos concretos o fusionarlo; separar AC-411 en a) y b) con horas y resultados válidos; completar AC-421 (estado, fecha de modificación y cantidades esperadas); dar fecha y lavadero a AC-419.
9. (m5, m6) Definir las salidas de ingresos sin Finalizadas, servicios con solo Canceladas y ocupación sin reservas, y la precedencia de "no hay reservas en el rango" sobre BR-408; decidir si los reportes están disponibles con el lavadero En configuración y ajustar CL-408 y la sección 16.
10. (m7 a m10) Agregar a la limitación de DEC-411 los días hoy cerrados con reservas pasadas; corregir el texto de AC-414 c); anotar la posible división de HU-403; precisar el beneficio de HU-402.
11. No marcar la SPEC como aprobada hasta que el estudiante confirme por escrito DEC-401, DEC-402, DEC-403, DEC-404 y DEC-414.
