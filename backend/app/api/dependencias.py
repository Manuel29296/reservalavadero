"""COMP-002. Dependencias comunes de los endpoints (ADR-006, ARQ-001 12B).

- X-Clave-Servicio: se compara en tiempo constante; si no coincide, 401.
- X-Telegram-Id: debe ser un entero; si no lo es, 422.
- Sesión, reloj y notificador se inyectan para poder reemplazarlos en las pruebas.

- UsuarioRegistrado: busca al usuario por X-Telegram-Id; si no aceptó el aviso, 403 "aviso_requerido"
  (HU-001). La verificación de elección y vínculos es la guardia autorizar() de
  app/servicios/permisos.py (HU-008), que llaman los servicios (ARQ-001 sección 11).
"""

import hmac
from typing import Annotated

from fastapi import Depends, Header
from sqlalchemy.orm import Session

from app.api.errores import ErrorDominio
from app.config import obtener_configuracion
from app.integraciones.telegram import Notificador, NotificadorTelegram
from app.persistencia.modelos import Usuario
from app.persistencia.repositorios import identidad as repositorio_identidad
from app.persistencia.sesion import obtener_sesion
from app.reloj import Reloj, RelojSistema


def verificar_clave_servicio(
    x_clave_servicio: Annotated[str | None, Header(alias="X-Clave-Servicio")] = None,
) -> None:
    esperada = obtener_configuracion().api_clave_servicio.encode()
    recibida = (x_clave_servicio or "").encode()
    if not hmac.compare_digest(recibida, esperada):
        raise ErrorDominio(401, "clave_servicio_invalida")


def obtener_telegram_id(
    x_telegram_id: Annotated[str | None, Header(alias="X-Telegram-Id")] = None,
) -> int:
    valor = (x_telegram_id or "").strip()
    if not (valor.isascii() and valor.isdigit()):
        raise ErrorDominio(
            422,
            "dato_invalido",
            "X-Telegram-Id debe ser numérico",
            {"campo": "X-Telegram-Id"},
        )
    return int(valor)


_reloj_sistema = RelojSistema()


def obtener_reloj() -> Reloj:
    return _reloj_sistema


def obtener_notificador() -> Notificador:
    return NotificadorTelegram(obtener_configuracion().telegram_token)


TelegramId = Annotated[int, Depends(obtener_telegram_id)]
SesionBD = Annotated[Session, Depends(obtener_sesion)]
RelojActual = Annotated[Reloj, Depends(obtener_reloj)]

MENSAJE_AVISO_REQUERIDO = (
    "Debe aceptar el aviso de tratamiento de datos para usar ReservaLavadero."
)


# BR-001, AC-031: una persona sin registrar no ejecuta ninguna operación; el bot le muestra el aviso.
def obtener_usuario_registrado(telegram_id: TelegramId, sesion: SesionBD) -> Usuario:
    usuario = repositorio_identidad.buscar_usuario_por_telegram(sesion, telegram_id)
    if usuario is None:
        raise ErrorDominio(403, "aviso_requerido", MENSAJE_AVISO_REQUERIDO)
    return usuario


UsuarioRegistrado = Annotated[Usuario, Depends(obtener_usuario_registrado)]
