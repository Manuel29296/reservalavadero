# Verificación corta: SPEC-005 v1.4 y SPEC-004 v1.3

Revisor: user-story-reviewer. Fecha: 2026-11-25. Tipo: verificación corta y focalizada. Solo revisa si se resolvieron B1 e I1 a I4 del informe docs/specs/revisiones/SPEC-005_v1.3_SPEC-004_v1.2_revision.md y si las correcciones traen problemas nuevos bloqueantes o importantes. No es una revisión completa.
Archivos revisados: docs/specs/borradores/SPEC-005/SPEC-005_v1.4.md, docs/specs/borradores/SPEC-004/SPEC-004_v1.3.md, docs/specs/aprobadas/SPEC-001_v1.4.md (BR-002, BR-003, BR-009, DEC-020) y RESERVALAVADERO_CONTEXTO.md. No se modificó ninguna SPEC.

## 1. Resumen
- SPEC-005 v1.4 (Candidata, modo Cambio): 7 HU (HU-400 a HU-406), 30 AC, 15 BR, 32 DEC.
- SPEC-004 v1.3 (Candidata, modo Cambio): 7 HU (HU-300 a HU-306), sin cambios de conteo; se agrega DEC-315.
- Veredicto: **lista para aprobación**. B1, I1, I2, I3 e I4 quedaron resueltos. No encontré problemas nuevos bloqueantes ni importantes. Hay dos observaciones menores nuevas (sección 4) que el estudiante puede aplicar o no.
- Pendiente para el estudiante (confirmado que es su decisión): ratificar al aprobar que DEC-427 a DEC-431 y DEC-315 recogen lo que respondió. La IA propone y el estudiante decide; este informe no aprueba nada.

## 2. Estado de los hallazgos anteriores

| Hallazgo | Estado | Evidencia |
|---|---|---|
| B1. OPEN-Q-414 sin responder (finalidad de los datos frente al aviso versión 1) | Resuelto | SPEC-005 DEC-427 (el aviso versión 1 cubre la consulta; finalidad operativa "conocer el historial de atención de mis clientes en mi lavadero"; el teléfono se mantiene; limitación del uso del teléfono fuera del bot). OPEN-Q-414 respondida (sección 15). HU-405 y HU-406 ya no mencionan descuentos (sección 4). Uso comercial fuera de alcance (sección 14, DEC-426). Restricciones y Limitaciones aceptadas (sección 13). SPEC-004 lo refleja en Contradicciones y en DEC-308. La finalidad operativa encaja con el texto de SPEC-001 DEC-020 ("la operación de los lavaderos que uses"). |
| I1. SPEC-004 BR-300 y AC-300 h) contradecían el permiso nuevo | Resuelto | SPEC-004 BR-300 termina con "La consulta del historial de los clientes del lavadero por su administrador se rige por SPEC-005 BR-406 y BR-414". Con eso, el encabezado de AC-300 ("solo se permite según BR-300") ya no choca con g). AC-300 h) quedó con el texto propuesto: el operario no ve el historial de clientes y el administrador llega a él solo desde Reportes (SPEC-005 AC-400 f y AC-428). Lo respalda DEC-315 a) y b), autorizada por el estudiante. |
| I2. Menciones a "Reportes (SPEC-006)" | Resuelto | SPEC-004, sección 12: una sola dependencia, "Notificaciones y reportes (SPEC-005, que reemplaza a SPEC-006)", que incluye el historial de clientes (HU-405 y HU-406). Sección 14: "Reportes (SPEC-005)". DEC-315 c). |
| I3. Historial pedido directo para un usuario que no sale en la lista | Resuelto | SPEC-005 DEC-428: si el usuario no tiene ninguna reserva en A, se rechaza con el mensaje de SPEC-001 BR-002, sin nombre y sin revelar si existe. Está igual en BR-406, BR-414 (viñeta Historial), RF-410, RNF-401, paso 9, E1, CL-413, el modelo de dominio y AC-429 g) (Julia y persona sin rol, misma respuesta). El caso del cliente que solo tiene reservas Canceladas está decidido en DEC-431 m5, BR-414 y CL-414 (ver sección 3). |
| I4. HU-405 no era pequeña | Resuelto | SPEC-005 DEC-429: HU-405 (lista) y HU-406 (historial). Sección 16: RF-409, AC-426 y AC-427 van con HU-405; RF-410 y AC-428 van con HU-406; AC-429 con las dos. Quedan 7 HU (máximo 8) y 30 AC. También se resolvió m1 ("clientes frecuentes" ya no aparece en el texto). |

