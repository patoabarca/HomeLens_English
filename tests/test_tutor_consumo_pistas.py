"""Integración del tutor con el adaptador estructurado y consumo simulado."""

from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from homelens.agente_tutor.cargador import cargar_ejecutor_skill, obtener_adaptador_gemini_tutor
from homelens.agente_tutor.contratos import (
    EsquemaActividadTutorIA, EsquemaDecisionOrquestadorIA,
    EsquemaEvaluacionTutorIA, EsquemaPistaTutorIA, EstadoPracticaTutor,
)
from homelens.config import cargar_configuracion
from homelens.modelos import ContextoUsuario
from tests.test_agente_tutor import _crear_exploracion_prueba


def _preparar():
    exp = _crear_exploracion_prueba(1)
    obj = exp.objetos[0]
    usuario = ContextoUsuario(user_id=exp.user_id, sesion_id="simulada", nombre="Prueba", es_demo=False)
    repo = Mock()
    cliente = Mock()
    cfg = cargar_configuracion().valor
    adaptador = obtener_adaptador_gemini_tutor(config=cfg, usuario=usuario, repositorio=repo)
    adaptador._cliente_inyectado = cliente
    adaptador.max_reintentos = 0
    respuestas = {
        EsquemaActividadTutorIA: EsquemaActividadTutorIA(
            consigna="¿Cómo se dice en inglés?", objeto_ids_elegidos=[str(obj.objeto_id)],
            objeto_objetivo_id=str(obj.objeto_id), criterio_correccion="Exacta",
            respuestas_aceptadas=[obj.nombre_en], es_refuerzo=False,
        ),
        EsquemaEvaluacionTutorIA: EsquemaEvaluacionTutorIA(valoracion="INCORRECTA", devolucion="Intentalo otra vez."),
        EsquemaDecisionOrquestadorIA: EsquemaDecisionOrquestadorIA(
            accion_siguiente="OFRECER_PISTA", motivo="Ayuda", mensaje_transicion="Una pista"),
        EsquemaPistaTutorIA: EsquemaPistaTutorIA(texto_pista="Se usa para beber.", objeto_resaltado_id=str(obj.objeto_id)),
    }
    def responder(**kwargs):
        esquema = kwargs["config"].response_schema
        return SimpleNamespace(text=respuestas[esquema].model_dump_json(), usage_metadata=SimpleNamespace(
            prompt_token_count=100, candidates_token_count=20, thoughts_token_count=None,
            total_token_count=120, cached_content_token_count=None))
    cliente.models.generate_content.side_effect = responder
    return exp, obj, usuario, repo, cliente, adaptador


def _operaciones(repo):
    return [c.args[1].metadatos["tipo_operacion"] for c in repo.registrar_consumo_gemini.call_args_list]


def test_adaptador_del_tutor_crea_repositorio_con_configuracion(monkeypatch):
    exp = _crear_exploracion_prueba(1)
    usuario = ContextoUsuario(user_id=exp.user_id, sesion_id="simulada", nombre="Prueba", es_demo=False)
    cfg = SimpleNamespace(tiene_supabase=True, supabase_url="https://supabase.invalid", supabase_anon_key="anon",
                          gemini_api_key="simulada", gemini_model="gemini-2.5-flash",
                          gemini_timeout_seconds=5, gemini_max_retries=0)
    repo = Mock()
    fabrica = Mock(return_value=repo)
    monkeypatch.setattr("homelens.datos.supabase.RepositorioSupabase", fabrica)
    adaptador = obtener_adaptador_gemini_tutor(config=cfg, usuario=usuario)
    assert adaptador.usuario is usuario and adaptador.repositorio is repo
    fabrica.assert_called_once_with(supabase_url=cfg.supabase_url, anon_key=cfg.supabase_anon_key)


