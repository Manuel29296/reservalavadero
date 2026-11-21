# Informe de revisión de SPEC-003 v1.0

## 1. Resumen
- SPEC revisada: SPEC-003 v1.0, Disponibilidad y creación de reservas (Candidata). Archivo: docs/specs/borradores/SPEC-003/SPEC-003_v1.0.md. No se modificó.
- Total: 7 HU (HU-200 a HU-206), 11 RF, 3 RNF, 15 BR, 8 CL, 30 AC, 4 preguntas abiertas pendientes (OPEN-Q-210 a 213), unas 260 líneas.
- Veredicto: **requiere correcciones**. La estructura es sólida (concurrencia, reasignación, fin excluido, zona horaria y límites de forma cumplidos), pero hay 5 hallazgos críticos: un rol inválido, dos AC que no prueban lo que dicen, AC sin formato Dado/Cuando/Entonces y una contradicción no declarada con SPEC-002.
- Comprobado contra SPEC-001 v1.4 y SPEC-002 v1.1: existen y se usan bien BR-002, BR-003, BR-009, BR-016, BR-018, DEC-015 (SPEC-001) y BR-102 a BR-107, BR-112, BR-113, RF-111, DEC-107, DEC-108 (SPEC-002). Los IDs 200 a 229 no chocan con los de 001 a 023 ni 100 a 128.
- Nota: no pude identificar qué son "D1-D3" en el archivo. Asumí que se refieren a las decisiones DEC-200 a DEC-212 de la SPEC. Si D1-D3 son otra cosa, indícalo.

### Verificaciones pedidas (resultado)
| Verificación | Resultado |
|---|---|
| ≥2 AC de concurrencia | Cumple: AC-220 a AC-224 (5), cada uno con datos concretos. |
| ≥1 AC de reasignación al desactivar puesto | Cumple en forma: AC-227 (reasigna) y AC-228 (imposible, caso de SPEC-002 AC-109a). Falta el caso intermedio (hallazgo C5). |
| Condición "simultáneas ≤ puestos Activos" | Cumple en BR-203 y DEC-207; AC-206, AC-209 y AC-224 la ejercitan. AC-209 tiene un defecto (C3). |
| Todo o nada | Cumple: BR-205, BR-206, AC-209, AC-228, CL-207. |
| Zona horaria America/Bogota | Cumple en DEC-202, BR-214, restricción 13. AC-229 es débil (m6). |
| Máx. 8 HU, 15 BR, ≤30 AC, ~300 líneas, IDs desde 200 | Cumple (7, 15, 30, ~260, 200+). Pero los 30 AC agrupan unos 45 escenarios (m8). |
| Sin decisiones técnicas | Cumple en lo esencial. Solo "atómica" en BR-210 roza lo técnico (m9). |
| OPEN-Q-210 a 213 | Revisadas abajo; ninguna impide aprobar por sí sola, pero 210 y 211 tienen más peso del que declara la SPEC. |

## 2. Hallazgos críticos (impiden aprobar)

**C1. HU-203, rol inválido.** Dice "Como lavadero, quiero...". "Lavadero" no es uno de los roles válidos (administrador, operario, cliente; contexto 2.3).
- Corrección: reescribir con rol válido. Por ejemplo, "Como administrador, quiero que ninguna reserva se superponga ni exceda mis puestos Activos, ni siquiera con solicitudes simultáneas, para no tener cruces en mi agenda". Si se prefiere el cliente, "...para que mi cita no se cruce con otra". Ajustar "Actores" si cambia.

**C2. AC-210, contradice BR-207 con los parámetros de la SPEC.** Dado ahora = 10:30 y la anticipación mínima de 1 hora supuesta, el inicio mínimo es 11:30. El AC reserva de 11:00 a 12:00, que BR-207 rechaza por anticipación. El AC no prueba "reservas iniciadas no se mueven".
- Corrección: declarar anticipación 0 en ese AC, o mover "ahora" a 9:30 (R1 iniciada de 9:00 a 11:30) y mantener la nueva a 11:00, o subir los horarios para respetar 1 hora.

