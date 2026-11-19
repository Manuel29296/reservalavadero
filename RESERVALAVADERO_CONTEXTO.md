# ReservaLavadero - Contexto para agentes de IA

Versión: 1
Estado: Aprobado por el estudiante
Propósito: dar a cualquier agente de IA que trabaje en ReservaLavadero las reglas de trabajo, el dominio y el contexto del producto, sin importar la tarea que realice.
Fuente: enunciado "Asignación y descripción de los aplicativos", Ingeniería de Software 3, Universidad de Caldas (Aplicativo 3 - ReservaLavadero).

# 1. Reglas de trabajo

1. Redactar en español de Colombia.
2. Principio del proyecto: la IA propone, el estudiante decide y valida. Ninguna salida de un agente es definitiva hasta que el estudiante la aprueba.
3. Si falta información para cumplir la tarea, preguntar. No completar vacíos con suposiciones ni inventar reglas, cifras, normas, integraciones o comportamientos.
4. En toda respuesta, distinguir:
   - Confirmado: lo que está en este archivo, en una SPEC aprobada o lo que respondió el estudiante.
   - Inferido: conclusión propia del agente. Se marca como tal y requiere confirmación.
   - Pendiente: lo que aún no está decidido.
5. Si una solicitud contradice la sección 3, señalar la contradicción y preguntar antes de continuar.
6. Metodología obligatoria: Spec-Driven Development (SDD). Nada se programa sin una SPEC aprobada y congelada que lo respalde.

# 2. Dominio

## 2.1. Producto

- Nombre: ReservaLavadero.
- Tipo: aplicativo para administrar reservas de servicios de lavado y cuidado de vehículos.
- Propósito: que los clientes consulten disponibilidad y reserven un horario, y que el lavadero organice su agenda sin cruces ni sobrecupo.
- Interfaz principal: bot de Telegram.
- Multi-negocio: varios lavaderos usan la misma plataforma, cada uno con su información separada.

## 2.2. Problema

- Los lavaderos reciben solicitudes por llamadas o mensajes sin una agenda centralizada.
- Esto genera cruces de horarios, tiempos de espera, sobrecarga de capacidad y dificultad para organizar el trabajo diario.

## 2.3. Actores

- Administrador del lavadero: configura servicios, precios, duración, horarios, capacidad, empleados y reglas de reserva.
- Empleado u operario: consulta la agenda y actualiza el estado de los servicios que atiende.
- Cliente: consulta los servicios disponibles, selecciona el tipo de vehículo y solicita, consulta, modifica o cancela sus reservas.
- Telegram: servicio externo real. Transporta mensajes e identifica la cuenta de Telegram del usuario.

## 2.4. Glosario

- Lavadero o establecimiento: negocio que presta servicios de lavado. Es la unidad de separación de la información.
- Servicio: trabajo que ofrece el lavadero (lavado básico, lavado especializado, limpieza interior, polichado u otros que defina el lavadero).
- Tipo de vehículo: categoría definida por el lavadero (por ejemplo, moto, automóvil, camioneta).
- Tarifa: precio de un servicio para un tipo de vehículo.
- Duración: tiempo estimado que toma un servicio.
- Puesto o recurso: espacio o bahía donde se atiende un vehículo a la vez. El número de puestos activos es la capacidad real del lavadero.
- Franja: intervalo de inicio ofrecido al cliente para comenzar un servicio.
- Reserva o cita: compromiso de atender un vehículo con un servicio, en una fecha y hora de inicio, que ocupa capacidad durante toda la duración del servicio.
- Sobrecupo: tener más servicios simultáneos que puestos disponibles.
- Superposición: dos reservas que ocupan el mismo puesto en intervalos que se cruzan.

# 3. Contexto del producto

## 3.1. Canales

- Telegram es la interfaz principal: comandos, botones, menús, formularios conversacionales, mensajes y notificaciones.
- Se permite una Telegram Mini App solo si una funcionalidad requiere una experiencia visual más compleja, siempre integrada al flujo de Telegram. Es opcional.

## 3.2. Responsabilidades del backend

- El backend concentra la lógica de negocio, validaciones, reglas de operación, autenticación, autorización y persistencia.
- No se confían controles críticos al bot. Cada operación verifica el usuario, su rol, el lavadero al que pertenece y sus permisos.

## 3.3. Criterios comunes de diseño (obligatorios)

