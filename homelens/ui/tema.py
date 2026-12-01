"""Sistema de diseño, paleta de colores y componentes visuales para HomeLens English.

Proporciona soporte completo para modo claro y modo oscuro,
inyección de CSS para navegación superior, tipografía legible con contraste
accesible garantizado (WCAG AA), fondos cálidos y acentos violeta, además
de logotipos vectoriales adaptables y selectores que no se cortan.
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
    color_texto_principal = "#F9FAFB" if es_oscuro else "#1E1B4B"
    color_violeta = "#A78BFA" if es_oscuro else "#7C3AED"
    color_violeta_sec = "#8B5CF6" if es_oscuro else "#6D28D9"
    color_subtexto = "#D1D5DB" if es_oscuro else "#6B7280"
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

    # Paleta de variables CSS con contraste WCAG AA verificado
    if es_oscuro:
        bg_app = "#12111A"
        bg_card = "#1B1926"
        bg_card_sec = "#232032"
        border_color = "#322E47"
        border_subtle = "#3E3A57"
        text_primary = "#F9FAFB"    # Blanco puro brillante (legible sobre fondo oscuro)
        text_secondary = "#D1D5DB"  # Gris claro legible
        text_muted = "#9CA3AF"      # Gris medio con buen contraste
        violet_primary = "#8B5CF6"
        violet_hover = "#A78BFA"
        violet_light = "rgba(139, 92, 246, 0.22)"
        tag_bg = "rgba(139, 92, 246, 0.25)"
        tag_text = "#C4B5FD"
        shadow_card = "0 4px 16px rgba(0, 0, 0, 0.5)"
        blue_box_bg = "rgba(59, 130, 246, 0.15)"
        blue_box_border = "#60A5FA"
        blue_box_tag = "#93C5FD"
    else:
        bg_app = "#FBF9F5"          # Fondo cálido
        bg_card = "#FFFFFF"
        bg_card_sec = "#F6F3EE"
        border_color = "#D1C9BC"    # Borde definido y visible
        border_subtle = "#DDD6FE"
        text_primary = "#1E1B4B"    # Índigo muy oscuro (alto contraste sobre fondos claros)
        text_secondary = "#374151"  # Gris carbón oscuro
        text_muted = "#6B7280"      # Gris legible
        violet_primary = "#7C3AED"  # Acento violeta
        violet_hover = "#6D28D9"
        violet_light = "rgba(124, 58, 237, 0.08)"
        tag_bg = "rgba(124, 58, 237, 0.12)"
        tag_text = "#6D28D9"
        shadow_card = "0 4px 20px rgba(124, 58, 237, 0.06), 0 1px 3px rgba(0, 0, 0, 0.04)"
        blue_box_bg = "rgba(37, 99, 235, 0.07)"
        blue_box_border = "#2563EB"
        blue_box_tag = "#1D4ED8"

    # El tema base de Streamlit es claro: en modo oscuro hay que repintar sus widgets nativos
    css_widgets_oscuros = ""
    if es_oscuro:
        css_widgets_oscuros = f"""
    section[data-testid="stFileUploaderDropzone"],
    div[data-testid="stSelectbox"] div[role="group"],
    div[data-testid="stDateInput"] div[role="group"],
    div[data-testid="stTextInputRootElement"],
    div[data-testid="stTextInputRootElement"] input,
    div:has(> div[data-testid="stSelectboxVirtualDropdown"]),
    div[data-testid="stSelectboxVirtualDropdown"],
    div[data-testid="stSelectboxVirtualDropdown"] div[role="listbox"] {{
        background-color: {bg_card_sec} !important;
        border-color: {border_subtle} !important;
    }}
    section[data-testid="stFileUploaderDropzone"] span,
    div[data-testid="stSelectbox"] input,
    div[data-testid="stSelectbox"] button,
    div[data-testid="stDateInput"] div[role="group"] *,
    div[data-testid="stTextInputRootElement"] input,
    div[data-testid="stSelectboxVirtualDropdown"] [role="option"],
    div[data-testid="stSelectboxVirtualDropdown"] [role="option"] * {{
        color: {text_primary} !important;
        -webkit-text-fill-color: {text_primary} !important;
    }}
    div[data-testid="stTextInputRootElement"] input::placeholder {{
        color: {text_muted} !important;
        -webkit-text-fill-color: {text_muted} !important;
    }}
    div[data-testid="stSelectboxVirtualDropdown"] [role="option"]:hover,
    div[data-testid="stSelectboxVirtualDropdown"] [role="option"][data-focused="true"] {{
        background-color: {violet_light} !important;
    }}
