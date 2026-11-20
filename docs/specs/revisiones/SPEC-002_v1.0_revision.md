> Recuperado del historial de sesión el 2026-11-20.
> Fuente: respuesta final del user-story-reviewer (agente a02721223b96e45b0, USO-005, sesión a736860f-fdfc-4952-a9cb-17689b8a178a, 2026-11-19), tal como se la devolvió a la conversación. El agente no guardó este informe en un archivo.

# Informe de revisión de SPEC-002 v1.0

**Veredicto: requiere correcciones menores antes de aprobar.** Revisé SPEC-002 v1.0 (7 HU). La SPEC es sólida en permisos, separación entre lavaderos, confirmaciones, cancelación y concurrencia. No guardé informe en archivo, porque las instrucciones de esta ejecución piden devolver los hallazgos directamente. No modifiqué la SPEC.

**Hallazgos importantes**

1. **HU-100 / RF-109 / AC-106: contradicción sobre el horario.**
   - HU-100 dice que el administrador define el horario "para que los clientes sepan cuándo atiendo".
   - RF-109 y AC-106 no incluyen el horario entre lo que consulta el cliente. Solo lo ven el operario y el administrador.
   - Corrección: o el cliente consulta días y horario (con un AC), o se cambia el "para" de HU-100.

2. **BR-105 / RF-108 / AC-113: no dice si lo que cuenta para activar debe estar Activo.**
   - Con "un tipo de vehículo y un servicio" a secas, se podría activar un lavadero con un servicio o tipo Inactivo. Entonces no habría nada ofrecible (BR-104).
   - Corrección: precisar que cuentan solo los Activos y agregar un AC.

3. **AC-109a / AC-117b / RF-111: "informa que 1 o más reservas lo impiden" es ambiguo.**
   - El resultado esperado no es concreto y no está definido cómo se cuenta cuántas reservas lo impiden.
   - Corrección: definir la regla de conteo y poner un número exacto en el AC.

4. **Cambio de horario que corta la duración de una reserva: sin AC.**
   - AC-117b solo prueba cerrar un día completo.
   - Falta el caso en que el cierre se adelanta y una reserva ya creada terminaría después de la nueva hora de cierre. Ejemplo: reserva de 16:00 a 17:00 y cierre nuevo a las 16:30. Es el "fin fuera del horario" de contexto 3.6.
   - Corrección: agregar el AC y su CL con ese ejemplo.

5. **INVEST, "pequeña": HU-102 y HU-105 son demasiado grandes o mezclan casos.**
   - HU-102 junta tipos de vehículo, servicios, duración y tarifa. No cabe en un día de trabajo.
   - HU-105 mezcla dos roles con permisos distintos (cliente y operario). El rol de la HU debe ser uno solo.
   - HU-100 también junta datos del lavadero y horario.
   - Corrección: dividir HU-102 en tipos y servicios, y en duración y tarifa. Separar HU-105 en consulta del cliente y consulta del operario.

6. **AC-120b y AC-121h no están en formato Dado/Cuando/Entonces.**
   - Verifican que algo "no existe" (eliminar, confirmación manual) sin una acción observable.
   - Corrección: reescribirlos como "Dado el menú del administrador, cuando lo abre, entonces no aparece la opción X" o como un intento directo al backend que se rechaza.

**Preguntas para el estudiante (máximo 5)**

1. ¿El cliente debe poder consultar los días y el horario de atención del lavadero?
2. Para activar el lavadero, ¿el puesto, el tipo de vehículo y el servicio deben estar Activos, o basta con que existan?
3. Cuando un cambio es rechazado, ¿"cuántas reservas lo impiden" cuenta todas las reservas involucradas en el cruce o solo las que sobran respecto a los puestos?
4. ¿Aceptas dividir HU-102 y HU-105 como se propone, o prefieres mantenerlas juntas por el tiempo disponible?
5. Cuando un cambio de horario deja una reserva con el fin fuera del nuevo cierre, ¿se rechaza siempre, como indica RF-111? Es una confirmación de la regla, no un cambio.

**Texto para el specification-agent**

"continuar SPEC-002 con estas correcciones:
1. Resolver la contradicción entre HU-100 y RF-109 sobre quién consulta el horario (según la respuesta del estudiante), con su AC.
2. Precisar en BR-105, RF-108 y AC-113 si lo que cuenta para activar debe estar Activo, y agregar el AC.
3. Definir cómo se cuentan las reservas que impiden un cambio y reemplazar "1 o más" por un número exacto en AC-109a y AC-117b.
4. Agregar CL y AC para un cambio de horario que adelanta el cierre y deja el fin de una reserva existente fuera del horario.
5. Dividir HU-102 y HU-105 (cliente y operario por separado) y ajustar la trazabilidad (sección 16).
6. Reescribir AC-120b y AC-121h en formato Dado/Cuando/Entonces con una acción observable."
