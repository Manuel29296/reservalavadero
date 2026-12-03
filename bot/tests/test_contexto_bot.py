"""DEC-579 a DEC-581: encabezado en cada mensaje, menús de otro contexto sin botones y copiar horario.
No cambian reglas de negocio ni la API. API falsa y Telegram falso; datos ficticios."""

import asyncio
from types import SimpleNamespace

import httpx
import pytest
from telegram import InlineKeyboardMarkup
from telegram.ext import ExtBot

from bot import teclados, textos
from bot.contexto_bot import BotConContexto, con_encabezado
from bot.handlers import configuracion
from test_hu100_horario import _abrir, _api_abierta, _callbacks, _secuencia, pulsar

CHAT = 700000001


def _yo(rol: str | None, lavadero_id: int = 10, nombre: str = "Lavadero El Sol") -> dict:
    eleccion = {"lavadero_id": lavadero_id, "lavadero_nombre": nombre, "rol": rol} if rol else None
    return {"id": 1, "eleccion": eleccion, "requiere_eleccion": False, "roles": [], "opciones": []}


class ApiYo:
    def __init__(self, yo: dict | httpx.Response):
        self.yo = yo

    async def solicitar(self, metodo, ruta, telegram_id, json=None, params=None):
        assert (metodo, ruta) == ("GET", "/v1/yo")
        return self.yo if isinstance(self.yo, httpx.Response) else httpx.Response(200, json=self.yo)


@pytest.fixture
def telegram(monkeypatch):
    """Reemplaza lo que ExtBot envía a Telegram y anota lo que recibiría."""
    registro = SimpleNamespace(enviados=[], editados=[], sin_botones=[], siguiente=100)

    async def send_message(self, chat_id, text, *args, **kwargs):
        registro.siguiente += 1
        registro.enviados.append((chat_id, text, kwargs.get("reply_markup")))
        return SimpleNamespace(message_id=registro.siguiente)

    async def edit_message_text(self, text, chat_id=None, message_id=None, *args, **kwargs):
        registro.editados.append((chat_id, message_id, text))
        return SimpleNamespace(message_id=message_id)

    async def edit_message_reply_markup(self, chat_id=None, message_id=None, reply_markup=None, **kwargs):
        registro.sin_botones.append(message_id)
        return True

    monkeypatch.setattr(ExtBot, "send_message", send_message)
    monkeypatch.setattr(ExtBot, "edit_message_text", edit_message_text)
    monkeypatch.setattr(ExtBot, "edit_message_reply_markup", edit_message_reply_markup)
    return registro


def _bot(api) -> BotConContexto:
    bot = BotConContexto("123456:token-de-prueba")
    bot.usar_api(api)
    return bot


TECLADO = teclados.teclado_menu_solo()


def test_dec_579_todo_mensaje_empieza_con_el_encabezado_de_lavadero_y_rol(telegram):
    bot = _bot(ApiYo(_yo("cliente")))
    asyncio.run(bot.send_message(CHAT, "No tiene reservas activas."))
    asyncio.run(bot.edit_message_text("Historial vacío.", chat_id=CHAT, message_id=5))
    assert telegram.enviados[0][1] == "📍 Lavadero El Sol · 👤 Cliente\nNo tiene reservas activas."
    assert telegram.editados[0][2] == "📍 Lavadero El Sol · 👤 Cliente\nHistorial vacío."


def test_dec_579_un_encabezado_que_ya_venia_en_el_texto_no_se_repite_y_queda_arriba():
    cabecera = "📍 Lavadero El Sol · 👤 Cliente"
    assert con_encabezado("✅ Listo.\n📍 Otro · 👤 Operario\nElija una opción:", cabecera) == (
        f"{cabecera}\n✅ Listo.\nElija una opción:"
    )
    assert con_encabezado(f"{cabecera}\nElija una opción:", cabecera) == f"{cabecera}\nElija una opción:"
    assert con_encabezado("📍 Editar datos", cabecera) == f"{cabecera}\n📍 Editar datos"


def test_dec_579_sin_registro_o_sin_api_el_mensaje_sale_igual(telegram):
    aviso = httpx.Response(403, json={"codigo": "aviso_requerido", "mensaje": "", "datos": {}})
    asyncio.run(_bot(ApiYo(aviso)).send_message(CHAT, "Aviso"))
    asyncio.run(BotConContexto("123456:token-de-prueba").send_message(CHAT, "Hola"))
    assert [t for _, t, _ in telegram.enviados] == ["Aviso", "Hola"]


def test_dec_579_sin_lavadero_ni_rol_usa_el_encabezado_de_siempre(telegram):
    asyncio.run(_bot(ApiYo(_yo(None))).send_message(CHAT, "Hola"))
    assert telegram.enviados[0][1] == "📍 Sin lavadero · 👤 Sin rol\nHola"


