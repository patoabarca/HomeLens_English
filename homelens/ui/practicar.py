"""Componente integrador para la sección de Práctica (M6 y M8).

Organiza en pestañas limpias los Cuestionarios interactivos pedagógicos,
los Desafíos de búsqueda Find It y el Progreso formativo del estudiante.
"""

from __future__ import annotations
import streamlit as st

from homelens.config import Configuracion
from homelens.ui.cuestionarios import renderizar_pantalla_cuestionarios
from homelens.ui.find_it import renderizar_pantalla_find_it
from homelens.datos.supabase import RepositorioSupabase
from homelens.progreso import consultar_progreso_usuario


def renderizar_pantalla_practicar(config: Configuracion) -> None:
    """Renderiza la sección de práctica educativa con pestañas interactivas."""
    st.markdown(
        """
        <div style="margin-bottom: 1rem;">
            <h1 style="font-size: 1.75rem; font-weight: 800; margin-bottom: 0.25rem;">
                📝 Prácticas y Desafíos
            </h1>
            <p style="font-size: 1rem; opacity: 0.85; margin: 0;">
                Poné a prueba lo que aprendiste de tus fotos con cuestionarios y desafíos en vivo.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_cuestionario, tab_find_it, tab_progreso = st.tabs(
        ["📝 Cuestionarios", "🎯 Desafíos Find It", "📊 Mi Progreso"]
    )

    with tab_cuestionario:
        renderizar_pantalla_cuestionarios(config)

    with tab_find_it:
        renderizar_pantalla_find_it(config)

    with tab_progreso:
        usuario = st.session_state.get("usuario")
        if usuario is None:
            st.info("🔒 Iniciá sesión para ver tus estadísticas y porcentaje de aciertos.")
        else:
            repo = RepositorioSupabase(
                supabase_url=config.supabase_url if config.tiene_supabase else None,
                anon_key=config.supabase_anon_key if config.tiene_supabase else None,
                almacen_demo=st.session_state.get("_exploraciones_demo"),
                almacen_intentos_demo=st.session_state.get("_intentos_demo"),
            )
            res_prog = consultar_progreso_usuario(usuario=usuario, repositorio=repo)
            if res_prog.ok and res_prog.valor:
                prog = res_prog.valor
                with st.container(border=True):
                    st.markdown("### Resumen de Aprendizaje")
                    m1, m2, m3 = st.columns(3)
                    with m1:
                        st.metric("Palabras Aprendidas", prog.total_palabras)
                    with m2:
                        st.metric("Total de Intentos", prog.total_intentos)
                    with m3:
                        pct_str = f"{prog.porcentaje_aciertos_global}%" if prog.porcentaje_aciertos_global is not None else "Sin evaluar"
                        st.metric("Porcentaje de Aciertos", pct_str)

                    if prog.palabras:
                        st.divider()
                        st.markdown("#### Vocabulario practicado:")
                        pills_html = " ".join(
                            f"<span style='background-color: rgba(124, 58, 237, 0.1); color: #7C3AED; "
                            f"font-weight: 600; padding: 4px 10px; border-radius: 9999px; margin-right: 6px; "
                            f"font-size: 0.85rem; display: inline-block;'>{p.nombre_en} ({p.nombre_es})</span>"
                            for p in prog.palabras[:15]
                        )
                        st.markdown(pills_html, unsafe_allow_html=True)
            else:
                st.info("Aún no registraste intentos de práctica. ¡Completá tu primer cuestionario para ver tu avance!")