**C3. AC-209, la hora de inicio no es una franja válida.** El AC reserva a las 10:45 (de 10:45 a 11:15), pero con intervalo de 30 minutos y apertura a las 8:00 las horas válidas son 10:30 y 11:00 (BR-202). La solicitud se rechazaría por franja, no por capacidad, y el AC no prueba el todo o nada.
- Corrección: usar intervalo de 15 minutos en ese AC, o una hora alineada. Por ejemplo, con R1 10:00-11:00 y R2 10:30-11:30, pedir 10:30-11:00 (30 minutos). Habría 3 simultáneas de 10:30 a 11:00 y se rechaza por capacidad.

**C4. Formato Dado/Cuando/Entonces incumplido en varios AC.** La sección "Verificación" afirma que los 30 lo cumplen y no es cierto.
- AC-202, AC-204 y AC-205 son listas de ejemplos ("Con... a)... las horas válidas son...") sin Dado/Cuando/Entonces.
- AC-203 y AC-229 no tienen "Cuando".
- AC-201b y AC-223 no tienen "Dado" (AC-223 empieza en "Cuando").
- AC-205 cierra con "Al intentar reservar un día más allá, se rechaza" sin dato concreto (qué fecha y hora, qué mensaje).
- Corrección: reescribir cada uno con las tres partes y datos concretos. Por ejemplo, AC-205: "Dado ahora 7/12/2026 8:00 y horizonte 30 días, cuando el cliente intenta confirmar el 6/1/2027 a las 8:30 por el backend, entonces se rechaza indicando que supera el horizonte y no se crea nada". Añadir al menos un AC de rechazo al confirmar una hora inválida (fuera de franja, fuera de horario, sin anticipación) con mensaje que indique el motivo, para cubrir E3 (hoy E3 no tiene AC de rechazo, solo de oferta).

**C5. BR-206 / OPEN-Q-211, contradicción no declarada con SPEC-002 y caso sin AC.** La SPEC dice "Contradicciones: ninguna", pero la regla literal de BR-206 ("reasignar cada una a otro puesto Activo libre", sin mover otras reservas) es más estricta que SPEC-002 RF-111 y BR-107, que rechazan solo si en algún instante hay más simultáneas que puestos Activos. Ejemplo que SPEC-002 acepta y BR-206 literal rechaza:
- Quedan 2 puestos Activos tras desactivar P1. En P2 hay A 9:00-9:30 y B 10:00-10:30. En P3 hay C 9:35-9:55. En P1 está R1 de 9:25 a 10:05.
- La simultaneidad máxima nunca pasa de 2, así que SPEC-002 acepta desactivar P1.
- R1 no cabe en P2 (cruza A y B) ni en P3 (cruza C). Solo cabe si se mueve C a P2.
- Esto es el mismo reacomodo que DEC-207 permite al crear. Ningún AC cubre este caso.
- Además, la sección "No invención" afirma que ninguna inferencia define un AC, pero OPEN-Q-211 define BR-206 y el alcance de AC-227 y AC-228.
- Corrección: pedir al estudiante que resuelva OPEN-Q-211 antes de aprobar (marcarla como crítica o aceptar la propuesta del agente). Si se acepta, BR-206 debe usar la misma regla de BR-205 y agregarse un AC de reasignación con reacomodo (el ejemplo de arriba, con horas alineadas a la franja). Si se rechaza, declarar en "Contradicciones" que BR-206 puede rechazar cambios que SPEC-002 aceptaría. Corregir la verificación en cualquier caso.

## 3. Hallazgos menores

**m1. Tamaño de HU (criterio "pequeña").**
- HU-201 reúne resumen, confirmación, asignación de puesto, reacomodo, mensaje de confirmación y registro (5 RF, AC-207 a AC-213). Sugerencia: separar "resumen y confirmar" (AC-211, 212, 213) de "asignación y reacomodo" (AC-207 a 210).
- HU-200 tiene 8 AC y mezcla consulta, horario, anticipación, horizonte y zona horaria.
- HU-204 mezcla dos objetivos (máximo y duplicados). Puede dividirse.
- El límite de 8 HU permite una HU más, no tres. Alternativa: dejar las HU y anotar que se estimarán por AC.

