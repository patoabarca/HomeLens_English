"""HomeLens English - Aplicación Principal.

Punto de entrada de Streamlit con interfaz de usuario rediseñada:
- Navegación superior: Inicio, Explorar, Practicar e Historial.
- Soporte para tema claro y tema oscuro con selector accesible.
- Menú de cuenta con perfil de usuario y cierre de sesión seguro.
- Tarjetas educativas con acentos violeta, tipografía legible y fondo cálido.
- Sin exposición pública de módulos técnicos (M0-M8), modelos ni diagnósticos.
"""

from __future__ import annotations
import streamlit as st

from homelens.config import cargar_configuracion, es_creador_autorizado
from homelens.acceso import obtener_usuario_actual, completar_acceso
from homelens.modelos import RespuestaAcceso
from homelens.ui.estado import inicializar_estado_sesion, cerrar_sesion_usuario, cambiar_tema
from homelens.ui.tema import inyectar_estilos, obtener_logo_svg
from homelens.ui.acceso import renderizar_pantalla_acceso
from homelens.ui.inicio import renderizar_pantalla_inicio
from homelens.ui.captura import renderizar_pantalla_captura
from homelens.ui.practicar import renderizar_pantalla_practicar
from homelens.ui.historial import renderizar_pantalla_historial
from homelens.ui.consumo import renderizar_pantalla_consumo
from homelens.ui.cuestionarios import renderizar_pantalla_cuestionarios
from homelens.ui.find_it import renderizar_pantalla_find_it
from homelens.ui.progreso import renderizar_pantalla_progreso


def _ir_a_seccion(seccion: str) -> None:
    """Callback de los botones de la barra superior."""
    st.session_state.seccion_navegacion = seccion


def _sincronizar_desde_radio() -> None:
    """Callback del radio oculto: solo actúa cuando su valor cambia."""
    st.session_state.seccion_navegacion = st.session_state.radio_nav_oculto


