"""Componente de interfaz para el Historial de Exploraciones (M7).

Permite consultar exploraciones previamente guardadas por el usuario,
recuperar el vocabulario y actividades educativas sin consultar a Gemini,
volver a abrir exploraciones en la vista interactiva y mostrar estados vacíos
con orientación clara para continuar aprendiendo.
"""

from __future__ import annotations
import html
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
import streamlit as st

from homelens.config import Configuracion
from homelens.datos.supabase import RepositorioSupabase
from homelens.ui.desplazamiento import pedir_desplazamiento
from homelens.ui.exploracion import mostrar_exploracion

try:
    _TZ_ARGENTINA = ZoneInfo("America/Argentina/Buenos_Aires")
except ZoneInfoNotFoundError:
    _TZ_ARGENTINA = timezone(timedelta(hours=-3), name="ART")


def formatear_fecha_local(creada_en: datetime) -> str:
    """Convierte una fecha/hora a hora local de Argentina (ART)."""
    fecha_utc = creada_en if creada_en.tzinfo is not None else creada_en.replace(tzinfo=timezone.utc)
    fecha_local = fecha_utc.astimezone(_TZ_ARGENTINA)
    return fecha_local.strftime("%d/%m/%Y — %H:%M ART")


def renderizar_pantalla_historial(config: Configuracion) -> None:
    """Renderiza la pantalla del historial privado de exploraciones."""
    usuario = st.session_state.get("usuario")
    if usuario is None:
        st.session_state.exploracion_en_vista_historial = None
        st.warning("🔒 Debés iniciar sesión para acceder a tu historial de exploraciones.")
        return

    # Descartar de inmediato cualquier detalle en vista perteneciente a otro usuario
    exp_previa = st.session_state.get("exploracion_en_vista_historial")
    if exp_previa is not None and exp_previa.user_id != usuario.user_id:
        st.session_state.exploracion_en_vista_historial = None

    st.markdown(
        """
        <div style="margin-bottom: 1rem;">
            <h1 style="font-size: 1.75rem; font-weight: 800; margin-bottom: 0.25rem;">
                📚 Mi Historial de Exploraciones
            </h1>
            <p style="font-size: 1rem; opacity: 0.85; margin: 0;">
                Consultá todas tus fotos analizadas y repasá el vocabulario aprendido en tu casa.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Mensajes de estado
    if st.session_state.get("mensaje_historial"):
        st.success(f"ℹ️ {st.session_state.mensaje_historial}")
        st.session_state.mensaje_historial = None
    if st.session_state.get("error_historial"):
        st.error(f"❌ {st.session_state.error_historial}")
        st.session_state.error_historial = None

    # Repositorio asegurando aislamiento de sesión
    repo = RepositorioSupabase(
        supabase_url=config.supabase_url if config.tiene_supabase else None,
        anon_key=config.supabase_anon_key if config.tiene_supabase else None,
        almacen_demo=st.session_state.get("_exploraciones_demo"),
        almacen_intentos_demo=st.session_state.get("_intentos_demo"),
    )

    res_listado = repo.listar_exploraciones(usuario=usuario, limite=None)
    if not res_listado.ok:
        st.error(f"❌ {res_listado.error.mensaje_usuario if res_listado.error else 'Error al cargar el historial.'}")
        return

    exploraciones = res_listado.valor or []

    # Estado vacío educativo y motivador
    if not exploraciones:
        with st.container(border=True, key="tarjeta_historial_vacio"):
            st.markdown(
                """
                <div style="text-align: center; padding: 2rem 1rem;">
                    <span style="font-size: 3rem;">📷</span>
                    <h3 style="margin-top: 0.5rem; margin-bottom: 0.5rem;">
                        Aún no tenés exploraciones guardadas
                    </h3>
                    <p style="opacity: 0.85; max-width: 480px; margin: 0 auto 1.5rem auto;">
                        Cuando tomes o subas una foto en <strong>Explorar</strong> y la analices,
                        hacé clic en el botón <strong>Guardar</strong> para conservar tu vocabulario acá.
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            col_vacia_c, _ = st.columns([1.5, 1])
            with col_vacia_c:
                if st.button("📸 Explorar mi primera foto", type="primary", use_container_width=True, key="btn_vacia_ir_explorar"):
                    st.session_state.seccion_navegacion = "Explorar"
                    st.rerun()
        return

    st.caption(f"Tenés **{len(exploraciones)}** exploración(es) guardada(s) en tu colección:")

    # Listado de exploraciones
    for exp in exploraciones:
        fecha_str = formatear_fecha_local(exp.creada_en)
        titulos = exp.titulos_objetos or []

        with st.container(border=True, key=f"tarjeta_historial_{exp.exploracion_id}"):
            col_info, col_accion = st.columns([2.5, 1.2], vertical_alignment="center")

            with col_info:
                st.markdown(f"**📅 Fecha:** `{fecha_str}` &bull; **Objetos:** `{exp.cantidad_objetos}`")
                if titulos:
                    tags_html = " ".join(
                        f"<span class='hl-tag-violet'>{html.escape(t)}</span>"
                        for t in titulos
                    )
                    st.markdown(tags_html, unsafe_allow_html=True)

            with col_accion:
                if st.button("📖 Abrir exploración", key=f"btn_recuperar_{exp.exploracion_id}", use_container_width=True):
                    with st.spinner("Abriendo…"):
                        res_recuperar = repo.obtener_exploracion(usuario=usuario, exploracion_id=exp.exploracion_id)
                    if res_recuperar.ok and res_recuperar.valor is not None:
                        st.session_state.imagen_cargada_bytes = None
                        st.session_state.imagen_preparada = None
                        st.session_state.imagen_asociada_id = None
                        st.session_state.objeto_seleccionado_id = None

                        guardadas = st.session_state.get("exploraciones_guardadas_ids", set())
                        guardadas.add(res_recuperar.valor.exploracion_id)
                        st.session_state.exploraciones_guardadas_ids = guardadas
                        st.session_state.exploracion_actual = res_recuperar.valor
                        st.session_state.exploracion_en_vista_historial = res_recuperar.valor
                        st.session_state.seccion_navegacion = "Explorar"
                        st.toast("✅ Exploración abierta con éxito.")
                        pedir_desplazamiento("vista_exploracion")
                        st.rerun()
                    else:
                        st.error(
                            res_recuperar.error.mensaje_usuario
                            if res_recuperar.error
                            else "No fue posible recuperar la exploración."
                        )

    # Vista de detalle si el usuario decide verla aquí mismo
    exp_detalle = st.session_state.get("exploracion_en_vista_historial")
    if exp_detalle is not None and exp_detalle.user_id != usuario.user_id:
        st.session_state.exploracion_en_vista_historial = None
        exp_detalle = None

    if exp_detalle is not None:
        st.divider()
        col_det_titulo, col_det_cerrar = st.columns([3, 1], vertical_alignment="center")
        with col_det_titulo:
            st.subheader("🔍 Contenido de la Exploración")
            st.caption(f"Creada el {formatear_fecha_local(exp_detalle.creada_en)}")
        with col_det_cerrar:
            if st.button("❌ Cerrar vista", use_container_width=True, key="btn_cerrar_vista_historial"):
                st.session_state.exploracion_en_vista_historial = None
                st.rerun()

        mostrar_exploracion(exploracion=exp_detalle, imagen=None)
