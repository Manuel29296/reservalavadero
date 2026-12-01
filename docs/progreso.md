# Progreso de la implementación (pasada P1)

Orden: ARQ-001 v1.2, sección 12E (primero los AC P1 de Inc 1 a Inc 5). Estado: **hecha** (con hash del commit) o **pendiente**.

## Inc 1. Identificación y roles (SPEC-001) — terminado
| HU | Estado | Commit |
|---|---|---|
| HU-001 | hecha | f506055 |
| HU-008 | hecha | 5efc42a |
| HU-003, HU-002 | hecha | 6add27c |
| HU-004, HU-005 | hecha | 395f3ef |
| HU-006, HU-007 | hecha | 604ba5b |

Pospuesto a la pasada P2: AC-016 b y e, y las partes de AC-017 que dependen de RF-018/RF-019 (DEC-550).

## Inc 2. Configuración (SPEC-002) — terminado (pasada P1)
| HU | Estado | Commit |
|---|---|---|
| HU-100 | hecha | 2d50312 |
| HU-101 | hecha | 9797800 |
| HU-102 | hecha | 214413c |
| HU-103 | hecha | 16cb085 |
| HU-104 | hecha | 9ca2712 |
| HU-105 | hecha | 19ad659 |
| HU-106 | hecha | daede64 |
| HU-107 | hecha | 75ac42a |

Lo pendiente del Inc 3 (DEC-553: AC-109, AC-117, AC-119 d y AC-128 con reservas reales, y AC-110 de concurrencia) quedó hecho con HU-206 (5211c4e).

## Inc 3. Disponibilidad y reservas (SPEC-003) — terminado (pasada P1)
| HU | Estado | Commit |
|---|---|---|
| HU-200 | hecha | 6e24c6d |
| HU-201 | hecha | 8a31391 |
| HU-202 | hecha | 0e34cfb |
| HU-203 (incluye prueba de concurrencia contra PostgreSQL real) | hecha | 7248964 |
| HU-204 | hecha | 0ef932b |
| HU-205 | hecha | c57433d |
| HU-206 | hecha | 5211c4e |

## Inc 4. Gestión y atención (SPEC-004, más AC-428 de SPEC-005) — terminado (pasada P1)
| HU | Estado | Commit |
|---|---|---|
| HU-300 | hecha | 0a20f56 |
| HU-301 | hecha | 7e541f4 |
| HU-302 | hecha | b74b2c9 |
| HU-303 | hecha | 50dd541 |
| HU-304 | hecha | 67cca04 |
| HU-305 | hecha | 7182644 |
| HU-306 | hecha | 6cc5112 |
| HU-406 (AC-428) | hecha | 331a521 |

Concurrencia de SPEC-004 (AC-325 a AC-331, 10 repeticiones contra PostgreSQL real): afaa1d1. El bot llega al historial de un cliente desde el reporte de clientes (HU-405, Inc 5); en el Inc 4 queda el endpoint. AC P2 con prueba mínima: AC-307, AC-310, AC-311, AC-315, AC-322, AC-323, AC-324. Sin prueba propia (P2): AC-304 (el plazo ya se evalúa al confirmar, DEC-311). Pendiente P2: AC-305 c (descarte del formulario a los 30 minutos).

## Inc 5. Recordatorio y reportes (SPEC-005) — terminado (pasada P1)
| HU | Estado | Commit |
|---|---|---|
| HU-400 | hecha | 56482d8 |
| HU-401 | hecha | 56482d8 |
| HU-402 | hecha | 9b7bb26 |
| HU-403 | hecha | 9b7bb26 |
| HU-404 | hecha | 9b7bb26 |
| HU-405 | hecha | 9b7bb26, 4a19a33 |
| HU-406 (AC-425, AC-429 completos) | hecha | 9b7bb26, 4a19a33 |

HU-400 y HU-401 comparten el servicio de recordatorios (un commit); HU-402 a HU-405 comparten el endpoint único de reportes (decisión H-14). AC-410 y AC-411 b con los casos [cancelacion-durante-envio], [cancelacion-antes], [conexion-dedicada] y [error-inesperado], 10 repeticiones. AC P2 con prueba mínima: AC-403, AC-404, AC-408, AC-413, AC-414, AC-418, AC-424, AC-427.

## Después de la pasada P1
| Tarea | Estado |
|---|---|
| Script de demo (TQ-007, H-13) | pendiente |
| qa-tester sobre todo lo nuevo (una vez) | hecha (dae0a7c, sin defectos; evidencia 20261201-Inc3-Inc4-Inc5.md) |
| revisor-trazabilidad (una vez) | hecha (informe docs/revisiones/20261201-revision-Inc3-Inc4-Inc5.md: 0 críticos, 0 altos, 2 medios anotados) |
