"""Componente de interfaz para el juego interactivo Find It (Partes 10 y 12).

Permite seleccionar un desafío de vocabulario, leer la consigna, subir o
capturar una fotografía, verificarla con Gemini, persistir el IntentoPractica
resultante de forma idempotente. Cuando en la foto hay además otros objetos, el
alumno primero señala cuál es el buscado y esa elección es la que se registra
(conservando INDETERMINABLE como estado propio
y permitiendo reintentar el guardado sin volver a llamar a Gemini) y consultar
los intentos anteriores para repasar.
"""

from __future__ import annotations
import html
import random
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from typing import Callable, Dict, List, Optional
from uuid import UUID, uuid4
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
import streamlit as st

from homelens.analisis import verificar_find_it
from homelens.config import Configuracion
from homelens.datos.repositorio import RepositorioHomeLens
from homelens.datos.supabase import RepositorioSupabase
from homelens.errores import Resultado
from homelens.exploracion import dibujar_recuadros
from homelens.imagenes import preparar_imagen
from homelens.modelos import (
    ContextoUsuario,
    DesafioFindIt,
    EstadoFindIt,
    ImagenPreparada,
    IntentoPractica,
    ObjetoEducativo,
    ResultadoIntento,
    TipoIntento,
    VerificacionFindIt,
)
from homelens.practicas import (
    construir_intento_find_it,
    obtener_desafios_find_it_disponibles,
)
from homelens.ui.desplazamiento import desplazar_si_corresponde, pedir_desplazamiento
from homelens.ui.estado import (
    inicializar_estado_sesion,
    limpiar_resultado_find_it,
)
from homelens.ui.tablero import mostrar_tablero
from homelens.ui.texto import _texto_literal_markdown

try:
    _TZ_ARGENTINA = ZoneInfo("America/Argentina/Buenos_Aires")
except ZoneInfoNotFoundError:
    _TZ_ARGENTINA = timezone(timedelta(hours=-3), name="ART")


def _formatear_fecha_find_it(fecha: datetime) -> str:
    """Formatea una fecha UTC en hora local de Argentina para repaso."""
    fecha_utc = fecha if fecha.tzinfo is not None else fecha.replace(tzinfo=timezone.utc)
    return fecha_utc.astimezone(_TZ_ARGENTINA).strftime("%d/%m/%Y — %H:%M ART")


def _obtener_repositorio_find_it(
    config: Configuracion,
    repositorio: Optional[RepositorioHomeLens] = None,
) -> RepositorioHomeLens:
    """Construye o reutiliza el repositorio de persistencia respetando aislamiento de sesión."""
    if repositorio is not None:
        return repositorio
    return RepositorioSupabase(
        supabase_url=config.supabase_url if config.tiene_supabase else None,
        anon_key=config.supabase_anon_key if config.tiene_supabase else None,
        almacen_demo=st.session_state.get("_exploraciones_demo"),
        almacen_intentos_demo=st.session_state.get("_intentos_demo"),
    )


def guardar_intento_actual_find_it(
    usuario: ContextoUsuario,
    repositorio: RepositorioHomeLens,
) -> bool:
    """Guarda de forma idempotente el intento activo de Find It conservando el mismo intento_id.

    Si el guardado falla, mantiene visible la verificación y el mismo `find_it_ultimo_intento`
    para poder reintentar el guardado sin volver a llamar a Gemini.
    """
    intento: Optional[IntentoPractica] = st.session_state.get("find_it_ultimo_intento")
    if intento is None:
        return False

    res_guardado = repositorio.guardar_intento(usuario, intento)
    if res_guardado.ok:
        st.session_state.find_it_intento_guardado = True
        st.session_state.find_it_error_guardado = None
        return True

    st.session_state.find_it_intento_guardado = False
    st.session_state.find_it_error_guardado = (
        res_guardado.error.mensaje_usuario
        if res_guardado.error
        else "No fue posible guardar el intento de Find It."
    )
    return False


