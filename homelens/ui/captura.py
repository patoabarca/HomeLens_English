"""Componente de interfaz para captura, preparación (M2) y exploración visual (M3-M4).

Presenta opciones claras de «Subir foto» y «Usar cámara», indica de forma precisa
el límite real de 10 MB y los formatos válidos, muestra la información de privacidad
y gestiona el análisis con Gemini ofreciendo recuperación amigable ante errores.
"""

from __future__ import annotations
from uuid import uuid4
import streamlit as st

from homelens.config import Configuracion
from homelens.imagenes import preparar_imagen
from homelens.analisis import analizar_exploracion
from homelens.ui.desplazamiento import desplazar_si_corresponde, pedir_desplazamiento
from homelens.ui.estado import (
    registrar_nueva_imagen,
    descartar_imagen_actual,
)
from homelens.ui.exploracion import mostrar_exploracion


def _analizar_foto_preparada() -> None:
    """Analiza la imagen preparada y deja en la sesión el resultado o el error."""
    with st.spinner("Analizando tu foto... Esto puede demorar unos segundos."):
        st.session_state.exploracion_actual = None
        st.session_state.error_analisis = None
        st.session_state.objeto_seleccionado_id = None

        res_analisis = analizar_exploracion(
            usuario=st.session_state.usuario,
            imagen=st.session_state.imagen_preparada,
            operacion_id=uuid4(),
        )

        if res_analisis.ok and res_analisis.valor is not None:
            st.session_state.exploracion_actual = res_analisis.valor
            st.session_state.error_analisis = None
            st.session_state.objeto_seleccionado_id = None
            st.session_state.imagen_asociada_id = hash(st.session_state.imagen_preparada.contenido)
            pedir_desplazamiento("vista_exploracion")
            st.rerun()
        else:
            st.session_state.exploracion_actual = None
            st.session_state.imagen_asociada_id = None
            st.session_state.error_analisis = (
                res_analisis.error.mensaje_usuario
                if res_analisis.error
                else "No pudimos analizar la foto. Verificá tu conexión o probá con otra imagen más nítida."
            )
            pedir_desplazamiento("tarjeta_error_analisis")
            st.rerun()


