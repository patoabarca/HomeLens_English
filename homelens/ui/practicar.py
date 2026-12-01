"""Componente integrador para la sección de Práctica (M6 y M8).

Organiza en pestañas limpias los Cuestionarios interactivos pedagógicos,
los Desafíos de búsqueda Find It y el Progreso formativo del estudiante.
"""

from __future__ import annotations
import streamlit as st

from homelens.config import Configuracion
from homelens.ui.cuestionarios import renderizar_pantalla_cuestionarios
from homelens.ui.find_it import renderizar_pantalla_find_it
from homelens.ui.progreso import renderizar_pantalla_progreso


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

    pestanas = ["📝 Cuestionarios", "🎯 Desafíos Find It", "📊 Mi Progreso"]

    # Un botón pidió abrir Find It: seleccionar la pestaña antes de crearla
    if st.session_state.get("seccion_navegacion") == "Desafíos Find It":
        st.session_state.tabs_practicar = pestanas[1]
        st.session_state.seccion_navegacion = "Practicar"

    # Se pidió empezar el cuestionario: asegurar que su pestaña sea la activa
    if st.session_state.get("scroll_hacia_cuestionario"):
        st.session_state.tabs_practicar = pestanas[0]

    tab_cuestionario, tab_find_it, tab_progreso = st.tabs(
        pestanas,
        key="tabs_practicar",
        on_change="rerun",
    )

    # Solo se ejecuta la pestaña abierta: las otras consultan datos y demoraban cada clic
    for pestana, renderizar in (
        (tab_cuestionario, renderizar_pantalla_cuestionarios),
        (tab_find_it, renderizar_pantalla_find_it),
        (tab_progreso, renderizar_pantalla_progreso),
    ):
        if pestana.open:
            with pestana:
                renderizar(config)
