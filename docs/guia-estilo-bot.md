# Guía de estilo de los mensajes del bot — ReservaLavadero

- Decisión: DEC-501 (ver `docs/decisiones-implementacion.md`).
- Aprobada por: Juan Manuel Carmona Villegas, 2026-11-26.
- Aplica a: todos los incrementos (Inc 1 a Inc 5) y a todos los textos y teclados del bot.
- Fuente: propuesta de Claude Code del 2026-11-26, aprobada sin cambios; trato de "usted" (DEC-502).

## 1. Contexto siempre visible (BR-019, SPEC-001)
- Todo menú empieza con la línea `📍 <Lavadero> · 👤 <Rol>`, por ejemplo `📍 Lavadero El Sol · 👤 Administrador`.

## 2. Botones en línea para todas las acciones
- Todas las acciones se ofrecen con botones en línea (inline keyboard).
- Texto del botón: verbo + objeto, máximo 24 caracteres (ej.: `🔑 Generar código`).
- Máximo 2 botones por fila; 3 por fila cuando son horas.
- Todo flujo termina en `🏠 Menú`. Los formularios tienen además `⬅️ Volver` y `❌ Cancelar`.
- Al navegar se edita el mismo mensaje en vez de enviar uno nuevo.
- Después de confirmar, se quitan los botones del mensaje (evita el doble clic).
- Solo se pide texto escrito cuando no hay otra forma (nombre, dirección, código), siempre con un ejemplo: *"Escriba la dirección. Ej.: Calle 10 # 5-20"*.

## 3. Menú según el rol
- Se muestran solo las opciones del rol elegido (BR-019). Nunca se ofrece una opción para luego rechazarla.
- Si la persona tiene varios roles o lavaderos, aparece `🔄 Cambiar lavadero o rol`.

## 4. Mensajes cortos
- Máximo 4 líneas y una sola idea por mensaje.
- Trato de **usted** (DEC-502).
- Formatos: fecha `mié 3 dic 2026`; hora `3:00 p. m.`; precio `$ 25.000`.

## 5. Emojis moderados
Uno o dos por mensaje, al inicio, siempre con el mismo significado:

| Emoji | Significado |
|---|---|
| ✅ | Éxito |
| ❌ | Error o cancelar |
| ⚠️ | Advertencia |
| 📅 | Fecha |
| 🕒 | Hora |
| 🚗 | Vehículo |
| 💲 | Precio |
| 🔑 | Código |
| 📍 | Lavadero |
| 👤 | Rol |

## 6. Resumen antes de confirmar
- Bloque con un dato por línea y los botones `✅ Confirmar` · `✏️ Corregir` · `❌ Cancelar`.

## 7. Errores: qué pasó y qué hacer
Formato en dos partes:
> ❌ Ese código ya fue usado.
> 👉 Pídale uno nuevo al administrador del lavadero.

- Sin códigos técnicos: cada código 409 de la API se traduce a un texto en `bot/bot/textos.py`.
- Nunca se muestran datos de otros lavaderos (BR-002, SPEC-001).
- Si la API no responde: *"El servicio tardó en responder. Intente de nuevo en un momento."* con el botón `🔁 Reintentar`.

## 8. Dónde viven los textos
- Todos los textos en `bot/bot/textos.py`; todos los teclados en `bot/bot/teclados.py`. Nunca escritos sueltos dentro de los handlers.

## 9. Excepción: textos literales aprobados
- Los textos que una SPEC aprobada fija de forma literal se muestran tal cual, aunque usen "tú". Caso conocido: el aviso de tratamiento de datos versión 1 (DEC-020, SPEC-001). Cambiar ese texto exigiría una nueva versión del aviso, y las SPEC están cerradas.
- Los mensajes que una SPEC o ARQ-001 describen sin fijarlos como literales (por ejemplo el de backend no disponible de ADR-009) se escriben con trato de usted, sin cambiar su sentido.

## 10. Resultados que se guardan o se comparten (DEC-546)
- Los resultados que el usuario debe guardar o compartir (código de operario, enlace del lavadero, confirmaciones de reserva) se envían como **mensaje nuevo** y **nunca se editan** después.
- El menú (o cualquier teclado de navegación, como `🏠 Menú`) va en **otro mensaje** aparte, debajo del resultado. Así, al tocar un botón, el bot edita el mensaje del menú y el resultado queda intacto en el chat.
- El mensaje del resultado no lleva botones que editen su propio texto.