def test_pista_directa_y_posterior_registrada_con_esquema():
    exp, obj, usuario, repo, cliente, adaptador = _preparar()
    orq = cargar_ejecutor_skill("orquestar-practica")
    estado = EstadoPracticaTutor(exploracion_id=str(exp.exploracion_id))
    assert orq.ejecutar_orquestar_practica("INICIAR_PRACTICA", estado, exp, adaptador=adaptador).ok
    assert cliente.models.generate_content.call_count == 1
    assert orq.ejecutar_orquestar_practica("PEDIR_PISTA", estado, exp, evento_id="p1", adaptador=adaptador).ok
    assert cliente.models.generate_content.call_count == 1
    assert _operaciones(repo) == ["tutor_preparar_actividad_gemini"]
    assert "9 letras" in estado.pistas_actividad_actual[0].texto_pista
    assert estado.objeto_resaltado_id == str(obj.objeto_id)
    assert estado.turnos_consumidos == 0
    assert orq.ejecutar_orquestar_practica("PEDIR_PISTA", estado, exp, evento_id="p2", adaptador=adaptador).ok
    assert cliente.models.generate_content.call_args.kwargs["config"].response_schema is EsquemaPistaTutorIA
    assert _operaciones(repo) == ["tutor_preparar_actividad_gemini", "tutor_dar_pista_gemini"]
    registro = repo.registrar_consumo_gemini.call_args.args[1]
    assert registro.user_id == usuario.user_id and registro.numero_llamadas == 1
    assert registro.prompt_tokens == 100 and registro.thoughts_tokens is None
    assert registro.costo_estimado is not None
    assert orq.ejecutar_orquestar_practica("PEDIR_PISTA", estado, exp, evento_id="p2", adaptador=adaptador).ok
    assert repo.registrar_consumo_gemini.call_count == 2


def test_pista_ofrecida_no_agrega_consumo_a_evaluacion_y_decision():
    exp, obj, _, repo, cliente, adaptador = _preparar()
    orq = cargar_ejecutor_skill("orquestar-practica")
    estado = EstadoPracticaTutor(exploracion_id=str(exp.exploracion_id))
    assert orq.ejecutar_orquestar_practica("INICIAR_PRACTICA", estado, exp, adaptador=adaptador).ok
    assert orq.ejecutar_orquestar_practica("ENVIAR_RESPUESTA", estado, exp, respuesta_alumno="window", adaptador=adaptador).ok
    assert _operaciones(repo) == ["tutor_preparar_actividad_gemini", "tutor_evaluar_respuesta_gemini", "tutor_orquestar_decision_gemini"]
    assert cliente.models.generate_content.call_count == 3
    assert estado.pistas_actividad_actual[0].origen == "DECISION_TUTOR"
    assert estado.objeto_resaltado_id == str(obj.objeto_id)


def test_consumo_reintento_y_tokens_no_informados(monkeypatch):
    exp, _, _, repo, cliente, adaptador = _preparar()
    adaptador.max_reintentos = 1
    monkeypatch.setattr("homelens.integraciones.gemini.time.sleep", lambda _: None)
    cliente.models.generate_content.side_effect = [
        RuntimeError("fallo transitorio"),
        SimpleNamespace(text=EsquemaPistaTutorIA(texto_pista="Otra ayuda").model_dump_json(), usage_metadata=None),
    ]
    resultado = adaptador.generar_respuesta_estructurada(
        instrucciones="Ayuda", prompt_usuario="Pregunta", esquema_respuesta=EsquemaPistaTutorIA,
        tipo_operacion="tutor_dar_pista_gemini",
    )
    assert resultado.ok
    assert repo.registrar_consumo_gemini.call_count == 1
    registro = repo.registrar_consumo_gemini.call_args.args[1]
    assert registro.estado == "EXITO" and registro.numero_llamadas == 2 and registro.numero_reintentos == 1
    assert registro.prompt_tokens is None and registro.candidates_tokens is None and registro.costo_estimado is None


def test_respuesta_invalida_se_registra_como_error():
    _, _, _, repo, cliente, adaptador = _preparar()
    cliente.models.generate_content.side_effect = None
    cliente.models.generate_content.return_value = SimpleNamespace(text='{"texto_pista": 42}', usage_metadata=None)
    resultado = adaptador.generar_respuesta_estructurada(
        instrucciones="Ayuda", prompt_usuario="Pregunta", esquema_respuesta=EsquemaPistaTutorIA,
        tipo_operacion="tutor_dar_pista_gemini",
    )
    assert not resultado.ok
    registro = repo.registrar_consumo_gemini.call_args.args[1]
    assert registro.estado == "ERROR" and registro.numero_llamadas == 1
    assert registro.metadatos["tipo_operacion"] == "tutor_dar_pista_gemini"


@pytest.mark.parametrize("nombre, esperado", [("chair", "5 letras"), ("coffee mug", "9 letras y 10 caracteres"), ("coat-rack", "8 letras y 9 caracteres")])
def test_primera_pista_local_sin_gemini(nombre, esperado):
    exp = _crear_exploracion_prueba(1)
    obj = replace(exp.objetos[0], nombre_en=nombre)
    skill = cargar_ejecutor_skill("dar-pista")
    resultado = skill.ejecutar_dar_pista("Consigna", obj, [], adaptador=None)
    assert resultado.ok
    assert esperado in resultado.valor.texto_pista
    assert resultado.valor.texto_pista.startswith(f"Empieza con {nombre[0].upper()} y tiene")
    assert nombre not in resultado.valor.texto_pista