def renderizar_pantalla_captura(config: Configuracion) -> None:
    """Renderiza la pantalla de captura, carga y exploración educativa."""
    # Si ya hay una exploración activa y terminada, mostrarla directamente
    if st.session_state.get("exploracion_actual") is not None:
        imagen_valida = None
        if (
            st.session_state.imagen_preparada is not None
            and st.session_state.get("imagen_asociada_id") == hash(st.session_state.imagen_preparada.contenido)
        ):
            imagen_valida = st.session_state.imagen_preparada

        with st.container(key="vista_exploracion"):
            mostrar_exploracion(
                exploracion=st.session_state.exploracion_actual,
                imagen=imagen_valida,
            )
            desplazar_si_corresponde("vista_exploracion")
        return

    # Si no hay exploración activa, mostrar la interfaz de carga / captura
    st.markdown(
        """
        <div style="margin-bottom: 1.25rem;">
            <h1 style="font-size: 1.75rem; font-weight: 800; margin-bottom: 0.25rem;">
                📸 Explorar una foto
            </h1>
            <p style="font-size: 1rem; opacity: 0.85; margin: 0;">
                Subí o tomá una foto de tu casa para descubrir cómo se llaman y pronuncian los objetos en inglés.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 1. Selector de Origen y Avisos de Formato, Límite y Privacidad
    col_selector, col_limites = st.columns([1.5, 1], vertical_alignment="center")

    with col_selector:
        origen_seleccionado = st.radio(
            "Método de captura:",
            options=["📁 Subir foto", "📷 Usar cámara"],
            index=0 if st.session_state.origen_imagen == "archivo" else 1,
            horizontal=True,
            label_visibility="collapsed",
            key="radio_origen_imagen",
        )
    with col_limites:
        st.markdown(
            """
            <div style="text-align: right; font-size: 0.85rem; opacity: 0.85;">
                <strong>Formatos:</strong> JPG, PNG &bull; <strong>Límite:</strong> 10 MB
            </div>
            """,
            unsafe_allow_html=True,
        )

    nuevo_origen = "archivo" if "subir" in origen_seleccionado.lower() else "camara"
    if st.session_state.origen_imagen != nuevo_origen:
        st.session_state.origen_imagen = nuevo_origen

    bytes_capturados: bytes | None = None
    uploader_key = f"uploader_archivo_{st.session_state.get('uploader_version', 0)}"
    camera_key = f"captura_camara_{st.session_state.get('camera_version', 0)}"

    # 2. Control de Entrada según el método elegido
    if nuevo_origen == "archivo":
        archivo_subido = st.file_uploader(
            "Elegí una foto de tu dispositivo (JPG o PNG hasta 10 MB):",
            type=["jpg", "jpeg", "png"],
            key=uploader_key,
            help="Seleccioná una imagen clara y bien iluminada de algún rincón de tu casa",
        )
        if archivo_subido is not None:
            bytes_capturados = archivo_subido.getvalue()
    else:
        foto_camara = st.camera_input(
            "Tomá una fotografía con tu cámara:",
            key=camera_key,
            help="Permití el acceso a la cámara de tu navegador para capturar tu entorno",
        )
        if foto_camara is not None:
            bytes_capturados = foto_camara.getvalue()

    # 3. Registro y Auto-preparación al recibir la imagen
    if bytes_capturados is not None:
        registrar_nueva_imagen(bytes_capturados, nuevo_origen)

    if st.session_state.imagen_cargada_bytes:
        # Auto-preparar si aún no está preparada
        if st.session_state.imagen_preparada is None and not st.session_state.error_preparacion:
            res_prep = preparar_imagen(
                contenido=st.session_state.imagen_cargada_bytes,
                max_bytes=config.max_image_size_bytes,
                max_dimension_px=1280,
            )
            if res_prep.ok and res_prep.valor is not None:
                st.session_state.imagen_preparada = res_prep.valor
                st.session_state.error_preparacion = None
                pedir_desplazamiento("tarjeta_vista_previa")
            else:
                st.session_state.imagen_preparada = None
                st.session_state.error_preparacion = (
                    res_prep.error.mensaje_usuario
                    if res_prep.error
                    else "No se pudo procesar la imagen seleccionada."
                )
                pedir_desplazamiento("tarjeta_error_preparacion")

        # Mostrar error de preparación si ocurrió (por ejemplo, límite de 10 MB superado)
        if st.session_state.get("error_preparacion"):
            with st.container(border=True, key="tarjeta_error_preparacion"):
                st.error(f"❌ {st.session_state.error_preparacion}")
                if st.button("🔄 Probar con otra foto", key="btn_error_prep_otra"):
                    descartar_imagen_actual()
                    st.rerun()
                desplazar_si_corresponde("tarjeta_error_preparacion")
            return

        # Vista previa y acción de análisis
        if st.session_state.imagen_preparada is not None:
            with st.container(border=True, key="tarjeta_vista_previa"):
                col_prev_img, col_prev_accion = st.columns([1.2, 1], vertical_alignment="center")

                with col_prev_img:
                    st.image(
                        st.session_state.imagen_preparada.contenido,
                        caption="Foto lista para analizar",
                        use_container_width=True,
                    )
                    st.markdown(":green[**✅ Imagen preparada correctamente**]")
                    st.caption("Formato validado · Orientación revisada · Metadatos saneados · Lista para analizar con IA")

                with col_prev_accion:
                    st.markdown("### ¿Listo para descubrir los objetos?")
                    st.write(
                        "Analizaremos los elementos de tu foto para generar vocabulario, "
                        "pronunciación y oraciones de práctica en inglés."
                    )

                    st.caption("Al tocar ‘Analizar foto con IA’, HomeLens enviará la imagen a Google Gemini para identificar los objetos que aparecen en ella.")
                    if st.button("🔍 Analizar foto con IA", type="primary", use_container_width=True, key="btn_iniciar_analisis"):
                        _analizar_foto_preparada()

                    if st.button("🗑️ Elegir otra foto", use_container_width=True, key="btn_descartar_antes_analisis"):
                        descartar_imagen_actual()
                        st.rerun()
                desplazar_si_corresponde("tarjeta_vista_previa")

        # Error en el análisis con recuperación pedagógica
        if st.session_state.get("error_analisis"):
            with st.container(border=True, key="tarjeta_error_analisis"):
                st.error("❌ **No pudimos analizar la foto.**")
                st.write(
                    f"{st.session_state.error_analisis}\n\n"
                    "**Sugerencias para resolverlo:**\n"
                    "- Asegurate de que la foto tenga buena luz y no esté movida.\n"
                    "- Intentá capturar objetos cotidianos definidos (mesa, silla, taza, etc.).\n"
                    "- Verificá tu conexión a internet y volvé a intentarlo."
                )
                col_btn_reint, col_btn_otra = st.columns(2)
                with col_btn_reint:
                    st.caption("Al tocar ‘Reintentar análisis’, HomeLens volverá a enviar la imagen a Google Gemini para identificar los objetos que aparecen en ella.")
                    if st.button("🔄 Reintentar análisis", type="primary", use_container_width=True, key="btn_reintentar_analisis"):
                        _analizar_foto_preparada()
                with col_btn_otra:
                    if st.button("📷 Cambiar foto", use_container_width=True, key="btn_cambiar_foto_tras_error"):
                        descartar_imagen_actual()
                        st.rerun()
                desplazar_si_corresponde("tarjeta_error_analisis")
