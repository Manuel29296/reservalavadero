"""COMP-002. Clasificación central de las operaciones de la API por el rol que exige la guardia
(RF-010, RNF-001, BR-018 de SPEC-001; DEC-548).

Cada ruta de /v1 debe aparecer aquí con el permiso que exige:
- "sin_registrar": no pide registro (aviso y registro, BR-001).
- "registrado": cualquier usuario registrado, sin importar su lavadero y rol elegidos.
- "administrador": guardia autorizar() con el lavadero de la ruta y el rol administrador.
- "consulta_por_rol": guardia autorizar_consulta() con el lavadero de la ruta y uno de varios roles
  (cada rol ve solo su parte, RF-109 de SPEC-002).
- "cliente": guardia autorizar() con el lavadero de la ruta y el rol cliente (BR-200 de SPEC-003);
- "cliente_elegido": sin lavadero en la ruta; el rol cliente elegido en cualquiera de sus lavaderos
  (/v1/yo/reservas-activas, RF-211).

La prueba tests/api/test_guardia_operaciones_administrador.py compara esta lista con las rutas
registradas en la app: si alguien agrega una ruta sin clasificarla, o una ruta sobre un lavadero
({lavadero_id}) como "registrado", o una operación de administrador que no pasa por la guardia,
la prueba falla.
"""

SIN_REGISTRAR = "sin_registrar"
REGISTRADO = "registrado"
ADMINISTRADOR = "administrador"
CONSULTA_POR_ROL = "consulta_por_rol"
CLIENTE = "cliente"
CLIENTE_ELEGIDO = "cliente_elegido"

