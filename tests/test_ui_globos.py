"""Los globos festejan un cuestionario perfecto una sola vez."""

from streamlit.testing.v1 import AppTest

from tests.test_ui_foto_cuestionario import SCRIPT


def _hay_globos(app):
    """Cuenta tanto los globos propios como los nativos de Streamlit."""
    propios = [e for e in app.get("html") if "hl-globos" in e.proto.body]
    return bool(propios) or bool(app.get("balloons"))


def _boton(app, texto):
    return next(b for b in app.button if texto in b.label)


def _responder_todo(app, texto_respuesta):
    for avance in ("Siguiente actividad", "Ver resumen final"):
        opcion = next(o for o in app.radio[0].options if texto_respuesta in o)
        app.radio[0].set_value(opcion).run()
        _boton(app, "Confirmar respuesta").click().run()
        _boton(app, avance).click().run()
        assert not app.exception


def test_festeja_una_sola_vez():
    app = AppTest.from_string(SCRIPT, default_timeout=10).run()
    _responder_todo(app, "A ceramic mug")
    assert _hay_globos(app)

    # Cualquier interacción posterior vuelve a ejecutar la pantalla
    for _ in range(3):
        app.run()
        assert not app.exception
        assert not _hay_globos(app)


def test_un_intento_nuevo_vuelve_a_festejar():
    app = AppTest.from_string(SCRIPT, default_timeout=10).run()
    _responder_todo(app, "A ceramic mug")
    app.run()

    _boton(app, "Reiniciar este cuestionario").click().run()
    assert not _hay_globos(app)
    _responder_todo(app, "A ceramic mug")
    assert _hay_globos(app)


def test_sin_puntaje_perfecto_no_hay_globos():
    app = AppTest.from_string(SCRIPT, default_timeout=10).run()
    _responder_todo(app, "A wooden chair")
    assert app.session_state.cuestionario_finalizado
    assert not _hay_globos(app)
