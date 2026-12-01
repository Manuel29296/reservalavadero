"""COMP-013. Semilla de datos de demostración (ARQ-001 12G, decisión H-13, TQ-007).

Uso (con la pila arriba: docker compose up -d):

    docker compose run --rm api python -m scripts.semilla_demo --reiniciar

- Sin --reiniciar: si "Lavadero El Sol" ya existe en Manizales no hace nada e informa.
- Con --reiniciar: borra los datos de demo (lavaderos El Sol, La Peña y Estrella con todo lo suyo y los
  usuarios ficticios de identificador negativo) y los vuelve a crear. Se puede repetir las veces que haga falta.

Identificadores reales de Telegram (solo para las cuentas del estudiante), leídos del entorno (.env):
DEMO_TG_ADMIN, DEMO_TG_OPERARIO, DEMO_TG_CLIENTE. Si una falta, ese usuario se crea con un
identificador negativo, que nunca recibe mensajes. Los demás usuarios siempre usan identificadores negativos.

Reglas de la semilla (H-13):
- Configuración, usuarios y reservas futuras: con los servicios de aplicación y el reloj real (respetan
  anticipación, horizonte y capacidad).
- Historial pasado: insertado directo en la base con las fábricas de tests/fabricas.py, sin pasar por las
  reglas de reserva.
- Solo días de atención según el horario de cada lavadero.
No corre en pruebas automáticas ni arranca con la API.
"""

import argparse
import os
import sys
from datetime import date, datetime, time, timedelta

from sqlalchemy import delete, select, update
from sqlalchemy.orm import Session

from app.config import obtener_configuracion
from app.api.errores import ErrorDominio
from app.persistencia import modelos
from app.persistencia.modelos import Lavadero, Reserva, Usuario
from app.persistencia.sesion import obtener_motor
from app.reloj import ZONA_BOGOTA, RelojSistema, a_bogota
from app.servicios import configuracion as cfg
from app.servicios import identidad, permisos, reservas
from tests import fabricas

A_NOMBRE, A_DIRECCION = "Lavadero El Sol", "Calle 10 # 5-20"
B_NOMBRE, B_DIRECCION = "Lavadero La Peña", "Carrera 23 # 60-15"
E_NOMBRE, E_DIRECCION = "Lavadero Estrella", "Avenida Santander # 40-10"
CIUDAD = "Manizales"
NOMBRES_LAVADEROS = (A_NOMBRE, B_NOMBRE, E_NOMBRE)
DIAS_ATENCION = (0, 1, 2, 3, 4)  # lunes a viernes
APERTURA, CIERRE = time(8, 0), time(17, 0)
PLAZO_H = 2  # DEC-108

# Identificadores ficticios (negativos: nunca reciben mensajes de Telegram).
ID_FICTICIO = {
    "Ana": -9010, "Beto": -9011, "Carlos": -9012,  # reemplazables por DEMO_TG_*
    "Carla": -9001, "Diana": -9002, "Bruno": -9003, "Eva": -9004,
}
VARIABLES = {"Ana": "DEMO_TG_ADMIN", "Beto": "DEMO_TG_OPERARIO", "Carlos": "DEMO_TG_CLIENTE"}


def identificadores() -> dict[str, int]:
    """Lee las variables DEMO_TG_*; nunca imprime sus valores."""
    ids = dict(ID_FICTICIO)
    for nombre, variable in VARIABLES.items():
        valor = os.environ.get(variable, "").strip()
        if not valor:
            continue
        try:
            ids[nombre] = int(valor)
        except ValueError:
            sys.exit(f"La variable {variable} debe ser un número entero (identificador de Telegram).")
    return ids


# ---------------------------------------------------------------- días y horas


def _atiende(dia: date) -> bool:
    return dia.weekday() in DIAS_ATENCION


def _siguientes_dias_de_atencion(hoy: date, cantidad: int) -> list[date]:
    dias, dia = [], hoy
    while len(dias) < cantidad:
        dia += timedelta(days=1)
        if _atiende(dia):
            dias.append(dia)
    return dias


def _dias_pasados_de_atencion(hoy: date, cantidad: int) -> list[date]:
    """Días de atención anteriores a hoy, los más recientes: primero los del mes actual y, si no alcanzan,
    los últimos del mes anterior (se recorre hacia atrás desde ayer)."""
    dias, dia = [], hoy
    while len(dias) < cantidad:
        dia -= timedelta(days=1)
        if _atiende(dia):
            dias.append(dia)
    return sorted(dias)


