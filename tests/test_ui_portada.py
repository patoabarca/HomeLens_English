"""La portada es la primera pantalla y da paso al ingreso."""

from xml.etree import ElementTree

from streamlit.testing.v1 import AppTest

from homelens.ui.fondo_portada import svg_fondo_portada
from tests.test_ui_acceso import RUTA_APP


def _textos(at):
    return " ".join(m.value for m in at.markdown)


def test_portada_es_lo_primero_y_comenzar_lleva_al_ingreso():
    at = AppTest.from_file(RUTA_APP, default_timeout=15).run()
    assert not at.exception

    texto = _textos(at)
    for dato in (
        "ENGLISH", "Creadores de la app",
        "Patricia M. Abarca", "Lucas R. Centurión", "M. Victoria Magliano",
    ):
        assert dato in texto
    # La app no muestra datos institucionales ni docentes
    for dato in ("Diplomatura", "Docentes", "Alumnos", "data:image/png"):
        assert dato not in texto
    # Todavía no se muestra el ingreso
    assert not at.radio

    at.button(key="btn_portada_comenzar").click().run()
    assert not at.exception
    assert "Acceso / Ingreso" in at.radio[0].options
    assert "Creadores de la app" not in _textos(at)


def test_fondo_de_objetos_solo_en_la_portada():
    # El mosaico tiene que ser un SVG válido; si no, el navegador no lo dibuja
    raiz = ElementTree.fromstring(svg_fondo_portada())
    assert raiz.tag.endswith("svg")

    at = AppTest.from_file(RUTA_APP, default_timeout=15).run()
    assert "data:image/svg+xml;base64," in _textos(at)
    at.button(key="btn_portada_comenzar").click().run()
    assert "data:image/svg+xml;base64," not in _textos(at)


def test_portada_no_tapa_un_error_de_ingreso():
    at = AppTest.from_file(RUTA_APP, default_timeout=15)
    at.session_state.error_auth = "No se pudo ingresar."
    at.run()
    assert not at.exception
    assert "Acceso / Ingreso" in at.radio[0].options
