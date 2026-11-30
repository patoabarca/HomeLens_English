"""Portada de la aplicación: es lo primero que se ve al abrirla."""

from __future__ import annotations

import streamlit as st

from homelens.ui.fondo_portada import ALTO_MOSAICO, ANCHO_MOSAICO, FONDO_LILA, url_fondo_portada
from homelens.ui.tema import obtener_logo_svg

CREADORES = ("Patricia M. Abarca", "Lucas R. Centurión", "M. Victoria Magliano")


def _icono_app() -> str:
    """Recorta el isotipo (lente y casa) del logotipo de la app."""
    return obtener_logo_svg("claro", ancho=112, alto=112).replace('viewBox="0 0 240 52"', 'viewBox="1 0 52 52"')


def _estilos() -> str:
    # La app siempre arranca en tema claro, el único momento en que se ve la portada
    fondo = "#FFFFFF"
    borde = "#DDD6FE"
    texto = "#1E1B4B"
    texto_sec = "#4B5563"
    violeta = "#7C3AED"
    panel = "rgba(124, 58, 237, 0.05)"

    return f"""<style>
.block-container {{ padding-bottom: 0.5rem !important; }}
/* Fondo lila con objetos del hogar: el estilo solo existe mientras se ve la portada */
.stApp {{
    background-color: {FONDO_LILA} !important;
    background-image: url("{url_fondo_portada()}") !important;
    background-size: {ANCHO_MOSAICO}px {ALTO_MOSAICO}px !important;
}}
.stApp header[data-testid="stHeader"] {{ background: transparent !important; }}
/* La tarjeta es un contenedor de Streamlit para que el botón quede adentro */
.stApp .st-key-tarjeta_portada {{
    box-sizing: border-box;
    width: 100% !important;
    max-width: 760px !important;
    margin: 0 auto !important;
    padding: 44px 32px 28px !important;
    border: 2px solid {borde} !important;
    border-radius: 28px !important;
    background:
        radial-gradient(circle at 8% 0%, rgba(124, 58, 237, 0.14), transparent 42%),
        radial-gradient(circle at 95% 100%, rgba(245, 158, 11, 0.12), transparent 40%),
        {fondo} !important;
    box-shadow: 0 18px 50px rgba(76, 29, 149, 0.14) !important;
}}
.hl-portada {{ padding-bottom: 20px; text-align: center; }}
/* Marco con esquinas de visor, como el encuadre de una cámara */
.hl-portada-marca {{
    --esquina: linear-gradient({violeta}, {violeta});
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-wrap: wrap;
    gap: 18px;
    margin: 0 auto 18px;
    padding: 20px 38px;
    background:
        var(--esquina) left top / 28px 3px, var(--esquina) left top / 3px 28px,
        var(--esquina) right top / 28px 3px, var(--esquina) right top / 3px 28px,
        var(--esquina) left bottom / 28px 3px, var(--esquina) left bottom / 3px 28px,
        var(--esquina) right bottom / 28px 3px, var(--esquina) right bottom / 3px 28px;
    background-repeat: no-repeat;
}}
.hl-portada-marca svg {{ flex: none; }}
.hl-portada-nombre {{
    font-size: clamp(2.6rem, 7vw, 4.4rem);
    font-weight: 800;
    letter-spacing: -0.03em;
    line-height: 1;
    color: {texto} !important;
}}
.hl-portada-acento {{ color: {violeta} !important; }}
.hl-portada-english {{
    display: inline-block;
    margin-top: 8px;
    padding: 3px 18px;
    border-radius: 9999px;
    background: {panel};
    border: 1px solid {borde};
    font-size: 0.95rem;
    font-weight: 800;
    letter-spacing: 0.42em;
    text-indent: 0.42em;
    color: {violeta} !important;
}}
.hl-portada-lema {{ font-size: 1.15rem; color: {texto_sec} !important; }}
.hl-portada-lema::after {{
    content: "";
    display: block;
    width: 72px;
    height: 4px;
    margin: 18px auto 0;
    border-radius: 4px;
    background: linear-gradient(90deg, #7C3AED, #F59E0B);
}}
.hl-portada-creadores {{
    margin-top: 24px;
    padding: 16px 20px 18px;
    border-radius: 16px;
    background: {panel};
    border: 1px solid {borde};
}}
.hl-portada-rol {{
    margin-bottom: 8px;
    font-size: 0.8rem;
    font-weight: 800;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: {violeta} !important;
}}
.hl-portada-nombres {{ display: flex; flex-wrap: wrap; justify-content: center; align-items: center; gap: 6px 16px; }}
.hl-portada-persona {{ font-size: 1.04rem; font-weight: 600; color: {texto} !important; }}
.hl-portada-punto {{ width: 8px; height: 8px; border-radius: 50%; background: {violeta}; flex: none; }}
@media (max-width: 640px) {{
    .stApp .st-key-tarjeta_portada {{ padding: 28px 14px 20px !important; }}
    .hl-portada-nombres {{ flex-direction: column; }}
}}
</style>"""


def _cb_comenzar() -> None:
    st.session_state.portada_vista = True


def renderizar_portada() -> None:
    """Muestra la portada y el botón que da paso a la aplicación."""
    separador = '<div class="hl-portada-punto" aria-hidden="true"></div>'
    nombres = separador.join(f'<div class="hl-portada-persona">{persona}</div>' for persona in CREADORES)
    # Sin líneas en blanco: Markdown cortaría el bloque HTML
    html_portada = "".join((
        '<div class="hl-portada">',
        '<div class="hl-portada-marca">',
        _icono_app(),
        '<div>',
        '<div class="hl-portada-nombre">Home<span class="hl-portada-acento">Lens</span></div>',
        '<div class="hl-portada-english">ENGLISH</div>',
        '</div>',
        '</div>',
        '<div class="hl-portada-lema">Aprendé inglés con fotos de tu casa</div>',
        '<div class="hl-portada-creadores">',
        '<div class="hl-portada-rol">Creadores de la app</div>',
        f'<div class="hl-portada-nombres">{nombres}</div>',
        '</div>',
        '</div>',
    ))
    html_portada = "\n".join(linea.strip() for linea in html_portada.splitlines() if linea.strip())
    with st.container(key="tarjeta_portada"):
        st.markdown(_estilos() + "\n" + html_portada, unsafe_allow_html=True)

        _, col_boton, _ = st.columns([1, 1, 1])
        with col_boton:
            st.button(
                "🚀 Comenzar",
                type="primary",
                use_container_width=True,
                key="btn_portada_comenzar",
                on_click=_cb_comenzar,
            )
