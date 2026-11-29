"""Conciliación por actividad y cuenta, sin conexiones a Gemini ni Supabase."""

from dataclasses import replace
from datetime import datetime, timezone
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import uuid4

from homelens.agente_tutor.cargador import cargar_ejecutor_skill
from homelens.agente_tutor.contratos import EsquemaPistaTutorIA
from homelens.integraciones.gemini import AdaptadorGemini
from homelens.modelos import ContextoUsuario, RegistroConsumoIA
from homelens.errores import Resultado
from homelens.ui.consumo import calcular_resumen_consumo, clasificar_consumo, desglosar_consumo
from streamlit.testing.v1 import AppTest
from tests.test_agente_tutor import _crear_exploracion_prueba


def test_consumo_por_usuario_y_pista_local_con_misma_clave():
    patricia = ContextoUsuario(user_id=uuid4(), sesion_id="token-p", nombre="Patricia", es_demo=False)
    victoria = ContextoUsuario(user_id=uuid4(), sesion_id="token-v", nombre="Victoria", es_demo=False)
    repo = Mock()
    cliente = Mock()
    cliente.models.generate_content.return_value = SimpleNamespace(
        text=EsquemaPistaTutorIA(texto_pista="respuesta simulada").model_dump_json(),
        usage_metadata=SimpleNamespace(prompt_token_count=100, candidates_token_count=20,
            thoughts_token_count=None, cached_content_token_count=None, total_token_count=120),
    )
    adaptadores = [AdaptadorGemini(api_key="clave-compartida-simulada", modelo="gemini-2.5-flash",
                                   cliente=cliente, repositorio=repo, usuario=usuario)
                   for usuario in (patricia, victoria)]
    for adaptador, tipo in ((adaptadores[0], "analisis_exploracion_gemini"),
                            (adaptadores[1], "tutor_preparar_actividad_gemini"),
                            (adaptadores[1], "tutor_evaluar_respuesta_gemini")):
        assert adaptador.generar_respuesta_estructurada("instrucciones", "prueba", EsquemaPistaTutorIA, tipo_operacion=tipo).ok
    objeto = _crear_exploracion_prueba(1).objetos[0]
    assert cargar_ejecutor_skill("dar-pista").ejecutar_dar_pista("Pregunta", objeto, [], adaptador=adaptadores[1]).ok
    assert cliente.models.generate_content.call_count == 3
    registros = [c.args[1] for c in repo.registrar_consumo_gemini.call_args_list]
    assert [c.args[0].user_id for c in repo.registrar_consumo_gemini.call_args_list] == [patricia.user_id, victoria.user_id, victoria.user_id]
    for uid, fotos, llamadas in ((None, 1, 3), (patricia.user_id, 1, 1), (victoria.user_id, 0, 2)):
        filtrados = [r for r in registros if uid is None or r.user_id == uid]
        resumen = calcular_resumen_consumo(filtrados)
        assert (resumen.total_fotografias, resumen.total_solicitudes) == (fotos, llamadas)
    assert {r.metadatos["tipo_operacion"] for r in registros} == {
        "analisis_exploracion_gemini", "tutor_preparar_actividad_gemini", "tutor_evaluar_respuesta_gemini"}