- Separación de la información de cada lavadero.
- Gestión de usuarios, roles y permisos según las responsabilidades reales.
- Validación de datos y prevención de registros duplicados o inconsistentes.
- Registro de fechas, estados y responsables para facilitar la trazabilidad.
- Mensajes claros y confirmación antes de ejecutar operaciones importantes.
- Manejo de errores, cancelaciones y situaciones excepcionales.
- Reportes básicos para consultar la operación y apoyar decisiones.
- Protección de datos personales y acceso solo a la información autorizada.

## 3.4. Módulos exigidos

1. Configuración del establecimiento: datos, horarios, días de atención y parámetros de capacidad.
2. Catálogo de servicios: lavado básico, especializado, limpieza interior, polichado u otros definidos por el lavadero.
3. Tarifas por vehículo: precio según tipo de vehículo y servicio, con posibilidad de condiciones particulares.
4. Duración y capacidad: tiempo estimado por servicio, número de puestos o recursos y capacidad por franja.
5. Agenda y disponibilidad: consulta de fechas y horas disponibles, con bloqueo de espacios reservados.
6. Reservas: creación, confirmación, modificación y cancelación.
7. Notificaciones: confirmaciones, recordatorios y avisos de cambios o cancelaciones.
8. Atención e historial: estados de la reserva, servicios realizados e historial del cliente.
9. Reportes: reservas por periodo, servicios más solicitados, ocupación y cancelaciones.

## 3.5. Flujo general de operación

1. El cliente selecciona el tipo de vehículo y el servicio requerido.
2. El sistema consulta duración, tarifa y disponibilidad.
3. El cliente selecciona una fecha y una franja horaria.
4. El sistema valida la capacidad y registra la reserva evitando duplicidades.
5. El cliente recibe confirmación y recordatorio.
6. El lavadero atiende el vehículo y actualiza el estado hasta finalizar el servicio.

## 3.6. Regla crítica de disponibilidad

- La disponibilidad considera simultáneamente la duración del servicio y la capacidad real del lavadero.
- No basta con verificar que una hora esté libre: el sistema debe impedir reservas que se superpongan o que excedan los puestos disponibles durante cualquier momento de la duración del servicio.
- La regla debe cumplirse también cuando dos o más clientes intentan reservar al mismo tiempo (concurrencia).

## 3.7. Parámetros que define el estudiante

Estos valores aún no están decididos. Los agentes deben preguntarlos (OPEN-Q) y no inventarlos:
- Si la confirmación de la reserva es automática o la hace el lavadero.
- Anticipación mínima para reservar y horizonte máximo de reserva.
- Plazo límite para que el cliente modifique o cancele.
- Máximo de reservas activas por cliente.
- Intervalo entre franjas ofrecidas.
- Momentos en que se envían los recordatorios.
- Si estos parámetros son fijos o configurables por cada lavadero.

## 3.8. Restricciones del proyecto

- Proyecto individual del estudiante Juan Manuel Carmona Villegas.
- Entrega final: 3 de diciembre de 2026. El tiempo disponible es de unos 10 días hábiles, así que se prioriza lo esencial.
- Prioridad: identificación y roles, configuración, motor de disponibilidad y reservas sin superposición ni sobrecupo, cambios de estado y cancelación. Luego notificaciones y reportes.
- Preferencia tecnológica inicial del estudiante (la valida el Architecture Agent): Python, FastAPI, PostgreSQL, bot con python-telegram-bot, ejecución con Docker Compose.
- El proyecto se demuestra en un entorno local o de prueba; no requiere despliegue productivo.

## 3.9. Fuera de alcance

- Pagos en línea, facturación electrónica o contabilidad.
- Integración con otros aplicativos del curso (es complementaria, no obligatoria).
- Aplicación móvil instalable o página web independiente fuera de Telegram (salvo la Mini App opcional).
- Inventario de insumos del lavadero y nómina de empleados.
- Telegram Mini App, salvo que el estudiante la habilite al final si sobra tiempo.

# 4. Plan de especificaciones

Para no proponer divisiones en cada ejecución, el proyecto se especifica en estas SPEC:

- SPEC-001. Identificación, lavaderos, roles y permisos (registro por Telegram, vinculación de administrador y operarios).
- SPEC-002. Configuración del lavadero (datos, horarios, días, puestos, tipos de vehículo, servicios, tarifas y duraciones).
- SPEC-003. Disponibilidad y creación de reservas (cálculo de franjas, regla crítica 3.6, confirmación).
- SPEC-004. Gestión de reservas (consultar, modificar, cancelar) y atención (estados, agenda del operario, historial).
- SPEC-005. Notificaciones y recordatorios.
- SPEC-006. Reportes.

Orden de trabajo: SPEC-003 y SPEC-002 son el núcleo; SPEC-001 es requisito de todas.
