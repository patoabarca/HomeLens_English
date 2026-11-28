"""Componente de interfaz para la Exploración Visual y Tarjetas Educativas (M4).

Distribución responsive:
- Escritorio: Foto con marcadores normalizados a la izquierda y tarjeta(s) del objeto
  a la derecha.
- Móvil: Tarjeta del objeto seleccionada ubicada debajo de la foto sin desborde.
- Selección bidireccional desde marcadores y lista accesible.
- Tarjeta educativa priorizando: palabra en inglés, traducción, pronunciación (audio),
  frase de ejemplo, cambio de foto y acceso a cuestionarios («Practicar estas palabras»).
"""

from __future__ import annotations
import html
from typing import Optional
from uuid import UUID
import streamlit as st
import streamlit.components.v1 as components

from homelens.modelos import Exploracion, ImagenPreparada, EstadoAnalisis, ObjetoEducativo
from homelens.exploracion import dibujar_recuadros, PALETA_COLORES_OBJETOS
from homelens.ui.estado import descartar_imagen_actual
from homelens.ui.audio import mostrar_controles_audio
from homelens.ui.tutor import renderizar_seccion_tutor_en_exploracion


def _cb_enfocar_objeto_tarjeta(
    objeto_id: Optional[UUID],
    opcion_widget: str,
    key_widget: str,
) -> None:
    """Callback invocado al seleccionar o enfocar un objeto."""
    st.session_state.objeto_seleccionado_id = objeto_id
    st.session_state[key_widget] = opcion_widget
    st.session_state.scroll_hacia_foto = True


def _cb_cambio_selector_superior(
    key_widget: str,
    mapa_opcion_a_id: dict[str, Optional[UUID]],
) -> None:
    """Callback invocado al cambiar manualmente la opción del selector superior."""
    opcion_elegida = st.session_state.get(key_widget)
    id_elegido = mapa_opcion_a_id.get(opcion_elegida)
    st.session_state.objeto_seleccionado_id = id_elegido
    st.session_state.scroll_hacia_foto = True


