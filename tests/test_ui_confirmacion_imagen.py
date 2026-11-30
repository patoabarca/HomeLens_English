"""La confirmación acompaña la preparación automática, sin invocar Gemini."""

import io
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from PIL import Image
from streamlit.testing.v1 import AppTest

from homelens.imagenes import preparar_imagen


def _app():
    from types import SimpleNamespace
    from homelens.ui.captura import renderizar_pantalla_captura
    from homelens.ui.estado import inicializar_estado_sesion

    inicializar_estado_sesion()
    renderizar_pantalla_captura(SimpleNamespace(max_image_size_bytes=10_000_000))


@pytest.mark.parametrize("origen", ["archivo", "camara"])
@pytest.mark.parametrize("valida", [True, False])
def test_confirmacion_de_preparacion_automatica(origen, valida):
    buffer = io.BytesIO()
    Image.new("RGB", (20, 20), "white").save(buffer, format="PNG")
    contenido = buffer.getvalue() if valida else b"imagen invalida"
    entrada = SimpleNamespace(getvalue=lambda: contenido)
    at = AppTest.from_function(_app, default_timeout=15)
    at.session_state.origen_imagen = origen

    with patch("streamlit.file_uploader", return_value=entrada if origen == "archivo" else None), \
         patch("streamlit.camera_input", return_value=entrada if origen == "camara" else None), \
         patch("homelens.ui.captura.preparar_imagen", wraps=preparar_imagen) as preparar, \
         patch("homelens.ui.captura.analizar_exploracion") as analizar:
        at.run()
        assert not at.exception
        preparar.assert_called_once()
        analizar.assert_not_called()
        mensajes = [elemento.value for elemento in at.markdown]
        confirmacion = ":green[**✅ Imagen preparada correctamente**]"
        detalle = "Formato validado · Orientación revisada · Metadatos saneados · Lista para analizar con IA"
        if valida:
            assert confirmacion in mensajes
            assert detalle in [elemento.value for elemento in at.caption]
            assert at.session_state.imagen_preparada is not None
            assert at.button(key="btn_iniciar_analisis")
        else:
            assert confirmacion not in mensajes
            assert detalle not in [elemento.value for elemento in at.caption]
            assert at.session_state.imagen_preparada is None
            assert at.error
            assert not any(boton.key == "btn_iniciar_analisis" for boton in at.button)
        assert not any("Preparar Imagen" in boton.label for boton in at.button)
        at.run()
        preparar.assert_called_once()
        analizar.assert_not_called()
