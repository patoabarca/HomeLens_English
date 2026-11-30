"""Regresiones de correlación OAuth y cierre aislado con proveedores simulados."""

from types import SimpleNamespace
from unittest.mock import MagicMock, patch
from uuid import uuid4
from urllib.parse import parse_qs, urlsplit

from homelens.acceso import cerrar_sesion, completar_acceso, iniciar_acceso
from homelens.integraciones.autenticacion import AdaptadorAutenticacion
from homelens.modelos import ContextoUsuario, RespuestaAcceso, SesionUsuario
from tests.test_acceso import MockSupabaseClient, MockSupabaseAuthResponse, MockSupabaseAuthSession, MockSupabaseAuthUser


def test_ingresos_inversos_vinculados_al_navegador_y_sin_solicitud_global():
    cliente = MockSupabaseClient()
    adaptador = AdaptadorAutenticacion(cliente_supabase=cliente)
    ids = {"code-a": uuid4(), "code-b": uuid4()}
    cliente.auth.exchange_code_for_session.side_effect = lambda params: MockSupabaseAuthResponse(
        MockSupabaseAuthUser(str(ids[params["auth_code"]])), MockSupabaseAuthSession(params["auth_code"])
    )
    a = iniciar_acceso("http://localhost:8501", adaptador=adaptador, navegador="a" * 64).valor
    b = iniciar_acceso("http://localhost:8501", adaptador=adaptador, navegador="b" * 64).valor
    # Una carga adicional de B no invalida el intento de A.
    iniciar_acceso("http://localhost:8501", adaptador=adaptador, navegador="b" * 64)
    redirect = cliente.auth.sign_in_with_oauth.call_args_list[0].args[0]["options"]["redirect_to"]
    assert parse_qs(urlsplit(redirect).query)["hle_attempt"] == [a.state]
    assert not completar_acceso(RespuestaAcceso(code="code-a"), adaptador=adaptador, navegador="a" * 64).ok
    assert not completar_acceso(RespuestaAcceso(code="code-a", state=a.state), adaptador=adaptador, navegador="b" * 64).ok
    for solicitud, navegador, codigo in [(b, "b" * 64, "code-b"), (a, "a" * 64, "code-a")]:
        respuesta = completar_acceso(RespuestaAcceso(code=codigo, state=solicitud.state), adaptador=adaptador, navegador=navegador)
        assert respuesta.ok and respuesta.valor.user_id == ids[codigo]
    assert cliente.auth.exchange_code_for_session.call_count == 2
    assert not completar_acceso(RespuestaAcceso(code="code-a", state=a.state), adaptador=adaptador, navegador="a" * 64).ok


def test_cierre_usa_token_y_scope_local_y_no_afecta_otra_sesion():
    cliente = MockSupabaseClient()
    adaptador = AdaptadorAutenticacion(cliente_supabase=cliente)
    a, b = uuid4(), uuid4()
    for uid, token in [(a, "token-a"), (b, "token-b")]:
        adaptador._sesiones_activas[token] = SesionUsuario(ContextoUsuario(uid, token), access_token=token)
    cliente.auth.get_user.return_value = SimpleNamespace(user=MockSupabaseAuthUser(str(b)))
    assert cerrar_sesion("token-a", adaptador=adaptador).ok
    cliente.auth.admin.sign_out.assert_called_once_with("token-a", scope="local")
    assert adaptador.verificar_sesion("token-b").valor.user_id == b
    assert "token-b" in adaptador._sesiones_activas


def test_fallo_revocacion_se_propagara_sin_exponer_detalles():
    cliente = MockSupabaseClient()
    cliente.auth.admin.sign_out.side_effect = RuntimeError("secreto del proveedor")
    adaptador = AdaptadorAutenticacion(cliente_supabase=cliente)
    resultado = cerrar_sesion("token-a", adaptador=adaptador)
    assert not resultado.ok
    assert "no se pudo revocar" in resultado.error.mensaje_usuario
    assert "secreto" not in resultado.error.mensaje_usuario


def test_cliente_real_se_crea_por_operacion_sin_renovacion_automatica():
    adaptador = AdaptadorAutenticacion("https://example.supabase.co", "anon")
    with patch("supabase.create_client", side_effect=[MagicMock(), MagicMock()]) as crear:
        assert adaptador._obtener_cliente() is not adaptador._obtener_cliente()
    opciones = crear.call_args.kwargs["options"]
    assert opciones.flow_type == "pkce" and opciones.auto_refresh_token is False


