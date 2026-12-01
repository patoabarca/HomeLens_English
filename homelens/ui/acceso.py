"""Componente de interfaz para la pantalla de Ingreso (M1).

Presenta el logotipo vectorial de HomeLens English, el lema educativo,
el botón principal «Continuar con Google», el manejo pedagógico de errores
con opción de reintento y el modo demostración local para desarrollo.
"""

from __future__ import annotations
import time
import streamlit as st

from homelens.config import Configuracion
from homelens.acceso import iniciar_acceso, iniciar_acceso_demo
from homelens.ui.tema import obtener_logo_svg
from homelens.ui.navegador import identificar_navegador


# El intento de ingreso se descarta a los 10 minutos: el enlace se renueva antes
_VIGENCIA_ENLACE_S = 8 * 60


@st.fragment(run_every=60)
def _boton_google(config: Configuracion) -> None:
    """Botón de ingreso con un enlace vigente aunque la pantalla quede abierta un rato."""
    navegador = identificar_navegador()
    res_acceso = st.session_state.get("_solicitud_acceso")
    if res_acceso is not None:
        creada = st.session_state.setdefault("_solicitud_acceso_creada", time.time())
        if time.time() - creada > _VIGENCIA_ENLACE_S:
            res_acceso = None
    if navegador and res_acceso is None:
        res_acceso = iniciar_acceso(
            retorno_permitido=config.auth_redirect_url,
            config=config,
            navegador=navegador,
        )
        if res_acceso.ok:
            st.session_state._solicitud_acceso = res_acceso
            st.session_state._solicitud_acceso_creada = time.time()

    if res_acceso is None:
        st.caption("Preparando ingreso seguro…")
    elif res_acceso.ok and res_acceso.valor is not None:
        st.link_button(
            "🌐 Continuar con Google",
            url=res_acceso.valor.url_autorizacion,
            type="primary",
            use_container_width=True,
            help="Ingresá de forma segura con tu cuenta de Google",
        )
        st.caption("🔒 Acceso seguro con Google. No almacenamos tus contraseñas.")
    else:
        error_msg = res_acceso.error.mensaje_usuario if res_acceso.error else "Error al iniciar conexión segura."
        st.error(f"⚠️ {error_msg}")


def renderizar_pantalla_acceso(config: Configuracion) -> None:
    """Renderiza la pantalla de ingreso con la nueva identidad visual y voseo natural."""
    tema = st.session_state.get("tema", "claro")

    # Mensajes de estado (cierre de sesión o información)
    if st.session_state.get("mensaje_auth"):
        st.info(f"ℹ️ {st.session_state.mensaje_auth}")
        st.session_state.mensaje_auth = None

    # Manejo amigable de fallos de acceso con opción clara de reintento
    if st.session_state.get("error_auth"):
        with st.container(border=True, key="tarjeta_error_acceso"):
            st.error(f"❌ {st.session_state.error_auth}")
            col_err_txt, col_err_btn = st.columns([3, 1])
            with col_err_txt:
                st.caption(
                    "Ocurrió un problema al validar tu cuenta con el proveedor. "
                    "Hacé clic en reintentar para generar una nueva autorización."
                )
            with col_err_btn:
                if st.button("🔄 Reintentar", key="btn_reintentar_acceso", use_container_width=True):
                    st.session_state.error_auth = None
                    st.rerun()

    # Contenedor centralizado para la tarjeta de bienvenida
    _, col_centro, _ = st.columns([1, 2, 1])

    with col_centro:
        with st.container(border=True, key="tarjeta_ingreso"):
            # 1. Logotipo y Lema Principal
            st.markdown(
                f"""
                <div style="text-align: center; padding: 1.5rem 0 1rem 0;">
                    <div style="display: inline-block; margin-bottom: 0.75rem;">
                        {obtener_logo_svg(tema=tema, ancho=260, alto=58)}
                    </div>
                    <h2 style="font-size: 1.45rem; font-weight: 700; margin: 0.5rem 0 0.25rem 0;">
                        Aprendé inglés con fotos de tu casa
                    </h2>
                    <p style="font-size: 0.98rem; opacity: 0.85; margin: 0 auto; max-width: 440px;">
                        Transformá los rincones y objetos de tu día a día en una experiencia interactiva de aprendizaje.
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )

            st.divider()

            # 2. Botón Principal: Continuar con Google vía Supabase Auth
            if config.tiene_supabase:
                _boton_google(config)
            else:
                st.warning("⚠️ **Ingreso con Google pendiente de configuración en .env**")
                st.caption("Se requiere configurar `SUPABASE_URL` y `SUPABASE_ANON_KEY` para OAuth.")

            # 3. Modo Demostración Local (para desarrollo y pruebas)
            if config.permitir_demo_local:
                st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
                st.caption("🧪 **Acceso de evaluación para desarrollo:**")
                if st.button("👤 Ingresar en Modo Demo", use_container_width=True, help="Probá la app sin requerir cuenta Google"):
                    res_demo = iniciar_acceso_demo(config=config)
                    if res_demo.ok and res_demo.valor:
                        st.session_state.usuario = res_demo.valor
                        st.session_state.mensaje_auth = "¡Bienvenido/a a la sesión de demostración!"
                        st.rerun()
                    else:
                        st.error(res_demo.error.mensaje_usuario if res_demo.error else "Error al iniciar demo.")

    # 4. Privacidad y Seguridad accesible
    st.markdown("<br>", unsafe_allow_html=True)
    with st.expander("🔒 Privacidad, seguridad y tratamiento de tus fotos", expanded=False):
        st.markdown(
            """
            - **Tus fotos:** Al analizar o verificar una foto, HomeLens puede enviarla a Google Gemini para identificar o comprobar los objetos que aparecen en ella.
            - **Identidad protegida:** El acceso con Google solo verifica tu identidad de manera segura.
            """
        )
