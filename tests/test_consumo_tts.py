"""Consumo TTS con clientes y repositorios simulados, sin red."""
from dataclasses import replace
from collections import OrderedDict
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import Mock
from uuid import uuid4

import pytest
from streamlit.testing.v1 import AppTest

from homelens import audio
from homelens.errores import Resultado
from homelens.integraciones.tts import AdaptadorTTS
from homelens.datos.supabase import RepositorioSupabase
from homelens.modelos import ContextoUsuario, SolicitudAudio, RegistroConsumoTTS, RegistroConsumoIA
from homelens.ui.consumo import renderizar_pantalla_consumo, costo_lista_audio, formatear_costo_audio
from decimal import Decimal


@pytest.fixture(autouse=True)
def sin_red(monkeypatch):
    monkeypatch.setattr(audio, "_CACHE_AUDIO_SESION", OrderedDict())
    monkeypatch.setattr(audio, "_EN_CURSO", {})
    monkeypatch.setattr(audio, "cargar_configuracion", lambda: Resultado.exito(
        SimpleNamespace(audio_cache_ttl_seconds=60, rate_limit_audio_por_minuto=30)
    ))


def test_sintesis_cache_y_cuentas_con_credencial_compartida(monkeypatch):
    cliente = Mock()
    cliente.synthesize_speech.return_value = SimpleNamespace(audio_content=b"mp3 simulado")
    monkeypatch.setattr(audio, "_crear_adaptador", lambda _: AdaptadorTTS(cliente=cliente))
    repo = Mock()
    repo.registrar_consumo_tts.return_value = Resultado.exito(uuid4())
    patricia = ContextoUsuario(uuid4(), "token-patricia")
    victoria = ContextoUsuario(uuid4(), "token-victoria")
    p_cache = replace(patricia, sesion_id="audio-privado-p")
    v_cache = replace(victoria, sesion_id="audio-privado-v")
    solicitud = SolicitudAudio("mirror")
    primer = audio.obtener_audio(p_cache, solicitud, uuid4(), usuario_autenticado=patricia, repositorio=repo)
    assert primer.ok and cliente.synthesize_speech.call_count == 1
    for _ in range(3):
        assert audio._consultar_audio_cache(p_cache, solicitud).contenido == primer.valor.contenido
    assert audio.obtener_audio(p_cache, solicitud, uuid4(), usuario_autenticado=patricia, repositorio=repo).valor.reutilizado
    assert cliente.synthesize_speech.call_count == 1 and repo.registrar_consumo_tts.call_count == 1
    assert audio.obtener_audio(v_cache, solicitud, uuid4(), usuario_autenticado=victoria, repositorio=repo).ok
    assert cliente.synthesize_speech.call_count == 2 and repo.registrar_consumo_tts.call_count == 2
    llamadas = repo.registrar_consumo_tts.call_args_list
    assert [c.args[1].user_id for c in llamadas] == [patricia.user_id, victoria.user_id]
    assert [c.args[0].sesion_id for c in llamadas] == ["token-patricia", "token-victoria"]
    for llamada in llamadas:
        registro = llamada.args[1]
        assert registro.caracteres == 6 and registro.estado == "EXITO"
        assert "mirror" not in repr(registro) and "mp3" not in repr(registro)
        assert not hasattr(registro, "total_tokens")


def test_error_del_proveedor_registra_una_solicitud_y_no_almacena_secreto(monkeypatch):
    cliente = Mock()
    cliente.synthesize_speech.side_effect = RuntimeError("error privado mirror")
    monkeypatch.setattr(audio, "_crear_adaptador", lambda _: AdaptadorTTS(cliente=cliente))
    repo = Mock()
    repo.registrar_consumo_tts.return_value = Resultado.exito(uuid4())
    usuario = ContextoUsuario(uuid4(), "token-real")
    solicitud = SolicitudAudio("mirror")
    resultado = audio.obtener_audio(usuario, solicitud, uuid4(), usuario_autenticado=usuario, repositorio=repo)
    assert not resultado.ok and cliente.synthesize_speech.call_count == 1
    registro = repo.registrar_consumo_tts.call_args.args[1]
    assert registro.estado == "ERROR" and registro.caracteres == 6
    assert "mirror" not in repr(registro) and "token-real" not in repr(registro)
    assert audio._consultar_audio_cache(usuario, solicitud) is None


def test_fallo_antes_de_solicitud_y_modo_demo_no_registran(monkeypatch):
    cliente = Mock()
    cliente.synthesize_speech.return_value = SimpleNamespace(audio_content=b"audio")
    repo = Mock()
    repo.registrar_consumo_tts.return_value = Resultado.exito(uuid4())
    demo = ContextoUsuario(uuid4(), "demo", es_demo=True)
    monkeypatch.setattr(audio, "_crear_adaptador", lambda _: AdaptadorTTS(cliente=cliente))
    assert audio.obtener_audio(demo, SolicitudAudio("mirror"), uuid4(), usuario_autenticado=demo, repositorio=repo).ok
    assert repo.registrar_consumo_tts.call_count == 0
    usuario = ContextoUsuario(uuid4(), "sesion")
    assert not audio.obtener_audio(usuario, SolicitudAudio(""), uuid4(), usuario_autenticado=usuario, repositorio=repo).ok
    assert cliente.synthesize_speech.call_count == 1


