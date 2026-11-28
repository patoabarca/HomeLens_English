"""Recorrido de la foto y las respuestas en el cuestionario."""

from streamlit.testing.v1 import AppTest


SCRIPT = '''
import io
from datetime import datetime, timezone
from uuid import UUID
from PIL import Image
import streamlit as st
from homelens.modelos import ContextoUsuario, Exploracion, ImagenPreparada, EstadoAnalisis
from homelens.ui.estado import inicializar_estado_sesion
from homelens.ui.cuestionarios import renderizar_pantalla_cuestionarios
from tests.test_cuestionarios import _crear_actividad_ejemplo

inicializar_estado_sesion()
if "fixture_lista" not in st.session_state:
    usuario_id = UUID("11111111-2222-3333-4444-555555555555")
    exp_id = UUID("aaaaaaaa-2222-3333-4444-555555555555")
    st.session_state.usuario = ContextoUsuario(user_id=usuario_id, sesion_id="test", email="test@example.com", nombre="Test")
    actividades = [_crear_actividad_ejemplo(exploracion_id=exp_id), _crear_actividad_ejemplo(exploracion_id=exp_id)]
    st.session_state.exploracion_actual = Exploracion(exploracion_id=exp_id, user_id=usuario_id, creada_en=datetime.now(timezone.utc), estado=EstadoAnalisis.UTILIZABLE, actividades=actividades)
    salida = io.BytesIO()
    Image.new("RGB", (40, 30), "red").save(salida, format="PNG")
    foto = salida.getvalue()
    st.session_state.imagen_cargada_bytes = foto
    st.session_state.imagen_preparada = ImagenPreparada(contenido=foto, mime_type="image/png", ancho=40, alto=30)
    st.session_state.imagen_asociada_id = hash(foto)
    st.session_state.fixture_lista = True
renderizar_pantalla_cuestionarios()
'''


def test_foto_y_progreso_en_dos_preguntas():
    app = AppTest.from_string(SCRIPT, default_timeout=10).run()
    assert not app.exception
    foto = app.session_state.cuestionario_foto_bytes
    assert foto
    assert len(app.get("image")) == 1
    # Un cambio posterior de la imagen temporal no reemplaza la foto del intento.
    app.session_state.imagen_cargada_bytes = b"otra foto"
    app.run()
    assert app.session_state.cuestionario_foto_bytes == foto

    app.radio[0].set_value(app.radio[0].options[0]).run()
    seleccion = app.radio[0].value
    next(b for b in app.button if "Ampliar foto" in b.label).click().run()
    assert not app.exception
    next(b for b in app.button if "Volver al cuestionario" in b.label).click().run()
    assert app.radio[0].value == seleccion
    assert app.session_state.cuestionario_indice_actual == 0
    next(b for b in app.button if "Confirmar respuesta" in b.label).click().run()
    assert len(app.get("image")) == 1
    next(b for b in app.button if "Siguiente actividad" in b.label).click().run()
    assert not app.exception
    assert app.session_state.cuestionario_indice_actual == 1
    assert app.session_state.cuestionario_foto_bytes == foto
    assert len(app.get("image")) == 1


def test_foto_ausente_no_impide_responder():
    app = AppTest.from_string(SCRIPT, default_timeout=10).run()
    app.session_state.cuestionario_foto_bytes = None
    app.run()
    assert any("disponible" in info.value for info in app.info)
    app.radio[0].set_value(app.radio[0].options[0]).run()
    next(b for b in app.button if "Confirmar respuesta" in b.label).click().run()
    assert not app.exception
    assert app.session_state.cuestionario_respuestas