def _reiniciar_intento_find_it() -> None:
    """Limpia la fotografía y el resultado actual conservando el desafío elegido."""
    st.session_state.find_it_imagen_bytes = None
    st.session_state.find_it_imagen_preparada = None
    limpiar_resultado_find_it()
    st.session_state.find_it_uploader_version = st.session_state.get("find_it_uploader_version", 0) + 1
    st.session_state.find_it_camera_version = st.session_state.get("find_it_camera_version", 0) + 1


_TABLERO = "tablero_find_it"


def _mezclar_opciones(verificacion: VerificacionFindIt) -> Optional[list[dict]]:
    """Recuadros entre los que elegir, en orden aleatorio. None si no hay nada que elegir."""
    if (
        verificacion.estado != EstadoFindIt.ENCONTRADO
        or verificacion.recuadro_encontrado is None
        or not verificacion.otros_recuadros
    ):
        return None
    opciones = [{"recuadro": verificacion.recuadro_encontrado, "correcto": True}]
    opciones += [{"recuadro": r, "correcto": False} for r in verificacion.otros_recuadros]
    random.shuffle(opciones)
    return opciones


def _elegir_recuadro_find_it(posicion: int) -> None:
    """Registra el primer recuadro elegido; el intento se guarda al volver a dibujar."""
    opciones = st.session_state.get("find_it_opciones")
    desafio = st.session_state.get("find_it_ultimo_desafio")
    verificacion = st.session_state.get("find_it_verificacion")
    usuario = st.session_state.get("usuario")
    if (
        not opciones or desafio is None or verificacion is None or usuario is None
        or st.session_state.get("find_it_eleccion") is not None
        or not 0 <= posicion < len(opciones)
    ):
        return
    st.session_state.find_it_eleccion = posicion
    intento = construir_intento_find_it(usuario=usuario, desafio=desafio, verificacion=verificacion)
    if not opciones[posicion]["correcto"]:
        intento = replace(intento, resultado=ResultadoIntento.INCORRECTO)
    st.session_state.find_it_ultimo_intento = intento
    pedir_desplazamiento("resultado_find_it")


def _al_tocar_recuadro_find_it() -> None:
    valor = getattr(st.session_state.get(_TABLERO), "elegido", None)
    if valor is not None:
        _elegir_recuadro_find_it(int(valor))


def _colorear_numeros(opciones: list[dict], eleccion: int) -> None:
    """Pinta el número correcto en verde y, si se eligió otro, ese en rojo, como en la foto."""
    correcta = next(n for n, o in enumerate(opciones) if o["correcto"])
    colores = {eleccion: "#B91C1C", correcta: "#15803D"}
    reglas = ""
    for posicion, color in colores.items():
        boton = f".stApp .st-key-numeros_find_it .st-key-btn_find_it_recuadro_{posicion} button"
        reglas += (
            f"{boton}{{background:{color} !important;border-color:{color} !important;opacity:1 !important}}"
            f"{boton} p{{color:#FFFFFF !important}}"
        )
    st.html(f"<style>{reglas}</style>")


def _renderizar_eleccion(imagen: ImagenPreparada, desafio: DesafioFindIt, opciones: list[dict]) -> None:
    """Foto con recuadros sin nombre para señalar cuál es el objeto buscado."""
    eleccion = st.session_state.get("find_it_eleccion")
    recuadros = []
    for posicion, opcion in enumerate(opciones):
        r = opcion["recuadro"]  # coordenadas de 0 a 1000
        if eleccion is None:
            estado = "libre"
        elif opcion["correcto"]:
            estado = "correcto"
        else:
            estado = "errado" if posicion == eleccion else "apagado"
        recuadros.append({
            "id": str(posicion),
            "numero": posicion + 1,
            "izquierda": r.xmin / 10,
            "arriba": r.ymin / 10,
            "ancho": (r.xmax - r.xmin) / 10,
            "alto": (r.ymax - r.ymin) / 10,
            "estado": estado,
            # El nombre viaja al navegador solo después de elegir
            "nombre": desafio.nombre_en if eleccion is not None and opcion["correcto"] else "",
        })

    with st.container(key="eleccion_find_it"):
        if eleccion is None:
            st.markdown(
                f"👆 **¿Cuál es «{_texto_literal_markdown(desafio.nombre_en)}»?** "
                "Tocá su recuadro en la foto o usá su número."
            )
        mostrar_tablero(imagen, recuadros, key=_TABLERO, al_elegir=_al_tocar_recuadro_find_it)
        with st.container(horizontal=True, horizontal_alignment="center", gap="small", key="numeros_find_it"):
            for posicion in range(len(opciones)):
                st.button(
                    f"{posicion + 1}",
                    key=f"btn_find_it_recuadro_{posicion}",
                    type="primary" if posicion == eleccion else "secondary",
                    disabled=eleccion is not None,
                    on_click=_elegir_recuadro_find_it,
                    args=(posicion,),
                )
        if eleccion is not None:
            _colorear_numeros(opciones, eleccion)
        desplazar_si_corresponde("eleccion_find_it")