## 3. Caso pedido: Gloria (cliente de A que solo tiene reservas Canceladas)
Datos: R5 de Gloria en A, Cancelada por el lavadero. Gloria no aparece en la lista (BR-414, viñeta Lista; CL-414; AC-426), así que desde el bot no se puede abrir su historial (limitación aceptada, DEC-431 m5). Si Ana pide su historial directamente al backend, recibe R5 (BR-414, viñeta Historial).

Conclusión: **es coherente**. No encontré contradicción.
- Con DEC-424: "desde la lista" describe cómo se llega al historial en el bot, no una condición del backend. La condición del backend quedó escrita en DEC-428 y en el modelo de dominio: el historial se entrega si el usuario tiene al menos una reserva en el lavadero, en cualquier estado. Gloria tiene R5. DEC-424 incluye las canceladas en el historial ("todas sus reservas pasadas y canceladas"), así que lo que recibe Ana es R5.
- Con DEC-428: el rechazo es solo para usuarios sin ninguna reserva en A. Gloria no entra en ese caso. DEC-431 m5 lo dice de forma explícita.
- Con BR-406: Ana tiene A, el rol administrador y A Activo. El historial solo incluye reservas de A. Se cumple.
- Con BR-414: la viñeta Historial cubre este caso de forma literal.
- Con SPEC-001 BR-002: el mensaje de rechazo no debe revelar datos de otro lavadero ni de otros usuarios. Aquí no hay rechazo, y lo que se entrega es una reserva de A al administrador de A. Saber que Gloria tiene reservas en A es información del propio lavadero de Ana, no de otro. Además, R5 la canceló el lavadero, así que Ana ya conocía esa reserva.
- Con SPEC-001 BR-003: Ana accede solo a información del lavadero donde tiene rol y que su rol permite. Desde la v1.4 ese permiso existe (SPEC-005 BR-406, SPEC-004 BR-300 y BR-312).
- Diferencia de trato entre Julia (rechazo) y Gloria (historial): no filtra nada de otro lavadero. Lo único que distingue es si el usuario tiene reservas en A, y eso es un dato de A.

Observación sobre cómo se prueba (menor, sección 4, n1): ningún AC verifica la parte de aceptación de este borde. AC-429 g) prueba el rechazo (Julia), pero no hay ejemplo que pruebe que se entrega el historial de Gloria. Por eso, una implementación que rechazara a cualquier usuario que no sale en la lista pasaría todos los AC.

## 4. Problemas nuevos
Bloqueantes: ninguno.
Importantes: ninguno.
Menores (no impiden aprobar; el estudiante decide):
- n1. Falta un ejemplo de aceptación para el caso Gloria (SPEC-005 BR-414 viñeta Historial, DEC-431 m5, CL-414). Corrección propuesta, sin AC nuevo (se mantienen los 30): agregar a AC-428 un ejemplo e): "Ana, con A y el rol administrador elegidos, pide directamente al backend el historial de Gloria en A: recibe R5, 04/12/2026 10:00 a 11:00, Polichado, Automóvil, 80000 pesos, Cancelada, canceló el lavadero". Luego, actualizar la trazabilidad de CL-414 y de RF-410.
- n2. El beneficio de HU-406 ("para conocer el historial de atención de mis clientes en mi lavadero") casi repite el objetivo ("consultar el historial de un cliente"). El texto es literal del estudiante (DEC-427), así que solo se señala. Si quiere, puede precisarlo con el uso operativo concreto que tenga en mente, sin volver a lo comercial.

## 5. Texto para el specification-agent (opcional, solo si el estudiante acepta n1 y n2)
"continuar SPEC-005 con estas correcciones: 1) agregar a AC-428 un ejemplo e) en el que Ana, con A y el rol administrador elegidos, pide directamente al backend el historial de Gloria en A y recibe R5 (04/12/2026 10:00 a 11:00, Polichado, Automóvil, 80000 pesos, Cancelada, canceló el lavadero), sin AC nuevo, y actualizar la trazabilidad de CL-414, RF-410 y DEC-431 (n1); 2) si el estudiante lo decide, precisar el beneficio de HU-406 para que no repita el objetivo (n2). Mantener 30 AC."