def test_pkce_en_clientes_independientes_y_renovacion_aislada():
    clientes = []
    ids = {"a": uuid4(), "b": uuid4()}

    def crear_cliente():
        cliente = MockSupabaseClient()
        indice = len(clientes)
        clientes.append(cliente)
        if indice < 2:
            def inicio(_):
                cliente.auth._storage.set_item("supabase.auth.token-code-verifier", f"verifier-{indice}")
                return SimpleNamespace(url="https://auth.example/authorize")
            cliente.auth.sign_in_with_oauth.side_effect = inicio
        else:
            def canje(params):
                nombre = params["auth_code"]
                assert params["code_verifier"] == {"a": "verifier-0", "b": "verifier-1"}[nombre]
                return MockSupabaseAuthResponse(MockSupabaseAuthUser(str(ids[nombre])), MockSupabaseAuthSession(nombre, expires_in=-1))
            cliente.auth.exchange_code_for_session.side_effect = canje
            cliente.auth.refresh_session.side_effect = lambda refresh: MockSupabaseAuthResponse(
                MockSupabaseAuthUser(str(ids[refresh[-1]])), MockSupabaseAuthSession("renovado-" + refresh[-1]))
        return cliente

    adaptador = AdaptadorAutenticacion("https://example.supabase.co", "anon")
    with patch.object(adaptador, "_obtener_cliente", side_effect=crear_cliente):
        a = iniciar_acceso("http://localhost:8501", adaptador=adaptador, navegador="a" * 64).valor
        b = iniciar_acceso("http://localhost:8501", adaptador=adaptador, navegador="b" * 64).valor
        for nombre, solicitud in [("b", b), ("a", a)]:
            respuesta = completar_acceso(RespuestaAcceso(code=nombre, state=solicitud.state), adaptador=adaptador, navegador=nombre * 64)
            assert respuesta.ok and respuesta.valor.user_id == ids[nombre]
        assert adaptador.verificar_sesion("a").valor.sesion_id == "renovado-a"
        assert "a" not in adaptador._sesiones_activas
        assert adaptador.verificar_sesion("b").valor.sesion_id == "renovado-b"


def test_interfaz_informa_fallo_remoto_y_descarta_datos_locales():
    from streamlit.testing.v1 import AppTest
    from homelens.errores import Resultado
    from tests.test_ui_acceso import RUTA_APP

    usuario = ContextoUsuario(uuid4(), "token-a", nombre="Persona A")
    fallo = Resultado.fallo(codigo="SERVICIO_NO_DISPONIBLE", mensaje_usuario="Fallo")
    with patch("homelens.acceso.obtener_usuario_actual", return_value=Resultado.exito(usuario)), \
         patch("homelens.acceso.cerrar_sesion", return_value=fallo):
        app = AppTest.from_file(RUTA_APP, default_timeout=15)
        app.session_state.usuario = usuario
        app.run()
        next(b for b in app.button if "Cerrar sesión" in b.label).click().run()
        assert not app.exception
        assert app.session_state.usuario is None
        assert any("no se pudo confirmar la revocación" in elemento.value for elemento in app.info)


def test_render_de_acceso_reutiliza_solicitud_y_otro_visitante_no_la_invalida():
    from streamlit.testing.v1 import AppTest
    from homelens.errores import Resultado
    from tests.test_ui_acceso import RUTA_APP

    cliente = MockSupabaseClient()
    adaptador = AdaptadorAutenticacion(cliente_supabase=cliente)
    cliente.auth.exchange_code_for_session.return_value = MockSupabaseAuthResponse(
        MockSupabaseAuthUser(str(uuid4())), MockSupabaseAuthSession("token-a")
    )
    config = SimpleNamespace(tiene_supabase=True, permitir_demo_local=False, auth_redirect_url="http://localhost:8501")
    with patch("homelens.config.cargar_configuracion", return_value=Resultado.exito(config)), \
         patch("homelens.ui.acceso.identificar_navegador", return_value="a" * 64), \
         patch("homelens.ui.acceso.iniciar_acceso", wraps=lambda **kwargs: iniciar_acceso(adaptador=adaptador, **kwargs)) as inicio:
        app = AppTest.from_file(RUTA_APP, default_timeout=15)
        app.session_state.portada_vista = True
        app.run()
        solicitud = app.session_state._solicitud_acceso.valor
        app.run()
        assert inicio.call_count == 1
        iniciar_acceso("http://localhost:8501", adaptador=adaptador, navegador="b" * 64)
        resultado = completar_acceso(RespuestaAcceso(code="a", state=solicitud.state), adaptador=adaptador, navegador="a" * 64)
        assert resultado.ok
