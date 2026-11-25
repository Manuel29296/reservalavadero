# Revisión corta de SPEC-005 v1.1 (Notificaciones y reportes)

Revisor: user-story-reviewer
Fecha: 2026-11-25
Archivo revisado: docs/specs/borradores/SPEC-005/SPEC-005_v1.1.md (Candidata)
Referencia: docs/specs/revisiones/SPEC-005_v1.0_revision.md
Alcance: verificación corta, pedida por el coordinador. Se revisó solo B1, las decisiones DEC-401 a DEC-404, DEC-414 a DEC-420 y una observación sobre DEC-421. No es una revisión INVEST completa ni se volvieron a revisar los menores de la v1.0.

## 1. Resumen
- SPEC y versión: SPEC-005 v1.1, Candidata. 5 HU (HU-400 a HU-404), 26 AC.
- Veredicto: **lista para aprobar**. No hay hallazgos críticos. Hay 4 observaciones menores que no bloquean y que el estudiante puede corregir ahora o dejar así. Antes de aprobar, el estudiante debe confirmar DEC-421 y que el máximo de 31 días aplica a los cuatro reportes (DEC-419), como dice la propia SPEC en "Siguiente paso".

## 2. Verificación

### 2.1 B1: resuelto
- DEC-400, DEC-403, RF-402, BR-402, la sección "Estados del recordatorio", A3, E5, CL-402, CL-403 y CL-405 aplican la misma regla. Al confirmarse una modificación se anula el Programado, si lo hay, y se aplican BR-400 y BR-401 a la hora nueva. Esto vale cualquiera sea el estado del anterior (Enviado, No entregado, Descartado) o aunque la reserva no haya tenido recordatorio. Nunca hay más de uno pendiente.
- Ya no aparece el texto de la v1.0 ("si ya se envió, no se programa otro" y "no vuelve a tener recordatorio"), salvo en el historial.
- El caso "sin recordatorio" está en la sección de estados y lo prueba AC-406 c). R2 se confirma a las 7:30, cuando M = 7:00 ya pasó. Se modifica a las 7:45, antes de la hora límite de las 8:00. El nuevo M es el 10/12 a las 11:00. Los cálculos cuadran.
- El caso No entregado lo prueba AC-407 b). La modificación del 9/12 a las 7:30 queda antes de la hora límite de las 8:00 y el nuevo M es el 10/12 a las 11:00. Los cálculos cuadran.

### 2.2 Decisiones del estudiante
- DEC-403: está reflejada en BR-402, RNF-402, el modelo de dominio y la sección 14. AC-406, AC-407 y AC-411 la prueban: en AC-411 a) solo llega el recordatorio del 11/12 a las 6:00, y en AC-411 b) hay dos resultados válidos y nunca dos pendientes. Es coherente.
- DEC-415: comparación al minuto. Está en DEC-402, BR-401 y CL-400, y AC-402 c) usa el ejemplo de las 7:00:40. Es coherente.
- DEC-416: la tolerancia está en RNF-404 y en la convención al inicio de la sección 11 ("A las HH:MM" significa nunca antes y a más tardar 1 minuto después). AC-401 prueba que a las 6:59 no se ha enviado nada. Es coherente.
- DEC-417: está en BR-413, el estado Descartado, A5, CL-412 y en Limitaciones aceptadas. AC-423 prueba 7:40 (se envía), 8:00 (borde incluido, se envía), 8:01 (queda Descartado) y la reserva cancelada antes (no se envía). Es coherente.
- DEC-418: está en BR-403 (la hora límite es indicativa), CL-401 y AC-403 b), y en Limitaciones aceptadas ligada a HU-400. Es coherente.
- DEC-419: está en DEC-408, BR-407, RF-407 y la sección 14. AC-424 prueba 31 días (31 líneas), 32 días (rechazo) y el comando de estados. Del 01/12/2026 al 01/01/2027 hay 32 días, así que el ejemplo es correcto.
- DEC-420: está en BR-406, RF-408, E2 y CL-408, y se quitó la rama "sin puestos Activos" de DEC-414 y de BR-411. AC-425 prueba la consulta por el bot y directamente al backend. Es coherente con SPEC-002 DEC-113.
- DEC-401, DEC-402, DEC-404 y DEC-414: están marcadas como confirmadas por el estudiante, sin cambios de contenido salvo el ajuste de DEC-414 por DEC-420 y DEC-421.

### 2.3 DEC-421
- No tiene problemas. Es coherente con BR-407 a BR-411 y con AC-414 d) a g), y define la precedencia sobre los estados en 0. Solo falta que el estudiante la confirme.

## 3. Hallazgos críticos
Ninguno.

## 4. Observaciones menores (no bloquean)
- n1. BR-413 frente a la sección de estados: BR-413 manda a Descartado el recordatorio atrasado si la reserva "no sigue Confirmada", pero la sección de estados lleva a Anulado el caso "la reserva ya no está Confirmada a la hora de enviarlo". En la práctica no ocurre, porque la cancelación ya anula el recordatorio (BR-402), pero las dos redacciones no coinciden. Corrección sugerida: en BR-413, "si la reserva ya no está Confirmada, pasa a Anulado; si pasó la hora límite, pasa a Descartado".
- n2. Modelo de dominio y DEC-400: "a lo sumo uno por cada hora vigente" se puede leer como "por cada valor de hora". Hay un caso que choca con esa lectura: el recordatorio ya se envió, el administrador baja el plazo y el cliente modifica la reserva y después vuelve a la hora original. En ese caso DEC-403 programa otro recordatorio para la misma hora. Corrección sugerida: "a lo sumo uno por cada modificación confirmada (vigencia de la hora)".
- n3. AC-406 c): R2 coincide con R a la misma hora (9/12 a las 10:00) y con el mismo cliente. Corrección sugerida: aclarar que el ejemplo c) no incluye a R, o verificar que SPEC-003 permite dos reservas simultáneas del mismo cliente.
- n4. AC-411 b), resultado 1): dice "el recordatorio de las 10:00 del 9/12/2026" cuando se refiere al recordatorio de las 7:00 para la cita de las 10:00. Corrección sugerida: "recibe el recordatorio de las 7:00 (cita del 9/12/2026 a las 10:00)".

## 5. Texto para el specification-agent
continuar SPEC-005 con estas correcciones (opcionales, no bloquean): n1) en BR-413, alinear el estado final con la sección de estados: Anulado si la reserva ya no está Confirmada y Descartado si pasó la hora límite; n2) en el modelo de dominio y en DEC-400, cambiar "uno por cada hora vigente" por "uno por cada modificación confirmada"; n3) aclarar en AC-406 c) que R no está en ese ejemplo; n4) corregir en AC-411 b) "el recordatorio de las 10:00" por "el recordatorio de las 7:00 (cita de las 10:00)". Pedir al estudiante que confirme DEC-421 y el alcance de DEC-419 antes de aprobar.