def _renderizar_repaso_intentos_find_it(
    usuario: ContextoUsuario,
    desafios_disponibles: List[DesafioFindIt],
    repositorio: RepositorioHomeLens,
) -> None:
    """Consulta y presenta los resultados anteriores de Find It del usuario para repasar."""
    st.divider()
    st.subheader("📚 Repaso de Intentos Anteriores (Find It)")
    st.caption("Consulta tus búsquedas previas ordenadas de la más reciente a la más antigua.")

    res_intentos = repositorio.listar_intentos(usuario)
    if not res_intentos.ok:
        st.warning(
            f"⚠️ {_texto_literal_markdown(res_intentos.error.mensaje_usuario) if res_intentos.error else 'No se pudieron recuperar tus intentos anteriores.'}"
        )
        return

    todos_intentos = res_intentos.valor or []
    intentos_find_it = [it for it in todos_intentos if it.tipo == TipoIntento.FIND_IT]

    if not intentos_find_it:
        st.info("ℹ️ Aún no tienes intentos de Find It guardados para repasar.")
        return

    mapa_desafios: Dict[UUID, str] = {}
    mapa_objetos: Dict[UUID, str] = {}
    for d in desafios_disponibles:
        etiqueta = f"{d.nombre_en} ({d.nombre_es})"
        mapa_desafios[d.desafio_id] = etiqueta
        mapa_objetos[d.objeto_origen_id] = etiqueta

    res_vocab = repositorio.listar_vocabulario(usuario)
    if res_vocab.ok and res_vocab.valor:
        for obj in res_vocab.valor:
            if obj.objeto_id not in mapa_objetos:
                mapa_objetos[obj.objeto_id] = f"{obj.nombre_en} ({obj.nombre_es})"

    with st.expander(
        f"📖 Ver historial de intentos de Find It ({len(intentos_find_it)})",
        expanded=True,
    ):
        for n, it in enumerate(intentos_find_it):
            if it.resultado == ResultadoIntento.CORRECTO:
                icono = "🎉"
                etiqueta_res = "Encontrado"
            elif it.resultado == ResultadoIntento.INCORRECTO:
                icono = "🔎"
                etiqueta_res = "No encontrado"
            else:
                icono = "📷"
                etiqueta_res = "Indeterminable"

            fecha_str = _formatear_fecha_find_it(it.fecha)
            nombre_obj = None
            if it.desafio_id and it.desafio_id in mapa_desafios:
                nombre_obj = mapa_desafios[it.desafio_id]
            elif it.objeto_ids:
                for oid in it.objeto_ids:
                    if oid in mapa_objetos:
                        nombre_obj = mapa_objetos[oid]
                        break

            titulo_desafio = nombre_obj or "Desafío Find It"
            with st.container(border=True, key=f"tarjeta_intento_find_it_{n}"):
                st.markdown(f"{icono} **{etiqueta_res}** — *{_texto_literal_markdown(titulo_desafio)}* · 📅 `{fecha_str}`")


