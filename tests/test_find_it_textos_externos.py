"""Los textos externos de Find It se presentan sin interpretar su contenido."""

from datetime import datetime, timezone
import html
from html.parser import HTMLParser
import re
from unittest.mock import MagicMock, patch
from uuid import uuid4

import pytest
from streamlit.testing.v1 import AppTest

from homelens.errores import Resultado
from homelens.modelos import (
    ContextoUsuario, DesafioFindIt, EstadoFindIt, ImagenPreparada,
    IntentoPractica, TipoIntento, VerificacionFindIt,
)


def test_consigna_muestra_nombres_literales():
    usuario = ContextoUsuario(uuid4(), "sesion-prueba")
    en = '<img src=x onerror="alert(1)"> [enlace](https://ejemplo.invalid)'
    es = '<b>objeto</b> [otro](https://ejemplo.invalid)'
    desafio = DesafioFindIt(uuid4(), usuario.user_id, uuid4(), en, es, datetime.now(timezone.utc))
    repo = MagicMock()
    repo.listar_intentos.return_value = Resultado.exito([])

    def pantalla():
        import streamlit as st
        from homelens.ui.find_it import renderizar_pantalla_find_it

        renderizar_pantalla_find_it(config=None, repositorio=st.session_state.repo_test)

    with patch("homelens.ui.find_it.obtener_desafios_find_it_disponibles", return_value=[desafio]):
        at = AppTest.from_function(pantalla, default_timeout=20)
        at.session_state.usuario = usuario
        at.session_state.repo_test = repo
        at.run()

    assert not at.exception
    consigna = next(m.value for m in at.markdown if "Consigna del desafío" in m.value)

    class Texto(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.tags = []
            self.texto = ""

        def handle_starttag(self, tag, attrs):
            self.tags.append(tag)

        def handle_data(self, data):
            self.texto += data

    parser = Texto()
    parser.feed(consigna)
    assert en in parser.texto and es in parser.texto
    assert "img" not in parser.tags and "b" not in parser.tags and "a" not in parser.tags


def test_texto_externo_en_markdown_no_genera_formato_ni_enlaces():
    from homelens.ui.find_it import _texto_literal_markdown

    texto = '<b>objeto</b> [enlace](https://ejemplo.invalid)'
    literal = _texto_literal_markdown(texto)
    assert "&lt;b&gt;objeto&lt;/b&gt;" in literal
    assert "\\[enlace\\]\\(https\u2060&#58;\u2060//ejemplo\\.invalid\\)" in literal


@pytest.mark.parametrize(("texto", "esperado"), [
    ("https://ejemplo.invalid", "https\u2060&#58;\u2060//ejemplo\\.invalid"),
    ("www.ejemplo.invalid", "www\u2060\\.ejemplo\\.invalid"),
    ("WWW.ejemplo.invalid", "WWW\u2060\\.ejemplo\\.invalid"),
    ("persona@ejemplo.invalid", "persona\u2060&#64;\u2060ejemplo\\.invalid"),
])
def test_texto_externo_no_forma_enlaces_automaticos(texto, esperado):
    from homelens.ui.find_it import _texto_literal_markdown

    assert _texto_literal_markdown(texto) == esperado


@pytest.mark.parametrize("estado", list(EstadoFindIt))
def test_caracteres_habituales_en_salidas_find_it(estado):
    nombre = "Children's salt & pepper (small)"
    usuario = ContextoUsuario(uuid4(), "sesion-prueba")
    desafio = DesafioFindIt(uuid4(), usuario.user_id, uuid4(), nombre, nombre, datetime.now(timezone.utc))
    intento = IntentoPractica(uuid4(), usuario.user_id, TipoIntento.FIND_IT, datetime.now(timezone.utc), desafio_id=desafio.desafio_id)
    repo = MagicMock()
    repo.listar_intentos.return_value = Resultado.exito([intento])
    repo.listar_vocabulario.return_value = Resultado.exito([])
    visor = MagicMock()

    def pantalla():
        import streamlit as st
        from homelens.ui.find_it import renderizar_pantalla_find_it

        renderizar_pantalla_find_it(config=st.session_state.config_test, repositorio=st.session_state.repo_test)

    with patch("homelens.ui.find_it.obtener_desafios_find_it_disponibles", return_value=[desafio]), \
         patch("homelens.ui.find_it.st.empty", return_value=visor):
        at = AppTest.from_function(pantalla, default_timeout=20)
        at.session_state.usuario = usuario
        at.session_state.repo_test = repo
        at.session_state.config_test = MagicMock(tiene_gemini=True)
        at.run()
        at.session_state.find_it_imagen_preparada = ImagenPreparada(b"imagen", "image/jpeg", 1, 1)
        at.session_state.find_it_verificacion = VerificacionFindIt(estado, nombre)
        at.session_state.find_it_error = nombre
        at.session_state.find_it_error_guardado = nombre
        at.run()

    assert not at.exception
    consigna = next(m.value for m in at.markdown if "Consigna del desafío" in m.value)
    parser = HTMLParser(convert_charrefs=True)
    textos = []
    parser.handle_data = textos.append
    parser.feed(consigna)
    assert nombre in "".join(textos)

    # La fuente de Markdown conserva escapes; se decodifica su subconjunto de
    # entidades y escapes para comprobar los caracteres que representa.
    def texto_markdown(fuente):
        return html.unescape(re.sub(r"\\([\\`*_{}\[\]()+\-.!|>~$])", r"\1", fuente))

    historial = next(m.value for m in at.markdown if "Encontrado" in m.value or "No encontrado" in m.value)
    assert nombre in texto_markdown(historial)
    assert nombre in texto_markdown(visor.image.call_args.kwargs["caption"])
    assert any(nombre in texto_markdown(e.value) for e in at.error)
    avisos = [*at.success, *at.warning, *at.info]
    assert any(nombre in texto_markdown(a.value) for a in avisos)
    assert any("No se pudo guardar" in e.value and nombre in texto_markdown(e.value) for e in at.error)

    repo.listar_intentos.return_value = Resultado.fallo(codigo="error", mensaje_usuario=nombre)
    with patch("homelens.ui.find_it.obtener_desafios_find_it_disponibles", return_value=[desafio]), \
         patch("homelens.ui.find_it.st.empty", return_value=visor):
        at.run()
    assert not at.exception
    assert any(nombre in texto_markdown(a.value) for a in at.warning)