PERMISO_POR_OPERACION: dict[tuple[str, str], str] = {
    # HU-001
    ("GET", "/v1/aviso"): SIN_REGISTRAR,
    ("POST", "/v1/usuarios"): SIN_REGISTRAR,
    ("PUT", "/v1/yo/perfil"): REGISTRADO,
    ("GET", "/v1/yo"): REGISTRADO,
    # HU-008: solo entre sus propios lavaderos y roles (BR-018), lo verifica el servicio.
    ("PUT", "/v1/yo/eleccion"): REGISTRADO,
    # HU-003
    ("POST", "/v1/lavaderos/validacion"): REGISTRADO,
    ("POST", "/v1/lavaderos"): REGISTRADO,
    # HU-002
    ("GET", "/v1/lavaderos/activos"): REGISTRADO,
    ("POST", "/v1/asociaciones"): REGISTRADO,
    # HU-005
    ("POST", "/v1/codigos/canje"): REGISTRADO,
    # BR-018: operaciones de administrador (HU-004, HU-006, HU-007).
    ("POST", "/v1/lavaderos/{lavadero_id}/codigos"): ADMINISTRADOR,
    ("GET", "/v1/lavaderos/{lavadero_id}/operarios"): ADMINISTRADOR,
    ("POST", "/v1/lavaderos/{lavadero_id}/operarios/{vinculacion_id}/desvinculacion"): ADMINISTRADOR,
    ("GET", "/v1/lavaderos/{lavadero_id}/enlace"): ADMINISTRADOR,
    # SPEC-002, RF-109: administrador, operario y cliente, cada uno con su parte.
    ("GET", "/v1/lavaderos/{lavadero_id}/configuracion"): CONSULTA_POR_ROL,
    # SPEC-002, BR-100: operaciones de configuración (HU-100 a HU-104).
    ("PATCH", "/v1/lavaderos/{lavadero_id}"): ADMINISTRADOR,
    ("PUT", "/v1/lavaderos/{lavadero_id}/horario"): ADMINISTRADOR,
    ("POST", "/v1/lavaderos/{lavadero_id}/puestos"): ADMINISTRADOR,
    ("POST", "/v1/lavaderos/{lavadero_id}/puestos/{puesto_id}/desactivacion"): ADMINISTRADOR,
    ("POST", "/v1/lavaderos/{lavadero_id}/puestos/{puesto_id}/reactivacion"): ADMINISTRADOR,
    ("POST", "/v1/lavaderos/{lavadero_id}/tipos-vehiculo"): ADMINISTRADOR,
    ("POST", "/v1/lavaderos/{lavadero_id}/tipos-vehiculo/{tipo_id}/desactivacion"): ADMINISTRADOR,
    ("POST", "/v1/lavaderos/{lavadero_id}/tipos-vehiculo/{tipo_id}/reactivacion"): ADMINISTRADOR,
    ("POST", "/v1/lavaderos/{lavadero_id}/servicios"): ADMINISTRADOR,
    ("POST", "/v1/lavaderos/{lavadero_id}/servicios/{servicio_id}/desactivacion"): ADMINISTRADOR,
    ("POST", "/v1/lavaderos/{lavadero_id}/servicios/{servicio_id}/reactivacion"): ADMINISTRADOR,
    ("PUT", "/v1/lavaderos/{lavadero_id}/tarifas/{servicio_id}/{tipo_id}"): ADMINISTRADOR,
    ("PATCH", "/v1/lavaderos/{lavadero_id}/parametros"): ADMINISTRADOR,
    ("POST", "/v1/lavaderos/{lavadero_id}/activacion"): ADMINISTRADOR,
    # SPEC-003, BR-200: disponibilidad y reservas, solo el cliente con ese lavadero elegido.
    ("GET", "/v1/lavaderos/{lavadero_id}/disponibilidad"): CLIENTE,
    ("POST", "/v1/lavaderos/{lavadero_id}/reservas/resumen"): CLIENTE,
    ("POST", "/v1/lavaderos/{lavadero_id}/reservas"): CLIENTE,
    # SPEC-003, RF-208, RF-211: Mis reservas activas, con el rol cliente elegido en cualquier lavadero.
    ("GET", "/v1/yo/reservas-activas"): CLIENTE_ELEGIDO,
    # SPEC-004, BR-300: cancelar y modificar, solo el cliente dueño con ese lavadero elegido.
    ("POST", "/v1/lavaderos/{lavadero_id}/reservas/{reserva_id}/cancelacion"): CLIENTE,
    ("POST", "/v1/lavaderos/{lavadero_id}/reservas/{reserva_id}/modificacion"): CLIENTE,
    # SPEC-004, BR-305: cancelar como lavadero, solo el administrador.
    ("POST", "/v1/lavaderos/{lavadero_id}/reservas/{reserva_id}/cancelacion-lavadero"): ADMINISTRADOR,
    # SPEC-004, BR-300: agenda y registro de la atención, operario o administrador.
    ("GET", "/v1/lavaderos/{lavadero_id}/agenda"): CONSULTA_POR_ROL,
    ("POST", "/v1/lavaderos/{lavadero_id}/reservas/{reserva_id}/estado"): CONSULTA_POR_ROL,
    # SPEC-004 RF-307: historial propio, con el rol cliente elegido.
    ("GET", "/v1/yo/historial"): CLIENTE_ELEGIDO,
    # SPEC-005 RF-410, BR-406: historial de un cliente, solo el administrador del lavadero.
    ("GET", "/v1/lavaderos/{lavadero_id}/clientes/{usuario_id}/historial"): ADMINISTRADOR,
    # SPEC-005 RF-403 a RF-409, BR-406: reportes, solo el administrador del lavadero.
    ("GET", "/v1/lavaderos/{lavadero_id}/reportes/{tipo}"): ADMINISTRADOR,
}


def operaciones_de_administrador() -> list[tuple[str, str]]:
    return sorted(op for op, permiso in PERMISO_POR_OPERACION.items() if permiso == ADMINISTRADOR)


def operaciones_de_cliente() -> list[tuple[str, str]]:
    return sorted(op for op, permiso in PERMISO_POR_OPERACION.items() if permiso == CLIENTE)
