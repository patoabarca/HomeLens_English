"""Sistema de diseño, paleta de colores y componentes visuales para HomeLens English.

Proporciona soporte completo para modo claro y modo oscuro,
inyección de CSS para navegación superior, tipografía legible,
fondos cálidos y acentos violeta, además de logotipos vectoriales adaptables.
"""

from __future__ import annotations
import streamlit as st


def obtener_logo_svg(tema: str = "claro", ancho: int = 210, alto: int = 48) -> str:
    """Genera el logotipo SVG vectorial de HomeLens English adaptado al tema.

    Args:
        tema: 'claro' u 'oscuro'.
        ancho: Ancho en píxeles.
        alto: Alto en píxeles.

    Returns:
        Cadena con el SVG optimizado.
    """
    es_oscuro = tema == "oscuro"
    color_texto_principal = "#F3F4F6" if es_oscuro else "#1E1B4B"
    color_violeta = "#A78BFA" if es_oscuro else "#7C3AED"
    color_violeta_sec = "#8B5CF6" if es_oscuro else "#6D28D9"
    color_subtexto = "#9CA3AF" if es_oscuro else "#6B7280"
    color_anillo = "#C4B5FD" if es_oscuro else "#DDD6FE"

    return f"""<svg width="{ancho}" height="{alto}" viewBox="0 0 240 52" fill="none" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="HomeLens English Logo">
        <defs>
            <linearGradient id="grad_lente_{tema}" x1="4" y1="4" x2="44" y2="44" gradientUnits="userSpaceOnUse">
                <stop stop-color="{color_violeta}" />
                <stop offset="1" stop-color="{color_violeta_sec}" />
            </linearGradient>
            <linearGradient id="grad_apertura_{tema}" x1="12" y1="12" x2="36" y2="36" gradientUnits="userSpaceOnUse">
                <stop stop-color="#F59E0B" />
                <stop offset="1" stop-color="{color_violeta}" />
            </linearGradient>
        </defs>
        <!-- Ícono Lente + Casa -->
        <g transform="translate(4, 3)">
            <!-- Aro exterior del lente -->
            <circle cx="23" cy="23" r="21" stroke="url(#grad_lente_{tema})" stroke-width="3" fill="none" opacity="0.9" />
            <circle cx="23" cy="23" r="17" fill="{color_anillo}" fill-opacity="{0.15 if es_oscuro else 0.25}" />
            <!-- Silueta estilizada de techo/casa dentro del lente -->
            <path d="M15 25L23 17L31 25" stroke="{color_violeta}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" />
            <path d="M17 24V30C17 30.5523 17.4477 31 18 31H28C28.5523 31 29 30.5523 29 30V24" stroke="{color_texto_principal}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" />
            <!-- Destello de enfoque / visor -->
            <circle cx="23" cy="25" r="2.5" fill="url(#grad_apertura_{tema})" />
            <!-- Marca de esquina de visor -->
            <path d="M38 12L44 6M44 6V11M44 6H39" stroke="{color_violeta}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" />
        </g>
        <!-- Logotipo tipográfico -->
        <text x="60" y="29" font-family="system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="22" font-weight="700" fill="{color_texto_principal}" letter-spacing="-0.5">
            Home<tspan fill="{color_violeta}" font-weight="800">Lens</tspan>
        </text>
        <rect x="175" y="14" width="58" height="18" rx="9" fill="{color_violeta}" fill-opacity="{0.22 if es_oscuro else 0.15}" />
        <text x="204" y="27" font-family="system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="10.5" font-weight="800" fill="{color_violeta}" text-anchor="middle" letter-spacing="1">
            ENGLISH
        </text>
        <text x="60" y="44" font-family="system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="10.5" font-weight="500" fill="{color_subtexto}" letter-spacing="0.2">
            Aprende inglés con fotos de tu casa
        </text>
    </svg>"""