**m2. Independencia.** HU-202 y HU-203 describen propiedades de la creación (HU-201), no valor aislable. Aceptable, pero HU-202 repite la parte del "para" ("sin empezar de cero" no tiene medida). Definir: "ve las horas libres de esa fecha y servicio sin repetir tipo y servicio".

**m3. RF-210 mal redactado.** "...el usuario, su rol, el lavadero y su lavadero y rol elegidos...". Corregir a "el usuario, su rol, el lavadero y su lavadero y rol elegidos" por "el usuario, su rol, el lavadero sobre el que actúa y su lavadero y rol elegidos" (como SPEC-001 RF-010).

**m4. Permisos de la reasignación.** RF-209 y BR-206 no dicen qué rol ejecuta la desactivación ni qué pasa si otro rol lo intenta. Referenciar SPEC-002 BR-100 y RF-110 (rechazo con el mensaje de SPEC-001 BR-002) y añadir una frase en BR-206.

**m5. AC-200 y operario con rol cliente.** Dice que un "operario de A" es rechazado. SPEC-001 BR-018 permite que el operario se asocie como cliente de A. Precisar "un operario de A con el rol operario elegido", y dejar claro que con el rol cliente elegido sí puede reservar.

**m6. AC-229, zona horaria débil.** Solo comprueba que 16:00 se muestre como 16:00 y menciona "vencimiento de las reservas", término que no existe en esta SPEC. Reemplazar por un caso con borde: ahora 7:00 hora de Bogotá, inicio 8:00 aceptado (anticipación de 1 hora) y 7:59 rechazado. Quitar "vencimiento".

**m7. AC-226, separación débil.** "Ni el cliente ni las consultas revelan reservas ni puestos de otro lavadero" no tiene datos. Concretar: cliente X con reservas en A y B ve solo las suyas agrupadas; el cliente de B que consulta disponibilidad en A es rechazado (ya en AC-200); el administrador de B no ve reservas de A.

**m8. 30 AC con ~45 escenarios.** AC-201 (a, b, c), AC-202 (a a d), AC-204, AC-206, AC-214, AC-221 agrupan varios escenarios. Cumple el límite de forma, pero cada AC debe ser comprobable por separado. Mantener la numeración y el límite, pero separar los escenarios con letras en pruebas.

**m9. Palabras ambiguas o técnicas.**
- "mensaje claro" (RF-203, RF-205, AC-218, AC-219) sin medida. Definir contenido mínimo (motivo + horas libres).
- "de inmediato" (RF-207, AC-213). Definir, por ejemplo, "en la misma respuesta de la confirmación".
- "atómica" (BR-210) es vocabulario técnico. Cambiar a "si dos clientes piden el último cupo a la vez, solo uno lo obtiene".
- "reacomodo del mismo día" (BR-205, DEC-207) no dice el día de referencia (el de la reserva nueva). Precisar.

**m10. Orden de validaciones sin definir.** Un cliente en el máximo que repite una reserva idéntica, o que pide una hora ya llena, ¿qué mensaje recibe primero: "ya tienes esa reserva", máximo, cupo? Agregar un orden en BR-209 o BR-208.

**m11. AC-225 depende de otra SPEC.** Usa una reserva "cancelada" e "iniciada", estados definidos en SPEC-004. Marcar la dependencia o usar solo "iniciada", que sí se define aquí por tiempo (DEC-206).

**m12. Sin AC de concurrencia entre desactivar un puesto y crear una reserva.** SPEC-002 AC-110 y AC-111 lo cubren desde la configuración, pero HU-206 y BR-206 no tienen el suyo. Sugerencia: agregar un AC (hay espacio solo si se fusiona algo; ver m8).

**m13. Opciones de menú.** SPEC-001 BR-019 deja a SPEC-003 agregar las opciones de reserva del cliente. La SPEC no las lista (reservar, mis reservas activas). Añadir una línea.

