"""Fondo de la portada: patrón de objetos del hogar dibujados con líneas.

Cada dibujo ocupa un cuadro de 64x64. El mosaico se repite sin cortes: lo que
sale por un borde vuelve a entrar por el opuesto.
"""

from __future__ import annotations

import base64
from functools import lru_cache

FONDO_LILA = "#EDE9FE"
_TRAZO = "#8B5CF6"
_RELLENO = "#FFFFFF"
_ACENTO = "#DDD6FE"

_CELDA = 112
_COLUMNAS = 5
_FILAS = 4
ANCHO_MOSAICO = _CELDA * _COLUMNAS
ALTO_MOSAICO = _CELDA * _FILAS

_A = f'fill="{_ACENTO}"'
_N = 'fill="none"'
_P = f'fill="{_TRAZO}"'

# Objetos que una foto de interior suele mostrar y HomeLens puede reconocer
OBJETOS = {
    "sofa": (
        f'<path d="M12 34V24a6 6 0 0 1 6-6h28a6 6 0 0 1 6 6v10"/>'
        f'<path {_A} d="M6 34a5 5 0 0 1 10 0v6h32v-6a5 5 0 0 1 10 0v14H6z"/>'
        f'<path {_N} d="M32 18v22M12 48v6M52 48v6"/>'
    ),
    "lamp": (
        f'<path {_A} d="M22 8h20l8 24H14z"/>'
        f'<path {_N} d="M32 32v20M40 32v9"/><circle cx="40" cy="43" r="2" {_P}/>'
        '<path d="M20 58a12 6 0 0 1 24 0z"/>'
    ),
    "chair": (
        '<path d="M20 34V9a3 3 0 0 1 3-3h18a3 3 0 0 1 3 3v25"/>'
        f'<path {_N} d="M28 12v22M36 12v22M20 41v18M44 41v18M20 51h24"/>'
        f'<rect x="15" y="34" width="34" height="7" rx="2" {_A}/>'
    ),
    "bed": (
        '<rect x="11" y="24" width="18" height="10" rx="4"/>'
        f'<path d="M32 34v-8h20a6 6 0 0 1 6 6v2z"/>'
        f'<path {_A} d="M6 34h52v14H6z"/>'
        f'<path {_N} d="M6 13v43M58 34v22"/>'
    ),
    "television": (
        '<rect x="5" y="12" width="54" height="36" rx="4"/>'
        f'<rect x="10" y="17" width="44" height="26" rx="1" {_A}/>'
        f'<path {_N} d="M32 48v7M21 56h22M16 25l7-4M16 31l13-8"/>'
    ),
    "plant": (
        f'<path {_N} d="M32 40V20"/>'
        '<path d="M32 30C20 30 13 22 13 13c11 0 19 7 19 17z"/>'
        f'<path {_A} d="M32 36c12 0 19-8 19-17-11 0-19 7-19 17z"/>'
        '<path d="M32 21c-6-5-6-12 0-18 6 6 6 13 0 18z"/>'
        f'<path {_A} d="M18 40h28v5H18z"/><path d="M21 45h22l-3 15H24z"/>'
    ),
    "clock": (
        f'<circle cx="32" cy="32" r="25" {_A}/><circle cx="32" cy="32" r="19"/>'
        f'<path {_N} d="M32 19v13l9 6M32 14v3M32 47v3M14 32h3M47 32h3"/>'
        f'<circle cx="32" cy="32" r="2" {_P}/>'
    ),
    "mug": (
        f'<path {_N} d="M44 30h4a8 8 0 0 1 0 16h-4M23 17c-4-4 4-6 0-11M34 17c-4-4 4-6 0-11"/>'
        '<path d="M14 24h30v25a8 8 0 0 1-8 8H22a8 8 0 0 1-8-8z"/>'
        f'<path {_A} d="M14 33h30v9H14z"/>'
    ),
    "picture": (
        f'<path {_N} d="M18 14L32 3l14 11"/>'
        '<rect x="7" y="14" width="50" height="40" rx="2"/>'
        f'<rect x="13" y="20" width="38" height="28" {_A}/>'
        f'<path {_N} d="M13 44l12-12 9 9 6-6 11 11"/><circle cx="41" cy="27" r="3.5"/>'
    ),
    "window": (
        f'<rect x="12" y="6" width="40" height="48" rx="2" {_A}/>'
        f'<path {_N} d="M32 6v48M12 30h40M18 17l7-6M38 41l7-6"/>'
        '<path d="M7 54h50v6H7z"/>'
    ),
    "books": (
        '<rect x="8" y="45" width="48" height="11" rx="2"/>'
        f'<rect x="13" y="34" width="41" height="11" rx="2" {_A}/>'
        '<rect x="9" y="23" width="39" height="11" rx="2"/>'
        f'<path {_N} d="M17 45v11M22 34v11M39 23v11M18 23l20-12 5 8"/>'
    ),
    "fridge": (
        '<rect x="16" y="5" width="32" height="52" rx="5"/>'
        f'<path {_N} d="M16 23h32M22 12v6M22 29v13M22 57v4M42 57v4"/>'
        f'<rect x="33" y="30" width="9" height="9" {_A}/>'
    ),
    "fan": (
        f'<path {_N} d="M32 4v19M32 36v12"/><circle cx="32" cy="50" r="2.5" {_P}/>'
        f'<path {_A} d="M25 27C15 20 3 23 4 30s12 9 21 3z"/>'
        f'<path {_A} d="M39 27c10-7 22-4 21 3s-12 9-21 3z"/>'
        '<ellipse cx="32" cy="30" rx="9" ry="7"/>'
    ),
    "kettle": (
        f'<path {_N} d="M16 28c0-17 30-17 30 0"/>'
        '<path d="M46 33l13-8-7 18-5 2"/>'
        '<path d="M16 28h30l4 23a5 5 0 0 1-5 6H17a5 5 0 0 1-5-6z"/>'
        f'<path {_A} d="M14 40h34l1 7H13z"/><circle cx="31" cy="23" r="3"/>'
    ),
    "vase": (
        f'<path {_N} d="M32 36V18M29 36L19 23M35 36l11-13"/>'
        f'<circle cx="32" cy="12" r="7" {_A}/><circle cx="17" cy="19" r="6"/><circle cx="48" cy="19" r="6"/>'
        f'<circle cx="32" cy="12" r="2" {_P}/><circle cx="17" cy="19" r="2" {_P}/><circle cx="48" cy="19" r="2" {_P}/>'
        '<path d="M25 36h14l-2 5c9 6 9 17 0 20H27c-9-3-9-14 0-20z"/>'
    ),
    "cushion": (
        f'<path {_A} d="M10 10c11 6 33 6 44 0-6 11-6 33 0 44-11-6-33-6-44 0 6-11 6-33 0-44z"/>'
        '<circle cx="32" cy="32" r="4"/>'
        f'<path {_N} d="M21 21l6 6M43 21l-6 6M21 43l6-6M43 43l-6-6"/>'
    ),
    "mirror": (
        '<ellipse cx="32" cy="29" rx="19" ry="25"/>'
        f'<ellipse cx="32" cy="29" rx="14" ry="20" {_A}/>'
        f'<path {_N} d="M25 23l8-8M26 33l14-14M32 54v6M19 61h26"/>'
    ),
    "wardrobe": (
        '<rect x="12" y="6" width="40" height="50" rx="3"/>'
        f'<path {_A} d="M12 45h40v11H12z"/>'
        f'<path {_N} d="M32 6v39M27 22v9M37 22v9M29 51h6M17 56v5M47 56v5"/>'
    ),
    "toaster": (
        f'<path {_A} d="M18 27v-11a5 5 0 0 1 5-5h18a5 5 0 0 1 5 5v11z"/>'
        '<rect x="7" y="27" width="50" height="28" rx="10"/>'
        f'<path {_N} d="M14 55v4M50 55v4M49 34v13M45 38h8"/><circle cx="19" cy="45" r="3.5"/>'
    ),
    "door": (
        '<rect x="15" y="5" width="34" height="53" rx="2"/>'
        f'<rect x="21" y="11" width="22" height="17" {_A}/><rect x="21" y="36" width="22" height="16" {_A}/>'
        f'<circle cx="42" cy="32" r="2.5" {_P}/><path {_N} d="M8 58h48"/>'
    ),
}