def test_historicos_reintentos_y_costos_desconocidos():
    base = RegistroConsumoIA(id=uuid4(), operacion_id=uuid4(), user_id=uuid4(), fecha=datetime.now(timezone.utc),
        modelo="gemini-2.5-flash", estado="EXITO", duracion_ms=10, numero_llamadas=1, numero_reintentos=0,
        total_tokens=0, costo_estimado=Decimal("0"), metadatos={"tipo_operacion": "analisis_exploracion_gemini"})
    foto_sin_costo = replace(base, id=uuid4(), operacion_id=uuid4(), costo_estimado=None, total_tokens=None)
    historico = replace(base, id=uuid4(), operacion_id=uuid4(), metadatos=None, numero_llamadas=2,
                        numero_reintentos=1, costo_estimado=None, total_tokens=None)
    tutor = replace(base, id=uuid4(), operacion_id=uuid4(), metadatos={"tipo_operacion": "tutor_dar_pista_gemini"},
                    costo_estimado=Decimal("2"))
    registros = [base, foto_sin_costo, historico, tutor]
    resumen = calcular_resumen_consumo(registros)
    assert resumen.total_fotografias == 2 and resumen.total_solicitudes == 5 and resumen.total_reintentos == 1
    assert resumen.costo_promedio_por_foto == Decimal("0.000000")
    assert clasificar_consumo(historico) == ("Sin clasificar", "Sin clasificar")
    filas = {f["Actividad"]: f for f in desglosar_consumo(registros)}
    assert filas["Sin clasificar"]["Tokens informados"] is None
    assert filas["Sin clasificar"]["Costo estimado (US$)"] is None
    assert filas["Exploración de fotos"]["Tokens informados"] == 0
    assert filas["Exploración de fotos"]["Costos sin informar"] == 1


def test_panel_filtra_todas_las_secciones_por_cuenta():
    patricia = ContextoUsuario(user_id=uuid4(), sesion_id="token-p", nombre="Patricia", es_demo=False)
    victoria_id = uuid4()
    registro = RegistroConsumoIA(id=uuid4(), operacion_id=uuid4(), user_id=patricia.user_id,
        fecha=datetime.now(timezone.utc), modelo="gemini-2.5-flash", estado="EXITO", duracion_ms=1,
        numero_llamadas=1, numero_reintentos=0, total_tokens=10, costo_estimado=Decimal("0.000010"),
        metadatos={"tipo_operacion": "analisis_exploracion_gemini"})
    registros = [registro, replace(registro, id=uuid4(), operacion_id=uuid4(), user_id=victoria_id,
        total_tokens=None, costo_estimado=None, metadatos={"tipo_operacion": "tutor_preparar_actividad_gemini"}),
        replace(registro, id=uuid4(), operacion_id=uuid4(), user_id=victoria_id,
        total_tokens=None, costo_estimado=None, metadatos={"tipo_operacion": "tutor_evaluar_respuesta_gemini"})]
    repo = Mock()
    repo.consultar_consumo_tts.return_value = Resultado.exito([])
    repo.consultar_consumo_gemini.side_effect = lambda usuario, filtro: Resultado.exito([
        r for r in registros if (not filtro.user_id or r.user_id == filtro.user_id)
        and (not filtro.modelo or r.modelo == filtro.modelo)
        and (not filtro.estado or r.estado == filtro.estado)
        and (not filtro.fecha_desde or r.fecha >= filtro.fecha_desde)
        and (not filtro.fecha_hasta or r.fecha <= filtro.fecha_hasta)])
    config = SimpleNamespace(creadores_autorizados={patricia.user_id: "Patricia", victoria_id: "Victoria"})

    def app():
        import streamlit as st
        from homelens.ui.consumo import renderizar_pantalla_consumo
        renderizar_pantalla_consumo(st.session_state.config_prueba, st.session_state.repo_prueba)

    at = AppTest.from_function(app, default_timeout=15)
    at.session_state.usuario = patricia
    at.session_state.config_prueba = config
    at.session_state.repo_prueba = repo
    at.run()
    assert not at.exception
    assert str(at.metric[0].value) == "1" and str(at.metric[1].value) == "3"
    at.selectbox[0].select("Patricia").run()
    assert not at.exception
    assert str(at.metric[0].value) == "1" and str(at.metric[1].value) == "1"
    assert set(at.dataframe[-1].value["Integrante"]) == {"Patricia"}
    at.selectbox[0].select("Victoria").run()
    assert not at.exception
    assert str(at.metric[0].value) == "0" and str(at.metric[1].value) == "2"
    assert at.metric[2].value == "N/D" and at.metric[3].value == "N/D"
    assert set(at.dataframe[-1].value["Integrante"]) == {"Victoria"}
    assert "Agente Tutor" in set(at.dataframe[0].value["Actividad"])
    assert repo.consultar_consumo_gemini.call_args.kwargs["usuario"] is patricia