def _instante(dia: date, hora: time) -> datetime:
    return datetime.combine(dia, hora, tzinfo=ZONA_BOGOTA)


# ---------------------------------------------------------------- reinicio


def _borrar_datos_demo(sesion: Session) -> None:
    ids = list(sesion.scalars(select(Lavadero.id).where(Lavadero.nombre.in_(NOMBRES_LAVADEROS))))
    if ids:
        sesion.execute(update(Usuario).where(Usuario.lavadero_elegido_id.in_(ids)).values(
            lavadero_elegido_id=None, rol_elegido=None))
        for tabla in reversed(modelos.Base.metadata.sorted_tables):
            if "lavadero_id" in tabla.c:
                sesion.execute(delete(tabla).where(tabla.c.lavadero_id.in_(ids)))
        sesion.execute(delete(Lavadero).where(Lavadero.id.in_(ids)))
    # Solo los usuarios ficticios (identificador negativo); las cuentas reales del estudiante se conservan.
    sesion.execute(delete(Usuario).where(Usuario.telegram_id.in_(list(ID_FICTICIO.values()))))
    sesion.commit()


# ---------------------------------------------------------------- usuarios


def _usuario(sesion: Session, ahora: datetime, ids: dict[str, int], nombre: str, telefono: str | None = None) -> Usuario:
    existente = sesion.scalar(select(Usuario).where(Usuario.telegram_id == ids[nombre]))
    usuario = existente or fabricas.crear_usuario(sesion, ahora, ids[nombre], nombre=nombre)
    if telefono and not usuario.telefono:
        usuario.telefono = telefono
    sesion.commit()
    return usuario


def _lavadero_configurado(
    sesion: Session, reloj: RelojSistema, admin: Usuario, *, nombre: str, direccion: str, telefono: str,
) -> Lavadero:
    lavadero = identidad.registrar_lavadero(
        sesion, reloj, admin, nombre=nombre, direccion=direccion, ciudad=CIUDAD, telefono=telefono)
    identidad.elegir_contexto(sesion, admin, lavadero_id=lavadero.id, rol=permisos.ROL_ADMINISTRADOR)
    return lavadero


def _configurar(
    sesion: Session, reloj: RelojSistema, admin: Usuario, lavadero: Lavadero, *,
    puestos: list[str], inactivos: list[str], tipos: list[str], servicios: list[str],
    tarifas: list[tuple[str, str, int, int]],
) -> dict[str, dict[str, int]]:
    """Configuración con los servicios de aplicación (respeta todas las reglas) y activación."""
    lid = lavadero.id
    cfg.cambiar_horario(sesion, reloj, admin, lavadero_id=lid, dias=[(d, APERTURA, CIERRE) for d in DIAS_ATENCION])
    for nombre in puestos + inactivos:
        cfg.crear_puesto(sesion, reloj, admin, lavadero_id=lid, nombre=nombre)
    ids: dict[str, dict[str, int]] = {"tipo": {}, "servicio": {}}
    for nombre in tipos:
        ids["tipo"][nombre] = cfg.crear_tipo_vehiculo(sesion, reloj, admin, lavadero_id=lid, nombre=nombre)["id"]
    for nombre in servicios:
        ids["servicio"][nombre] = cfg.crear_servicio(sesion, reloj, admin, lavadero_id=lid, nombre=nombre)["id"]
    for servicio, tipo, duracion, precio in tarifas:
        cfg.definir_tarifa(
            sesion, reloj, admin, lavadero_id=lid, servicio_id=ids["servicio"][servicio],
            tipo_vehiculo_id=ids["tipo"][tipo], duracion_min=duracion, precio=precio)
    # El puesto Inactivo se desactiva con el servicio (muestra que no cuenta en la capacidad).
    if inactivos:
        por_nombre = {p.nombre: p.id for p in sesion.scalars(select(modelos.Puesto).where(modelos.Puesto.lavadero_id == lid))}
        for nombre in inactivos:
            cfg.desactivar_puesto(sesion, reloj, admin, lavadero_id=lid, puesto_id=por_nombre[nombre])
    cfg.activar_lavadero(sesion, reloj, admin, lavadero_id=lid)
    sesion.commit()
    return ids