# Orden en el mosaico, de izquierda a derecha, para no juntar formas parecidas
_ORDEN = (
    "sofa", "plant", "clock", "chair", "television",
    "lamp", "mug", "bed", "picture", "kettle",
    "fridge", "books", "fan", "vase", "window",
    "cushion", "wardrobe", "toaster", "mirror", "door",
)
_GIROS = (-12, 10, -6, 16, -8, 14, -15, 6, -9, 12, -14, 8, -5, 17, -11, 9, -16, 7, -10, 13)
# Variaciones fijas de tamaño y posición para que no parezca una grilla
_ESCALAS = (1.28, 1.08, 1.18, 1.02, 1.22, 1.12, 1.0, 1.25, 1.1, 1.16)
_DESVIOS = ((-6, 5), (7, -7), (-2, -3), (5, 8), (-8, -4), (3, 3), (8, -2), (-5, 7), (0, -8), (-7, 0))

_ADORNOS = (
    f'<circle r="3.5" {_N}/>',
    f'<path {_N} d="M-5 0h10M0-5v10"/>',
    f'<path {_N} d="M0-7c1 4 3 6 7 7-4 1-6 3-7 7-1-4-3-6-7-7 4-1 6-3 7-7z"/>',
    f'<circle r="2" {_P}/>',
    f'<path {_N} d="M-6 3l6-5 6 5M-6 9l6-5 6 5"/>',
)


