# Anexo EV-006. Resultado de la revisión externa (Claude Opus 5.5, claude.ai, 2026-11-19)

Pedido del estudiante: revisar juntas SPEC-001 v1.4 y SPEC-002 v1.1 y señalar ambigüedades o vacíos, sin reabrir las SPEC aprobadas.

Hallazgos:
1. ¿La reserva ocupa un puesto concreto o solo cuenta capacidad? SPEC-002 dice ambas cosas. Recomendación: asignar un puesto Activo concreto al crear la reserva (lo elige el sistema); al desactivar un puesto con reservas, reasignarlas a otro libre si se puede.
2. Cualquier puesto atiende cualquier tipo de vehículo: está implícito y conviene dejarlo explícito.
3. Zona horaria America/Bogota para horarios, franjas, anticipación, plazos y vencimientos: no está escrita.
4. Los AC agrupados siguen teniendo muchos casos (SPEC-001 ~80, SPEC-002 AC-100 = 40); se cubren con pruebas parametrizadas.
5. Detalles editoriales sin impacto: "Modo: Iteración" desactualizado en SPEC-001, HU-007 muy grande, RF-102 no permite renombrar puestos.
6. Pedir que SPEC-003 sea más corta para ahorrar cupo.

Decisión del estudiante: aceptar 1, 2 y 3 y resolverlos en SPEC-003; dejar 4 y 5 anotados; aplicar 6.