# ---------------------------------------------------------------- historial pasado (directo en la base)


def _historial(
    sesion: Session, *, lavadero_id: int, cliente: Usuario, responsable: Usuario, puesto_id: int,
    servicio_id: int, tipo_id: int, inicio: datetime, duracion: int, precio: int, estado: str,
    cancelado_por: str | None = None,
) -> Reserva:
    """Reserva pasada con su estado final y su historial de estados (sin pasar por las reglas)."""
    creada = inicio - timedelta(days=1)
    reserva = fabricas.crear_reserva(
        sesion, creada, lavadero_id=lavadero_id, cliente_id=cliente.id, servicio_id=servicio_id,
        tipo_vehiculo_id=tipo_id, puesto_id=puesto_id, inicio=inicio, duracion_min=duracion, precio=precio,
        estado="Cancelada" if estado == "Cancelada" else "Confirmada",
    )
    fin = reserva.fin
    if estado == "Cancelada":
        reserva.cancelado_por = cancelado_por or "cliente"
        quien = cliente if reserva.cancelado_por == "cliente" else responsable
        momento, anterior = inicio - timedelta(hours=5), "Confirmada"
    elif estado == "Confirmada":
        sesion.flush()
        return reserva
    else:
        quien, momento, anterior = responsable, fin, "Confirmada"
    reserva.estado, reserva.version, reserva.actualizado_en = estado, 2, momento
    sesion.add(modelos.CambioEstadoReserva(
        reserva_id=reserva.id, lavadero_id=lavadero_id, estado_anterior=anterior, estado_nuevo=estado,
        responsable_id=quien.id, creado_en=momento))
    sesion.flush()
    return reserva


# ---------------------------------------------------------------- reserva "en vivo" (recordatorio)


def _hora_para_recordatorio(ahora: datetime, duracion: int) -> datetime | None:
    """Inicio de hoy (franja de 30 min dentro del horario) cuyo momento M = inicio - (plazo + 1 h) cae entre
    2 y 30 minutos después de ahora (DEC-415). None si hoy no es día de atención o ninguna franja sirve."""
    hoy = a_bogota(ahora).date()
    if not _atiende(hoy):
        return None
    inicio = _instante(hoy, APERTURA)
    while inicio + timedelta(minutes=duracion) <= _instante(hoy, CIERRE):
        m = inicio - timedelta(hours=PLAZO_H + 1)
        if ahora + timedelta(minutes=2) <= m <= ahora + timedelta(minutes=30):
            return inicio
        inicio += timedelta(minutes=30)
    return None


# ---------------------------------------------------------------- semilla


