# Verificación acotada de SPEC-003 v1.1

## 1. Resumen
- SPEC revisada: SPEC-003 v1.1 (Candidata), docs/specs/borradores/SPEC-003/SPEC-003_v1.1.md. No se modificó.
- Alcance: solo comprobar que los hallazgos críticos C1 a C5 del informe SPEC-003_v1.0_revision.md quedaron resueltos. No es una revisión completa. SPEC-002 v1.1 (aprobada) se leyó para comprobar C5.
- Veredicto sobre C1 a C5: los cinco quedan resueltos.

## 2. Resultado por hallazgo crítico

| ID | Veredicto | Evidencia |
|---|---|---|
| C1 | Resuelto | HU-203: "Como administrador, quiero que ninguna reserva se superponga ni exceda mis puestos Activos, ni siquiera con solicitudes simultáneas, para no tener cruces en mi agenda". Rol válido y el "para" no repite el "quiero". "Administrador" ya figura en los actores. |
| C2 | Resuelto | AC-210: anticipación 0, ahora 10:30, R1 en curso de 10:00 a 11:30 en P2, R3 futura de 11:30 a 12:30 en P1, nueva de 11:00 a 12:00. Con anticipación 0 la hora 11:00 pasa BR-207 y es franja válida. Sin mover R3 no cabe (P1 cruza con R3 y P2 con R1). Tras mover R3 a P2 (empieza a las 11:30, cuando R1 termina), la nueva queda en P1 y R1 sigue en P2. La simultaneidad máxima es 2 con 2 puestos. La prueba ya no depende de la anticipación. |
| C3 | Resuelto | AC-209: R1 10:00-11:00 en P1, R2 10:30-11:30 en P2, intento de 10:30 a 11:00 (30 min, franja válida). De 10:30 a 11:00 habría 3 simultáneas con 2 puestos, así que se rechaza por capacidad con aviso de cupo agotado y R1 y R2 no cambian. Ya no falla por franja. |
| C4 | Resuelto | Revisé los 32 AC uno por uno. Todos tienen Dado (o Dada), Cuando y Entonces, incluidos AC-201 (y su ejemplo b), AC-202, AC-203, AC-204, AC-205, AC-223 y AC-229. AC-205 ahora tiene datos concretos (ahora 7/12/2026 8:00; límite 6/1/2027 8:00, miércoles; las 8:30 se rechazan con "supera el horizonte de 30 días"; las fechas son correctas). Los ejemplos van con letra y cada rechazo trae mensaje o motivo. AC-230 existe: 4 ejemplos (8:15 no es franja; 16:30 termina después del cierre; domingo 13/12/2026 sin atención; 9:00 con ahora 8:10 sin anticipación), todos correctos contra BR-202 y BR-207 y cada uno con motivo. La sección "Verificación" dice la verdad. Conteo real: 7 HU (200 a 206), 12 RF, 3 RNF, 15 BR, 11 CL y 32 AC (15 de AC-200 a AC-214, 2 de AC-216 y AC-218, 15 de AC-220 a AC-234). 6 de concurrencia (AC-220 a AC-224 y AC-234) y 26 sin concurrencia. Todo coincide. |
| C5 | Resuelto | BR-206: el administrador con el rol elegido es el único que desactiva (SPEC-002 BR-100, RF-110, rechazo con el mensaje de SPEC-001 BR-002). Una reserva en curso impide desactivar. Puede reacomodar con las condiciones de BR-205. La única condición de rechazo es "más reservas simultáneas que puestos Activos restantes tras reacomodar todo o nada", y entonces aplica SPEC-002 RF-111 y BR-107 (cantidad, lista, nada se mueve). Esto coincide con SPEC-002 RF-111 y BR-107. La sección "Contradicciones" lo declara. AC-231 existe y su ejemplo es coherente: el 7/12/2026, P1 con R1 de 9:00 a 10:30, P2 con A de 9:00 a 9:30 y B de 10:00 a 10:30, P3 con C de 9:30 a 10:00. R1 no cabe en P2 ni en P3. C pasa a P2 (hueco de 9:30 a 10:00) y R1 a P3. Simultáneas: 9:00-9:30 R1 y A (2); 9:30-10:00 R1 y C (2); 10:00-10:30 R1 y B (2). Máximo 2 con 2 puestos restantes. Todo es futuro, del mismo día y del mismo lavadero. AC-228 sigue reproduciendo SPEC-002 AC-109a. |

## 3. Hallazgos críticos
Ninguno pendiente de C1 a C5.

## 4. Observaciones (no impiden aprobar)
- Formato de los ejemplos: solo AC-200 los pone en una línea aparte. En AC-201, AC-202, AC-204, AC-206, AC-214, AC-216, AC-218, AC-221, AC-230 y AC-232 van en el mismo párrafo, separados por letras. La introducción de la sección 11 dice que "van debajo". Es un asunto de redacción: la lectura y la prueba no cambian. Se puede ajustar la frase o el formato la próxima vez que se edite.
- Siguen pendientes OPEN-Q-214 y OPEN-Q-215. Son no críticas, pero el estudiante debe responderlas antes de aprobar, porque definen el orden de BR-209 (usado en AC-216d y AC-230) y las precisiones de "mensaje", "misma respuesta" y "mismo día".
- No encontré errores graves que rompan lo corregido.

## 5. Texto para el specification-agent
No hace falta corregir nada de C1 a C5. Opcional: "continuar SPEC-003 con esta corrección menor: poner los ejemplos con letra de AC-201, AC-202, AC-204, AC-206, AC-214, AC-216, AC-218, AC-221, AC-230 y AC-232 en líneas aparte debajo del AC, o ajustar la frase de la sección 11 que dice que van debajo."
