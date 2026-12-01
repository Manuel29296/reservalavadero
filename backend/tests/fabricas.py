"""Fábricas de datos ficticios para las pruebas (sin datos reales).

Crean filas válidas directamente en la base para preparar el "Dado" de cada AC.
Las columnas *_norm usan la misma función de dominio de BR-012 que el servicio (HU-003).
"""

import secrets
from datetime import datetime, time, timedelta

from sqlalchemy.orm import Session

from app.dominio.normalizacion import normalizar

from app.persistencia.modelos import (
    ALFABETO_CODIGOS,
    AsociacionCliente,
    CambioEstadoReserva,
    CodigoInvitacion,
    HorarioDia,
    Lavadero,
    Puesto,
    Reserva,
    Servicio,
    Tarifa,
    TipoVehiculo,
    Usuario,
    Vinculacion,
)
from app.reloj import a_bogota


def _codigo(longitud: int) -> str:
    return "".join(secrets.choice(ALFABETO_CODIGOS) for _ in range(longitud))


def crear_usuario(
    sesion: Session,
    ahora: datetime,
    telegram_id: int,
    nombre: str = "Usuario de prueba",
    alias: str | None = None,
) -> Usuario:
    usuario = Usuario(
        telegram_id=telegram_id,
        nombre=nombre,
        alias=alias,
        aviso_version=1,
        aviso_aceptado_en=ahora,
        creado_en=ahora,
    )
    sesion.add(usuario)
    sesion.flush()
    return usuario


def crear_lavadero(
    sesion: Session,
    ahora: datetime,
    nombre: str = "Lavadero A",
    direccion: str = "Calle 1 # 1-01",
    ciudad: str = "Manizales",
    telefono: str = "3000000000",
    estado: str = "Activo",
) -> Lavadero:
    lavadero = Lavadero(
        nombre=nombre,
        direccion=direccion,
        ciudad=ciudad,
        telefono=telefono,
        nombre_norm=normalizar(nombre),
        direccion_norm=normalizar(direccion),
        ciudad_norm=normalizar(ciudad),
        estado=estado,
        codigo_publico=f"LAV-{_codigo(6)}",
        creado_en=ahora,
    )
    sesion.add(lavadero)
    sesion.flush()
    return lavadero


def crear_vinculacion(
    sesion: Session,
    ahora: datetime,
    usuario_id: int,
    lavadero_id: int,
    rol: str,
    codigo_id: int | None = None,
    estado: str = "Activa",
) -> Vinculacion:
    vinculacion = Vinculacion(
        usuario_id=usuario_id,
        lavadero_id=lavadero_id,
        rol=rol,
        estado=estado,
        codigo_id=codigo_id,
        creado_en=ahora,
    )
    sesion.add(vinculacion)
    sesion.flush()
    return vinculacion


def crear_codigo_usado(
    sesion: Session, ahora: datetime, lavadero_id: int, generado_por: int, usado_por: int
) -> CodigoInvitacion:
    codigo = CodigoInvitacion(
        lavadero_id=lavadero_id,
        codigo=_codigo(8),
        estado="Usado",
        generado_por=generado_por,
        generado_en=ahora,
        vence_en=ahora + timedelta(hours=24),
        usado_por=usado_por,
        usado_en=ahora,
    )
    sesion.add(codigo)
    sesion.flush()
    return codigo


def crear_asociacion(
    sesion: Session, ahora: datetime, usuario_id: int, lavadero_id: int
) -> AsociacionCliente:
    asociacion = AsociacionCliente(usuario_id=usuario_id, lavadero_id=lavadero_id, creado_en=ahora)
    sesion.add(asociacion)
    sesion.flush()
    return asociacion


def crear_codigo_pendiente(
    sesion: Session, generado_en: datetime, lavadero_id: int, generado_por: int
) -> CodigoInvitacion:
    """Código Pendiente generado en ese instante; vence 24 horas después (BR-010)."""
    codigo = CodigoInvitacion(
        lavadero_id=lavadero_id,
        codigo=_codigo(8),
        estado="Pendiente",
        generado_por=generado_por,
        generado_en=generado_en,
        vence_en=generado_en + timedelta(hours=24),
    )
    sesion.add(codigo)
    sesion.flush()
    return codigo


# ---------------------------------------------------------------- Inc 2 (SPEC-002)


def crear_horario(
    sesion: Session, lavadero_id: int, dia_semana: int, apertura: time, cierre: time
) -> HorarioDia:
    """Un tramo de atención (0 lunes a 6 domingo)."""
    fila = HorarioDia(lavadero_id=lavadero_id, dia_semana=dia_semana, apertura=apertura, cierre=cierre)
    sesion.add(fila)
    sesion.flush()
    return fila


def crear_puesto(
    sesion: Session, ahora: datetime, lavadero_id: int, nombre: str, estado: str = "Activo"
) -> Puesto:
    puesto = Puesto(
        lavadero_id=lavadero_id, nombre=nombre, nombre_norm=normalizar(nombre), estado=estado, creado_en=ahora
    )
    sesion.add(puesto)
    sesion.flush()
    return puesto