def inyectar_estilos(tema: str = "claro") -> None:
    """Inyecta reglas CSS globales para el tema claro u oscuro, navegación y componentes."""
    es_oscuro = tema == "oscuro"

    # Paleta de variables CSS
    if es_oscuro:
        bg_app = "#12111A"
        bg_card = "#1B1926"
        bg_card_sec = "#232032"
        border_color = "#322E47"
        text_primary = "#F3F4F6"
        text_secondary = "#9CA3AF"
        violet_primary = "#8B5CF6"
        violet_hover = "#7C3AED"
        violet_light = "rgba(139, 92, 246, 0.18)"
        tag_bg = "rgba(139, 92, 246, 0.25)"
        shadow_card = "0 4px 16px rgba(0, 0, 0, 0.4)"
    else:
        bg_app = "#FBF9F5"  # Fondo cálido
        bg_card = "#FFFFFF"
        bg_card_sec = "#F6F3EE"
        border_color = "#E8E2D8"
        text_primary = "#1E1B4B"  # Índigo oscuro legible
        text_secondary = "#4B5563"
        violet_primary = "#7C3AED"  # Acento violeta
        violet_hover = "#6D28D9"
        violet_light = "rgba(124, 58, 237, 0.08)"
        tag_bg = "rgba(124, 58, 237, 0.12)"
        shadow_card = "0 4px 20px rgba(124, 58, 237, 0.06), 0 1px 3px rgba(0, 0, 0, 0.04)"

    css = f"""
    <style>
    /* 1. Fondo de la aplicación y tipografía */
    .stApp {{
        background-color: {bg_app} !important;
        color: {text_primary} !important;
        font-family: system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Inter', sans-serif !important;
    }}

    /* Ocultar elementos innecesarios de la interfaz de Streamlit */
    #MainMenu, footer, header {{
        visibility: hidden !important;
        height: 0 !important;
    }}
    div[data-testid="stToolbar"] {{
        display: none !important;
    }}
    div[data-testid="stDecoration"] {{
        display: none !important;
    }}

    /* Estilo del contenedor principal */
    .block-container {{
        padding-top: 1rem !important;
        padding-bottom: 3rem !important;
        max-width: 1200px !important;
    }}

    /* 2. Barra de Navegación Superior */
    .homelens-topbar {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 0.75rem 1.25rem;
        background-color: {bg_card};
        border: 1px solid {border_color};
        border-radius: 16px;
        box-shadow: {shadow_card};
        margin-bottom: 1.5rem;
        gap: 1rem;
        flex-wrap: wrap;
    }}

    /* Ocultar el selector de estado en pantalla de ingreso para vista limpia */
    div[data-testid="stRadio"]:has(input[value="Acceso / Ingreso"]) {{
        position: absolute !important;
        opacity: 0 !important;
        pointer-events: none !important;
        height: 0 !important;
        overflow: hidden !important;
    }}

    /* Selector de navegación horizontal transformado en píldoras */
    div[data-testid="stRadio"] > div[role="radiogroup"] {{
        display: flex !important;
        flex-direction: row !important;
        flex-wrap: wrap !important;
        gap: 0.5rem !important;
        align-items: center !important;
        justify-content: center !important;
        background-color: {bg_card_sec} !important;
        padding: 4px 6px !important;
        border-radius: 9999px !important;
        border: 1px solid {border_color} !important;
    }}

    div[data-testid="stRadio"] > div[role="radiogroup"] label {{
        margin: 0 !important;
        padding: 6px 16px !important;
        border-radius: 9999px !important;
        background: transparent !important;
        cursor: pointer !important;
        font-weight: 600 !important;
        font-size: 0.92rem !important;
        color: {text_secondary} !important;
        transition: all 0.2s ease !important;
        border: none !important;
    }}

    /* Ocultar el círculo del radio button */
    div[data-testid="stRadio"] > div[role="radiogroup"] label div[data-testid="stRadioButtonCustomDot"] {{
        display: none !important;
    }}
    div[data-testid="stRadio"] > div[role="radiogroup"] label input[type="radio"] {{
        display: none !important;
    }}

    /* Estado seleccionado de la píldora */
    div[data-testid="stRadio"] > div[role="radiogroup"] label:has(input:checked),
    div[data-testid="stRadio"] > div[role="radiogroup"] label[data-checked="true"] {{
        background-color: {violet_primary} !important;
        color: #FFFFFF !important;
        box-shadow: 0 2px 8px rgba(124, 58, 237, 0.35) !important;
    }}

    div[data-testid="stRadio"] > div[role="radiogroup"] label:hover:not(:has(input:checked)) {{
        color: {violet_primary} !important;
        background-color: {violet_light} !important;
    }}

    /* 3. Tarjetas Educativas y Contenedores */
    div[data-testid="stVerticalBlock"] > div:has(> div[data-testid="stVerticalBlockBorderWrapper"]),
    div[data-testid="stVerticalBlockBorderWrapper"] {{
        border-radius: 16px !important;
        border-color: {border_color} !important;
        background-color: {bg_card} !important;
        box-shadow: {shadow_card} !important;
        transition: transform 0.2s ease, box-shadow 0.2s ease !important;
    }}

    /* 4. Botones Principales y Secundarios */
    button[kind="primary"] {{
        background-color: {violet_primary} !important;
        border-color: {violet_primary} !important;
        color: #FFFFFF !important;
        font-weight: 600 !important;
        border-radius: 12px !important;
        padding: 0.55rem 1.25rem !important;
        box-shadow: 0 3px 10px rgba(124, 58, 237, 0.25) !important;
        transition: all 0.2s ease !important;
    }}

    button[kind="primary"]:hover {{
        background-color: {violet_hover} !important;
        border-color: {violet_hover} !important;
        box-shadow: 0 4px 14px rgba(124, 58, 237, 0.4) !important;
        transform: translateY(-1px) !important;
    }}

    button[kind="secondary"] {{
        border-radius: 12px !important;
        border-color: {border_color} !important;
        color: {text_primary} !important;
        font-weight: 500 !important;
        background-color: {bg_card} !important;
        transition: all 0.2s ease !important;
    }}

    button[kind="secondary"]:hover {{
        border-color: {violet_primary} !important;
        color: {violet_primary} !important;
        background-color: {violet_light} !important;
    }}

    /* 5. Uploader y límite 10 MB */
    div[data-testid="stFileUploader"] {{
        border-radius: 16px !important;
        border: 2px dashed {border_color} !important;
        padding: 1.25rem !important;
        background-color: {bg_card_sec} !important;
        text-align: center !important;
    }}
    /* Ocultar el texto por defecto de 200MB de Streamlit para no confundir al usuario */
    div[data-testid="stFileUploader"] small {{
        display: none !important;
    }}

    /* 6. Menú desplegable Popover */
    div[data-testid="stPopoverBody"] {{
        background-color: {bg_card} !important;
        border: 1px solid {border_color} !important;
        border-radius: 16px !important;
        box-shadow: {shadow_card} !important;
        padding: 1rem !important;
    }}

    /* 7. Adaptaciones para Dispositivos Móviles */
    @media (max-width: 768px) {{
        .block-container {{
            padding-left: 0.75rem !important;
            padding-right: 0.75rem !important;
        }}
        .homelens-topbar {{
            padding: 0.5rem 0.75rem !important;
            flex-direction: column !important;
            align-items: stretch !important;
        }}
        div[data-testid="stRadio"] > div[role="radiogroup"] {{
            width: 100% !important;
            display: grid !important;
            grid-template-columns: repeat(4, 1fr) !important;
            padding: 3px !important;
        }}
        div[data-testid="stRadio"] > div[role="radiogroup"] label {{
            padding: 6px 4px !important;
            font-size: 0.8rem !important;
            text-align: center !important;
            justify-content: center !important;
        }}
    }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)