def test_dec_580_al_cambiar_de_rol_se_quitan_los_botones_de_los_menus_anteriores(telegram):
    api = ApiYo(_yo("administrador"))
    bot = _bot(api)
    asyncio.run(bot.send_message(CHAT, "Menú admin", reply_markup=TECLADO))  # mensaje 101
    asyncio.run(bot.send_message(CHAT, "Menú admin 2", reply_markup=TECLADO))  # mensaje 102
    asyncio.run(bot.send_message(CHAT, "Sin botones"))  # mensaje 103, no se sigue
    assert telegram.sin_botones == []  # mismo contexto: nada que quitar
    api.yo = _yo("cliente")
    asyncio.run(bot.send_message(CHAT, "Menú cliente", reply_markup=TECLADO))
    assert sorted(telegram.sin_botones) == [101, 102]
    asyncio.run(bot.send_message(CHAT, "Otro", reply_markup=TECLADO))
    assert sorted(telegram.sin_botones) == [101, 102]  # los ya quitados no se repiten


def test_dec_580_al_cambiar_de_lavadero_tambien_y_el_mensaje_que_se_edita_conserva_sus_botones(telegram):
    api = ApiYo(_yo("administrador", 10))
    bot = _bot(api)
    asyncio.run(bot.send_message(CHAT, "Selector", reply_markup=TECLADO))  # 101
    asyncio.run(bot.send_message(CHAT, "Menú", reply_markup=TECLADO))  # 102
    api.yo = _yo("administrador", 11, "Lavadero La Luna")
    # El selector (101) se edita con la bienvenida: es el mensaje de la acción y no se toca.
    asyncio.run(bot.edit_message_text("Bienvenido", chat_id=CHAT, message_id=101, reply_markup=TECLADO))
    assert telegram.sin_botones == [102]


def test_dec_580_personas_distintas_no_se_mezclan(telegram):
    bot = _bot(ApiYo(_yo("administrador")))
    asyncio.run(bot.send_message(CHAT, "Menú de ella", reply_markup=TECLADO))
    bot.usar_api(ApiYo(_yo("cliente")))
    asyncio.run(bot.send_message(CHAT + 1, "Menú de otra persona", reply_markup=TECLADO))
    assert telegram.sin_botones == []


# ---------------------------------------------------------------- DEC-581: copiar el horario a otros días


def _tras_configurar_el_lunes():
    contexto, consulta = _abrir(_api_abierta())
    consulta = _secuencia(contexto, "hor:d:0", "hor:a:0", "hor:ah:0:8", "hor:am:0:8:0", "hor:ch:0:17", "hor:cm:0:17:0")
    return contexto, consulta


def test_dec_581_despues_de_configurar_un_dia_se_ofrece_copiarlo():
    _, consulta = _tras_configurar_el_lunes()
    texto, teclado = consulta.editados[-1]
    assert "lun: 8:00 a. m. a 5:00 p. m." in texto
    assert {"hor:cp:0:5", "hor:cp:0:7", "hor:guardar"} <= set(_callbacks(teclado))
    botones = [b.text for fila in teclado.inline_keyboard for b in fila]
    assert textos.BOTON_COPIAR_LUNES_VIERNES in botones and textos.BOTON_COPIAR_SEMANA in botones
    assert all(len(b) <= 24 for b in botones)


def test_dec_581_copiar_a_lunes_viernes_no_toca_sabado_ni_domingo_y_no_guarda_nada():
    api = _api_abierta()
    contexto, _ = _abrir(api)
    _secuencia(contexto, "hor:d:0", "hor:a:0", "hor:ah:0:8", "hor:am:0:8:0", "hor:ch:0:17", "hor:cm:0:17:0")
    consulta = _secuencia(contexto, "hor:cp:0:5")
    texto, teclado = consulta.editados[-1]
    for dia in ("lun", "mar", "mié", "jue", "vie"):
        assert f"{dia}: 8:00 a. m. a 5:00 p. m." in texto
    assert "dom: cerrado" in texto
    assert "hor:cp:0:5" not in _callbacks(teclado)  # la oferta de copiar ya se usó
    assert ("PUT", "/v1/lavaderos/10/horario") not in api.rutas()  # solo se guarda con «Guardar horario»


def test_dec_581_copiar_a_toda_la_semana_incluye_sabado_y_domingo():
    contexto, _ = _tras_configurar_el_lunes()
    consulta = _secuencia(contexto, "hor:cp:0:7")
    texto, _ = consulta.editados[-1]
    assert "dom: 8:00 a. m. a 5:00 p. m." in texto and "sáb: 8:00 a. m. a 5:00 p. m." in texto