**m14. Mensaje de abandono sin AC.** BR-211 y E6 cubren cancelar el resumen (AC-211), pero "no confirma" por inactividad depende de OPEN-Q-213 y no tiene AC. Si el estudiante acepta 30 minutos, agregar un AC (29 minutos continúa, 30 se descarta, como SPEC-002 BR-114).

## 4. Preguntas abiertas
- **OPEN-Q-210 (reserva en curso al desactivar un puesto).** Correcta como pregunta. Falta aclarar un efecto adicional: mientras esa reserva siga, ¿cuenta para la simultaneidad (BR-203) y sigue bloqueando su puesto Inactivo? La propuesta (se atiende hasta terminar, se define en SPEC-004) es razonable. Pedir también que se diga si cuenta para la disponibilidad.
- **OPEN-Q-211.** Ver C5. Debería resolverse antes de aprobar.
- **OPEN-Q-212.** Correcta; aceptar la propuesta. La cuenta del AC-205 es coherente (7/12/2026 + 30 días = miércoles 6/1/2027). Anotar en el AC que la hora límite es 8:00 por ser el borde incluido.
- **OPEN-Q-213.** Correcta; aceptar. Agregar el AC de m14 si se acepta.

## 5. Texto listo para el specification-agent

continuar SPEC-003 con estas correcciones:
1. HU-203: cambiar el rol "lavadero" por administrador (o cliente) y ajustar el "para". Corregir "Actores" si cambia.
2. AC-210: la nueva reserva de 11:00 con "ahora" 10:30 viola la anticipación de 1 hora. Fijar anticipación 0 en el AC o cambiar las horas, sin perder el caso (reserva iniciada no se mueve, R3 pasa a P2, la nueva queda en P1).
3. AC-209: la hora 10:45 no es franja válida con intervalo de 30. Usar 10:30-11:00 con R1 10:00-11:00 y R2 10:30-11:30 (3 simultáneas de 10:30 a 11:00), o declarar intervalo de 15 minutos. Mantener que R1 y R2 no cambian de puesto.
4. Reescribir en formato Dado/Cuando/Entonces con datos concretos: AC-201 b, AC-202 (a a d), AC-203, AC-204, AC-205, AC-223 y AC-229. Dar a AC-205 una fecha, hora y mensaje de rechazo concretos. Agregar al menos un AC de rechazo al confirmar una hora inválida (fuera de franja, de horario, de anticipación) con el motivo en el mensaje. Corregir la afirmación de "Verificación" sobre el formato.
5. BR-206 y OPEN-Q-211: pedir al estudiante que resuelva OPEN-Q-211 antes de aprobar. Si se acepta, BR-206 usa las condiciones de BR-205 y se agrega un AC de reasignación con reacomodo (por ejemplo, P2 con A 9:00-9:30 y B 10:00-10:30, P3 con C 9:30-10:00... ajustado a franjas válidas, y R1 de P1 que solo cabe si se mueve C). Si se rechaza, declarar en "Contradicciones" que BR-206 puede rechazar cambios que SPEC-002 acepta. Corregir la sección "No invención", que hoy dice que ninguna inferencia define un AC.
6. Menores: reescribir RF-210; indicar en BR-206 qué rol desactiva y qué pasa si otro rol lo intenta (SPEC-002 BR-100, RF-110); precisar "operario de A" en AC-200; reforzar AC-229 (borde 7:59 y 8:00; quitar "vencimiento") y AC-226 (datos concretos); definir "mensaje claro" y "de inmediato"; cambiar "atómica" en BR-210; precisar el día de referencia del reacomodo; fijar el orden de validaciones; marcar la dependencia de AC-225 con SPEC-004; añadir las opciones de menú del cliente (SPEC-001 BR-019); valorar dividir HU-201 y HU-204.
7. Preguntas: ampliar OPEN-Q-210 (¿la reserva en curso cuenta para la simultaneidad y la disponibilidad?); si el estudiante acepta OPEN-Q-212 y OPEN-Q-213, registrarlas como DEC, actualizar BR-207 y BR-211 y agregar el AC de abandono a los 30 minutos.
