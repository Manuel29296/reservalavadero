# 05. Plan y evidencias de pruebas

Plan de pruebas de ReservaLavadero, resultados de la última ejecución y pruebas funcionales manuales en Telegram. Cada prueba automática lleva en su nombre o docstring el AC que verifica (`test_ac_012_...`, CLAUDE.md); la trazabilidad completa HU ↔ AC ↔ prueba está en [`docs/matriz-trazabilidad.md`](../matriz-trazabilidad.md) y los informes de QA en [`docs/pruebas/evidencias/`](../pruebas/evidencias/).

## Índice

1. [Estrategia de pruebas](#1-estrategia-de-pruebas)
2. [Pruebas automáticas](#2-pruebas-automáticas)
3. [Pruebas de concurrencia](#3-pruebas-de-concurrencia)
4. [Cómo ejecutar las pruebas](#4-cómo-ejecutar-las-pruebas)
5. [Resultados](#5-resultados)
6. [Pruebas funcionales manuales en Telegram](#6-pruebas-funcionales-manuales-en-telegram)
7. [Errores encontrados al probar a mano y su corrección](#7-errores-encontrados-al-probar-a-mano-y-su-corrección)
8. [Limitaciones y pendientes](#8-limitaciones-y-pendientes)

## 1. Estrategia de pruebas

| Nivel | Qué verifica | Dónde |
|---|---|---|
| Unitarias | Reglas puras del dominio con reloj fijo: franjas, ventana de reserva, capacidad, reacomodo, plazos, opciones de menú, programador | `backend/tests/unit/` (8 archivos) |
| API | Cada historia de usuario contra la API real y PostgreSQL: permisos por rol y lavadero, reglas, errores, auditoría | `backend/tests/api/` (33 archivos) |
| Concurrencia | La regla crítica con solicitudes simultáneas contra PostgreSQL real, **10 repeticiones** por prueba | `backend/tests/concurrencia/` (9 archivos) |
| Bot | Que el bot solo muestre lo que decide la API, con API y Telegram falsos: menús, formularios, confirmaciones y rechazos | `bot/tests/` (24 archivos) |
| Manuales | Recorrido por rol en Telegram real (cliente, operario, administrador), con capturas | Sección 6 |

Principios: todo con **datos ficticios**; permisos probados con cinco actores (persona sin rol, cliente, operario, administrador de otro lavadero y el propio administrador con otro rol elegido, AC-100); pruebas que se saltan se anotan con su motivo (3 omitidas por DEC-550: AC-033 y AC-048, que son P2).

## 2. Pruebas automáticas

- **Unitarias y de API:** cada AC P1 de las cinco SPEC tiene al menos una prueba cuyo nombre empieza con `test_ac_NNN` (DRV-005, ARQ-001 12F). Las marcas `p1`, `p2` y `p3` de pytest separan las prioridades.
- **Permisos:** una prueba general lee todas las rutas de la API (esquema OpenAPI), exige que cada una esté clasificada por rol en `backend/app/api/operaciones.py` y envía cada operación de administrador con cinco actores sin permiso y una persona sin registrar: 403, sin datos ajenos y sin cambios (DEC-548, DEC-564).
- **Bot:** cada pantalla se prueba con una API falsa; se verifica el texto, los botones (máximo 24 caracteres y 2 por fila, guía de estilo) y que ninguna regla de negocio viva en el bot.

## 3. Pruebas de concurrencia

Corren contra **PostgreSQL real** (nunca SQLite). Cada una prepara datos con reloj fijo, lanza 2 o 3 hilos con sesiones propias que arrancan juntos (`threading.Barrier`), usa un gancho de pausa solo para pruebas que fuerza el cruce y afirma: cantidad exacta de operaciones aceptadas y rechazadas, motivos correctos y los invariantes por SQL (ninguna pareja de reservas se cruza en un puesto; nunca más reservas simultáneas que puestos activos; ninguna reserva fuera de horario). Cada prueba se repite **10 veces** y hay pruebas de control que, sin el bloqueo, deben fallar.

| AC | Situación | Archivo |
|---|---|---|
| AC-003, AC-080 a AC-082 | Aviso aceptado, mismo código de invitación y asociaciones a la vez | `test_ac_003_aceptacion_aviso.py`, `test_ac_080_mismo_codigo.py`, `test_ac_079_081_082_lavadero_y_asociacion.py` |
| AC-220 | Último cupo pedido por varios clientes a la vez | `test_ac_220_ultimo_cupo.py` |
| AC-221, AC-224 | Capacidad y reacomodo simultáneos | `test_ac_221_224_capacidad.py` |
| AC-222, AC-223 | Máximo por cliente y solicitud idéntica repetida | `test_ac_222_223_cliente.py` |
| AC-234, AC-110 | Desactivar un puesto mientras se reserva | `test_ac_234_desactivar_y_reservar.py` |

Otras de la ARQ-001 12C, implementadas en el Inc 4 y el Inc 5: AC-325 y AC-326 (cancelar y modificar la misma reserva a la vez; dos transiciones de estado), AC-329 a AC-331 (modificación con reacomodo y con cambio de horario) y AC-410 y AC-411 (cancelación o modificación mientras sale el recordatorio, con conexión dedicada y bloqueo consultivo).

## 4. Cómo ejecutar las pruebas

Las pruebas del backend crean y destruyen **su propia base** `<nombre de la base>_test` (o `TEST_DATABASE_URL`); no usan la base de la demo. Comandos (PowerShell, desde la raíz del repositorio), tomados de los informes de QA:

```powershell
# Backend (unitarias, API y concurrencia)
docker compose run --rm --no-deps -v "${PWD}/backend:/app" api pytest -q -rs

# Bot
docker compose run --rm --no-deps -v "${PWD}/bot:/app" bot pytest -q
```

Más detalle en [07-documentacion-tecnica.md](07-documentacion-tecnica.md#7-cómo-correr-las-pruebas).

## 5. Resultados

| Suite | Resultado de la última ejecución | Fuente |
|---|---|---|
| Backend (unitarias, API y concurrencia) | **994 pasan, 3 omitidas** (AC-033 y AC-048, P2, DEC-550), 0 fallan | [`20261201-Inc3-Inc4-Inc5.md`](../pruebas/evidencias/20261201-Inc3-Inc4-Inc5.md), [EV-012](../agentes/evidencias/EV-012.md) |
| Concurrencia (dentro del backend) | 233 ejecuciones (cada prueba con 10 repeticiones) contra PostgreSQL real, todas pasan | EV-012 |
| Bot | **352 pasan**, 0 fallan (286 al cerrar el Inc 5; las 66 nuevas cubren los arreglos del 1 y 2 de diciembre: menús por rol, encabezado, copiar horario, tipos y servicios, datos del lavadero y «Mi cuenta») | Ejecución del 2026-12-02 |

Informes de QA por historia y por incremento (con AC → prueba → resultado): [`docs/pruebas/evidencias/`](../pruebas/evidencias/) (`20261126-HU-001.md` a `20261201-Inc3-Inc4-Inc5.md`). Revisión única de trazabilidad: [`docs/revisiones/20261201-revision-Inc3-Inc4-Inc5.md`](../revisiones/20261201-revision-Inc3-Inc4-Inc5.md) (sin hallazgos críticos ni altos; 2 medios corregidos en `697bffd`).

## 6. Pruebas funcionales manuales en Telegram

El estudiante recorrió el bot en Telegram con los tres roles y con datos ficticios (script de demo `backend/scripts/semilla_demo.py`: lavaderos «Lavadero El Sol», «Lavadero La Peña» y «Lavadero Estrella»). Cada fila enlaza sus capturas en [`docs/pruebas/evidencias/capturas/`](../pruebas/evidencias/capturas/).

> **Para completar y confirmar por el estudiante:** la columna «Resultado obtenido» se redactó a partir de lo que describe el nombre de cada captura; confirmar mirando la imagen. La asociación de cada caso con su AC se hizo por el tema del caso; si alguna captura corresponde a otro AC, corregirlo aquí.

| # | Rol | Caso | AC / DEC relacionado | Pasos | Resultado esperado | Resultado obtenido | Evidencia |
|---|---|---|---|---|---|---|---|
| 1 | Cliente | Elegir lavadero y rol | AC-021 a | `/start` → «🔄 Cambiar lavadero o rol» → elegir «Cliente · Lavadero El Sol» | Mensaje de bienvenida y menú de cliente con el encabezado del lavadero y rol | Se muestra el selector y, al elegir, el menú del cliente del lavadero elegido | [16](../pruebas/evidencias/capturas/16-selector-lavadero-y-rol.png)<br>[01](../pruebas/evidencias/capturas/01-cliente-menu-lavadero-el-sol.png) |
| 2 | Cliente | Unirse a un lavadero con su enlace | AC-006 a | Abrir el enlace del lavadero (`/start LAV-XXXXXX`) | Queda asociado como cliente del lavadero Activo | El bot asocia a la persona y muestra el menú | [20](../pruebas/evidencias/capturas/20-cliente-unirse-por-enlace.png) |
| 3 | Cliente | Asociarse de nuevo a un lavadero donde ya es cliente | AC-006 | Usar otra vez el enlace o elegirlo de la lista | Informa que ya está asociado, sin duplicar | Se informa «ya asociado» | [14](../pruebas/evidencias/capturas/14-cliente-ya-asociado.png) |
| 4 | Cliente | Cambiar de lavadero | AC-021 a | «Cambiar lavadero o rol» → «Cliente · Lavadero La Peña» | El menú pasa al otro lavadero | El menú y el encabezado cambian a La Peña | [15](../pruebas/evidencias/capturas/15-cliente-cambio-a-la-pena.png) |
| 5 | Cliente | Ver servicios, tarifas y horario | AC-106 | «💲 Servicios y horario» | Servicios por tipo de vehículo con duración y tarifa, y horario de la semana | Se muestran servicios, tarifas por tipo de vehículo y horario | [03](../pruebas/evidencias/capturas/03-cliente-servicios-y-horario.png)<br>[04](../pruebas/evidencias/capturas/04-cliente-servicios-por-tipo-de-vehiculo.png) |
| 6 | Cliente | Fechas ofrecidas solo en días de atención | AC-116 a, DEC-577 | «📅 Reservar» → tipo → servicio | Solo fechas en que el lavadero atiende y tienen horas | No aparecen sábados ni domingos | [11](../pruebas/evidencias/capturas/11-cliente-fechas-sin-fin-de-semana.png) |
| 7 | Cliente | Horas disponibles por fecha | AC-200, AC-206 | Elegir una fecha | Lista de horas de inicio disponibles | Se listan las horas libres de la fecha | [12](../pruebas/evidencias/capturas/12-cliente-horas-disponibles.png) |
| 8 | Cliente | Hora llena no se ofrece | AC-206, AC-221 | Con la capacidad de las 10:00 ocupada, consultar el día | La hora de las 10:00 no aparece | La hora de las 10:00 no aparece | [05](../pruebas/evidencias/capturas/05-cliente-capacidad-10am-llena-no-aparece.png) |
| 9 | Cliente | Hora liberada vuelve a aparecer | AC-302 | Cancelar una reserva de las 10:00 y consultar de nuevo | La hora vuelve a ofrecerse | La hora liberada vuelve a aparecer | [06](../pruebas/evidencias/capturas/06-cliente-hora-liberada-vuelve-a-aparecer.png) |
| 10 | Cliente | Confirmar una reserva | AC-207, AC-230 | Elegir hora → resumen → «✅ Confirmar» | Reserva Confirmada con lavadero, servicio, fecha, hora y precio | Confirmación con el resumen de la reserva y el encabezado de contexto | [07](../pruebas/evidencias/capturas/07-cliente-reserva-confirmada-el-sol.png)<br>[13](../pruebas/evidencias/capturas/13-cliente-reserva-confirmada-la-pena.png)<br>[17](../pruebas/evidencias/capturas/17-cliente-reserva-confirmada-encabezado.png)<br>[22](../pruebas/evidencias/capturas/22-cliente-reserva-para-atencion.png)<br>[89](../pruebas/evidencias/capturas/89-cliente-reserva-8am-para-demo.png) |
| 11 | Cliente | Mis reservas activas | AC-225 | «🗓️ Mis reservas» | Solo las reservas activas propias, agrupadas por lavadero | Se listan las reservas propias por lavadero | [02](../pruebas/evidencias/capturas/02-cliente-mis-reservas.png)<br>[21](../pruebas/evidencias/capturas/21-cliente-dos-reservas-lavadero-prueba1.png) |
| 12 | Cliente | Cambiar o cancelar: lista | AC-300, AC-301 | «✏️ Cambiar o cancelar» | Lista de reservas que aún se pueden gestionar | Se muestra la lista con las reservas modificables | [08](../pruebas/evidencias/capturas/08-cliente-lista-cambiar-o-cancelar.png) |
| 13 | Cliente | Cancelar dentro del plazo | AC-301, AC-302 | Elegir reserva → «❌ Cancelar reserva» → confirmar | Reserva Cancelada y capacidad liberada | La reserva queda cancelada; el mensaje lleva el encabezado | [09](../pruebas/evidencias/capturas/09-cliente-reserva-cancelada.png)<br>[18](../pruebas/evidencias/capturas/18-cliente-cancelacion-con-encabezado.png) |
| 14 | Cliente | Cancelar fuera de plazo | AC-303 | Cancelar una reserva a menos del plazo del lavadero | Rechazo indicando el plazo, la hora límite y el teléfono del lavadero | La cancelación se rechaza por fuera de plazo | [19](../pruebas/evidencias/capturas/19-cliente-cancelacion-fuera-de-plazo-rechazada.png) |
| 15 | Cliente | Historial paginado | AC-323 | «🧾 Historial» | Reservas pasadas en páginas de 10, agrupadas por lavadero | Se muestra el historial en páginas | [10](../pruebas/evidencias/capturas/10-cliente-historial-paginado.png) |
| 16 | Operario | Menú del operario | AC-316, BR-019 | Entrar como operario | Solo agenda y servicios y horario (sin tarifas), más «Mi cuenta» | Menú reducido al rol de operario | [30](../pruebas/evidencias/capturas/30-operario-menu.png) |
| 17 | Operario | Servicios y horario sin precios | AC-123 (DEC-564) | «💲 Servicios y horario» | Duraciones sin tarifas y puestos activos | No se muestran precios | [31](../pruebas/evidencias/capturas/31-operario-servicios-sin-precios.png) |
| 18 | Operario | Agenda por día | AC-316 a | «📋 Agenda» | Reservas del día sin teléfonos del cliente | La agenda del día se muestra sin teléfonos | [32](../pruebas/evidencias/capturas/32-operario-agenda-por-dia.png)<br>[35](../pruebas/evidencias/capturas/35-operario-agenda-jueves.png) |
| 19 | Operario | Nombre actualizado desde Telegram | AC-002 b | Cambiar el nombre en Telegram y volver a abrir la agenda | Se muestra el nombre vigente | El nombre corregido aparece en la agenda | [36](../pruebas/evidencias/capturas/36-operario-agenda-jueves-nombre-corregido.png) |
| 20 | Operario | Reserva futura sin botones de estado | AC-318 a | Abrir la agenda de una reserva que aún no empieza | No se ofrece pasar a «En atención» antes de la hora de inicio | La reserva futura no tiene botones de estado | [33](../pruebas/evidencias/capturas/33-operario-reserva-futura-sin-botones-de-estado.png)<br>[77](../pruebas/evidencias/capturas/77-admin-reserva-antes-de-hora-sin-en-atencion.png) |
| 21 | Operario | No asistió pide confirmación | AC-319 c, AC-305 e | Reserva ya iniciada → «No asistió» | Resumen y confirmación antes de cambiar el estado | Se pide confirmar antes de registrar «No asistió» | [34](../pruebas/evidencias/capturas/34-operario-no-asistio-con-confirmacion.png) |
| 22 | Operario | Ingresar código de invitación | AC-013 a | «👤 Mi cuenta» → «🔑 Tengo un código de operario» | Queda vinculado como operario del lavadero | El bot confirma la vinculación | [37](../pruebas/evidencias/capturas/37-operario-ingresar-codigo-invitacion.png) |
| 23 | Administrador | Menú del administrador | AC-021, BR-019 | Entrar como administrador | Opciones de configuración, agenda, reportes e invitar operario | Menú inicial del administrador | [40](../pruebas/evidencias/capturas/40-admin-menu-inicial.png)<br>[60](../pruebas/evidencias/capturas/60-admin-menu-limpio-por-rol.png) |
| 24 | Administrador | Agenda con teléfono | AC-317 | «📋 Agenda» | Reservas del día con el teléfono del cliente y el responsable de cada cambio | La agenda muestra el teléfono | [41](../pruebas/evidencias/capturas/41-admin-agenda-con-telefono.png)<br>[76](../pruebas/evidencias/capturas/76-admin-agenda-reserva-del-dia.png) |
| 25 | Administrador | Cancelar una reserva con aviso al cliente | AC-314 | Agenda → reserva no iniciada → cancelar | Reserva Cancelada y aviso único al cliente | La reserva se cancela y se avisa | [42](../pruebas/evidencias/capturas/42-admin-cancela-reserva-con-aviso.png) |
| 26 | Administrador | Menú y reportes | AC-412 | «📊 Reportes» | Cinco reportes y comandos con rango | Menú de reportes | [43](../pruebas/evidencias/capturas/43-admin-menu-reportes.png) |
| 27 | Administrador | Reporte de ocupación | AC-417 | Reporte «📈 Ocupación» | Ocupación por día | Se muestra la ocupación por día | [44](../pruebas/evidencias/capturas/44-admin-reporte-ocupacion.png) |
| 28 | Administrador | Reporte de clientes (mes actual) | AC-426 | Reporte «👥 Clientes» | Lista de clientes del mes actual | Lista de clientes del mes | [45](../pruebas/evidencias/capturas/45-admin-reporte-clientes-mes-actual.png) |
| 29 | Administrador | Historial de un cliente | AC-428 a | Elegir un cliente de la lista | Reservas del cliente solo de este lavadero | Historial del cliente en el lavadero | [46](../pruebas/evidencias/capturas/46-admin-historial-de-un-cliente.png) |
| 30 | Administrador | Reporte de estados con rango | AC-412 | `/estados` con fechas de noviembre | Conteo de reservas por estado | Reporte de estados de noviembre | [47](../pruebas/evidencias/capturas/47-admin-reporte-estados-noviembre.png) |
| 31 | Administrador | Reporte de ingresos | AC-415 | `/ingresos` con fechas de noviembre | Valor de servicios finalizados | Reporte de ingresos de noviembre | [48](../pruebas/evidencias/capturas/48-admin-reporte-ingresos-noviembre.png) |
| 32 | Administrador | Reporte de servicios más pedidos | AC-416 | `/servicios` con fechas de noviembre | Servicios más pedidos | Reporte de servicios de noviembre | [49](../pruebas/evidencias/capturas/49-admin-reporte-servicios-noviembre.png) |
| 33 | Administrador | Reporte de clientes con rango | AC-426 | `/clientes` con fechas de noviembre | Clientes del rango | Reporte de clientes de noviembre | [50](../pruebas/evidencias/capturas/50-admin-reporte-clientes-noviembre.png) |
| 34 | Administrador | Invitar operario (código) | AC-012 a, DEC-572, DEC-578 | «👷 Invitar operario» → confirmar | Código de 8 caracteres con explicación de uso y vencimiento de 24 horas | El código se genera y se explica cómo usarlo | [51](../pruebas/evidencias/capturas/51-admin-confirmar-codigo-operario.png)<br>[52](../pruebas/evidencias/capturas/52-admin-codigo-operario-generado.png)<br>[61](../pruebas/evidencias/capturas/61-admin-invitar-operario-con-explicacion.png)<br>[67](../pruebas/evidencias/capturas/67-admin-codigo-operario-explicado.png) |
| 35 | Administrador | Enlace del lavadero | RF-017 (HU-007) | «📍 Enlace del lavadero» | Enlace y código del lavadero para compartir | Se muestra el enlace del lavadero | [53](../pruebas/evidencias/capturas/53-admin-enlace-y-puestos.png)<br>[68](../pruebas/evidencias/capturas/68-admin-enlace-lavadero-prueba.png) |
| 36 | Administrador | Registrar lavadero y pasar a administrarlo | AC-007 a, DEC-574 | «👤 Mi cuenta» → «📍 Registrar mi lavadero» → datos → confirmar | Lavadero En configuración, la persona queda como administradora y ve los pasos para configurarlo | El lavadero se registra y el bot pasa a administrarlo | [56](../pruebas/evidencias/capturas/56-admin-registrar-lavadero.png)<br>[62](../pruebas/evidencias/capturas/62-admin-registro-pasa-a-administrar.png) |
| 37 | Administrador | Activar sin configurar es rechazado | AC-113 | «✅ Activar lavadero» sin puestos, horario ni servicios | Rechazo indicando lo que falta | Se rechaza e indica lo que falta | [63](../pruebas/evidencias/capturas/63-admin-activar-sin-configurar-rechazado.png) |
| 38 | Administrador | Agregar puestos y tipos | AC-118, AC-120 | «Puestos y capacidad» → «Agregar puesto»; «Tipos de vehículo» → «Agregar tipo» | Puesto y tipo creados; capacidad = puestos activos | Puesto y tipo agregados; la capacidad se actualiza | [57](../pruebas/evidencias/capturas/57-admin-agregar-puesto.png)<br>[58](../pruebas/evidencias/capturas/58-admin-tipos-de-vehiculo.png)<br>[64](../pruebas/evidencias/capturas/64-admin-agregar-puesto-y-tipo.png)<br>[70](../pruebas/evidencias/capturas/70-admin-segundo-puesto.png) |
| 39 | Administrador | Horario por día y guardado | AC-116 a | «Horario de atención» → elegir día → apertura y cierre → «Guardar horario» → confirmar | Horario guardado | El horario por día se guarda | [65](../pruebas/evidencias/capturas/65-admin-horario-por-dia.png)<br>[75](../pruebas/evidencias/capturas/75-admin-horario-guardado.png) |
| 40 | Administrador | Copiar horario a lunes–viernes | DEC-581 | Configurar el lunes → «Copiar a lunes–viernes» | Mismo horario en lunes a viernes antes de guardar | El horario queda copiado de lunes a viernes | [71](../pruebas/evidencias/capturas/71-admin-horario-copiado-lunes-viernes.png) |
| 41 | Administrador | Activar el lavadero | AC-114 | «✅ Activar lavadero» con todo configurado → confirmar | Lavadero Activo | El lavadero queda activado | [59](../pruebas/evidencias/capturas/59-admin-lavadero-activado.png)<br>[66](../pruebas/evidencias/capturas/66-admin-lavadero-prueba-activado.png) |
| 42 | Administrador | Desactivar un puesto reacomoda reservas | AC-227 | Desactivar un puesto con reservas futuras → confirmar | Reservas reasignadas a otro puesto | Las reservas pasan a otro puesto | [54](../pruebas/evidencias/capturas/54-admin-desactivar-puesto-reacomoda-reserva.png) |
| 43 | Administrador | No se desactiva el último puesto | AC-126 a | Desactivar el único puesto con el lavadero Activo | Rechazo indicando el motivo | Se rechaza | [55](../pruebas/evidencias/capturas/55-admin-desactivar-ultimo-puesto-rechazado.png) |
| 44 | Administrador | Datos del lavadero | RF-100, DEC-583 | «✏️ Datos del lavadero» | Se ven nombre, dirección, ciudad y teléfono, y se pueden editar con confirmación | Se muestran los datos del lavadero | [69](../pruebas/evidencias/capturas/69-admin-datos-del-lavadero.png) |
| 45 | Administrador | Desactivar servicio y tipo con confirmación | AC-120 a, AC-105 c y d | «Servicios y tarifas» → «Desactivar X» → confirmar; igual con tipos | Resumen y confirmación; luego queda Inactivo | Pide confirmar y deja el servicio desactivado | [72](../pruebas/evidencias/capturas/72-admin-servicio-desactivado.png)<br>[74](../pruebas/evidencias/capturas/74-admin-desactivar-tipo-confirmacion.png) |
| 46 | Administrador | Reactivar servicio sin confirmación | AC-122 | «Reactivar X» | Queda Activo sin pedir confirmación | El servicio queda activo | [73](../pruebas/evidencias/capturas/73-admin-servicio-reactivado.png) |
| 47 | Administrador | Botones de estado dentro de la franja de la reserva | AC-318 b, AC-316 | «📋 Agenda» con una reserva cuya hora de inicio ya llegó y aún no termina | Aparecen los botones «🚿 En atención», «✅ Finalizada» y «🚫 No asistió» | Dentro de la franja de la reserva se muestran los botones de estado | [90](../pruebas/evidencias/capturas/90-admin-botones-de-estado-dentro-de-la-franja.png) |
| 48 | Administrador | Pasar la reserva a En atención | AC-318 b, AC-320 | Tocar «🚿 En atención» | La reserva queda En atención sin pedir confirmación, con fecha, hora y responsable | La reserva queda En atención | [91](../pruebas/evidencias/capturas/91-admin-en-atencion.png) |
| 49 | Administrador | Pasar la reserva a Finalizada con confirmación | AC-319 a, BR-313 | Tocar «✅ Finalizada» → revisar el resumen → «✅ Confirmar» | Resumen y confirmación; luego la reserva queda Finalizada (estado final) | Se pide confirmar y la reserva queda Finalizada | [92](../pruebas/evidencias/capturas/92-admin-finalizada.png) |
| 50 | Administrador | Reportes de estados e ingresos con la reserva finalizada | AC-412, AC-415 | `/estados` e `/ingresos` del mes actual después de finalizar la reserva | La reserva cuenta como Finalizada en estados y su valor suma en ingresos | Los reportes incluyen la reserva finalizada | [93](../pruebas/evidencias/capturas/93-admin-reporte-con-finalizada.png) |
| 51 | Todos | Texto fuera de un flujo | DEC-576 | Escribir un texto cualquiera | «No entendí ese mensaje» y el menú del rol | Responde con el aviso y el menú | [82](../pruebas/evidencias/capturas/82-general-texto-no-esperado.png)<br>[83](../pruebas/evidencias/capturas/83-general-operario-texto-no-esperado.png) |
| 52 | Todos | Selector con varios roles | AC-021, HU-008 | «🔄 Cambiar lavadero o rol» con 5 roles | Un botón por lavadero y rol | Se listan todos los roles de la persona | [84](../pruebas/evidencias/capturas/84-general-selector-cinco-roles.png)<br>[85](../pruebas/evidencias/capturas/85-general-selector-roles.png) |
| 53 | Todos | Bienvenida al cambiar de rol | AC-021 a, DEC-575 | Elegir un rol | «¡Bienvenido a X! Ingresó como …» | Mensaje de bienvenida | [86](../pruebas/evidencias/capturas/86-general-bienvenida-al-cambiar-rol.png)<br>[87](../pruebas/evidencias/capturas/87-general-bienvenida-cliente.png) |
| 54 | Todos | «Mi cuenta» | DEC-572, DEC-584 | Tocar «👤 Mi cuenta» | Acciones de la cuenta con su explicación | Se muestran las tres acciones de la cuenta | [80](../pruebas/evidencias/capturas/80-general-mi-cuenta-opciones.png)<br>[81](../pruebas/evidencias/capturas/81-general-mi-cuenta-cliente.png)<br>[88](../pruebas/evidencias/capturas/88-general-menu-cliente-con-mi-cuenta.png) |

Total: 54 casos con 82 de las 82 capturas enlazadas.
## 7. Errores encontrados al probar a mano y su corrección

Las pruebas manuales del 1 y 2 de diciembre llevaron a 13 correcciones del bot (menús por rol, bienvenida, texto no esperado, «Invitar operario», encabezado de contexto, menús de otro rol sin botones, copiar horario, desactivar tipos y servicios, datos del lavadero y «Mi cuenta»). Cada una tiene su decisión (DEC-572 a DEC-584) y su commit; la tabla completa está en [04-evidencias-agentes.md](04-evidencias-agentes.md#5-pruebas-manuales-en-telegram-y-correcciones-del-1-y-2-de-diciembre-ev-013).

## 8. Limitaciones y pendientes

- Solo se implementó la pasada **P1** de los AC; los P2 y P3 (por ejemplo, ver y desvincular operarios, consultar y anular códigos, AC-033 y AC-048) están descritos en la ARQ-001 12F y no se implementaron (DEC-550).
- Los recordatorios a Telegram real dependen de que el bot de la demo pueda escribirle a la persona; con identificadores ficticios (negativos) no se envían mensajes.
- El rendimiento no se midió: ni el contexto ni las SPEC definen cifras de carga (ARQ-001 sección 1).
- Mejora futura anotada: tolerancia de llegada anticipada (`docs/mejoras-futuras.md`).