def sembrar(sesion: Session, reiniciar: bool) -> int:
    reloj = RelojSistema()
    ahora = reloj.ahora()
    hoy = a_bogota(ahora).date()

    existe = sesion.scalar(select(Lavadero.id).where(
        Lavadero.nombre == A_NOMBRE, Lavadero.ciudad == CIUDAD))
    if existe and not reiniciar:
        print(f'"{A_NOMBRE}" ya existe: no se hizo nada. Para recrear los datos use --reiniciar.')
        return 0
    if reiniciar:
        _borrar_datos_demo(sesion)

    ids = identificadores()
    avisos: list[str] = []
    ana = _usuario(sesion, ahora, ids, "Ana")
    beto = _usuario(sesion, ahora, ids, "Beto")
    carla = _usuario(sesion, ahora, ids, "Carla")
    carlos = _usuario(sesion, ahora, ids, "Carlos", telefono="3001234567")
    diana = _usuario(sesion, ahora, ids, "Diana")
    bruno = _usuario(sesion, ahora, ids, "Bruno")
    eva = _usuario(sesion, ahora, ids, "Eva")

    # Lavadero A: 2 puestos Activos (P1, P2) y P3 Inactivo; listo para el guion de la demo.
    a = _lavadero_configurado(sesion, reloj, ana, nombre=A_NOMBRE, direccion=A_DIRECCION, telefono="6068881234")
    cat_a = _configurar(
        sesion, reloj, ana, a, puestos=["P1", "P2"], inactivos=["P3"],
        tipos=["Moto", "Automóvil", "Camioneta"],
        servicios=["Lavado básico", "Polichado", "Limpieza interior", "Lavado especializado"],
        tarifas=[
            ("Lavado básico", "Automóvil", 60, 30000), ("Lavado básico", "Moto", 60, 15000),
            ("Lavado básico", "Camioneta", 60, 40000), ("Polichado", "Automóvil", 60, 80000),
            ("Limpieza interior", "Automóvil", 45, 35000), ("Lavado especializado", "Camioneta", 90, 70000),
        ],
    )
    # Lavadero B: completo (BR-105) y Activo, para mostrar la separación.
    b = _lavadero_configurado(sesion, reloj, bruno, nombre=B_NOMBRE, direccion=B_DIRECCION, telefono="6068885678")
    cat_b = _configurar(
        sesion, reloj, bruno, b, puestos=["P1"], inactivos=[], tipos=["Automóvil"],
        servicios=["Lavado básico"], tarifas=[("Lavado básico", "Automóvil", 60, 20000)],
    )
    # Lavadero E: En configuración (no aparece a los clientes).
    e = _lavadero_configurado(sesion, reloj, eva, nombre=E_NOMBRE, direccion=E_DIRECCION, telefono="6068889999")

    # Operarios y clientes (vinculaciones y asociaciones directas; el código Pendiente se deja para la demo).
    for operario in (beto, carla):
        fabricas.crear_vinculacion(sesion, ahora, operario.id, a.id, "operario")
    for cliente, lavadero in ((carlos, a), (carlos, b), (diana, a)):
        fabricas.crear_asociacion(sesion, ahora, cliente.id, lavadero.id)
    sesion.commit()
    identidad.elegir_contexto(sesion, beto, lavadero_id=a.id, rol="operario")
    identidad.elegir_contexto(sesion, carla, lavadero_id=a.id, rol="operario")
    identidad.elegir_contexto(sesion, diana, lavadero_id=a.id, rol="cliente")
    identidad.elegir_contexto(sesion, carlos, lavadero_id=a.id, rol="cliente")

    puestos_a = {p.nombre: p.id for p in sesion.scalars(select(modelos.Puesto).where(modelos.Puesto.lavadero_id == a.id))}
    puesto_b = sesion.scalar(select(modelos.Puesto.id).where(modelos.Puesto.lavadero_id == b.id))
    sv, tp = cat_a["servicio"], cat_a["tipo"]
    tarifa = {
        (s, t): (d, p) for s, t, d, p in (
            ("Lavado básico", "Automóvil", 60, 30000), ("Lavado básico", "Moto", 60, 15000),
            ("Lavado básico", "Camioneta", 60, 40000), ("Polichado", "Automóvil", 60, 80000),
            ("Limpieza interior", "Automóvil", 45, 35000), ("Lavado especializado", "Camioneta", 90, 70000))
    }

    # Historial pasado de A (insertado directo): los cinco estados para que los reportes muestren datos.
    pasados = _dias_pasados_de_atencion(hoy, 5)
    plan = [  # (día, hora, puesto, cliente, servicio, tipo, estado, cancelado_por)
        (0, 8, "P1", carlos, "Lavado básico", "Automóvil", "Finalizada", None),
        (0, 8, "P2", diana, "Polichado", "Automóvil", "Finalizada", None),
        (1, 9, "P1", carlos, "Lavado básico", "Moto", "No asistió", None),
        (1, 10, "P1", diana, "Limpieza interior", "Automóvil", "Cancelada", "cliente"),
        (2, 8, "P1", carlos, "Lavado especializado", "Camioneta", "Finalizada", None),
        (3, 11, "P2", diana, "Lavado básico", "Camioneta", "Cancelada", "lavadero"),
        (4, 14, "P1", carlos, "Lavado básico", "Automóvil", "Confirmada", None),
        (4, 15, "P2", diana, "Lavado básico", "Automóvil", "Finalizada", None),
    ]
    for dia, hora, puesto, cliente, servicio, tipo, estado, por in plan:
        duracion, precio = tarifa[(servicio, tipo)]
        _historial(
            sesion, lavadero_id=a.id, cliente=cliente, responsable=beto, puesto_id=puestos_a[puesto],
            servicio_id=sv[servicio], tipo_id=tp[tipo], inicio=_instante(pasados[dia], time(hora, 0)),
            duracion=duracion, precio=precio, estado=estado, cancelado_por=por)
    # En B, una Finalizada de Carlos (Lavado básico Automóvil, 20000).
    _historial(
        sesion, lavadero_id=b.id, cliente=carlos, responsable=bruno, puesto_id=puesto_b,
        servicio_id=cat_b["servicio"]["Lavado básico"], tipo_id=cat_b["tipo"]["Automóvil"],
        inicio=_instante(pasados[-1], time(10, 0)), duracion=60, precio=20000, estado="Finalizada")
    sesion.commit()

    # Reservas futuras de A, con los servicios de aplicación (respetan las reglas).
    dia1, dia2 = _siguientes_dias_de_atencion(hoy, 2)
    creadas: list[str] = []

    def reservar(cliente: Usuario, dia: date, hora: time, servicio: str, tipo: str, etiqueta: str) -> None:
        try:
            r = reservas.crear_reserva(
                sesion, reloj, cliente, lavadero_id=a.id, servicio_id=sv[servicio],
                tipo_vehiculo_id=tp[tipo], inicio=_instante(dia, hora))
            sesion.commit()
            creadas.append(f"{etiqueta}: {cliente.nombre}, {servicio} {tipo}, {dia:%d/%m/%Y} {hora:%H:%M} ({r['puesto']})"
                           if isinstance(r, dict) and "puesto" in r else
                           f"{etiqueta}: {cliente.nombre}, {servicio} {tipo}, {dia:%d/%m/%Y} {hora:%H:%M}")
        except ErrorDominio as error:
            sesion.rollback()
            avisos.append(f"No se pudo crear la reserva '{etiqueta}': {error}")

    reservar(carlos, dia1, time(10, 0), "Lavado básico", "Automóvil", "Primer día, puesto 1")
    reservar(diana, dia1, time(10, 0), "Lavado básico", "Automóvil", "Primer día, misma hora en el otro puesto (el cupo queda agotado)")
    reservar(diana, dia2, time(14, 0), "Polichado", "Automóvil", "Segundo día")
    en_vivo = _hora_para_recordatorio(reloj.ahora(), 60)
    if en_vivo is None:
        avisos.append(
            "No hay reserva para el recordatorio en vivo: hoy no es día de atención o ninguna franja deja el "
            "momento del aviso entre 2 y 30 minutos desde ahora. Vuelva a correr el script con --reiniciar "
            "a una hora en que sí se pueda.")
    else:
        reservar(carlos, en_vivo.date(), en_vivo.timetz().replace(tzinfo=None), "Lavado básico", "Automóvil",
                 f"Recordatorio en vivo (aviso hacia las {en_vivo - timedelta(hours=PLAZO_H + 1):%H:%M})")

    # Código Pendiente de A para vincular en vivo a un operario nuevo.
    codigo = identidad.generar_codigo(sesion, reloj, ana, lavadero_id=a.id)
    sesion.commit()

    usuario_bot = obtener_configuracion().telegram_bot_usuario
    print("Datos de demostración listos (ficticios).")
    for lavadero in (a, b, e):
        enlace = f"https://t.me/{usuario_bot}?start={lavadero.codigo_publico}" if usuario_bot else f"código {lavadero.codigo_publico}"
        print(f"  {lavadero.nombre} ({lavadero.estado}): {enlace}")
    print(f"  Código Pendiente de {a.nombre} para un operario nuevo: {codigo.codigo} (vence en 24 horas)")
    print("  Reservas futuras creadas:")
    for linea in creadas:
        print(f"    - {linea}")
    print(f"  Historial pasado de {a.nombre}: del {pasados[0]:%d/%m/%Y} al {pasados[-1]:%d/%m/%Y} "
          f"(use ese rango en los reportes); en {b.nombre}: {pasados[-1]:%d/%m/%Y}.")
    sin_real = [v for n, v in VARIABLES.items() if not os.environ.get(v, "").strip()]
    if sin_real:
        print(f"  Sin identificador real (usuario ficticio que no recibe mensajes): {', '.join(sin_real)}")
    for aviso in avisos:
        print(f"  AVISO: {aviso}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Semilla de datos de demostración de ReservaLavadero.")
    parser.add_argument("--reiniciar", action="store_true", help="borra los datos de demo y los vuelve a crear")
    argumentos = parser.parse_args()
    with Session(obtener_motor(), expire_on_commit=False) as sesion:
        return sembrar(sesion, argumentos.reiniciar)


if __name__ == "__main__":
    sys.exit(main())
