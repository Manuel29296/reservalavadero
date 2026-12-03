# 06. Manual de uso de ReservaLavadero

ReservaLavadero se usa **desde Telegram**, con botones. No hay que instalar nada ni crear usuario o contraseña: la cuenta de Telegram es la identificación. Este manual explica, por rol, qué botones aparecen y para qué sirven. Los nombres de los botones son los reales del bot.

## Índice

1. [Empezar](#1-empezar)
2. [Cómo leer los mensajes](#2-cómo-leer-los-mensajes)
3. [Cambiar de lavadero o de rol](#3-cambiar-de-lavadero-o-de-rol)
4. [Cliente](#4-cliente)
5. [Operario](#5-operario)
6. [Administrador](#6-administrador)
7. [Mi cuenta](#7-mi-cuenta)
8. [Mensajes y avisos del bot](#8-mensajes-y-avisos-del-bot)
9. [Problemas frecuentes](#9-problemas-frecuentes)

## 1. Empezar

1. Abra el bot de ReservaLavadero en Telegram y envíe **/start**.
2. Lea el aviso de tratamiento de datos y toque **✅ Acepto** (si toca «❌ No acepto» no se guarda nada y no puede usar el servicio; puede volver a empezar con /start). Referencias: SPEC-001 HU-001, BR-001.
3. Si la persona aún no tiene ningún rol, ve tres opciones: **📍 Unirme como cliente a un lavadero**, **📍 Registrar mi lavadero** y **🔑 Tengo un código de operario** (ver [Mi cuenta](#7-mi-cuenta)).

Las personas que ya tienen un lavadero y rol ven directamente el menú de su rol. Quien trabaja con **varios lavaderos o roles** debe elegir primero con cuál quiere trabajar.

## 2. Cómo leer los mensajes

- **Todo mensaje empieza con «📍 Lavadero · 👤 Rol»**: dice en qué lavadero y con qué rol está trabajando (por ejemplo, `📍 Lavadero El Sol · 👤 Cliente`). Si no tiene lavadero elegido dice «Sin lavadero · Sin rol».
- Los mensajes cuentan **qué pasó** y **qué hacer**: ❌ indica un rechazo, ✅ un resultado exitoso, 👉 la siguiente acción, ⚠️ una confirmación.
- Las acciones importantes (confirmar una reserva, cancelar, desactivar, cambiar el horario) muestran un **resumen** con **✅ Confirmar**, **✏️ Corregir** y **❌ Cancelar**; si no confirma, no cambia nada.
- **🏠 Menú** lleva siempre al menú de su rol. **⬅️ Volver** retrocede un paso. **🔁 Reintentar** aparece si el servicio no respondió.
- Si escribe un texto cuando el bot no lo espera, responde «No entendí ese mensaje 🤔. Use los botones del menú.» y le muestra su menú.
- Cuando cambia de lavadero o de rol, los botones de los menús anteriores desaparecen para que no toque por error el menú de otro rol.
- Los formularios se cierran si usted toca cualquier otro botón o envía `/start`.

## 3. Cambiar de lavadero o de rol

Si usted tiene más de un lavadero o rol (por ejemplo, es administrador de un lavadero y cliente de otro), el menú incluye **🔄 Cambiar lavadero o rol**. Al tocarlo aparece un botón por cada combinación («Cliente · Lavadero El Sol»). Al elegir una, el bot responde **«👋 ¡Bienvenido a X! Ingresó como cliente.»** y muestra el menú de ese rol. La elección no cambia sola. Referencias: SPEC-001 HU-008, AC-021.

## 4. Cliente

Menú del cliente:

| Botón | Para qué sirve |
|---|---|
| **📅 Reservar** | Crear una reserva |
| **🗓️ Mis reservas** | Ver sus reservas activas, de todos sus lavaderos |
| **✏️ Cambiar o cancelar** | Cambiar la fecha y hora de una reserva o cancelarla |
| **🧾 Historial** | Ver sus reservas pasadas, de 10 en 10 |
| **💲 Servicios y horario** | Ver servicios, duraciones, tarifas y horario del lavadero |
| **👤 Mi cuenta** | Unirse a otro lavadero, registrar el suyo o usar un código |
| **🔄 Cambiar lavadero o rol** | Aparece si tiene más de un lavadero o rol |

### Reservar

1. Toque **📅 Reservar**.
2. Elija el **tipo de vehículo**, luego el **servicio**.
3. Elija la **fecha**: solo se ofrecen días en que el lavadero atiende y que tienen horas libres (hasta el horizonte del lavadero). **📅 Más fechas** muestra más.
4. Elija la **hora de inicio**: el bot solo muestra horas en que hay un puesto libre durante todo el servicio.
5. Revise el **resumen** (lavadero, servicio, tipo, fecha, hora de inicio y fin, precio) y toque **✅ Confirmar**. **✏️ Corregir** vuelve a las horas de esa fecha.
6. Recibe la confirmación. Se le enviará un recordatorio antes de la cita.

Casos que puede ver (SPEC-003): si alguien tomó el último cupo mientras usted confirmaba, el bot muestra las horas que aún quedan libres como botones o **📅 Otra fecha**; si ya tiene el máximo de reservas activas del lavadero, se lo indica; si pide la misma reserva dos veces, lo avisa.

### Mis reservas, cambiar o cancelar

- **🗓️ Mis reservas** muestra las reservas activas agrupadas por lavadero.
- **✏️ Cambiar o cancelar**: elija la reserva y toque **✏️ Cambiar hora** o **❌ Cancelar reserva**. Ambas piden confirmación con un resumen.
- Solo se puede cambiar o cancelar **dentro del plazo** del lavadero (por defecto, hasta 2 horas antes). Fuera de plazo, o si la reserva ya empezó, el bot lo rechaza y le da la hora límite y el **teléfono del lavadero** (SPEC-004 BR-301).
- Una reserva cancelada libera el cupo para otras personas.

### Historial

**🧾 Historial** muestra sus reservas finalizadas, canceladas, no asistidas y las que ya pasaron, de la más reciente a la más antigua, en páginas con **Más ▶️** y **◀️ Anteriores**.

## 5. Operario

Un operario se vincula con un código de invitación que le da el administrador (ver [Mi cuenta](#7-mi-cuenta)). Su menú:

| Botón | Para qué sirve |
|---|---|
| **📋 Agenda** | Ver las reservas de un día y registrar la atención |
| **💲 Servicios y horario** | Ver servicios, duraciones, horario y puestos activos (sin tarifas) |
| **👤 Mi cuenta** | Opciones de la cuenta |

### Agenda y atención

1. **📋 Agenda** muestra las reservas del día, con **◀️ Día anterior** y **Día siguiente ▶️**. El operario **no ve teléfonos** de los clientes.
2. En cada reserva, según su hora, aparecen los botones de estado:
   - **🚿 En atención**: solo desde la hora de inicio y hasta antes de la hora de fin (no antes del inicio). No pide confirmación.
   - **✅ Finalizada**: pide confirmación; se puede en cualquier momento después de empezar, incluso después de la hora de fin.
   - **🚫 No asistió**: pide confirmación; desde la hora de inicio, incluso en días posteriores.
3. Finalizada, No asistió y Cancelada son estados finales: no se pueden deshacer (SPEC-004 BR-306, BR-307).

## 6. Administrador

El administrador registra su lavadero y es su único administrador. Su menú incluye (según el estado del lavadero):

| Botón | Para qué sirve |
|---|---|
| **📋 Agenda** | Ver las reservas de un día, con el teléfono del cliente y quién cambió cada estado |
| **❌ Cancelar reserva** | Cancelar una reserva que aún no empezó (el cliente recibe un aviso) |
| **📊 Reportes** | Cinco reportes del lavadero |
| **👷 Invitar operario** | Generar un código de invitación para un operario |
| **📍 Enlace del lavadero** | Obtener el enlace y el código para compartir con clientes |
| **✏️ Datos del lavadero** | Ver y cambiar nombre, dirección, ciudad y teléfono |
| **🕒 Horario de atención** | Definir los días y horas de atención |
| **📍 Puestos y capacidad** | Agregar, desactivar y reactivar puestos |
| **🚗 Tipos de vehículo** | Agregar, desactivar y reactivar tipos |
| **💲 Servicios y tarifas** | Agregar servicios, definir duración y tarifa, desactivar y reactivar |
| **📅 Parámetros de reserva** | Intervalo, anticipación, horizonte, plazo y máximo por cliente |
| **✅ Activar lavadero** | Abrir el lavadero a los clientes (solo mientras está «En configuración») |
| **👤 Mi cuenta** y **🔄 Cambiar lavadero o rol** | Opciones de la cuenta |

### Primer uso: registrar y configurar un lavadero

1. Con **👤 Mi cuenta → 📍 Registrar mi lavadero**, escriba nombre, dirección, ciudad y teléfono de 10 dígitos (uno por mensaje), revise el resumen y confirme. El lavadero queda **En configuración** y usted queda como su administrador, trabajando ya en ese lavadero.
2. Configúrelo en este orden: **puestos**, **tipos de vehículo**, **servicios y tarifas** y **horario de atención**. Un lavadero no se puede activar sin al menos un puesto activo, un día de atención, un tipo de vehículo activo y un servicio activo con tarifa.
3. Toque **✅ Activar lavadero**: el bot le muestra un resumen (puestos activos, días de atención, servicios ofrecidos) y le pide confirmar. Si falta algo, le dice qué. Desde ese momento los clientes pueden asociarse y reservar.

### Datos del lavadero

**✏️ Datos del lavadero** muestra los cuatro datos con un botón por cada uno (✏️ Nombre, ✏️ Dirección, ✏️ Ciudad, ✏️ Teléfono). Escriba el nuevo valor y el bot muestra el cambio («antes → después») para **✅ Confirmar**, **✏️ Corregir** o **❌ Cancelar**. Si el dato no es válido (vacío, de más de 100 caracteres, teléfono sin 10 dígitos) o ya existe otro lavadero igual, el bot lo rechaza con el motivo (SPEC-002 RF-100, BR-109).

### Horario de atención

1. **🕒 Horario de atención** muestra la semana. Toque un día y elija **Atiende** o **Cerrado**.
2. Si atiende, elija la hora de apertura (hora en punto y minutos) y la de cierre.
3. Al terminar un día aparecen **Copiar a lunes–viernes** y **Copiar a toda la semana**, que aplican ese mismo horario a esos días.
4. Toque **✅ Guardar horario**, revise el resumen y confirme. El sistema rechaza un horario que dejaría reservas fuera del horario, y le dice cuántas y cuáles; un lavadero Activo no puede cerrar su último día de atención (SPEC-002 BR-105, BR-107).

### Puestos, tipos de vehículo y servicios

- **Puestos y capacidad**: muestra cada puesto y la **capacidad** (número de puestos activos). **📍 Agregar puesto** pide el nombre. **Desactivar X** pide confirmación y, si hay reservas futuras, las **pasa a otro puesto**; si no se puede sin dejar reservas sin puesto, o hay una reserva en curso, el bot lo rechaza y lo explica. **Reactivar X** no pide confirmación. El último puesto activo de un lavadero Activo no se puede desactivar.
- **Tipos de vehículo**: **🚗 Agregar tipo**; **Desactivar X** (con confirmación) y **Reactivar X**.
- **Servicios y tarifas**: **💲 Agregar servicio**; **💲 Definir tarifa** (servicio → tipo de vehículo → duración en minutos → tarifa en pesos, sin puntos); **Desactivar X** (con confirmación) y **Reactivar X**.
- Desactivar un tipo o un servicio **no afecta las reservas ya hechas**: se mantienen y se atienden; solo deja de ofrecerse para reservas nuevas. Si es el último tipo o servicio con tarifa en un lavadero Activo, el bot muestra el motivo y no lo desactiva.
- Ningún puesto, tipo ni servicio se elimina: solo se desactiva y se puede reactivar.

### Parámetros de reserva

**📅 Parámetros de reserva** muestra los cinco valores y un botón por cada uno: **Intervalo** (15, 30 o 60 minutos), **Anticipación**, **Horizonte**, **Plazo** y **Máximo por cliente**. Se guardan sin pedir confirmación y solo afectan reservas nuevas.

### Invitar operarios y compartir el lavadero

- **👷 Invitar operario** genera un código de 8 caracteres. El mensaje explica cómo usarlo: la persona invitada abre el bot, toca **👤 Mi cuenta → 🔑 Tengo un código de operario** y lo escribe. **Vence en 24 horas y sirve una sola vez.** Cuando se vincula, el administrador recibe un aviso.
- **📍 Enlace del lavadero** entrega el enlace (`https://t.me/<bot>?start=LAV-XXXXXX`) y el código `LAV-XXXXXX` para compartir con los clientes.

### Agenda, cancelar y reportes

- **📋 Agenda**: como la del operario, pero con el **teléfono del cliente** y el responsable de cada cambio de estado.
- **❌ Cancelar reserva**: elija una reserva que no haya empezado y confirme; el cliente recibe un aviso una sola vez.
- **📊 Reportes**: botones **📊 Estados**, **💲 Ingresos**, **🧽 Servicios**, **📈 Ocupación** y **👥 Clientes** para el mes actual. Para otro rango escriba el comando con dos fechas (máximo 31 días), por ejemplo `/estados 01/12/2026 15/12/2026`; los comandos son `/estados`, `/ingresos`, `/servicios`, `/ocupacion` y `/clientes`. En **Clientes** puede elegir una persona para ver su historial **solo en su lavadero**.

## 7. Mi cuenta

**👤 Mi cuenta** reúne las acciones de la cuenta, **no del rol actual** (es la misma opción para cualquier rol):

| Botón | Para qué sirve |
|---|---|
| **📍 Unirme como cliente a un lavadero** | Elegir un lavadero Activo de la lista para reservar en él (no muestra los lavaderos donde ya tiene un rol) |
| **📍 Registrar mi lavadero** | Crear y administrar su propio lavadero |
| **🔑 Tengo un código de operario** | Escribir el código que le dio un administrador para trabajar en su lavadero |

También puede asociarse como cliente abriendo el **enlace** que comparte el lavadero. Un código vencido, usado o anulado se rechaza; el bot ofrece **🔑 Escribir otro código**.

## 8. Mensajes y avisos del bot

- **Recordatorio:** el cliente recibe un mensaje antes de su cita, con la hora límite para cambiar o cancelar (SPEC-005). Si el bot está bloqueado por la persona, no se entrega y no se reintenta.
- **Cancelación por el lavadero:** el cliente recibe un aviso con los datos de su reserva.
- **Nuevo operario:** el administrador recibe un aviso cuando alguien se vincula con su código.

## 9. Problemas frecuentes

| Qué pasa | Qué hacer |
|---|---|
| «El servicio no está disponible en este momento» | Toque **🔁 Reintentar**; no se guardó nada |
| «No tiene permiso para esa operación» | Elija el rol correcto con **🔄 Cambiar lavadero o rol** |
| No aparece una hora | Ya hay un puesto ocupado en esa franja, o la hora no cumple la anticipación o el horizonte del lavadero |
| No puedo cancelar | Está fuera del plazo o la reserva ya empezó; llame al teléfono que muestra el bot |
| Un botón no responde | Es de un menú anterior (de otro lavadero o rol); toque **🏠 Menú** |
| Escribí algo y no pasó nada | Los formularios solo reciben texto cuando el bot lo pidió; use los botones del menú |