def main() -> None:
    st.set_page_config(
        page_title="HomeLens English",
        page_icon="🔍",
        layout="wide",
        initial_sidebar_state="collapsed",
    )

    inicializar_estado_sesion()

    # Inyectar estilos globales según el tema activo (claro u oscuro)
    tema_actual = st.session_state.get("tema", "claro")
    inyectar_estilos(tema_actual)

    # 1. Cargar configuración del sistema
    res_config = cargar_configuracion()
    if not res_config.ok or res_config.valor is None:
        st.error(f"Error de configuración: {res_config.error.mensaje_usuario if res_config.error else 'Desconocido'}")
        st.stop()

    config = res_config.valor

    # 2. Procesar retorno de OAuth (Google / Supabase) si existen parámetros en la URL
    params = st.query_params
    auth_code = params.get("code")
    auth_state = params.get("state") or st.session_state.get("auth_state")
    auth_error = params.get("error")
    auth_error_desc = params.get("error_description")

    if auth_code or auth_error:
        st.query_params.clear()
        st.session_state.pop("auth_state", None)

        resp_acceso = RespuestaAcceso(
            code=auth_code,
            state=auth_state,
            error=auth_error,
            error_description=auth_error_desc,
        )
        res_comp = completar_acceso(
            respuesta_proveedor=resp_acceso,
            config=config,
            retorno_permitido=config.auth_redirect_url,
        )
        if res_comp.ok and res_comp.valor is not None:
            st.session_state.usuario = res_comp.valor
            st.session_state.mensaje_auth = (
                f"¡Bienvenido/a, {res_comp.valor.nombre or res_comp.valor.email or 'estudiante'}!"
            )
            st.session_state.error_auth = None
        else:
            st.session_state.usuario = None
            st.session_state.error_auth = (
                res_comp.error.mensaje_usuario if res_comp.error else "Error al completar el acceso con el proveedor."
            )
        st.rerun()

    # 3. Comprobar vigencia de la sesión en curso si existe usuario activo
    if st.session_state.get("usuario") is not None:
        sesion_actual_id = st.session_state.usuario.sesion_id
        res_verificacion = obtener_usuario_actual(
            sesion_id=sesion_actual_id,
            config=config,
        )
        if not res_verificacion.ok or res_verificacion.valor is None:
            cerrar_sesion_usuario(config=config)
            st.session_state.error_auth = (
                res_verificacion.error.mensaje_usuario
                if res_verificacion.error
                else "Tu sesión ha expirado. Por favor, ingresá nuevamente con Google."
            )
            st.rerun()
        else:
            st.session_state.usuario = res_verificacion.valor

    usuario_autenticado = st.session_state.get("usuario") is not None

    # 4. Navegación e Interfaz
    if not usuario_autenticado:
        # Selector de estado no autenticado para compatibilidad de pruebas de acceso
        st.radio("Navegación", ["Acceso / Ingreso"], index=0, key="radio_acceso", label_visibility="collapsed")
        renderizar_pantalla_acceso(config)
        return

    # Opciones de navegación superior para usuario autenticado
    opciones_navegacion = [
        "Inicio",
        "Explorar",
        "Practicar",
        "Historial",
    ]
    if es_creador_autorizado(st.session_state.usuario, config):
        opciones_navegacion.append("Consumo de IA")

    # Mapeo de normalización para retrocompatibilidad
    sec_guardada = st.session_state.get("seccion_navegacion", "Inicio")
    if "explora" in sec_guardada.lower():
        sec_normalizada = "Explorar"
    elif "cuestionario" in sec_guardada.lower() or "practica" in sec_guardada.lower() or "find" in sec_guardada.lower() or "progreso" in sec_guardada.lower():
        sec_normalizada = "Practicar"
    elif "historial" in sec_guardada.lower():
        sec_normalizada = "Historial"
    elif "consumo" in sec_guardada.lower():
        sec_normalizada = "Consumo de IA"
    else:
        sec_normalizada = "Inicio"

    if sec_normalizada not in opciones_navegacion:
        sec_normalizada = "Inicio"

    # 1. Encabezado Superior: Logotipo Destacado y Menú de Cuenta
    with st.container():
        col_logo, col_espacio, col_cuenta = st.columns([4, 2, 3], vertical_alignment="center")

        with col_logo:
            st.markdown(
                f"<div>{obtener_logo_svg(tema_actual, ancho=260, alto=54)}</div>",
                unsafe_allow_html=True,
            )

        with col_cuenta:
            usr = st.session_state.usuario
            nombre_btn = usr.nombre.split()[0] if usr.nombre else (usr.email.split("@")[0] if usr.email else "Mi Cuenta")

            col_sub_tema, col_sub_pop = st.columns([1, 3], vertical_alignment="center")
            with col_sub_tema:
                icono_tema = "🌙" if tema_actual == "claro" else "☀️"
                tooltip_tema = "Cambiar a modo oscuro" if tema_actual == "claro" else "Cambiar a modo claro"
                if st.button(icono_tema, help=tooltip_tema, key="btn_toggle_tema_rapido", use_container_width=True):
                    cambiar_tema()
                    st.rerun()

            with col_sub_pop:
                with st.popover(f"👤 {nombre_btn}", use_container_width=True):
                    st.markdown(f"**{usr.nombre or 'Estudiante'}**")
                    if usr.email:
                        st.caption(f"📧 {usr.email}")

                    if usr.es_demo:
                        st.caption("🧪 Modo Demostración Local")
                    else:
                        st.caption("🟢 Sesión Google verificada")

                    st.divider()

                    # Selector explícito de tema con botones
                    st.markdown("**🎨 Tema visual:**")
                    col_t1, col_t2 = st.columns(2)
                    with col_t1:
                        if st.button("☀️ Claro", key="btn_tema_claro_popover", use_container_width=True):
                            cambiar_tema("claro")
                            st.rerun()
                    with col_t2:
                        if st.button("🌙 Oscuro", key="btn_tema_oscuro_popover", use_container_width=True):
                            cambiar_tema("oscuro")
                            st.rerun()

                    st.divider()

                    if st.button("🚪 Cerrar sesión", key="btn_cerrar_sesion_popover", use_container_width=True):
                        cerrar_sesion_usuario(config=config)
                        st.rerun()

    st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)

    # 2. Barra de Navegación de Actividades sola en su propia fila completa
    with st.container():
        # Control de radio para compatibilidad con tests automatizados (oculto en UI visible)
        st.markdown(
            """
            <style>
            .st-key-radio_nav_oculto {
                position: absolute !important;
                opacity: 0 !important;
                pointer-events: none !important;
                height: 0 !important;
                overflow: hidden !important;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )
        # La sección activa manda: el radio se alinea con ella antes de crearse,
        # para que un valor anterior del widget no deshaga la navegación.
        st.session_state.radio_nav_oculto = sec_normalizada
        st.radio(
            "Navegación principal",
            opciones_navegacion,
            key="radio_nav_oculto",
            label_visibility="collapsed",
            on_change=_sincronizar_desde_radio,
        )

        # Fila completa dedicada a los botones de actividades
        nav_cols = st.columns(len(opciones_navegacion), gap="small")
        iconos_nav = {
            "Inicio": "🏠",
            "Explorar": "📸",
            "Practicar": "📝",
            "Historial": "📖",
            "Consumo de IA": "⚙️",
        }
        for i, opt in enumerate(opciones_navegacion):
            with nav_cols[i]:
                es_activa = (sec_normalizada == opt)
                tipo_btn = "primary" if es_activa else "secondary"
                icono = iconos_nav.get(opt, "")
                label_btn = f"{icono} {opt}".strip()
                st.button(
                    label_btn,
                    key=f"btn_nav_item_{opt}",
                    type=tipo_btn,
                    use_container_width=True,
                    on_click=_ir_a_seccion,
                    args=(opt,),
                )

    seccion = sec_normalizada
    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

    # 5. Renderizado de Contenido Principal según Sección
    if seccion == "Inicio":
        renderizar_pantalla_inicio(config)
    elif seccion == "Explorar":
        renderizar_pantalla_captura(config)
    elif seccion == "Practicar":
        renderizar_pantalla_practicar(config)
    elif seccion == "Historial":
        renderizar_pantalla_historial(config)
    elif seccion == "Prácticas y Cuestionarios":
        renderizar_pantalla_cuestionarios(config)
    elif seccion == "Desafíos Find It":
        renderizar_pantalla_find_it(config)
    elif seccion == "Mi Progreso":
        renderizar_pantalla_progreso(config)
    elif seccion == "Consumo de IA":
        renderizar_pantalla_consumo(config)


if __name__ == "__main__":
    main()
