"""Globos de festejo, más lentos que los de Streamlit (que no permiten ajustar la velocidad)."""

from __future__ import annotations

import streamlit as st

# Posición horizontal (%), ancho (px), color, demora (s), duración del ascenso (s), vaivén (px)
GLOBOS = (
    (3, 62, "#7C3AED", 0.3, 6.3, 26),
    (9, 48, "#F59E0B", 1.4, 7.0, -20),
    (16, 70, "#0EA5E9", 0.0, 5.8, -30),
    (23, 54, "#EC4899", 0.9, 6.6, 22),
    (30, 66, "#10B981", 1.7, 6.0, -24),
    (37, 50, "#A78BFA", 0.4, 7.1, 28),
    (44, 72, "#F59E0B", 1.1, 6.1, 20),
    (51, 56, "#7C3AED", 0.1, 6.8, -26),
    (58, 64, "#EC4899", 1.5, 5.9, 30),
    (65, 52, "#0EA5E9", 0.6, 6.5, -22),
    (72, 68, "#A78BFA", 0.2, 6.0, 24),
    (79, 50, "#10B981", 1.3, 7.1, -28),
    (86, 66, "#7C3AED", 0.8, 6.2, 18),
    (92, 54, "#F59E0B", 0.0, 6.7, -24),
)

_ESTILOS = """<style>
.hl-globos { position: fixed; inset: 0; overflow: hidden; pointer-events: none; z-index: 999999; }
/* Cada globo parte debajo de la pantalla y sale por el borde superior */
.hl-globo {
    position: absolute;
    top: 100%;
    width: var(--ancho);
    height: calc(var(--ancho) * 1.22);
    border-radius: 50% 50% 50% 50% / 46% 46% 54% 54%;
    background:
        radial-gradient(ellipse at 32% 28%, rgba(255, 255, 255, 0.75) 0, rgba(255, 255, 255, 0) 30%),
        var(--color);
    box-shadow: inset -6px -8px 14px rgba(30, 27, 75, 0.18);
    animation: hl-globo-subir var(--duracion) linear var(--demora) both;
}
/* Nudo */
.hl-globo::after {
    content: "";
    position: absolute;
    left: calc(50% - 6px);
    bottom: -7px;
    border-left: 6px solid transparent;
    border-right: 6px solid transparent;
    border-bottom: 9px solid var(--color);
}
/* Hilo ondulado: una curva dibujada en SVG */
.hl-globo::before {
    content: "";
    position: absolute;
    left: calc(50% - 10px);
    top: calc(100% + 7px);
    width: 20px;
    height: 76px;
    background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='20' height='76'%3E%3Cpath d='M10 0C19 9 17 18 10 26S1 43 8 52S18 66 11 76' fill='none' stroke='%236B7280' stroke-opacity='0.75' stroke-width='1.5' stroke-linecap='round'/%3E%3C/svg%3E") no-repeat;
}
@keyframes hl-globo-subir {
    0%   { transform: translate(0, 0) rotate(0deg); }
    25%  { transform: translate(var(--vaiven), calc(-25vh - 70px)) rotate(4deg); }
    50%  { transform: translate(0, calc(-50vh - 140px)) rotate(0deg); }
    75%  { transform: translate(var(--vaiven), calc(-75vh - 210px)) rotate(-4deg); }
    100% { transform: translate(0, calc(-100vh - 280px)) rotate(0deg); }
}
@media (max-width: 640px) {
    .hl-globo { width: calc(var(--ancho) * 0.72); height: calc(var(--ancho) * 0.88); }
}
@media (prefers-reduced-motion: reduce) {
    .hl-globos { display: none; }
}
</style>"""


def html_globos() -> str:
    """Capa decorativa que no intercepta clics ni la leen los lectores de pantalla."""
    globos = "".join(
        f'<div class="hl-globo" style="left:{izquierda}%; --ancho:{ancho}px; --color:{color}; '
        f'--demora:{demora}s; --duracion:{duracion}s; --vaiven:{vaiven}px;"></div>'
        for izquierda, ancho, color, demora, duracion, vaiven in GLOBOS
    )
    return f'{_ESTILOS}<div class="hl-globos" aria-hidden="true">{globos}</div>'


def festejar_una_vez(clave: str, corresponde: bool) -> None:
    """Muestra los globos la primera vez que corresponde y recuerda que ya se festejó."""
    # El lugar se reserva siempre para que el resto de la pantalla no cambie de posición
    lugar = st.empty()
    if corresponde and not st.session_state.get(clave, False):
        st.session_state[clave] = True
        lugar.html(html_globos())
