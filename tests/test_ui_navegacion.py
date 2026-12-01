"""Un clic debe alcanzar y el resultado de cada acción debe quedar señalado para mostrarlo."""

from streamlit.testing.v1 import AppTest

from tests.test_ui_foto_cuestionario import SCRIPT

CAPTURA = """
from homelens.config import cargar_configuracion
from homelens.ui.estado import inicializar_estado_sesion
from homelens.ui.captura import renderizar_pantalla_captura

inicializar_estado_sesion()
renderizar_pantalla_captura(cargar_configuracion().valor)
"""


def _desplazamientos(app: AppTest) -> list[str]:
    """Destinos de los scripts de desplazamiento dibujados en la última ejecución."""
    destinos = []
    for elemento in app.get("html"):
        cuerpo = elemento.proto.body
        if "scrollIntoView" in cuerpo:
            destinos.append(cuerpo.split('".st-key-')[1].split('"')[0])
    return destinos


def _pulsar(app: AppTest, prefijo: str) -> AppTest:
    return next(b for b in app.button if b.key and b.key.startswith(prefijo)).click().run()


def test_cada_cambio_de_metodo_de_captura_se_aplica():
    app = AppTest.from_string(CAPTURA, default_timeout=30).run()

    for indice, origen in ((1, "camara"), (0, "archivo"), (1, "camara"), (0, "archivo")):
        app.radio[0].set_value(app.radio[0].options[indice]).run()
        assert app.session_state["origen_imagen"] == origen


def test_el_cuestionario_muestra_cada_resultado_una_sola_vez():
    app = AppTest.from_string(SCRIPT, default_timeout=30).run()
    assert _desplazamientos(app) == []

    _pulsar(app, "btn_confirmar_")
    assert [w.value for w in app.warning if "seleccionar" in w.value]
    assert _desplazamientos(app) == ["aviso_cuestionario"]

    app.radio[0].set_value(next(o for o in app.radio[0].options if "A ceramic mug" in o)).run()
    _pulsar(app, "btn_confirmar_")
    assert len(app.success) == 1
    assert _desplazamientos(app) == ["resultado_cuestionario"]

    # Redibujar por otra causa no vuelve a mover la pantalla
    app.run()
    assert _desplazamientos(app) == []

    _pulsar(app, "btn_sig_")
    assert _desplazamientos(app) == ["pregunta_cuestionario"]


def test_reiniciar_conserva_la_foto():
    app = AppTest.from_string(SCRIPT, default_timeout=30).run()
    foto = app.session_state["cuestionario_foto_bytes"]
    assert foto
    for _ in range(2):
        app.radio[0].set_value(next(o for o in app.radio[0].options if "A ceramic mug" in o)).run()
        _pulsar(app, "btn_confirmar_")
        _pulsar(app, "btn_sig_")
    assert _desplazamientos(app) == ["resumen_cuestionario"]

    _pulsar(app, "btn_reiniciar_cuestionario")

    assert app.session_state["cuestionario_foto_bytes"] == foto
    assert _desplazamientos(app) == ["pregunta_cuestionario"]


ACCESO = """
from unittest.mock import patch
import streamlit as st
from dataclasses import replace
from homelens.config import cargar_configuracion
from homelens.errores import Resultado
from homelens.modelos import SolicitudAcceso
from homelens.ui import acceso


def solicitud(**_):
    numero = st.session_state.get("pedidos", 0) + 1
    st.session_state.pedidos = numero
    return Resultado.exito(SolicitudAcceso(url_autorizacion=f"https://example.com/{numero}",
                                           proveedor="google", state="s", code_verifier="v"))


config = replace(cargar_configuracion().valor, supabase_url="https://example.supabase.co",
                 supabase_anon_key="clave-ficticia", permitir_demo_local=False)
with patch.object(acceso, "identificar_navegador", return_value="a" * 64), \
        patch.object(acceso, "iniciar_acceso", solicitud):
    acceso.renderizar_pantalla_acceso(config)
"""


def test_el_enlace_de_google_se_renueva_antes_de_vencer():
    app = AppTest.from_string(ACCESO, default_timeout=30).run()
    app.run()
    assert app.session_state["pedidos"] == 1

    app.session_state["_solicitud_acceso_creada"] = app.session_state["_solicitud_acceso_creada"] - 9 * 60
    app.run()

    assert app.session_state["pedidos"] == 2
    assert app.session_state["_solicitud_acceso"].valor.url_autorizacion.endswith("/2")
