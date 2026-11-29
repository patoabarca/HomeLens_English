"""Cobertura del límite compartido, demo y lectura completa del consumo."""

from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock, patch
from uuid import UUID, uuid4

import pytest

from homelens.datos.supabase import RepositorioSupabase
from homelens.errores import CODIGO_LIMITE_ALCANZADO
from homelens.integraciones.gemini import AdaptadorGemini
from homelens.modelos import ContextoUsuario, FiltroConsumoIA


def _respuesta():
    return SimpleNamespace(text='{"estado":"SIN_OBJETOS_CLAROS","objetos":[],"actividades":[]}', usage_metadata=None)


def test_limite_compartido_por_usuario_y_bloqueo_antes_del_proveedor(monkeypatch):
    from homelens import limites
    limites._llamadas.clear()
    monkeypatch.setenv("RATE_LIMIT_EXPLORACIONES_POR_MINUTO", "1")
    cliente = MagicMock()
    cliente.models.generate_content.return_value = _respuesta()
    adaptador = AdaptadorGemini(cliente=cliente, max_reintentos=0)
    uid_a, uid_b = uuid4(), uuid4()
    a = ContextoUsuario(uid_a, "pestana-a")
    a_recarga = ContextoUsuario(uid_a, "otra-pestana")
    b = ContextoUsuario(uid_b, "pestana-b")
    def llamada(usuario):
        return adaptador.analizar_imagen_exploracion(b"foto", "image/jpeg", "instrucciones", usuario=usuario)
    assert llamada(a).ok
    bloqueada = llamada(a_recarga)
    assert not bloqueada.ok and bloqueada.error.codigo == CODIGO_LIMITE_ALCANZADO
    assert cliente.models.generate_content.call_count == 1
    assert llamada(b).ok
    assert cliente.models.generate_content.call_count == 2
    limites._llamadas.clear()


def test_demo_llamadas_reales_deshabilitadas_y_habilitadas(monkeypatch):
    from homelens import limites
    from homelens.audio import _crear_adaptador
    from homelens.integraciones.tts import ErrorConfiguracionTTS
    limites._llamadas.clear()
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("GOOGLE_TTS_ENABLED", "true")
    monkeypatch.setenv("ALLOW_DEMO_PAID_SERVICES", "false")
    cliente = MagicMock()
    cliente.models.generate_content.return_value = _respuesta()
    adaptador = AdaptadorGemini(api_key="simulada", max_reintentos=0)
    demo = ContextoUsuario(uuid4(), "local_demo_session", es_demo=True)
    with patch.object(adaptador, "_obtener_cliente", return_value=cliente):
        def llamada():
            return adaptador.analizar_imagen_exploracion(b"foto", "image/jpeg", "instrucciones", usuario=demo)
        assert not llamada().ok
        cliente.models.generate_content.assert_not_called()
        with pytest.raises(ErrorConfiguracionTTS):
            _crear_adaptador(demo)
        monkeypatch.setenv("ALLOW_DEMO_PAID_SERVICES", "true")
        assert llamada().ok
        with patch("homelens.audio.AdaptadorTTS") as tts:
            assert _crear_adaptador(demo) is tts.return_value
    limites._llamadas.clear()


def test_demo_audio_con_cache_y_sin_llamada_cuando_esta_deshabilitado(monkeypatch):
    from homelens import audio
    from homelens.integraciones.tts import AdaptadorTTS
    from homelens.modelos import SolicitudAudio
    audio._CACHE_AUDIO_SESION.clear()
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("GOOGLE_TTS_ENABLED", "true")
    monkeypatch.setenv("ALLOW_DEMO_PAID_SERVICES", "false")
    demo = ContextoUsuario(uuid4(), "local_demo_session", es_demo=True)
    solicitud = SolicitudAudio("Chair")
    with patch.object(AdaptadorTTS, "sintetizar", return_value=b"audio-simulado") as sintetizar:
        assert not audio.obtener_audio(demo, solicitud, uuid4()).ok
        sintetizar.assert_not_called()
        monkeypatch.setenv("ALLOW_DEMO_PAID_SERVICES", "true")
        primero = audio.obtener_audio(demo, solicitud, uuid4())
        monkeypatch.setenv("ALLOW_DEMO_PAID_SERVICES", "false")
        segundo = audio.obtener_audio(demo, solicitud, uuid4())
        assert primero.ok and segundo.ok and segundo.valor.reutilizado
        sintetizar.assert_called_once()
    audio.limpiar_cache_audio(demo.sesion_id)


class _Consulta:
    def __init__(self, filas, fallo=False):
        self.filas, self.fallo, self.cursor, self.tope = filas, fallo, None, 1000
        self.filtros = []
    def select(self, *_): return self
    def order(self, *_, **__): return self
    def eq(self, campo, valor): self.filtros.append(lambda f: str(f[campo]) == str(valor)); return self
    def gte(self, campo, valor): self.filtros.append(lambda f: f[campo] >= valor); return self
    def lte(self, campo, valor): self.filtros.append(lambda f: f[campo] <= valor); return self
    def limit(self, tope): self.tope = tope; return self
    def or_(self, texto):
        self.cursor = texto.rsplit("operacion_id.gt.", 1)[1].rstrip(")")
        return self
    def execute(self):
        if self.cursor and self.fallo:
            raise RuntimeError("fallo de página")
        filas = [f for f in self.filas if (self.cursor is None or f["operacion_id"] > self.cursor)
                 and all(filtro(f) for filtro in self.filtros)]
        return SimpleNamespace(data=filas[:min(self.tope, 400)])


@pytest.mark.parametrize("tabla", ["consumo_gemini", "consumo_tts"])
def test_paginacion_mas_de_mil_y_error_sin_subtotal(tabla):
    uid = uuid4()
    fecha = datetime(2026, 11, 20, tzinfo=timezone.utc).isoformat()
    filas = [{"id": str(UUID(int=i)), "operacion_id": str(UUID(int=i)), "user_id": str(uid),
              "fecha": fecha, "voz": "en-US-Standard-C", "idioma": "en-US", "caracteres": 5,
              "estado": "EXITO", "duracion_ms": 1, "modelo": "gemini-3.6-flash",
              "numero_llamadas": 1, "total_tokens": 10, "costo_estimado": "0.001"} for i in range(1, 1206)]
    cliente = MagicMock()
    cliente.table.side_effect = lambda _: _Consulta(filas)
    repo = RepositorioSupabase(cliente_supabase=cliente)
    usuario = ContextoUsuario(uid, "token")
    with patch("homelens.datos.supabase.es_creador_autorizado", return_value=True):
        consultar = repo.consultar_consumo_gemini if tabla == "consumo_gemini" else repo.consultar_consumo_tts
        filtro = FiltroConsumoIA(user_id=uid, estado="EXITO", modelo="gemini-3.6-flash")
        resultado = consultar(usuario, filtro=filtro)
        assert resultado.ok and len(resultado.valor) == 1205
        assert len({r.operacion_id for r in resultado.valor}) == 1205
        if tabla == "consumo_gemini":
            from homelens.ui.consumo import calcular_resumen_consumo
            resumen = calcular_resumen_consumo(resultado.valor)
            assert resumen.total_solicitudes == 1205 and resumen.total_tokens == 12050
        else:
            assert sum(r.caracteres for r in resultado.valor) == 6025
        cliente.table.side_effect = lambda _: _Consulta(filas, fallo=True)
        fallo = consultar(usuario, filtro=filtro)
        assert not fallo.ok and fallo.valor is None