"""

    # En oscuro el borde base casi no se distingue del fondo de la tarjeta
    borde_tarjeta = "#4A4568" if es_oscuro else border_color

    css = f"""
    <style>
    /* =========================================================
       1. Fondo General y Contraste de Textos
       ========================================================= */
    .stApp {{
        background-color: {bg_app} !important;
        color: {text_primary} !important;
        font-family: system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Inter', sans-serif !important;
    }}

    /* Texto base con alto contraste. :where() mantiene baja la prioridad para que
       botones, etiquetas propias (hl-*) y colores en línea puedan imponerse. */
    .stApp :where(p, label, li, span:not([class^="hl-"]):not([style*="color"])) {{
        color: {text_primary} !important;
    }}

    .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6,
    .stApp div[data-testid="stMarkdownContainer"] h1,
    .stApp div[data-testid="stMarkdownContainer"] h2,
    .stApp div[data-testid="stMarkdownContainer"] h3,
    .stApp div[data-testid="stMarkdownContainer"] h4 {{
        color: {text_primary} !important;
    }}

    .stApp small,
    .stApp .stCaption,
    .stApp div[data-testid="stCaptionContainer"],
    .stApp div[data-testid="stCaptionContainer"] p,
    .stApp div[data-testid="stCaptionContainer"] span {{
        color: {text_secondary} !important;
    }}

    /* Frases de ejemplo y citas blockquote */
    .stApp blockquote,
    .stApp div[data-testid="stMarkdownContainer"] blockquote {{
        background-color: {bg_card_sec} !important;
        border-left: 4px solid {violet_primary} !important;
        padding: 10px 16px !important;
        border-radius: 8px !important;
        margin: 8px 0 !important;
        opacity: 1 !important;
    }}
    .stApp blockquote p,
    .stApp blockquote em,
    .stApp div[data-testid="stMarkdownContainer"] blockquote p,
    .stApp div[data-testid="stMarkdownContainer"] blockquote em {{
        color: {text_primary} !important;
    }}

    /* Ocultar elementos innecesarios de Streamlit */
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

    .block-container {{
        padding-top: 1rem !important;
        padding-bottom: 3rem !important;
        max-width: 1200px !important;
    }}

    /* =========================================================
       2. Barra de Navegación Superior (Píldoras)
       ========================================================= */
    .st-key-radio_acceso {{
        display: none !important;
    }}

    div[data-testid="stRadio"] > div[role="radiogroup"] {{
        display: flex !important;
        flex-direction: row !important;
        flex-wrap: wrap !important;
        gap: 0.4rem !important;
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

    div[data-testid="stRadio"] > div[role="radiogroup"] label div[data-testid="stRadioButtonCustomDot"],
    div[data-testid="stRadio"] > div[role="radiogroup"] label input[type="radio"] {{
        display: none !important;
    }}

    div[data-testid="stRadio"] > div[role="radiogroup"] label:has(input:checked),
    div[data-testid="stRadio"] > div[role="radiogroup"] label[data-checked="true"] {{
        background-color: {violet_primary} !important;
        color: #FFFFFF !important;
        box-shadow: 0 2px 8px rgba(124, 58, 237, 0.35) !important;
    }}
    div[data-testid="stRadio"] > div[role="radiogroup"] label:has(input:checked) p,
    div[data-testid="stRadio"] > div[role="radiogroup"] label[data-checked="true"] p,
    div[data-testid="stRadio"] > div[role="radiogroup"] label:has(input:checked) span,
    div[data-testid="stRadio"] > div[role="radiogroup"] label[data-checked="true"] span {{
        color: #FFFFFF !important;
    }}

    div[data-testid="stRadio"] > div[role="radiogroup"] label:hover:not(:has(input:checked)) {{
        color: {violet_primary} !important;
        background-color: {violet_light} !important;
    }}

    /* Botones de navegación superior (una sola línea, estilo píldora uniforme) */
    div[data-testid="stHorizontalBlock"]:has([class*="st-key-btn_nav_item_"]) {{
        flex-wrap: nowrap !important;
        gap: 6px !important;
        align-items: center !important;
    }}
    div[data-testid="stHorizontalBlock"]:has([class*="st-key-btn_nav_item_"]) > div[data-testid="stColumn"] {{
        min-width: 0 !important;
    }}
    .stApp [class*="st-key-btn_nav_item_"] button {{
        border-radius: 9999px !important;
        padding: 8px 12px !important;
        font-weight: 700 !important;
        font-size: 0.92rem !important;
        white-space: nowrap !important;
        transition: all 0.2s ease !important;
    }}

    /* =========================================================
       3. Selector de Objetos y Controles Segmentados (NO se cortan)
       ========================================================= */
    div[data-testid="stButtonGroup"],
    div[data-testid="stSegmentedControl"],
    div[data-testid="stPills"] {{
        width: 100% !important;
        max-width: 100% !important;
        overflow: visible !important;
    }}

    div[data-testid="stButtonGroup"] > div,
    div[data-baseweb="button-group"],
    div[data-testid="stSegmentedControl"] > div,
    div[data-testid="stPills"] > div {{
        display: flex !important;
        flex-direction: row !important;
        flex-wrap: wrap !important;
        gap: 6px !important;
        background-color: {bg_card_sec} !important;
        border: 1px solid {border_color} !important;
        border-radius: 12px !important;
        padding: 5px !important;
        overflow: visible !important;
        width: 100% !important;
    }}

    div[data-testid="stButtonGroup"] button,
    button[data-testid="stBaseButton-segmented_control"],
    button[data-testid="stBaseButton-segmented_controlActive"],
    div[data-testid="stSegmentedControl"] button,
    div[data-testid="stPills"] button {{
        white-space: normal !important;
        height: auto !important;
        min-height: 38px !important;
        padding: 6px 14px !important;
        border-radius: 8px !important;
        background-color: {bg_card} !important;
        border: 1px solid {border_color} !important;
        color: {text_primary} !important;
        font-weight: 600 !important;
        font-size: 0.9rem !important;
        line-height: 1.35 !important;
        transition: all 0.18s ease !important;
        margin: 2px !important;
        box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05) !important;
    }}

    div[data-testid="stButtonGroup"] button p,
    div[data-testid="stButtonGroup"] button span,
    button[data-testid="stBaseButton-segmented_control"] p,
    button[data-testid="stBaseButton-segmented_control"] span,
    div[data-testid="stSegmentedControl"] button p,
    div[data-testid="stSegmentedControl"] button span,
    div[data-testid="stPills"] button p,
    div[data-testid="stPills"] button span {{
        color: {text_primary} !important;
    }}

    div[data-testid="stButtonGroup"] button:hover,
    button[data-testid="stBaseButton-segmented_control"]:hover,
    div[data-testid="stSegmentedControl"] button:hover,
    div[data-testid="stPills"] button:hover {{
        background-color: {violet_light} !important;
        border-color: {violet_primary} !important;
        color: {violet_primary} !important;
    }}
    div[data-testid="stButtonGroup"] button:hover p,
    button[data-testid="stBaseButton-segmented_control"]:hover p,
    div[data-testid="stSegmentedControl"] button:hover p,
    div[data-testid="stPills"] button:hover p {{
        color: {violet_primary} !important;
    }}

    div[data-testid="stButtonGroup"] button[aria-checked="true"],
    div[data-testid="stButtonGroup"] button[aria-selected="true"],
    div[data-testid="stButtonGroup"] button[data-checked="true"],
    button[data-testid="stBaseButton-segmented_controlActive"],
    div[data-testid="stSegmentedControl"] button[aria-selected="true"],
    div[data-testid="stSegmentedControl"] button[data-checked="true"],
    div[data-testid="stPills"] button[aria-selected="true"],
    div[data-testid="stPills"] button[data-checked="true"] {{
        background-color: {violet_primary} !important;
        border-color: {violet_primary} !important;
        color: #FFFFFF !important;
        font-weight: 700 !important;
        box-shadow: 0 2px 8px rgba(124, 58, 237, 0.35) !important;
    }}
    div[data-testid="stButtonGroup"] button[aria-checked="true"] p,
    div[data-testid="stButtonGroup"] button[aria-checked="true"] span,
    div[data-testid="stButtonGroup"] button[aria-selected="true"] p,
    div[data-testid="stButtonGroup"] button[data-checked="true"] p,
    div[data-testid="stButtonGroup"] button[aria-selected="true"] span,
    div[data-testid="stButtonGroup"] button[data-checked="true"] span,
    button[data-testid="stBaseButton-segmented_controlActive"] p,
    button[data-testid="stBaseButton-segmented_controlActive"] span,
    div[data-testid="stSegmentedControl"] button[aria-selected="true"] p,
    div[data-testid="stSegmentedControl"] button[data-checked="true"] p,
    div[data-testid="stSegmentedControl"] button[aria-selected="true"] span,
    div[data-testid="stSegmentedControl"] button[data-checked="true"] span,
    div[data-testid="stPills"] button[aria-selected="true"] p,
    div[data-testid="stPills"] button[data-checked="true"] p {{
        color: #FFFFFF !important;
    }}

    /* Selector de objetos compacto: debe entrar junto a la foto y la tarjeta */
    .stApp [class*="st-key-selector_objeto_activo"] div[data-testid="stButtonGroup"] button {{
        min-height: 32px !important;
        padding: 3px 10px !important;
        margin: 0 !important;
        font-size: 0.84rem !important;
    }}
    .stApp [class*="st-key-selector_objeto_activo"] div[data-testid="stButtonGroup"] button p {{
        font-size: 0.84rem !important;
    }}

    /* Toggles (interruptores) con texto completo y legible */
    div[data-testid="stToggle"] {{
        width: fit-content !important;
        max-width: 100% !important;
        overflow: visible !important;
    }}
    div[data-testid="stToggle"] label {{
        display: flex !important;
        align-items: center !important;
        overflow: visible !important;
        max-width: 100% !important;
    }}
    div[data-testid="stToggle"] label p,
    div[data-testid="stToggle"] label span {{
        white-space: nowrap !important;
        overflow: visible !important;
        text-overflow: clip !important;
        font-weight: 600 !important;
        color: {text_primary} !important;
    }}

    /* =========================================================
       4. Tarjetas Educativas, Contenedores y Métricas
       ========================================================= */
    /* Las tarjetas se identifican por su key (st.container(key="tarjeta_...")) */
    div[class*="st-key-tarjeta_"] {{
        border: 2px solid {borde_tarjeta} !important;
        border-radius: 18px !important;
        background-color: {bg_card} !important;
        box-shadow: {shadow_card} !important;
        transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease !important;
    }}

    div[data-testid="stMetric"] {{
        background-color: {bg_card} !important;
        border: 1px solid {border_color} !important;
        border-radius: 12px !important;
        padding: 12px 16px !important;
    }}
    div[data-testid="stMetricLabel"] p,
    div[data-testid="stMetricLabel"] span {{
        color: {text_secondary} !important;
        font-weight: 600 !important;
    }}
    div[data-testid="stMetricValue"] div {{
        color: {violet_primary} !important;
        font-weight: 800 !important;
    }}

    /* Pestañas (Tabs) */
    div[data-testid="stTabs"] button[role="tab"] {{
        color: {text_secondary} !important;
        font-weight: 600 !important;
        border-bottom: 2px solid transparent !important;
        background: transparent !important;
        padding: 8px 16px !important;
    }}
    div[data-testid="stTabs"] button[role="tab"] p {{
        color: inherit !important;
    }}
    div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {{
        color: {violet_primary} !important;
        border-bottom: 2px solid {violet_primary} !important;
        font-weight: 700 !important;
    }}
    div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] p {{
        color: {violet_primary} !important;
    }}

    /* Expanders */
    div[data-testid="stExpander"] details {{
        background-color: {bg_card} !important;
        border: 1px solid {border_color} !important;
        border-radius: 12px !important;
    }}
    div[data-testid="stExpander"] details summary {{
        color: {text_primary} !important;
        font-weight: 600 !important;
    }}
    div[data-testid="stExpander"] details summary p,
    div[data-testid="stExpander"] details summary span {{
        color: {text_primary} !important;
    }}
    div[data-testid="stExpander"] details summary:hover {{
        color: {violet_primary} !important;
    }}
    div[data-testid="stExpander"] details div[data-testid="stExpanderDetails"] {{
        color: {text_primary} !important;
    }}

    /* =========================================================
       5. Botones Principales y Secundarios
       ========================================================= */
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
    button[kind="primary"] p,
    button[kind="primary"] span {{
        color: #FFFFFF !important;
    }}

    button[kind="primary"]:hover {{
        background-color: {violet_hover} !important;
        border-color: {violet_hover} !important;
        box-shadow: 0 4px 14px rgba(124, 58, 237, 0.4) !important;
        transform: translateY(-1px) !important;
    }}

    button[kind="secondary"] {{
        border-radius: 12px !important;
        border: 1px solid {border_color} !important;
        color: {text_primary} !important;
        font-weight: 600 !important;
        background-color: {bg_card} !important;
        transition: all 0.2s ease !important;
    }}
    button[kind="secondary"] p,
    button[kind="secondary"] span {{
        color: {text_primary} !important;
    }}

    button[kind="secondary"]:hover {{
        border-color: {violet_primary} !important;
        color: {violet_primary} !important;
        background-color: {violet_light} !important;
    }}
    button[kind="secondary"]:hover p,
    button[kind="secondary"]:hover span {{
        color: {violet_primary} !important;
    }}

    /* Números para elegir el recuadro en Find It: círculos iguales */
    .stApp .st-key-numeros_find_it button {{
        width: 3.25rem !important;
        min-width: 3.25rem !important;
        height: 3.25rem !important;
        min-height: 3.25rem !important;
        padding: 0 !important;
        border-radius: 50% !important;
        border: 2px solid {violet_primary} !important;
        box-shadow: 0 3px 10px rgba(124, 58, 237, 0.22) !important;
    }}
    .stApp .st-key-numeros_find_it button p {{
        font-size: 1.25rem !important;
        font-weight: 800 !important;
        line-height: 1 !important;
    }}

    /* Botones primarios y enlaces primarios: texto blanco sobre violeta (WCAG AA) */
    .stApp button[kind="primary"],
    .stApp a[kind="primary"] {{
        background-color: #7C3AED !important;
        border-color: #7C3AED !important;
    }}
    .stApp button[kind="primary"]:hover,
    .stApp a[kind="primary"]:hover {{
        background-color: #6D28D9 !important;
        border-color: #6D28D9 !important;
    }}
    .stApp a[kind="primary"],
    .stApp a[kind="primary"] p,
    .stApp a[kind="primary"] span {{
        color: #FFFFFF !important;
    }}
    .stApp button:disabled {{
        opacity: 0.45 !important;
        cursor: not-allowed !important;
        box-shadow: none !important;
        transform: none !important;
    }}
{css_widgets_oscuros}
    /* =========================================================
       6. Componentes Custom: Tarjetas, Badges, Tutor y Progreso
       ========================================================= */
    .hl-badge-enfocado {{
        background-color: {violet_light} !important;
        color: {violet_primary} !important;
        font-weight: 700 !important;
        border: 1px solid {violet_primary} !important;
        padding: 3px 9px !important;
        border-radius: 6px !important;
        font-size: 0.8rem !important;
        display: inline-block !important;
        margin-bottom: 6px !important;
        letter-spacing: 0.04em !important;
    }}

    .hl-card-num {{
        color: {text_muted} !important;
        font-size: 0.85em !important;
        font-weight: 700 !important;
        letter-spacing: 0.05em !important;
        text-transform: uppercase !important;
    }}

    .hl-card-word {{
        color: {text_primary} !important;
        font-size: 1.4em !important;
        font-weight: 800 !important;
    }}

    .hl-card-trans {{
        color: {text_secondary} !important;
        font-size: 1.15em !important;
        font-weight: 600 !important;
    }}

    .hl-card-sep {{
        color: {border_color} !important;
        margin: 0 6px !important;
        font-weight: 400 !important;
    }}

    .hl-badge-en {{
        background-color: #1D4ED8 !important;
        color: #FFFFFF !important;
        font-size: 0.65em !important;
        font-weight: 700 !important;
        padding: 2px 7px !important;
        border-radius: 4px !important;
        letter-spacing: 0.05em !important;
        vertical-align: 2px !important;
        margin-right: 6px !important;
        display: inline-block !important;
    }}

    .hl-badge-es {{
        background-color: #475569 !important;
        color: #FFFFFF !important;
        font-size: 0.65em !important;
        font-weight: 700 !important;
        padding: 2px 7px !important;
        border-radius: 4px !important;
        letter-spacing: 0.05em !important;
        vertical-align: 2px !important;
        margin-right: 6px !important;
        display: inline-block !important;
    }}

    .hl-tag-violet {{
        background-color: {tag_bg} !important;
        color: {tag_text} !important;
        font-weight: 600 !important;
        padding: 4px 10px !important;
        border-radius: 9999px !important;
        margin-right: 6px !important;
        font-size: 0.88rem !important;
        display: inline-block !important;
        border: 1px solid {violet_light} !important;
    }}

    /* Cuadro de Agente Tutor */
    .hl-tutor-box {{
        background-color: {blue_box_bg} !important;
        border-left: 4px solid {blue_box_border} !important;
        padding: 12px 16px !important;
        border-radius: 8px !important;
        margin: 8px 0 12px 0 !important;
    }}
    .hl-tutor-tag {{
        font-size: 0.82rem !important;
        font-weight: 700 !important;
        color: {blue_box_tag} !important;
        text-transform: uppercase !important;
        letter-spacing: 0.04em !important;
    }}
    .hl-tutor-consigna {{
        font-size: 1.08rem !important;
        font-weight: 600 !important;
        color: {text_primary} !important;
        margin-top: 4px !important;
    }}

    /* Tarjetas de vocabulario en pantalla Progreso */
    .hl-vocab-card {{
        border: 1px solid {border_color} !important;
        border-radius: 10px !important;
        padding: 12px 14px !important;
        margin-bottom: 10px !important;
        display: flex !important;
        flex-wrap: wrap !important;
        align-items: center !important;
        justify-content: space-between !important;
        gap: 8px 14px !important;
        background-color: {bg_card} !important;
    }}
    .hl-vocab-en {{
        font-size: 1.08rem !important;
        font-weight: 700 !important;
        color: {text_primary} !important;
    }}
    .hl-vocab-es {{
        font-size: 1.0rem !important;
        color: {text_secondary} !important;
    }}
    .hl-badge-practicada {{
        background-color: {"#DCFCE7" if not es_oscuro else "rgba(34, 197, 94, 0.22)"} !important;
        color: {"#166534" if not es_oscuro else "#86EFAC"} !important;
    }}
    .hl-badge-explorada {{
        background-color: {"#E0F2FE" if not es_oscuro else "rgba(56, 189, 248, 0.22)"} !important;
        color: {"#075985" if not es_oscuro else "#BAE6FD"} !important;
    }}
    .hl-progreso-fecha {{
        font-size: 0.82rem !important;
        color: {text_muted} !important;
    }}

    /* =========================================================
       7. Uploader y Menú Popover
       ========================================================= */
    div[data-testid="stFileUploader"] {{
        border-radius: 16px !important;
        border: 2px dashed {border_color} !important;
        padding: 1.25rem !important;
        background-color: {bg_card_sec} !important;
        text-align: center !important;
    }}
    div[data-testid="stFileUploader"] small {{
        display: none !important;
    }}
    div[data-testid="stFileUploader"] p,
    div[data-testid="stFileUploader"] span {{
        color: {text_primary} !important;
    }}

    div[data-testid="stPopoverBody"] {{
        background-color: {bg_card} !important;
        border: 1px solid {border_color} !important;
        border-radius: 16px !important;
        box-shadow: {shadow_card} !important;
        padding: 1rem !important;
    }}

    /* El menú emergente se dibuja fuera de .stApp: necesita su propio color de texto */
    div[data-testid="stPopoverBody"] :where(p, span, strong, li, a) {{
        color: {text_primary} !important;
    }}

    /* Historial de intentos: plegado, pero fácil de encontrar */
    .st-key-historial_cuestionario div[data-testid="stExpander"] details {{
        border: 2px solid {violet_primary} !important;
        background-color: {bg_card} !important;
    }}
    .st-key-historial_cuestionario details summary {{
        background-color: {violet_light} !important;
    }}
    .st-key-historial_cuestionario details summary p {{
        font-size: 1.05rem !important;
    }}

    /* En dos columnas, ambas cabeceras miden lo mismo para alinear foto y tarjeta */
    @media (min-width: 641px) {{
        .st-key-cabecera_foto,
        .st-key-cabecera_tarjetas {{
            min-height: 128px !important;
            justify-content: flex-end !important;
        }}
    }}

    /* =========================================================
       8. Adaptaciones para Dispositivos Móviles
       ========================================================= */
    @media (max-width: 768px) {{
        .block-container {{
            padding-left: 0.75rem !important;
            padding-right: 0.75rem !important;
        }}
        .stApp [class*="st-key-btn_nav_item_"] button {{
            padding: 6px 2px !important;
            line-height: 1.2 !important;
            min-height: 64px !important;
            border-radius: 16px !important;
        }}
        .stApp [class*="st-key-btn_nav_item_"] button * {{
            white-space: normal !important;
            overflow: visible !important;
            text-overflow: clip !important;
            text-align: center !important;
        }}
        .stApp [class*="st-key-btn_nav_item_"] button p {{
            font-size: 0.72rem !important;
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
        /* Respuestas del cuestionario: una por renglón, para tocarlas con comodidad */
        .st-key-pregunta_cuestionario div[data-testid="stRadio"] > div[role="radiogroup"] {{
            display: flex !important;
            flex-direction: column !important;
            align-items: stretch !important;
            border-radius: 18px !important;
        }}
        .st-key-pregunta_cuestionario div[data-testid="stRadio"] > div[role="radiogroup"] label {{
            width: 100% !important;
            padding: 11px 14px !important;
            font-size: 0.92rem !important;
        }}
    }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)