def mostrar_exploracion(
    exploracion: Exploracion,
    imagen: Optional[ImagenPreparada] = None,
) -> None:
    """Renderiza la exploración visual en 2 columnas (foto a la izquierda, tarjeta a la derecha)."""
    if exploracion is None:
        return

    # 1. Estados no utilizables (mensajes exactos requeridos por las pruebas del dominio)
    if exploracion.estado == EstadoAnalisis.SIN_OBJETOS_CLAROS:
        with st.container(border=True):
            st.warning("🔍 **Sin objetos cotidianos claros identificados**")
            st.write(
                "No pudimos identificar con suficiente claridad objetos cotidianos en esta fotografía.\n\n"
                "**Consejos para mejorar el resultado:**\n"
                "- Asegurate de que los objetos principales estén bien iluminados.\n"
                "- Evitá fotos con demasiado desenfoque o movimiento.\n"
                "- Enfocá elementos típicos de tu casa (taza, mesa, silla, lámpara, etc.)."
            )
            if st.button("🔄 Probar con otra fotografía", type="primary", use_container_width=True, key="btn_sin_obj_otra"):
                descartar_imagen_actual()
                st.rerun()
        return

    if exploracion.estado == EstadoAnalisis.REPETIR_CAPTURA:
        st.warning("No pudimos identificar el ambiente. Probá con una foto más clara y amplia")
        if st.button("🔄 Cargar otra foto", type="primary", use_container_width=True, key="btn_repetir_otra"):
            descartar_imagen_actual()
            st.rerun()
        return

    if exploracion.estado == EstadoAnalisis.FUERA_DE_ALCANCE:
        st.warning("Elegí una foto tomada dentro de una casa o departamento")
        if st.button("🔄 Cargar otra foto", type="primary", use_container_width=True, key="btn_fuera_alcance_otra"):
            descartar_imagen_actual()
            st.rerun()
        return

    if not exploracion.objetos:
        st.info("ℹ️ No hay objetos registrados para mostrar en esta exploración.")
        return

    # 2. Barra de acciones rápidas superior: Guardar y Cambiar Foto
    col_titulo_top, col_acciones_top = st.columns([2, 1.2], vertical_alignment="center")
    with col_titulo_top:
        st.markdown(
            f"""
            <div style="margin-bottom: 0.5rem;">
                <h2 style="font-size: 1.5rem; font-weight: 800; margin: 0;">
                    🔍 Exploración Visual
                </h2>
                <span style="font-size: 0.9rem; opacity: 0.85;">
                    {len(exploracion.objetos)} objetos encontrados en tu foto
                </span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_acciones_top:
        col_g, col_c = st.columns(2)
        with col_g:
            usuario_actual = st.session_state.get("usuario")
            guardadas = st.session_state.get("exploraciones_guardadas_ids", set())
            es_guardada = exploracion.exploracion_id in guardadas
            if es_guardada:
                st.button("✅ Guardada", disabled=True, use_container_width=True, key="btn_exp_guardada_ok")
            else:
                if st.button("💾 Guardar", key=f"btn_guardar_{exploracion.exploracion_id}", use_container_width=True, help="Guardá esta exploración en tu colección"):
                    from homelens.datos.supabase import RepositorioSupabase
                    from homelens.config import cargar_configuracion
                    cfg = cargar_configuracion().valor
                    repo = RepositorioSupabase(
                        supabase_url=cfg.supabase_url if cfg else None,
                        anon_key=cfg.supabase_anon_key if cfg else None,
                        almacen_demo=st.session_state.get("_exploraciones_demo"),
                    )
                    res_g = repo.guardar_exploracion(usuario_actual, exploracion)
                    if res_g.ok:
                        guardadas.add(exploracion.exploracion_id)
                        st.session_state.exploraciones_guardadas_ids = guardadas
                        st.toast("✅ ¡Exploración guardada en tu historial!")
                        st.rerun()
                    else:
                        st.error(res_g.error.mensaje_usuario if res_g.error else "Error al guardar.")
        with col_c:
            if st.button("📷 Cambiar foto", key="btn_cambiar_foto_top", use_container_width=True):
                descartar_imagen_actual()
                st.rerun()

    # 3. Determinación de objeto enfocado y selector accesible
    objeto_enfocado_id = st.session_state.get("objeto_seleccionado_id")

    opciones_seleccion = ["👁️ Ver todos"] + [
        f"#{i + 1} — {obj.nombre_en} / {obj.nombre_es}"
        for i, obj in enumerate(exploracion.objetos)
    ]

    mapa_opcion_a_id: dict[str, Optional[UUID]] = {"👁️ Ver todos": None}
    mapa_id_a_opcion: dict[str, str] = {str(None): "👁️ Ver todos"}
    for i, obj in enumerate(exploracion.objetos):
        etiqueta = f"#{i + 1} — {obj.nombre_en} / {obj.nombre_es}"
        mapa_opcion_a_id[etiqueta] = obj.objeto_id
        mapa_id_a_opcion[str(obj.objeto_id)] = etiqueta

    key_widget = f"selector_objeto_activo_{exploracion.exploracion_id}"
    key_pendiente = f"_pendiente_selector_objeto_activo_{exploracion.exploracion_id}"
    id_actual = st.session_state.get("objeto_seleccionado_id")
    opcion_sincronizada = mapa_id_a_opcion.get(str(id_actual), "👁️ Ver todos")

    # Si el tutor dejó una selección pendiente tras el renderizado previo, aplicarla una sola vez antes de crear el widget
    if key_pendiente in st.session_state:
        opcion_pendiente = st.session_state.pop(key_pendiente)
        st.session_state[key_widget] = (
            opcion_pendiente if opcion_pendiente in opciones_seleccion else opcion_sincronizada
        )
    # Inicializar la clave del widget únicamente si aún no existe en session_state
    elif key_widget not in st.session_state:
        st.session_state[key_widget] = opcion_sincronizada

    # 4. Distribución en 2 Columnas (Izquierda: Foto, Derecha: Tarjeta Educativa)
    col_foto, col_tarjeta = st.columns([1.1, 1], gap="medium")

    # COLUMNA IZQUIERDA: FOTOGRAFÍA CON MARCADORES NORMALIZADOS + LISTA ACCESIBLE
    with col_foto:
        st.markdown('<div id="visor-fotografia"></div>', unsafe_allow_html=True)

        if st.session_state.get("scroll_hacia_foto"):
            st.session_state.scroll_hacia_foto = False
            components.html(
                """
                <script>
                    setTimeout(function() {
                        const doc = window.parent.document;
                        const target = doc.getElementById("visor-fotografia");
                        if (target) {
                            target.scrollIntoView({behavior: "smooth", block: "start"});
                        }
                    }, 100);
                </script>
                """,
                height=0,
                width=0,
            )

        col_estado_foto, col_ampliar_foto = st.columns([3, 1], vertical_alignment="center")
        with col_estado_foto:
            if objeto_enfocado_id is not None:
                info_enfocado = next(
                    ((i + 1, o) for i, o in enumerate(exploracion.objetos) if str(o.objeto_id) == str(objeto_enfocado_id)),
                    None,
                )
                if info_enfocado:
                    num_f, obj_f = info_enfocado
                    st.success(f"🎯 **Objeto seleccionado: #{num_f} — {obj_f.nombre_en} / {obj_f.nombre_es}**")
                else:
                    st.info("👁️ Mostrando todos los objetos reconocidos.")
            else:
                st.info("👁️ Mostrando todos los objetos reconocidos en la fotografía.")

        with col_ampliar_foto:
            ampliar_imagen = st.toggle(
                "🔍 Ampliar imagen",
                value=False,
                key=f"toggle_ampliar_foto_{exploracion.exploracion_id}",
                help="Muestra la fotografía a ancho completo",
            )

        if imagen is not None and imagen.contenido:
            bytes_anotados = dibujar_recuadros(
                imagen=imagen,
                objetos=exploracion.objetos,
                objeto_seleccionado_id=objeto_enfocado_id,
            )
            subtitulo_foto = (
                "Mostrando todos los objetos reconocidos"
                if objeto_enfocado_id is None
                else "Objeto seleccionado destacado con foco exclusivo"
            )

            if ampliar_imagen:
                with st.container(key="visor_foto_exploracion_ampliada"):
                    st.image(
                        bytes_anotados,
                        caption=f"Fotografía activa (vista ampliada) — {subtitulo_foto}",
                        width="stretch",
                    )
            else:
                # Reglas CSS exactas verificadas por test_visor_responsivo_orientaciones_y_ampliacion_opcional
                st.markdown(
                    """
                    <style>
                    .st-key-visor_foto_exploracion {
                        width: 100% !important;
                        align-items: center !important;
                        overflow: hidden;
                    }
                    .st-key-visor_foto_exploracion > [data-testid="stElementContainer"],
                    .st-key-visor_foto_exploracion [data-testid="stFullScreenFrame"],
                    .st-key-visor_foto_exploracion [data-testid="stImage"] {
                        width: 100% !important;
                        max-width: 100% !important;
                        display: flex !important;
                        flex-direction: column !important;
                        align-items: center !important;
                        justify-content: center !important;
                        margin-left: auto !important;
                        margin-right: auto !important;
                    }
                    .st-key-visor_foto_exploracion [data-testid="stImageContainer"] {
                        width: fit-content !important;
                        max-width: 100% !important;
                        margin-left: auto !important;
                        margin-right: auto !important;
                        display: flex !important;
                        flex-direction: column !important;
                        align-items: center !important;
                        justify-content: center !important;
                        overflow: hidden !important;
                    }
                    .st-key-visor_foto_exploracion [data-testid="stImageContainer"] img {
                        max-height: min(68vh, 640px) !important;
                        max-width: 100% !important;
                        width: auto !important;
                        height: auto !important;
                        object-fit: contain !important;
                        display: block !important;
                        margin-left: auto !important;
                        margin-right: auto !important;
                        border-radius: 8px;
                    }
                    .st-key-visor_foto_exploracion [data-testid="stImageCaption"] {
                        text-align: center !important;
                        width: 100% !important;
                    }
                    @media (max-width: 640px) {
                        .st-key-visor_foto_exploracion [data-testid="stImageContainer"] img {
                            max-height: 65vh !important;
                        }
                    }
                    </style>
                    """,
                    unsafe_allow_html=True,
                )
                with st.container(key="visor_foto_exploracion", horizontal_alignment="center"):
                    st.image(
                        bytes_anotados,
                        caption=f"Fotografía activa — {subtitulo_foto}",
                        width="content",
                    )
        else:
            st.info("ℹ️ **Foto no disponible en memoria:** Visualizando vocabulario de la exploración.")

        st.markdown("#### Selección de objeto:")
        if hasattr(st, "segmented_control"):
            st.segmented_control(
                "Selecciona un objeto para enfocarlo:",
                options=opciones_seleccion,
                key=key_widget,
                on_change=_cb_cambio_selector_superior,
                args=(key_widget, mapa_opcion_a_id),
                label_visibility="collapsed",
            )
        elif hasattr(st, "pills"):
            st.pills(
                "Selecciona un objeto para enfocarlo:",
                options=opciones_seleccion,
                key=key_widget,
                on_change=_cb_cambio_selector_superior,
                args=(key_widget, mapa_opcion_a_id),
                label_visibility="collapsed",
            )
        else:
            st.radio(
                "Selecciona un objeto para enfocarlo:",
                options=opciones_seleccion,
                key=key_widget,
                horizontal=True,
                on_change=_cb_cambio_selector_superior,
                args=(key_widget, mapa_opcion_a_id),
                label_visibility="collapsed",
            )

    # COLUMNA DERECHA: TARJETA(S) EDUCATIVA(S)
    with col_tarjeta:
        st.markdown("### 📚 Tarjetas Educativas")

        # Determinar qué objetos mostrar: si hay uno enfocado, mostrarlo destacado;
        # si ninguno está enfocado, mostrar las tarjetas de todos los objetos.
        objetos_a_mostrar = (
            [o for o in exploracion.objetos if str(o.objeto_id) == str(objeto_enfocado_id)]
            if objeto_enfocado_id is not None
            else exploracion.objetos
        )

        for i, obj in enumerate(objetos_a_mostrar):
            # Obtener el número original del objeto
            numero_original = exploracion.objetos.index(obj) + 1
            es_activo = objeto_enfocado_id is not None and str(objeto_enfocado_id) == str(obj.objeto_id)
            color_item = PALETA_COLORES_OBJETOS[(numero_original - 1) % len(PALETA_COLORES_OBJETOS)]
            borde_hex = f"#{color_item['borde'][0]:02x}{color_item['borde'][1]:02x}{color_item['borde'][2]:02x}"

            nombre_en_esc = html.escape(obj.nombre_en)
            nombre_es_esc = html.escape(obj.nombre_es)
            frase_en_esc = html.escape(obj.frase_en)
            frase_es_esc = html.escape(obj.frase_es)

            with st.container(border=True):
                col_titulo, col_accion = st.columns([3, 1])
                with col_titulo:
                    badge_enfocado = (
                        f"<span style='background-color: {borde_hex}; color: #0f172a; font-weight: bold; padding: 2px 8px; border-radius: 4px; font-size: 0.8em; margin-bottom: 4px; display: inline-block;'>⭐ OBJETO ENFOCADO</span><br>"
                        if es_activo
                        else ""
                    )
                    st.markdown(
                        f"<div style='border-left: 5px solid {borde_hex}; padding-left: 10px; margin-bottom: 6px;'>"
                        f"{badge_enfocado}"
                        f"<span style='font-size: 0.85em; color: gray;'>OBJETO #{numero_original}</span><br>"
                        f"<span style='font-size: 1.45em; font-weight: bold;'>"
                        f"<span style='background-color: #1D4ED8; color: #FFFFFF; font-size: 0.62em; font-weight: 700; padding: 2px 7px; border-radius: 4px; letter-spacing: 0.05em; vertical-align: 2px; margin-right: 6px; display: inline-block;' title='Inglés estadounidense'>EN · US</span>"
                        f"{nombre_en_esc}</span> "
                        f"<span style='font-size: 1.15em; color: #4B5563;'>"
                        f"<span style='margin: 0 4px; color: #9CA3AF;'>/</span>"
                        f"<span style='background-color: #475569; color: #FFFFFF; font-size: 0.65em; font-weight: 700; padding: 2px 7px; border-radius: 4px; letter-spacing: 0.05em; vertical-align: 2px; margin-right: 6px; display: inline-block;' title='Español'>ES</span>"
                        f"{nombre_es_esc}</span>"
                        f"</div>",
                        unsafe_allow_html=True,
                    )

                with col_accion:
                    if es_activo:
                        st.button(
                            "👁️ Ver todos",
                            key=f"btn_unfocus_{obj.objeto_id}",
                            on_click=_cb_enfocar_objeto_tarjeta,
                            args=(None, "👁️ Ver todos", key_widget),
                            use_container_width=True,
                        )
                    else:
                        etiqueta_este_obj = mapa_id_a_opcion.get(str(obj.objeto_id), "👁️ Ver todos")
                        st.button(
                            f"🔍 Enfocar #{numero_original}",
                            key=f"btn_focus_{obj.objeto_id}",
                            on_click=_cb_enfocar_objeto_tarjeta,
                            args=(obj.objeto_id, etiqueta_este_obj, key_widget),
                            use_container_width=True,
                        )

                # Frase de ejemplo pedagógica y su traducción
                st.markdown(
                    f"""
                    **💬 Frase de ejemplo:**  
                    > *"{frase_en_esc}"*  
                    > *"{frase_es_esc}"*
                    """
                )

                # Controles de audio bajo demanda con síntesis y selección de velocidad
                mostrar_controles_audio(exploracion, obj)

                # Si está enfocado como tarjeta única, agregar acciones directas de práctica y cambio
                if es_activo:
                    st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)
                    if exploracion.actividades:
                        if st.button("🚀 Practicar estas palabras", type="primary", use_container_width=True, key=f"btn_practicar_tarjeta_{obj.objeto_id}"):
                            st.session_state.seccion_navegacion = "Practicar"
                            st.rerun()

                    if st.button("📷 Cambiar foto", key=f"btn_cambiar_foto_tarjeta_{obj.objeto_id}", use_container_width=True):
                        descartar_imagen_actual()
                        st.rerun()

        # Si hay un objeto enfocado, mostrar expander accesible con el resto de objetos para no perder contexto
        if objeto_enfocado_id is not None and len(exploracion.objetos) > 1:
            otros = [o for o in exploracion.objetos if str(o.objeto_id) != str(objeto_enfocado_id)]
            with st.expander(f"📋 Ver otros objetos en esta foto ({len(otros)})", expanded=False):
                for obj_otro in otros:
                    num_otro = exploracion.objetos.index(obj_otro) + 1
                    co1, co2 = st.columns([3, 1], vertical_alignment="center")
                    with co1:
                        st.markdown(f"**#{num_otro} — {obj_otro.nombre_en}** / {obj_otro.nombre_es}")
                        mostrar_controles_audio(exploracion, obj_otro)
                    with co2:
                        etiqueta_otro = mapa_id_a_opcion.get(str(obj_otro.objeto_id), "👁️ Ver todos")
                        st.button(
                            f"Enfocar #{num_otro}",
                            key=f"btn_focus_{obj_otro.objeto_id}",
                            on_click=_cb_enfocar_objeto_tarjeta,
                            args=(obj_otro.objeto_id, etiqueta_otro, key_widget),
                            use_container_width=True,
                        )

    # 5. Práctica opcional de vocabulario con el Agente Tutor
    renderizar_seccion_tutor_en_exploracion(exploracion)

    # 6. Invitación al Cuestionario Interactivo de la Exploración (M6 - Tarea 9)
    if exploracion.actividades:
        st.divider()
        st.markdown(
            f"""
            <div style='background-color: rgba(124, 58, 237, 0.06); border: 1px solid rgba(124, 58, 237, 0.25); padding: 16px 20px; border-radius: 12px; margin-top: 10px;'>
                <h4 style='margin: 0 0 6px 0; color: #7C3AED;'>📝 Cuestionario Interactivo</h4>
                <p style='margin: 0; font-size: 0.95rem;'>Esta fotografía cuenta con <strong>{len(exploracion.actividades)} actividad(es) educativa(s)</strong> para poner a prueba tu vocabulario.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("🚀 Comenzar Cuestionario Interactivo", type="primary", use_container_width=True, key="btn_iniciar_cuestionario_desde_exploracion"):
            st.session_state.seccion_navegacion = "Practicar"
            st.rerun()
