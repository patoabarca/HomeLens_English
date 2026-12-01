"""La exploración no revela la respuesta mientras el tutor espera un reintento."""

import io
from dataclasses import replace
from unittest.mock import patch

import pytest
from PIL import Image, ImageDraw
from streamlit.testing.v1 import AppTest

from homelens.agente_tutor.contratos import EsquemaActividadTutorIA, EsquemaDecisionOrquestadorIA, EsquemaEvaluacionTutorIA
from homelens.errores import Resultado
from homelens.exploracion import dibujar_recuadros
from homelens.modelos import ImagenPreparada
from tests.test_agente_tutor import AdaptadorGeminiTutorSimulado, _crear_exploracion_prueba


def test_vista_tutor_oculta_mirror_y_conserva_pista_local(monkeypatch):
    import streamlit as st
    monkeypatch.setattr(st, "segmented_control", lambda *a, **kw: st.radio(*a, horizontal=True, **kw))
    exp = _crear_exploracion_prueba(1)
    obj = replace(exp.objetos[0], nombre_en="mirror", nombre_es="espejo")
    exp = replace(exp, objetos=[obj])
    imagen_bytes = io.BytesIO()
    Image.new("RGB", (200, 200), "white").save(imagen_bytes, format="PNG")
    imagen = ImagenPreparada(contenido=imagen_bytes.getvalue(), mime_type="image/png", ancho=200, alto=200)

    def respuestas(tipo, esquema):
        if tipo == "tutor_preparar_actividad_gemini":
            return Resultado.exito(EsquemaActividadTutorIA(consigna="¿Cómo se dice espejo?", objeto_ids_elegidos=[str(obj.objeto_id)], objeto_objetivo_id=str(obj.objeto_id), criterio_correccion="exacto", respuestas_aceptadas=["mirror"], es_refuerzo=False))
        if tipo == "tutor_evaluar_respuesta_gemini":
            return Resultado.exito(EsquemaEvaluacionTutorIA(valoracion="INCORRECTA", devolucion="La respuesta no es mirror."))
        if tipo == "tutor_orquestar_decision_gemini":
            return Resultado.exito(EsquemaDecisionOrquestadorIA(accion_siguiente="PERMITIR_OTRO_INTENTO", motivo="Otra oportunidad", mensaje_transicion="Intentá de nuevo."))
        raise AssertionError(tipo)

    adaptador = AdaptadorGeminiTutorSimulado(resolvedor=respuestas)

    def app():
        import streamlit as st
        from homelens.ui.estado import inicializar_estado_sesion
        from homelens.ui.exploracion import mostrar_exploracion
        inicializar_estado_sesion()
        mostrar_exploracion(st.session_state.exp_test, st.session_state.foto_test)

    at = AppTest.from_function(app, default_timeout=15)
    at.session_state.exp_test = exp
    at.session_state.foto_test = imagen
    at.session_state._tutor_adaptador_override = adaptador
    at.run()
    assert any("mirror" in m.value.lower() for m in at.markdown)
    at.button(key="btn_practicar_con_tutor").click().run()

    def verificar_oculto():
        assert not at.exception
        assert not at.radio
        assert len(at.get("image")) == 1
        assert all("mirror" not in (e.placeholder or "").lower() for e in at.text_input)
        textos = [e.value for e in list(at.markdown) + list(at.info) + list(at.warning) + list(at.caption)]
        assert all("mirror" not in texto.lower() for texto in textos)
        assert at.session_state.tutor_estado.objeto_resaltado_id == str(obj.objeto_id)

    verificar_oculto()
    llamadas = len(adaptador.llamadas)
    at.button(key="btn_tutor_pedir_pista").click().run()
    verificar_oculto()
    assert len(adaptador.llamadas) == llamadas
    assert at.session_state.tutor_estado.pistas_actividad_actual[0].texto_pista == "Empieza con M y tiene 6 letras"
    at.text_input[0].set_value("window").run()
    at.button(key="btn_tutor_enviar_respuesta").click().run()
    verificar_oculto()
    assert at.session_state.tutor_estado.turnos_consumidos == 1
    at.button(key="btn_tutor_volver_foto").click().run()
    assert not at.exception
    assert any("mirror" in m.value.lower() for m in at.markdown)
    assert at.radio


@pytest.mark.parametrize("ancho,alto", [(400, 200), (200, 400)])
def test_recuadro_sin_etiqueta_conserva_imagen_y_borde(ancho, alto):
    exp = _crear_exploracion_prueba(1)
    salida = io.BytesIO()
    Image.new("RGB", (ancho, alto), "white").save(salida, format="PNG")
    foto = ImagenPreparada(contenido=salida.getvalue(), mime_type="image/png", ancho=ancho, alto=alto)
    with patch.object(ImageDraw.ImageDraw, "text", autospec=True) as texto:
        anotada = dibujar_recuadros(foto, exp.objetos, exp.objetos[0].objeto_id, mostrar_etiquetas=False)
    texto.assert_not_called()
    with Image.open(io.BytesIO(anotada)) as resultado:
        assert resultado.size == (ancho, alto)
        assert resultado.convert("RGB").getpixel((ancho // 10, alto // 10)) != (255, 255, 255)


def test_ocultar_la_respuesta_no_recorta_otras_palabras():
    exp = _crear_exploracion_prueba(1)
    obj = replace(exp.objetos[0], nombre_en="table", nombre_es="mesa")
    exp = replace(exp, objetos=[obj])
    devolucion = "'Tablet' es una tableta, no una mesa. Table y tables quedan ocultas."

    def respuestas(tipo, esquema):
        if tipo == "tutor_preparar_actividad_gemini":
            return Resultado.exito(EsquemaActividadTutorIA(consigna="¿Cómo se dice mesa?", objeto_ids_elegidos=[str(obj.objeto_id)], objeto_objetivo_id=str(obj.objeto_id), criterio_correccion="exacto", respuestas_aceptadas=["table"], es_refuerzo=False))
        if tipo == "tutor_evaluar_respuesta_gemini":
            return Resultado.exito(EsquemaEvaluacionTutorIA(valoracion="INCORRECTA", devolucion=devolucion))
        return Resultado.exito(EsquemaDecisionOrquestadorIA(accion_siguiente="PERMITIR_OTRO_INTENTO", motivo="Otra oportunidad", mensaje_transicion="Intentá de nuevo."))

    def app():
        import streamlit as st
        from homelens.ui.estado import inicializar_estado_sesion
        from homelens.ui.tutor import renderizar_seccion_tutor_en_exploracion
        inicializar_estado_sesion()
        renderizar_seccion_tutor_en_exploracion(st.session_state.exp_test)

    at = AppTest.from_function(app, default_timeout=30)
    at.session_state.exp_test = exp
    at.session_state._tutor_adaptador_override = AdaptadorGeminiTutorSimulado(resolvedor=respuestas)
    at.run()
    at.button(key="btn_practicar_con_tutor").click().run()
    at.text_input[0].set_value("Tablet").run()
    at.button(key="btn_tutor_enviar_respuesta").click().run()

    assert not at.exception
    assert at.warning[0].value == "**'Tablet' es una tableta, no una mesa. … y … quedan ocultas.**"
