# 07. Documentación técnica

Cómo instalar, ejecutar y probar ReservaLavadero. Para entender cómo está construido, ver [02](02-especificacion-tecnica-arquitectura.md) y [03](03-modelo-de-datos-y-componentes.md).

## Índice

1. [Requisitos](#1-requisitos)
2. [Instalación con Docker](#2-instalación-con-docker)
3. [Variables de entorno](#3-variables-de-entorno)
4. [Ejecución y operación diaria](#4-ejecución-y-operación-diaria)
5. [Cómo cargar los datos de demostración](#5-cómo-cargar-los-datos-de-demostración)
6. [Migraciones de la base de datos](#6-migraciones-de-la-base-de-datos)
7. [Cómo correr las pruebas](#7-cómo-correr-las-pruebas)
8. [Estructura de carpetas](#8-estructura-de-carpetas)
9. [Convenciones del proyecto](#9-convenciones-del-proyecto)
10. [Seguridad](#10-seguridad)
11. [Solución de problemas](#11-solución-de-problemas)

## 1. Requisitos

- **Docker** con Docker Compose v2 (Docker Desktop en Windows). Es lo único que hay que instalar: Python, PostgreSQL y las librerías van dentro de las imágenes.
- Un **bot de Telegram** creado con @BotFather (se necesita su token) y una cuenta de Telegram para probarlo.
- Un computador con acceso a internet (el bot usa polling hacia Telegram; no necesita servidor público ni puertos abiertos).
- Para desarrollo sin Docker (opcional): Python 3.12, dependencias en `backend/pyproject.toml` (FastAPI, SQLAlchemy 2, Alembic, psycopg 3, APScheduler, httpx) y `bot/pyproject.toml` (python-telegram-bot 21, httpx).

## 2. Instalación con Docker

1. Clone el repositorio y entre a la carpeta del proyecto.
2. Cree el archivo `.env` en la raíz con las variables de la sección 3 (el repositorio trae `.env.example` como plantilla de nombres). **El archivo `.env` nunca se sube a git.**
3. Levante todo:

```powershell
docker compose up -d --build
```

Compose crea tres contenedores (`db`, `api`, `bot`) y los espera en orden: la API arranca cuando la base está sana y el bot cuando la API responde. Al arrancar, la API **aplica las migraciones** (`alembic upgrade head`) y levanta `uvicorn` con un solo proceso. La API queda en `http://127.0.0.1:8000` (solo accesible desde el mismo computador; `/docs` muestra la documentación interactiva de la API) y la base **no** se publica fuera de Docker.

Estado y registros:

```powershell
docker compose ps
docker compose logs bot --tail 20
docker compose logs api --tail 20
```

Los datos de la base viven en el volumen `datos_db`.

## 3. Variables de entorno

Solo se listan los **nombres**; los valores van en `.env` y no se documentan ni se suben.

| Variable | Quién la usa | Obligatoria | Para qué sirve |
|---|---|---|---|
| `TELEGRAM_TOKEN` (también se acepta `TELEGRAM_BOT_TOKEN`) | api y bot | Sí | Token del bot de Telegram. El bot lo usa para el polling y la API para los mensajes iniciados por el sistema (recordatorios y avisos) |
| `API_CLAVE_SERVICIO` | api y bot | Sí | Clave compartida con la que el bot se autentica ante la API (cabecera `X-Clave-Servicio`); distinta del token de Telegram |
| `TELEGRAM_BOT_USUARIO` | api | No | Usuario público del bot, sin `@`, para armar el enlace `https://t.me/<usuario>?start=LAV-XXXXXX`; si falta, el bot lo arma con su propio usuario |
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | db y api | No | Credenciales y nombre de la base; si no se definen, Compose usa valores locales por defecto |
| `DATABASE_URL` | api | Sí (la arma Compose) | Cadena de conexión; `docker-compose.yml` la construye a partir de las variables `POSTGRES_*` apuntando al servicio `db` |
| `API_URL` | bot | Sí (la define Compose) | Dirección interna de la API (`http://api:8000`) |
| `DEMO_TG_ADMIN`, `DEMO_TG_OPERARIO`, `DEMO_TG_CLIENTE` | script de demo | No | Identificadores de Telegram reales de las cuentas de prueba del estudiante para la semilla; si faltan, esos usuarios se crean con identificadores ficticios que no reciben mensajes |
| `TEST_DATABASE_URL` | pruebas del backend | No | Base de pruebas alterna; por defecto se usa `<base>_test` |

## 4. Ejecución y operación diaria

| Quiero... | Comando |
|---|---|
| Levantar todo | `docker compose up -d --build` |
| Reconstruir y reiniciar **solo el bot** (tras cambiar código del bot) | `docker compose up -d --build bot` |
| Ver el estado | `docker compose ps` |
| Apagar sin borrar datos | `docker compose down` |
| Apagar **y borrar la base** | `docker compose down -v` (borra el volumen `datos_db`: no lo use antes de una demo) |

Nota: al reconstruir el bot, Compose puede reiniciar también la API por la dependencia entre contenedores; los datos de la base no se tocan.

## 5. Cómo cargar los datos de demostración

El script `backend/scripts/semilla_demo.py` (COMP-013, ARQ-001 12G) crea **datos ficticios repetibles**: tres lavaderos (**Lavadero El Sol**, **Lavadero La Peña** y **Lavadero Estrella**, en Manizales, lunes a viernes de 8:00 a 17:00), sus puestos, tipos de vehículo, servicios y tarifas, usuarios de ejemplo (Ana administradora, Beto operario, Carlos cliente y otros), reservas futuras en días de atención e historial pasado con distintos estados. No corre solo ni con las pruebas automáticas.

```powershell
# Primera carga (con la pila arriba: docker compose up -d)
docker compose run --rm api python -m scripts.semilla_demo

# Borrar los datos de demo y volver a crearlos
docker compose run --rm api python -m scripts.semilla_demo --reiniciar
```

- Sin `--reiniciar`: si «Lavadero El Sol» ya existe en Manizales, no hace nada e informa.
- Con `--reiniciar`: **borra** los tres lavaderos de demo con todo lo suyo y los usuarios ficticios, y los vuelve a crear. No ejecute esto si ya preparó una demostración que quiere conservar.
- Para probar con sus cuentas reales de Telegram, defina `DEMO_TG_ADMIN`, `DEMO_TG_OPERARIO` y `DEMO_TG_CLIENTE` en `.env` antes de ejecutar la semilla; el script nunca imprime esos valores.

## 6. Migraciones de la base de datos

Alembic, en `backend/alembic/versions/`: `0001` identidad, `0002` horario, `0003` puestos, `0004` catálogo (tipos, servicios y tarifas), `0005` parámetros del lavadero, `0006` reservas (con la restricción de exclusión por puesto) y `0007` recordatorios. Se aplican solas al arrancar la API. Manualmente: `docker compose run --rm api alembic upgrade head`.

## 7. Cómo correr las pruebas

Las pruebas corren **dentro de contenedores** (PowerShell, desde la raíz del repositorio):

```powershell
# Pruebas del bot (API y Telegram falsos; no tocan ninguna base)
docker compose run --rm --no-deps -v "${PWD}/bot:/app" bot pytest -q

# Pruebas del backend: unitarias, de API y de concurrencia (usan PostgreSQL real)
docker compose run --rm --no-deps -v "${PWD}/backend:/app" api pytest -q -rs

# Solo las de prioridad P1, o solo un archivo
docker compose run --rm --no-deps -v "${PWD}/backend:/app" api pytest -q -m p1
docker compose run --rm --no-deps -v "${PWD}/backend:/app" api pytest -q tests/api/test_hu406_historial_de_cliente.py
```

**Importante sobre la base de datos:** las pruebas del backend **crean y borran su propia base**, llamada `<nombre de la base>_test` (o la que indique `TEST_DATABASE_URL`), dentro del mismo servidor PostgreSQL. No usan los datos de la demo, pero conviene no correrlas mientras se hace una demostración. Las pruebas del bot no necesitan base de datos.

Resultados de la última ejecución y significado de cada nivel: [05-plan-y-evidencias-de-pruebas.md](05-plan-y-evidencias-de-pruebas.md).

## 8. Estructura de carpetas

```
RESERVALAVADERO_CONTEXTO.md   contexto del producto para los agentes
CLAUDE.md                     reglas del proyecto para Claude Code (SDD)
docker-compose.yml            db, api y bot
.env.example                  plantilla de nombres de variables (el .env real no se sube)
.claude/                      agentes, comandos (/spec, /arquitectura, /implementar, /evidencia, /estado) y hook de registro
backend/
  app/
    main.py, config.py, reloj.py, programador.py     arranque, configuración, reloj y recordatorios
    api/            routers /v1, dependencias, errores y clasificación de operaciones por rol
    servicios/      casos de uso: identidad, permisos, configuración, reservas, atención, recordatorios, reportes, auditoría
    dominio/        reglas puras sin base de datos (franjas, reacomodo, plazos, transiciones, reportes, menús)
    persistencia/   modelos SQLAlchemy, sesión, bloqueos y repositorios
    integraciones/  envío de mensajes de Telegram desde el backend
  alembic/versions/ migraciones 0001 a 0007
  scripts/          semilla_demo.py
  tests/            unit/, api/, concurrencia/, fabricas.py
bot/
  bot/              main.py, api_cliente.py, contexto_bot.py, textos.py, teclados.py, perfil.py
  bot/handlers/     inicio, lavadero, configuracion, reservas, gestion, agenda, reportes
  tests/            pruebas del bot con API falsa
docs/
  specs/            SPEC-001 a SPEC-005 (aprobadas/, borradores/, revisiones/, registro.md)
  arquitectura/     ARQ-001 (aprobadas/, borradores/)
  agentes/          registro-uso.md y evidencias/EV-001 a EV-013
  pruebas/          informes de QA y capturas (evidencias/)
  revisiones/       informes de trazabilidad y calidad
  entrega/          entregables de este documento
  decisiones-implementacion.md, guia-estilo-bot.md, matriz-trazabilidad.md, plan-incrementos.md, progreso.md, mejoras-futuras.md
```

## 9. Convenciones del proyecto

- **SDD:** nada se programa sin SPEC aprobada en `docs/specs/aprobadas/` y arquitectura aprobada en `docs/arquitectura/aprobadas/`.
- **IDs con tres dígitos:** SPEC-001, HU-001, RF-001, RNF-001, BR-001, AC-001, CL-001, OPEN-Q-001, DEC-001, ARQ-001, ADR-001, TQ-001, EV-001.
- **Commits** con su ID: `feat(HU-007): crear reserva validando capacidad`.
- En el código, las funciones que implementan una regla llevan un comentario con su ID (`# BR-004`) y cada prueba lleva el AC que verifica (`test_ac_012_...`).
- El hook `.claude/hooks/registrar_agente.py` registra cada uso de un agente en `docs/agentes/registro-uso.md`.
- Mensajes del bot según [`docs/guia-estilo-bot.md`](../guia-estilo-bot.md): botones de máximo 24 caracteres y dos por fila, qué pasó y qué hacer, confirmación antes de acciones importantes.

## 10. Seguridad

- El token del bot y la clave de servicio van **solo en `.env`**, que está fuera del repositorio; nunca se imprimen en los registros (el bot desactiva el registro de las URLs de httpx porque incluyen el token).
- La API solo se publica en `127.0.0.1`; la base no se publica.
- Todo permiso se verifica en la API con el usuario, su rol y el lavadero elegido; los rechazos no revelan datos de otros lavaderos.
- Los datos de las pruebas y de la demo son ficticios.
- La clave de servicio asume que la API no está expuesta (ADR-006): no publique el puerto 8000 en una red abierta.

## 11. Solución de problemas

| Síntoma | Causa probable y solución |
|---|---|
| El bot no responde | `docker compose logs bot --tail 20`: ¿falta `TELEGRAM_TOKEN` o `API_CLAVE_SERVICIO`? ¿La API está `healthy` en `docker compose ps`? |
| El bot dice «El servicio no está disponible en este momento» | La API no responde; revise `docker compose logs api` y use **🔁 Reintentar** |
| No salen los recordatorios | La tarea corre dentro de la API: si la API estuvo caída, al volver decide qué enviar (DEC-417). El bot debe poder escribirle a la persona (que haya iniciado el chat con él) |
| «Falta la variable de entorno …» al arrancar | Complete `.env` con esa variable y vuelva a levantar |
| Enlace del lavadero sin usuario del bot | Defina `TELEGRAM_BOT_USUARIO`; si no, el bot lo arma con su propio usuario |
