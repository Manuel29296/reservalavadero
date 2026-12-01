"""COMP-008. Reportes del administrador (SPEC-005 HU-402 a HU-405; ARQ-001 12B, decisión H-14).

Un solo punto de entrada con el tipo: estados, ingresos, servicios, ocupacion y clientes. Solo
lectura y solo texto (BR-412): la API arma el mensaje con el rango usado (RNF-403) y el bot lo
muestra. Permisos de BR-406: administrador de ese lavadero, con el rol elegido y el lavadero Activo.
"""

from datetime import date
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.errores import ErrorDominio
from app.dominio import reportes as reglas
from app.persistencia.modelos import Lavadero, Reserva, Servicio, Usuario
from app.persistencia.repositorios import configuracion as repositorio_configuracion
from app.persistencia.repositorios import reservas as repositorio_reservas
from app.reloj import Reloj, a_bogota
from app.servicios import permisos

TIPOS = ("estados", "ingresos", "servicios", "ocupacion", "clientes")
NO_HAY_RESERVAS = "no hay reservas en el rango"


def _dmy(fecha: date) -> str:
    return fecha.strftime("%d/%m/%Y")


def _pesos(valor: int) -> str:
    return "$ " + f"{int(valor):,}".replace(",", ".")


def _filas(sesion: Session, lavadero_id: int, desde: date, hasta: date) -> list[reglas.FilaReporte]:
    """DEC-408: reservas del lavadero cuya hora de inicio vigente, en Bogotá, está en el rango."""
    return [
        reglas.FilaReporte(r.id, r.fecha_local, r.fin, r.estado, r.cancelado_por, servicio, r.duracion_min, r.precio, r.cliente_id)
        for r, servicio in sesion.execute(
            select(Reserva, Servicio.nombre)
            .join(Servicio, Servicio.id == Reserva.servicio_id)
            .where(Reserva.lavadero_id == lavadero_id, Reserva.fecha_local >= desde, Reserva.fecha_local <= hasta)
            .order_by(Reserva.inicio, Reserva.id)
        ).all()
    ]


def lavadero_activo_o_rechazo(sesion: Session, lavadero_id: int) -> Lavadero:
    """BR-406, DEC-420, AC-425: con el lavadero En configuración no hay reportes."""
    lavadero = sesion.get(Lavadero, lavadero_id)
    if lavadero.estado != "Activo":
        raise ErrorDominio(409, "lavadero_no_activo", "Los reportes están disponibles cuando el lavadero esté Activo.")
    return lavadero


# RF-403 a RF-409, BR-406 a BR-412, BR-414, AC-400, AC-412 a AC-418, AC-424 a AC-427.
def reporte(sesion: Session, reloj: Reloj, usuario: Usuario, *, lavadero_id: int, tipo: str, rango: str | None) -> dict[str, Any]:
    permisos.autorizar(sesion, usuario, lavadero_id, permisos.ROL_ADMINISTRADOR)  # BR-406
    if tipo not in TIPOS:
        raise ErrorDominio(404, "tipo_reporte_invalido", "Ese reporte no existe.")  # 12B: después de la guardia
    lavadero = lavadero_activo_o_rechazo(sesion, lavadero_id)
    ahora = reloj.ahora()
    try:
        desde, hasta = reglas.interpretar_rango(rango, a_bogota(ahora).date())
    except reglas.RangoInvalido as error:
        raise ErrorDominio(422, "rango_invalido", f"Rango no válido: {error.motivo}.", {"motivo": error.motivo}) from None
    filas = _filas(sesion, lavadero_id, desde, hasta)
    encabezado = f"Rango: {_dmy(desde)} a {_dmy(hasta)}"
    resultado: dict[str, Any] = {"tipo": tipo, "desde": desde.isoformat(), "hasta": hasta.isoformat()}

    if tipo in ("estados", "ingresos", "servicios") and not filas:
        lineas = [NO_HAY_RESERVAS.capitalize() + ".", encabezado]  # BR-407, DEC-421
    elif tipo == "estados":
        lineas = ["📊 Reservas por estado", encabezado] + [f"{k}: {v}" for k, v in reglas.estados(filas, ahora).items()]
    elif tipo == "ingresos":
        lineas = ["💲 Valor de servicios finalizados (informativo)", encabezado, _pesos(reglas.valor_finalizados(filas))]
    elif tipo == "servicios":
        pedidos = reglas.servicios_mas_pedidos(filas)
        lineas = ["🧽 Servicios más pedidos", encabezado] + (
            [f"{nombre}: {cantidad}" for nombre, cantidad in pedidos]
            or ["No hay servicios pedidos en el rango (todas las reservas están Canceladas)."]
        )
    elif tipo == "ocupacion":
        horario = repositorio_configuracion.horario_del_lavadero(sesion, lavadero_id)
        minutos = {
            dia: (t.cierre.hour * 60 + t.cierre.minute) - (t.apertura.hour * 60 + t.apertura.minute)
            for dia, t in horario.items()
        }
        puestos = len(repositorio_reservas.puestos_activos(sesion, lavadero_id))
        lineas = ["📈 Ocupación por día", encabezado] + [
            f"{_dmy(dia)}: {'cerrado' if pct is None else f'{pct} %'}"
            for dia, pct in reglas.ocupacion(filas, desde, hasta, minutos, puestos)
        ]
    else:
        ids = {f.cliente_id for f in filas}
        datos = {u.id: (u.nombre, u.telefono) for u in sesion.scalars(select(Usuario).where(Usuario.id.in_(ids)))}
        lista, hay_mas = reglas.clientes(filas, datos)
        if not lista:
            lineas = [f"👥 No hay clientes con reservas no Canceladas entre el {_dmy(desde)} y el {_dmy(hasta)}."]
        else:
            lineas = ["👥 Clientes", encabezado]
            for i, c in enumerate(lista, start=1):
                lineas.append(
                    f"{i}) {c.nombre}, {c.telefono or 'sin teléfono'}: Finalizadas {c.finalizadas}, "
                    f"No asistió {c.no_asistio}, canceladas por el cliente {c.canceladas_cliente}, valor {_pesos(c.valor)}"
                )
            if hay_mas:
                lineas.append("Hay más clientes que no se muestran (máximo 20).")
        resultado["clientes"] = [{"id": c.cliente_id, "nombre": c.nombre} for c in lista]
        resultado["hay_mas"] = hay_mas
    sesion.commit()
    resultado["texto"] = "\n".join(lineas)
    return resultado

