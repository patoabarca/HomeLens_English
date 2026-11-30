"""El HTML de las tarjetas muestra nombres literales, también tras recuperar una exploración."""

from datetime import datetime, timezone
from html.parser import HTMLParser
from unittest.mock import MagicMock, patch
from uuid import uuid4

from streamlit.testing.v1 import AppTest

from homelens.errores import Resultado
from homelens.modelos import ContextoUsuario, EstadoAnalisis, Exploracion, ObjetoEducativo, RecuadroNormalizado, ResumenExploracion
from tests.test_ui_rediseno import RUTA_APP


class _TextoTarjetas(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.textos = []
        self.etiquetas_inesperadas = []
        self.en_tarjeta = False

    def handle_starttag(self, tag, attrs):
        if tag == "span" and dict(attrs).get("class") == "hl-tag-violet":
            self.en_tarjeta = True
        elif self.en_tarjeta:
            self.etiquetas_inesperadas.append(tag)

    def handle_endtag(self, tag):
        if tag == "span":
            self.en_tarjeta = False

    def handle_data(self, data):
        if self.en_tarjeta:
            self.textos.append(data)


def _tarjetas(at):
    parser = _TextoTarjetas()
    for elemento in at.markdown:
        if "hl-tag-violet" in elemento.value:
            parser.feed(elemento.value)
    return parser


def test_texto_literal_en_inicio_historial_y_reapertura():
    nombres = ["chair", "salt & pepper", "Caja <azul>"]
    usuario = ContextoUsuario(uuid4(), "sesion-prueba", nombre="Estudiante")
    exp_id = uuid4()
    objetos = [ObjetoEducativo(uuid4(), exp_id, nombre, nombre, RecuadroNormalizado(0, 0, 500, 500), "A phrase", "Una frase") for nombre in nombres]
    exploracion = Exploracion(exp_id, usuario.user_id, datetime.now(timezone.utc), EstadoAnalisis.UTILIZABLE, objetos)
    resumen = ResumenExploracion(exp_id, exploracion.creada_en, len(objetos), nombres.copy())
    repo = MagicMock()
    repo.listar_exploraciones.return_value = Resultado.exito([resumen])
    repo.obtener_exploracion.return_value = Resultado.exito(exploracion)

    with patch("homelens.acceso.obtener_usuario_actual", return_value=Resultado.exito(usuario)), \
         patch("homelens.ui.inicio.RepositorioSupabase", return_value=repo), \
         patch("homelens.ui.historial.RepositorioSupabase", return_value=repo):
        at = AppTest.from_file(RUTA_APP, default_timeout=20)
        at.session_state.usuario = usuario
        at.run()
        assert not at.exception
        tarjetas = _tarjetas(at)
        assert tarjetas.textos == nombres and not tarjetas.etiquetas_inesperadas

        at.button(key="btn_nav_item_Historial").click().run()
        tarjetas = _tarjetas(at)
        assert tarjetas.textos == nombres and not tarjetas.etiquetas_inesperadas
        at.button(key=f"btn_recuperar_{exp_id}").click().run()
        assert not at.exception
        assert [o.nombre_en for o in at.session_state.exploracion_actual.objetos] == nombres
        at.button(key=f"btn_carrusel_sig_{exp_id}").click().run()
        assert not at.exception
        segunda = next(m.value for m in at.markdown if "OBJETO #2" in m.value)
        assert "salt &amp; pepper" in segunda and "&amp;amp;" not in segunda
        at.button(key=f"btn_carrusel_sig_{exp_id}").click().run()
        assert not at.exception
        tercera = next(m.value for m in at.markdown if "OBJETO #3" in m.value)
        assert "Caja &lt;azul&gt;" in tercera and "<azul>" not in tercera

        at.button(key="btn_nav_item_Historial").click().run()
        tarjetas = _tarjetas(at)
        assert tarjetas.textos == nombres and not tarjetas.etiquetas_inesperadas
    assert resumen.titulos_objetos == nombres