def crear_tipo_vehiculo(sesion: Session, lavadero_id: int, nombre: str, estado: str = "Activo") -> TipoVehiculo:
    tipo = TipoVehiculo(lavadero_id=lavadero_id, nombre=nombre, nombre_norm=normalizar(nombre), estado=estado)
    sesion.add(tipo)
    sesion.flush()
    return tipo


def crear_servicio(sesion: Session, lavadero_id: int, nombre: str, estado: str = "Activo") -> Servicio:
    servicio = Servicio(lavadero_id=lavadero_id, nombre=nombre, nombre_norm=normalizar(nombre), estado=estado)
    sesion.add(servicio)
    sesion.flush()
    return servicio


def crear_tarifa(
    sesion: Session, lavadero_id: int, servicio_id: int, tipo_vehiculo_id: int, duracion_min: int, precio: int
) -> Tarifa:
    tarifa = Tarifa(
        lavadero_id=lavadero_id,
        servicio_id=servicio_id,
        tipo_vehiculo_id=tipo_vehiculo_id,
        duracion_min=duracion_min,
        precio=precio,
    )
    sesion.add(tarifa)
    sesion.flush()
    return tarifa


# ---------------------------------------------------------------- Inc 3 (SPEC-003)


def crear_lavadero_con_oferta(
    sesion: Session,
    ahora: datetime,
    *,
    nombre: str = "Lavadero El Sol",
    direccion: str = "Calle 10 # 5-20",
    puestos: int = 2,
    puestos_inactivos: int = 0,
    dias: tuple[int, ...] = (0, 1, 2, 3, 4),
    apertura: time = time(8, 0),
    cierre: time = time(17, 0),
    duracion_min: int = 60,
    precio: int = 30000,
) -> dict:
    """Lavadero Activo con el escenario de SPEC-003 sección 11 (lunes a viernes de 8:00 a 17:00,
    parámetros iniciales: intervalo 30, anticipación 1 h, horizonte 30 días, máximo 3), puestos
    P1, P2... (los inactivos al final), tipo "Automóvil" y servicio "Lavado básico"."""
    lavadero = crear_lavadero(sesion, ahora, nombre=nombre, direccion=direccion)
    for dia in dias:
        crear_horario(sesion, lavadero.id, dia, apertura, cierre)
    lista = [crear_puesto(sesion, ahora, lavadero.id, f"P{i + 1}") for i in range(puestos)]
    lista += [
        crear_puesto(sesion, ahora, lavadero.id, f"P{puestos + i + 1}", estado="Inactivo")
        for i in range(puestos_inactivos)
    ]
    tipo = crear_tipo_vehiculo(sesion, lavadero.id, "Automóvil")
    servicio = crear_servicio(sesion, lavadero.id, "Lavado básico")
    crear_tarifa(sesion, lavadero.id, servicio.id, tipo.id, duracion_min, precio)
    return {"lavadero": lavadero, "puestos": lista, "tipo": tipo, "servicio": servicio}


def crear_cliente(
    sesion: Session, ahora: datetime, telegram_id: int, lavadero_id: int, nombre: str = "Cliente de prueba"
) -> Usuario:
    """Cliente asociado al lavadero, con ese lavadero y el rol cliente elegidos (BR-200)."""
    usuario = crear_usuario(sesion, ahora, telegram_id, nombre=nombre)
    crear_asociacion(sesion, ahora, usuario.id, lavadero_id)
    usuario.lavadero_elegido_id, usuario.rol_elegido = lavadero_id, "cliente"
    sesion.flush()
    return usuario


def crear_reserva(
    sesion: Session,
    ahora: datetime,
    *,
    lavadero_id: int,
    cliente_id: int,
    servicio_id: int,
    tipo_vehiculo_id: int,
    puesto_id: int,
    inicio: datetime,
    duracion_min: int = 60,
    precio: int = 30000,
    estado: str = "Confirmada",
) -> Reserva:
    """Reserva insertada directo en la base (el "Dado" de los AC), sin pasar por las reglas."""
    reserva = Reserva(
        lavadero_id=lavadero_id,
        cliente_id=cliente_id,
        servicio_id=servicio_id,
        tipo_vehiculo_id=tipo_vehiculo_id,
        puesto_id=puesto_id,
        inicio=inicio,
        fin=inicio + timedelta(minutes=duracion_min),
        fecha_local=a_bogota(inicio).date(),
        duracion_min=duracion_min,
        precio=precio,
        estado=estado,
        cancelado_por="cliente" if estado == "Cancelada" else None,
        version=1,
        creado_en=ahora,
        actualizado_en=ahora,
    )
    sesion.add(reserva)
    sesion.flush()
    sesion.add(
        CambioEstadoReserva(
            reserva_id=reserva.id, lavadero_id=lavadero_id, estado_anterior=None,
            estado_nuevo="Confirmada", responsable_id=cliente_id, creado_en=ahora,
        )
    )
    sesion.flush()
    return reserva