def _repetido(x: float, y: float, radio: float, dibujo: str) -> str:
    """Coloca el dibujo y sus copias en los bordes opuestos si se sale del mosaico."""
    copias = []
    for dx in (-ANCHO_MOSAICO, 0, ANCHO_MOSAICO):
        for dy in (-ALTO_MOSAICO, 0, ALTO_MOSAICO):
            cx, cy = x + dx, y + dy
            if -radio < cx < ANCHO_MOSAICO + radio and -radio < cy < ALTO_MOSAICO + radio:
                copias.append(dibujo.format(x=cx, y=cy))
    return "".join(copias)


@lru_cache(maxsize=1)
def svg_fondo_portada() -> str:
    """Arma el mosaico SVG con los objetos y los adornos."""
    piezas = []
    for indice, nombre in enumerate(_ORDEN):
        fila, columna = divmod(indice, _COLUMNAS)
        # Las filas impares se corren media celda para que no parezca una grilla
        x = columna * _CELDA + _CELDA / 2 + (_CELDA / 2 if fila % 2 else 0)
        y = fila * _CELDA + _CELDA / 2
        escala = _ESCALAS[indice % len(_ESCALAS)]
        desvio_x, desvio_y = _DESVIOS[(indice * 3) % len(_DESVIOS)]
        dibujo = (
            f'<g transform="translate({{x}} {{y}}) rotate({_GIROS[indice]}) scale({escala}) translate(-32 -32)" '
            # El trazo mantiene el mismo grosor aunque cambie el tamaño del objeto
            f'stroke-width="{2.1 / escala:.2f}">{OBJETOS[nombre]}</g>'
        )
        piezas.append(_repetido(x + desvio_x, y + desvio_y, 60, dibujo))

        # Dos adornos en los huecos entre objetos
        for numero, (dx, dy) in enumerate(((56, -4), (14, 55))):
            adorno = _ADORNOS[(indice * 2 + numero) % len(_ADORNOS)]
            piezas.append(_repetido(x + dx, y + dy, 12, f'<g transform="translate({{x}} {{y}})">{adorno}</g>'))

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{ANCHO_MOSAICO}" height="{ALTO_MOSAICO}" '
        f'viewBox="0 0 {ANCHO_MOSAICO} {ALTO_MOSAICO}">'
        f'<g fill="{_RELLENO}" stroke="{_TRAZO}" stroke-width="2" stroke-linecap="round" '
        f'stroke-linejoin="round" opacity="0.25">{"".join(piezas)}</g></svg>'
    )


@lru_cache(maxsize=1)
def url_fondo_portada() -> str:
    """Devuelve el mosaico como data URI para usarlo desde CSS."""
    datos = base64.b64encode(svg_fondo_portada().encode("utf-8")).decode("ascii")
    return f"data:image/svg+xml;base64,{datos}"
