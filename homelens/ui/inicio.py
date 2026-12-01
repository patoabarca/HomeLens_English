"""Componente de interfaz para la pantalla de Inicio (Home).

Presenta el acceso directo prioritario «Explorar una foto», accesos a Practicar
e Historial, y permite reanudar la última exploración guardada del usuario
utilizando datos reales de su cuenta.
"""

from __future__ import annotations
import html
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
import streamlit as st

from homelens.config import Configuracion
from homelens.datos.supabase import RepositorioSupabase
from homelens.modelos import ContextoUsuario
from homelens.ui.desplazamiento import pedir_desplazamiento

try:
    _TZ_ARGENTINA = ZoneInfo("America/Argentina/Buenos_Aires")
except ZoneInfoNotFoundError:
    _TZ_ARGENTINA = timezone(timedelta(hours=-3), name="ART")


def _formatear_fecha(creada_en: datetime) -> str:
    """Formatea la fecha de creación en hora local de Argentina."""
    fecha_utc = creada_en if creada_en.tzinfo is not None else creada_en.replace(tzinfo=timezone.utc)
    return fecha_utc.astimezone(_TZ_ARGENTINA).strftime("%d/%m/%Y — %H:%M ART")


def renderizar_pantalla_inicio(config: Configuracion) -> None:
    """Renderiza la pantalla principal de Inicio orientada al usuario final."""
    usuario: ContextoUsuario = st.session_state.get("usuario")
    nombre_mostrar = usuario.nombre if usuario and usuario.nombre else "estudiante"

    if usuario and usuario.es_demo:
        if config.permitir_servicios_demo:
            st.info("Modo demo: las llamadas reales a Gemini están habilitadas si hay clave. El audio requiere además habilitar TTS y sus credenciales. El consumo demo no aparece en el panel.")
        else:
            st.info("Modo demo: Gemini y audio real están deshabilitados. Podés navegar y usar el tutor local con contenido disponible; analizar fotos y verificar desafíos requieren habilitar los servicios reales.")

    # 1. Encabezado de Bienvenida y Hero Card
    with st.container(border=True, key="tarjeta_bienvenida"):
        # Misma proporción que la tarjeta de última exploración: los botones quedan alineados
        col_texto, col_cta = st.columns([3, 1], vertical_alignment="center")
        with col_texto:
            st.markdown(
                f"""
                <div style="padding: 0.5rem 0.25rem;">
                    <h1 style="font-size: 1.85rem; font-weight: 800; margin-bottom: 0.25rem;">
                        ¡Hola, {nombre_mostrar}! 👋
                    </h1>
                    <p style="font-size: 1.05rem; opacity: 0.85; margin-bottom: 1.25rem;">
                        Aprendé vocabulario y gramática en inglés a partir de los objetos reales de tu casa.
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with col_cta:
            if st.button("📸 Explorar una foto", type="primary", use_container_width=True, key="btn_inicio_explorar"):
                st.session_state.seccion_navegacion = "Explorar"
                st.rerun()

    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

    # 2. Última Exploración Guardada (Datos reales de la cuenta)
    repo = RepositorioSupabase(
        supabase_url=config.supabase_url if config.tiene_supabase else None,
        anon_key=config.supabase_anon_key if config.tiene_supabase else None,
        almacen_demo=st.session_state.get("_exploraciones_demo"),
        almacen_intentos_demo=st.session_state.get("_intentos_demo"),
    )

    ultima_exp = None
    if usuario is not None:
        res_listado = repo.listar_exploraciones(usuario=usuario, limite=1)
        if res_listado.ok and res_listado.valor:
            ultima_exp = res_listado.valor[0]

    if ultima_exp is not None:
        with st.container(border=True, key="tarjeta_ultima_exploracion"):
            st.markdown("### 📌 Tu última exploración")
            col_info_exp, col_btn_abrir = st.columns([3, 1], vertical_alignment="center")

            with col_info_exp:
                fecha_str = _formatear_fecha(ultima_exp.creada_en)
                st.caption(f"📅 Realizada el **{fecha_str}**")
                if ultima_exp.titulos_objetos:
                    palabras_html = " ".join(
                        f"<span class='hl-tag-violet'>{html.escape(palabra)}</span>"
                        for palabra in ultima_exp.titulos_objetos[:5]
                    )
                    st.markdown(f"**Palabras encontradas:**<br>{palabras_html}", unsafe_allow_html=True)
                else:
                    st.caption(f"{ultima_exp.cantidad_objetos} objeto(s) detectado(s)")

            with col_btn_abrir:
                if st.button("📖 Abrir exploración", key="btn_abrir_ultima_exp", use_container_width=True):
                    with st.spinner("Abriendo…"):
                        res_rec = repo.obtener_exploracion(usuario=usuario, exploracion_id=ultima_exp.exploracion_id)
                    if res_rec.ok and res_rec.valor:
                        # Limpiar fotografía temporal para no mezclar
                        st.session_state.imagen_cargada_bytes = None
                        st.session_state.imagen_preparada = None
                        st.session_state.imagen_asociada_id = None
                        st.session_state.objeto_seleccionado_id = None

                        # Asignar como exploración activa y navegar a Explorar
                        st.session_state.exploracion_actual = res_rec.valor
                        guardadas = st.session_state.get("exploraciones_guardadas_ids", set())
                        guardadas.add(res_rec.valor.exploracion_id)
                        st.session_state.exploraciones_guardadas_ids = guardadas
                        st.session_state.seccion_navegacion = "Explorar"
                        pedir_desplazamiento("vista_exploracion")
                        st.rerun()

    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

    # 3. Accesos rápidos a Practicar e Historial
    col_prac, col_hist = st.columns(2)

    with col_prac:
        with st.container(border=True, key="tarjeta_practicar"):
            st.markdown(
                """
                ### 📝 Practicar
                Pone a prueba lo que aprendiste respondiendo cuestionarios y buscando objetos con los desafíos Find It.
                """
            )
            if st.button("Comenzar práctica", key="btn_inicio_ir_practicar", use_container_width=True):
                st.session_state.seccion_navegacion = "Practicar"
                st.rerun()

    with col_hist:
        with st.container(border=True, key="tarjeta_historial_inicio"):
            st.markdown(
                """
                ### 📚 Historial
                Consultá todas tus fotos analizadas anteriormente y repasá las palabras que ya descubriste.
                """
            )
            if st.button("Ver mi colección", key="btn_inicio_ir_historial", use_container_width=True):
                st.session_state.seccion_navegacion = "Historial"
                st.rerun()
