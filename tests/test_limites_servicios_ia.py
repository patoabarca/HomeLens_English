"""Límites de servicios pagos con reloj y proveedores simulados."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import Mock, patch
from uuid import uuid4

import pytest

from homelens import audio, limites
from homelens.agente_tutor.cargador import cargar_ejecutor_skill
from homelens.agente_tutor.contratos import EsquemaPistaTutorIA, EstadoPracticaTutor
from homelens.config import cargar_configuracion
from homelens.errores import CODIGO_LIMITE_ALCANZADO
from homelens.integraciones.gemini import AdaptadorGemini
from homelens.integraciones.tts import AdaptadorTTS
from homelens.modelos import ContextoUsuario, SolicitudAudio
from tests.test_tutor_consumo_pistas import _preparar


@pytest.fixture(autouse=True)
def aislamiento(monkeypatch):
    limites._llamadas.clear()
    audio._CACHE_AUDIO_SESION.clear()
    audio._EN_CURSO.clear()
    monkeypatch.setattr("homelens.config.load_dotenv", lambda **kw: None)
    yield
    limites._llamadas.clear()
    audio._CACHE_AUDIO_SESION.clear()
    audio._EN_CURSO.clear()


def test_configuracion_predeterminada_explicita_invalida_y_cero(monkeypatch):
    nombres = ["RATE_LIMIT_FIND_IT_POR_MINUTO", "RATE_LIMIT_TUTOR_POR_MINUTO", "RATE_LIMIT_AUDIO_POR_MINUTO"]
    campos = ["rate_limit_find_it_por_minuto", "rate_limit_tutor_por_minuto", "rate_limit_audio_por_minuto"]
    for nombre in nombres:
        monkeypatch.delenv(nombre, raising=False)
    cfg = cargar_configuracion().valor
    assert [getattr(cfg, campo) for campo in campos] == [10, 20, 30]
    for nombre, valor in zip(nombres, ["0", "invalido", "42"]):
        monkeypatch.setenv(nombre, valor)
    cfg = cargar_configuracion().valor
    assert [getattr(cfg, campo) for campo in campos] == [0, 20, 42]


def test_ventana_concurrencia_y_aislamiento(monkeypatch):
    reloj = Mock(return_value=100.0)
    monkeypatch.setattr(limites, "monotonic", reloj)
    a, b = uuid4(), uuid4()
    with ThreadPoolExecutor(max_workers=16) as pool:
        resultados = list(pool.map(lambda _: limites.reservar_operacion(a, "tutor", 3), range(40)))
    assert sum(resultados) == 3
    assert limites.reservar_operacion(a, "audio", 1)
    assert limites.reservar_operacion(b, "tutor", 1)
    assert not limites.reservar_operacion(a, "audio", 1)
    reloj.return_value = 159.999
    assert not limites.reservar_operacion(a, "tutor", 3)
    reloj.return_value = 160
    assert limites.reservar_operacion(a, "tutor", 3)
    assert not limites.reservar_operacion(a, "find it", 0)


def test_tutor_pista_local_correccion_bloqueada_y_reintentos(monkeypatch):
    monkeypatch.setenv("RATE_LIMIT_TUTOR_POR_MINUTO", "1")
    exp, obj, usuario, repo, cliente, adaptador = _preparar()
    orq = cargar_ejecutor_skill("orquestar-practica")
    estado = EstadoPracticaTutor(exploracion_id=str(exp.exploracion_id))
    assert orq.ejecutar_orquestar_practica("INICIAR_PRACTICA", estado, exp, adaptador=adaptador).ok
    assert orq.ejecutar_orquestar_practica("PEDIR_PISTA", estado, exp, adaptador=adaptador).ok
    assert len(estado.pistas_actividad_actual) == 1
    bloqueada = orq.ejecutar_orquestar_practica("ENVIAR_RESPUESTA", estado, exp, respuesta_alumno="window", adaptador=adaptador)
    assert not bloqueada.ok and bloqueada.error.codigo == CODIGO_LIMITE_ALCANZADO
    assert estado.turnos_consumidos == 0 and estado.actividad_actual is not None
    assert cliente.models.generate_content.call_count == repo.registrar_consumo_gemini.call_count == 1
    # Otra pestaña de la misma cuenta comparte el límite.
    otra = AdaptadorGemini(cliente=cliente, usuario=replace(usuario, sesion_id="otra"), max_reintentos=0)
    resultado = otra.generar_respuesta_estructurada("i", "p", EsquemaPistaTutorIA, tipo_operacion="tutor_dar_pista_gemini")
    assert resultado.error.codigo == CODIGO_LIMITE_ALCANZADO
    assert cliente.models.generate_content.call_count == 1


def test_reintentos_internos_cuentan_una_operacion(monkeypatch):
    monkeypatch.setenv("RATE_LIMIT_TUTOR_POR_MINUTO", "1")
    monkeypatch.setattr("homelens.integraciones.gemini.time.sleep", lambda _: None)
    _, _, _, repo, cliente, adaptador = _preparar()
    adaptador.max_reintentos = 1
    cliente.models.generate_content.side_effect = [RuntimeError("transitorio"), SimpleNamespace(text='{"texto_pista":"Ayuda"}', usage_metadata=None)]
    def pedir():
        return adaptador.generar_respuesta_estructurada("i", "p", EsquemaPistaTutorIA, tipo_operacion="tutor_dar_pista_gemini")
    assert pedir().ok
    assert pedir().error.codigo == CODIGO_LIMITE_ALCANZADO
    assert cliente.models.generate_content.call_count == 2
    assert repo.registrar_consumo_gemini.call_count == 1


def test_evaluacion_local_disponible_con_cupo_agotado(monkeypatch):
    monkeypatch.setenv("RATE_LIMIT_TUTOR_POR_MINUTO", "0")
    exp, obj, _, _, _, _ = _preparar()
    skill = cargar_ejecutor_skill("evaluar-respuesta")
    resultado = skill.ejecutar_evaluar_respuesta(
        consigna="¿Qué objeto es?", objetos_actividad=[obj], objeto_objetivo=obj,
        criterio_correccion="exacta", respuesta_alumno=obj.nombre_en,
        todos_objetos_foto=exp.objetos, adaptador=None,
    )
    assert resultado.ok and resultado.valor.valoracion == "CORRECTA"


@pytest.mark.parametrize("actividad", ["find_it", "tutor"])
def test_demo_gemini_respeta_permiso_y_limite(monkeypatch, actividad):
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("ALLOW_DEMO_PAID_SERVICES", "false")
    monkeypatch.setenv("RATE_LIMIT_FIND_IT_POR_MINUTO", "0")
    monkeypatch.setenv("RATE_LIMIT_TUTOR_POR_MINUTO", "0")
    demo = ContextoUsuario(uuid4(), "local_demo_session", es_demo=True)
    cliente = Mock()
    adaptador = AdaptadorGemini(api_key="simulada", usuario=demo, max_reintentos=0)
    def pedir():
        if actividad == "find_it":
            return adaptador.verificar_imagen_find_it(b"foto", "image/jpeg", "i", "chair")
        return adaptador.generar_respuesta_estructurada("i", "p", EsquemaPistaTutorIA, tipo_operacion="tutor_dar_pista_gemini")
    with patch.object(adaptador, "_obtener_cliente", return_value=cliente):
        assert not pedir().ok
        monkeypatch.setenv("ALLOW_DEMO_PAID_SERVICES", "true")
        assert pedir().error.codigo == CODIGO_LIMITE_ALCANZADO
        cliente.models.generate_content.assert_not_called()


def test_find_it_bloqueado_y_exploracion_independiente(monkeypatch):
    monkeypatch.setenv("RATE_LIMIT_FIND_IT_POR_MINUTO", "0")
    monkeypatch.setenv("RATE_LIMIT_EXPLORACIONES_POR_MINUTO", "1")
    cliente, repo = Mock(), Mock()
    cliente.models.generate_content.return_value = SimpleNamespace(text='{"estado":"SIN_OBJETOS_CLAROS","objetos":[],"actividades":[]}', usage_metadata=None)
    usuario = ContextoUsuario(uuid4(), "sesion")
    adaptador = AdaptadorGemini(cliente=cliente, max_reintentos=0, repositorio=repo)
    bloqueada = adaptador.verificar_imagen_find_it(b"foto", "image/jpeg", "instrucciones", "chair", usuario=usuario)
    assert bloqueada.error.codigo == CODIGO_LIMITE_ALCANZADO
    cliente.models.generate_content.assert_not_called()
    repo.registrar_consumo_gemini.assert_not_called()
    assert adaptador.analizar_imagen_exploracion(b"foto", "image/jpeg", "instrucciones", usuario=usuario).ok
    assert adaptador.analizar_imagen_exploracion(b"foto", "image/jpeg", "instrucciones", usuario=usuario).error.codigo == CODIGO_LIMITE_ALCANZADO


def test_audio_cache_sesiones_y_demo(monkeypatch):
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("GOOGLE_TTS_ENABLED", "true")
    monkeypatch.setenv("ALLOW_DEMO_PAID_SERVICES", "false")
    monkeypatch.setenv("RATE_LIMIT_AUDIO_POR_MINUTO", "1")
    demo = ContextoUsuario(uuid4(), "local_demo_session", es_demo=True)
    a = ContextoUsuario(uuid4(), "sesion-a")
    b = ContextoUsuario(uuid4(), "sesion-b")
    def pedir(u, texto):
        return audio.obtener_audio(u, SolicitudAudio(texto), uuid4())
    with patch.object(AdaptadorTTS, "sintetizar", return_value=b"audio") as sintetizar:
        assert not pedir(demo, "Chair").ok
        sintetizar.assert_not_called()
        monkeypatch.setenv("ALLOW_DEMO_PAID_SERVICES", "true")
        assert pedir(demo, "Chair").ok
        assert pedir(demo, "Chair").valor.reutilizado
        assert pedir(demo, "Table").error.codigo == CODIGO_LIMITE_ALCANZADO
        assert pedir(a, "Chair").ok
        assert pedir(a, "Chair").valor.reutilizado
        assert pedir(replace(a, sesion_id="otra-pestana"), "Table").error.codigo == CODIGO_LIMITE_ALCANZADO
        assert pedir(b, "Chair").ok
        assert sintetizar.call_count == 3


def test_interfaz_find_it_conserva_foto_y_desafio_al_bloquear(monkeypatch):
    from tests.test_find_it import TestPantallaFindItParte12
    monkeypatch.setenv("RATE_LIMIT_FIND_IT_POR_MINUTO", "0")
    soporte = TestPantallaFindItParte12()
    at = soporte._construir_apptest("ENCONTRADO")
    at.run()
    soporte._inyectar_foto(at)
    at.run()
    foto = at.session_state["find_it_imagen_bytes"]
    desafio = at.selectbox[0].value
    at.button(key="btn_verificar_find_it").click().run()
    assert not at.exception
    assert at.session_state["find_it_imagen_bytes"] == foto
    assert at.selectbox[0].value == desafio
    assert at.session_state["find_it_verificacion"] is None
    assert any("límite de Find It" in item.value for item in at.error)


def test_interfaz_tutor_conserva_respuesta_al_bloquear(monkeypatch):
    import io
    import streamlit as st
    from PIL import Image
    from streamlit.testing.v1 import AppTest
    from homelens.modelos import ImagenPreparada

    monkeypatch.setenv("RATE_LIMIT_TUTOR_POR_MINUTO", "1")
    monkeypatch.setattr(st, "segmented_control", lambda *a, **kw: st.radio(*a, horizontal=True, **kw))
    exp, _, _, repo, cliente, adaptador = _preparar()
    salida = io.BytesIO()
    Image.new("RGB", (200, 200), "white").save(salida, format="PNG")
    imagen = ImagenPreparada(contenido=salida.getvalue(), mime_type="image/png", ancho=200, alto=200)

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
    at.button(key="btn_practicar_con_tutor").click().run()
    at.text_input[0].set_value("window").run()
    at.button(key="btn_tutor_enviar_respuesta").click().run()
    assert not at.exception
    assert at.text_input[0].value == "window"
    assert at.session_state.tutor_estado.turnos_consumidos == 0
    assert any("límite de tutor" in item.value for item in at.warning)
    assert cliente.models.generate_content.call_count == repo.registrar_consumo_gemini.call_count == 1