def renderizar_pantalla_find_it(
    config: Configuracion,
    verificar_fn: Optional[
        Callable[[ContextoUsuario, ImagenPreparada, DesafioFindIt, UUID], Resultado[VerificacionFindIt]]
    ] = None,
    repositorio: Optional[RepositorioHomeLens] = None,
) -> None:
    """Renderiza la pantalla de Desafíos Find It conectada a verificar_find_it y persistencia."""
    inicializar_estado_sesion()

    st.header("🎯 Desafíos Find It")
    st.caption("Encuentra objetos reales de tu entorno y verifica tu hallazgo con inteligencia artificial.")

    usuario: Optional[ContextoUsuario] = st.session_state.get("usuario")
    if usuario is None:
        st.warning("🔒 Inicia sesión para participar en los desafíos Find It.")
        return

    repo = _obtener_repositorio_find_it(config=config, repositorio=repositorio)

    desafios = obtener_desafios_find_it_disponibles(
        usuario=usuario,
        exploracion_actual=st.session_state.get("exploracion_actual"),
    )
    if not desafios:
        st.info("No hay desafíos disponibles en este momento.")
        return

    # 1. Selector de desafío (al cambiar de desafío, limpia el resultado anterior)
    mapa_por_etiqueta = {f"{d.nombre_en} ({d.nombre_es})": d for d in desafios}
    etiquetas_desafios = list(mapa_por_etiqueta.keys())
    desafio_id_previo = st.session_state.get("find_it_desafio_id")
    indice_inicial = 0
    if desafio_id_previo is not None:
        for idx, d in enumerate(desafios):
            if str(d.desafio_id) == str(desafio_id_previo):
                indice_inicial = idx
                break

    etiqueta_seleccionada: str = st.selectbox(
        "Elige un desafío:",
        options=etiquetas_desafios,
        index=indice_inicial,
        key="find_it_selector_desafio",
    )
    desafio_seleccionado = mapa_por_etiqueta[etiqueta_seleccionada]

    if str(desafio_seleccionado.desafio_id) != str(desafio_id_previo):
        st.session_state.find_it_desafio_id = str(desafio_seleccionado.desafio_id)
        limpiar_resultado_find_it()

    with st.container(key="consigna_find_it"):
        # 2. Consigna del desafío
        st.markdown(
            f"""
            <div class="hl-tutor-box">
                <div class="hl-tutor-tag">Consigna del desafío</div>
                <div style='font-size: 1.25em; font-weight: 700; margin-top: 4px;'>
                    Find: <span style='color: #0284C7;'>{html.escape(desafio_seleccionado.nombre_en)}</span>
                    <span style='font-size: 0.85em; font-weight: 500; opacity: 0.85;'>({html.escape(desafio_seleccionado.nombre_es)})</span>
                </div>
                <div style='font-size: 0.95em; margin-top: 6px; opacity: 0.9;'>
                    Busca este objeto a tu alrededor, toma o sube una fotografía clara y presiona <strong>Verificar Desafío</strong>.
                    Si aparece junto a otras cosas, vas a tener que señalar cuál es.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        desplazar_si_corresponde("consigna_find_it")

    # 3. Carga o captura de fotografía
    origen_sel = st.radio(
        "Método para enviar tu fotografía:",
        options=["Subir archivo (JPEG / PNG)", "Usar cámara web / móvil"],
        index=0 if st.session_state.get("find_it_origen_imagen", "archivo") == "archivo" else 1,
        horizontal=True,
        key="find_it_radio_origen",
    )
    nuevo_origen = "archivo" if "archivo" in origen_sel.lower() else "camara"
    st.session_state.find_it_origen_imagen = nuevo_origen

    bytes_capturados: Optional[bytes] = None
    uploader_key = f"find_it_uploader_{st.session_state.get('find_it_uploader_version', 0)}"
    camera_key = f"find_it_camera_{st.session_state.get('find_it_camera_version', 0)}"

    if nuevo_origen == "archivo":
        archivo = st.file_uploader(
            "Sube una fotografía del objeto buscado:",
            type=["jpg", "jpeg", "png"],
            key=uploader_key,
        )
        if archivo is not None:
            bytes_capturados = archivo.getvalue()
    else:
        foto = st.camera_input(
            "Toma una fotografía del objeto buscado:",
            key=camera_key,
        )
        if foto is not None:
            bytes_capturados = foto.getvalue()

    # Al cambiar de foto, limpiar resultado anterior y preparar la nueva imagen
    if bytes_capturados is not None and bytes_capturados != st.session_state.get("find_it_imagen_bytes"):
        limpiar_resultado_find_it()
        st.session_state.find_it_imagen_bytes = bytes_capturados
        res_prep = preparar_imagen(
            contenido=bytes_capturados,
            max_bytes=config.max_image_size_bytes,
            max_dimension_px=1280,
        )
        if res_prep.ok and res_prep.valor is not None:
            st.session_state.find_it_imagen_preparada = res_prep.valor
            st.session_state.find_it_error = None
        else:
            st.session_state.find_it_imagen_preparada = None
            st.session_state.find_it_error = (
                res_prep.error.mensaje_usuario if res_prep.error else "No se pudo preparar la imagen."
            )

    imagen_prep: Optional[ImagenPreparada] = st.session_state.get("find_it_imagen_preparada")

    # 4. Vista previa y botón de verificación
    opciones: Optional[list[dict]] = st.session_state.get("find_it_opciones")
    if imagen_prep is not None and opciones:
        _renderizar_eleccion(imagen_prep, desafio_seleccionado, opciones)
    elif imagen_prep is not None:
        visor_foto = st.empty()

        verificador = verificar_fn or verificar_find_it
        puede_verificar = bool(config.tiene_gemini or verificar_fn is not None)

        if not puede_verificar:
            st.warning("⚠️ El servicio Gemini no está configurado (`GEMINI_API_KEY`).")

        if verificar_fn is None:
            st.caption("Al tocar ‘Verificar Desafío’, HomeLens puede enviar la imagen a Google Gemini para comprobar si aparece el objeto buscado.")
        if st.button(
            "🔍 Verificar Desafío",
            type="primary",
            disabled=not puede_verificar,
            use_container_width=True,
            key="btn_verificar_find_it",
        ):
            verificacion_existente: Optional[VerificacionFindIt] = st.session_state.get("find_it_verificacion")
            intento_existente: Optional[IntentoPractica] = st.session_state.get("find_it_ultimo_intento")
            desafio_existente: Optional[DesafioFindIt] = st.session_state.get("find_it_ultimo_desafio")

            # Protección contra doble clic: si ya se verificó esta foto para este desafío,
            # reutilizar el mismo intento_id sin volver a llamar a Gemini.
            if (
                verificacion_existente is not None
                and intento_existente is not None
                and desafio_existente is not None
                and desafio_existente.desafio_id == desafio_seleccionado.desafio_id
            ):
                guardar_intento_actual_find_it(usuario, repo)
            else:
                with st.spinner("Verificando fotografía con Gemini..."):
                    res_verif = verificador(usuario, imagen_prep, desafio_seleccionado, uuid4())

                if res_verif.ok and res_verif.valor is not None:
                    st.session_state.find_it_verificacion = res_verif.valor
                    st.session_state.find_it_ultimo_desafio = desafio_seleccionado
                    st.session_state.find_it_error = None
                    opciones = _mezclar_opciones(res_verif.valor)
                    if opciones:
                        # El intento se registra recién cuando el alumno elige
                        st.session_state.find_it_opciones = opciones
                        st.session_state.find_it_eleccion = None
                        st.session_state.find_it_ultimo_intento = None
                        st.session_state.find_it_intento_guardado = False
                        pedir_desplazamiento("eleccion_find_it")
                        st.rerun()
                    st.session_state.find_it_ultimo_intento = construir_intento_find_it(
                        usuario=usuario,
                        desafio=desafio_seleccionado,
                        verificacion=res_verif.valor,
                    )
                    # Guardar inmediatamente al recibir el resultado porque la sesión conserva solo el último
                    guardar_intento_actual_find_it(usuario, repo)
                else:
                    st.session_state.find_it_verificacion = None
                    st.session_state.find_it_ultimo_intento = None
                    st.session_state.find_it_intento_guardado = False
                    st.session_state.find_it_error_guardado = None
                    st.session_state.find_it_error = (
                        res_verif.error.mensaje_usuario
                        if res_verif.error
                        else "No se pudo completar la verificación con Gemini."
                    )

            pedir_desplazamiento("resultado_find_it")

        # Renderizar la foto (con recuadro si fue encontrado) después de procesar el botón
        verificacion_actual: Optional[VerificacionFindIt] = st.session_state.get("find_it_verificacion")
        imagen_a_mostrar = imagen_prep.contenido
        if (
            verificacion_actual is not None
            and verificacion_actual.estado == EstadoFindIt.ENCONTRADO
            and verificacion_actual.recuadro_encontrado is not None
        ):
            obj_temp = ObjetoEducativo(
                objeto_id=desafio_seleccionado.objeto_origen_id,
                exploracion_id=desafio_seleccionado.desafio_id,
                nombre_en=desafio_seleccionado.nombre_en,
                nombre_es=desafio_seleccionado.nombre_es,
                recuadro=verificacion_actual.recuadro_encontrado,
                frase_en="",
                frase_es="",
            )
            imagen_a_mostrar = dibujar_recuadros(imagen_prep, [obj_temp])

        visor_foto.image(
            imagen_a_mostrar,
            caption=f"Fotografía para: {_texto_literal_markdown(desafio_seleccionado.nombre_en)}",
            width="content",
        )

    # 5. Presentación del resultado de los 3 estados, estado de guardado y botón Volver a intentar
    verificacion_actual = st.session_state.get("find_it_verificacion")
    error_actual = st.session_state.get("find_it_error")
    opciones = st.session_state.get("find_it_opciones")
    eleccion = st.session_state.get("find_it_eleccion")

    # La elección se guarda acá, una sola vez, mientras no haya fallado
    if (
        eleccion is not None
        and not st.session_state.get("find_it_intento_guardado", False)
        and not st.session_state.get("find_it_error_guardado")
    ):
        with st.spinner("Guardando el intento..."):
            guardar_intento_actual_find_it(usuario, repo)
    error_guardado = st.session_state.get("find_it_error_guardado")

    with st.container(key="resultado_find_it"):
        if error_actual:
            st.error(f"❌ {_texto_literal_markdown(error_actual)}")

        esperando_eleccion = bool(opciones) and eleccion is None
        if verificacion_actual is not None and not esperando_eleccion:
            if opciones and not opciones[eleccion]["correcto"]:
                correcto = next(n for n, o in enumerate(opciones, start=1) if o["correcto"])
                st.error(
                    f"❌ **Ese no es.** «{_texto_literal_markdown(desafio_seleccionado.nombre_en)}» "
                    f"está en el recuadro {correcto}, marcado en verde."
                )
            elif verificacion_actual.estado == EstadoFindIt.ENCONTRADO:
                st.success(f"🎉 **¡Encontrado!** {_texto_literal_markdown(verificacion_actual.mensaje)}")
            elif verificacion_actual.estado == EstadoFindIt.NO_ENCONTRADO:
                st.warning(f"🔎 **No encontrado:** {_texto_literal_markdown(verificacion_actual.mensaje)}")
            else:
                st.info(f"📷 **No se pudo determinar:** {_texto_literal_markdown(verificacion_actual.mensaje)}")

            if error_guardado:
                st.error(f"❌ No se pudo guardar este intento: {_texto_literal_markdown(error_guardado)}")
                if st.button(
                    "💾 Reintentar guardado del intento",
                    type="primary",
                    use_container_width=True,
                    key="btn_reintentar_guardado_find_it",
                ):
                    with st.spinner("Guardando el intento..."):
                        guardado = guardar_intento_actual_find_it(usuario, repo)
                    if guardado:
                        st.toast("✅ Intento de Find It guardado correctamente.")
                    pedir_desplazamiento("resultado_find_it")
                    st.rerun()
            elif st.session_state.get("find_it_intento_guardado", False):
                st.caption("💾 Intento guardado en tu historial de práctica.")

        if (
            verificacion_actual is not None
            or error_actual is not None
            or st.session_state.get("find_it_imagen_bytes") is not None
        ):
            if st.button(
                "🔄 Volver a intentar",
                use_container_width=True,
                key="btn_reintentar_find_it",
            ):
                _reiniciar_intento_find_it()
                pedir_desplazamiento("consigna_find_it")
                st.rerun()
        desplazar_si_corresponde("resultado_find_it")

    # 6. Repaso de resultados anteriores de Find It
    _renderizar_repaso_intentos_find_it(
        usuario=usuario,
        desafios_disponibles=desafios,
        repositorio=repo,
    )