def test_panel_audio_filtra_integrantes_sin_contaminar_tokens():
    patricia = ContextoUsuario(uuid4(), "patricia")
    victoria_id = uuid4()
    reg = RegistroConsumoTTS(operacion_id=uuid4(), user_id=patricia.user_id, fecha=datetime.now(timezone.utc),
                             voz="en-US-Standard-C", idioma="en-US", caracteres=7, estado="EXITO", duracion_ms=5)
    registros = [reg, replace(reg, operacion_id=uuid4(), user_id=victoria_id, estado="ERROR")]
    repo = Mock()
    repo.consultar_consumo_gemini.return_value = Resultado.exito([])
    def consultar(usuario, filtro=None, solo_primero=False):
        if solo_primero: return Resultado.exito(registros[:1])
        return Resultado.exito([r for r in registros if (not filtro.user_id or filtro.user_id == r.user_id)
                                and (not filtro.estado or filtro.estado == r.estado)])
    repo.consultar_consumo_tts.side_effect = consultar
    config = SimpleNamespace(creadores_autorizados={patricia.user_id: "Patricia", victoria_id: "Victoria"})
    def app():
        import streamlit as st
        from homelens.ui.consumo import renderizar_pantalla_consumo
        renderizar_pantalla_consumo(st.session_state.cfg, st.session_state.repo)
    at = AppTest.from_function(app, default_timeout=15)
    at.session_state.usuario, at.session_state.cfg, at.session_state.repo = patricia, config, repo
    at.run()
    assert not at.exception
    assert [m.value for m in at.metric] == ["2", "14", "US$ 0,000028"]
    assert at.dataframe[0].value["Costo estimado a tarifa de lista"].tolist() == ["US$ 0,000028", "No disponible"]
    assert sum("Límite gratuito de Google Cloud para voces Standard: 4.000.000 de caracteres por mes" in c.value for c in at.caption) == 1
    at.selectbox[0].select("Victoria").run()
    assert not at.exception
    assert [m.value for m in at.metric] == ["1", "7", "No disponible"]
    assert set(at.dataframe[0].value["Integrante"]) == {"Victoria"}
    at.selectbox[2].select("Éxito").run()
    assert at.metric[0].value == "0"


def test_costo_lista_por_voz_estado_y_registros_previos():
    registro = RegistroConsumoTTS(operacion_id=uuid4(), user_id=uuid4(), fecha=datetime.now(timezone.utc),
        voz="en-US-Standard-C", idioma="en-US", caracteres=7, estado="EXITO", duracion_ms=1)
    assert costo_lista_audio(registro) == Decimal("0.000028")
    assert formatear_costo_audio(costo_lista_audio(registro)) == "US$ 0,000028"
    assert costo_lista_audio(replace(registro, voz="en-US-Neural2-C")) is None
    assert costo_lista_audio(replace(registro, estado="ERROR")) is None


def test_panel_ubica_audio_despues_de_todo_gemini():
    usuario = ContextoUsuario(uuid4(), "sesion")
    ahora = datetime.now(timezone.utc)
    gemini = RegistroConsumoIA(id=uuid4(), operacion_id=uuid4(), user_id=usuario.user_id,
        fecha=ahora, modelo="gemini-2.5-flash", estado="EXITO", duracion_ms=1,
        numero_llamadas=1, numero_reintentos=0, total_tokens=5,
        metadatos={"tipo_operacion": "analisis_exploracion_gemini"})
    tts = RegistroConsumoTTS(operacion_id=uuid4(), user_id=usuario.user_id, fecha=ahora,
        voz="en-US-Standard-C", idioma="en-US", caracteres=7, estado="EXITO", duracion_ms=1)
    repo = Mock()
    repo.consultar_consumo_gemini.return_value = Resultado.exito([gemini])
    repo.consultar_consumo_tts.return_value = Resultado.exito([tts])
    config = SimpleNamespace(creadores_autorizados={usuario.user_id: "Patricia"})

    def app():
        import streamlit as st
        from homelens.ui.consumo import renderizar_pantalla_consumo
        renderizar_pantalla_consumo(st.session_state.cfg, st.session_state.repo)

    at = AppTest.from_function(app, default_timeout=15)
    at.session_state.usuario, at.session_state.cfg, at.session_state.repo = usuario, config, repo
    at.run()
    assert not at.exception
    subheaders = [e.value for e in at.subheader]
    assert subheaders.index("📋 Registro Detallado de Operaciones") < subheaders.index("🔊 Audio de pronunciación")
    assert "Actividad" in at.dataframe[-2].value.columns
    assert "Voz" in at.dataframe[-1].value.columns


def test_repositorio_envia_sesion_autenticada_y_no_acepta_otro_usuario(monkeypatch):
    monkeypatch.setattr("homelens.datos.supabase.es_creador_autorizado", lambda _: True)
    cliente = Mock()
    repo = RepositorioSupabase(cliente_supabase=cliente)
    usuario = ContextoUsuario(uuid4(), "token-autenticado")
    registro = RegistroConsumoTTS(operacion_id=uuid4(), user_id=usuario.user_id,
        fecha=datetime.now(timezone.utc), voz="en-US-Standard-C", idioma="en-US",
        caracteres=6, estado="EXITO", duracion_ms=7)
    assert repo.registrar_consumo_tts(usuario, registro).ok
    cliente.postgrest.auth.assert_called_with("token-autenticado")
    tabla = cliente.table.return_value
    args = tabla.upsert.call_args
    assert args.kwargs == {"on_conflict": "operacion_id", "ignore_duplicates": True}
    assert args.args[0]["user_id"] == str(usuario.user_id)
    assert set(args.args[0]) == {"operacion_id", "user_id", "fecha", "voz", "idioma", "caracteres", "estado", "duracion_ms"}
    assert not repo.registrar_consumo_tts(usuario, replace(registro, user_id=uuid4())).ok
    assert tabla.upsert.call_count == 1
