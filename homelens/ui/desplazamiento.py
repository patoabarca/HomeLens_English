"""Lleva la vista hasta el resultado de una acción para que no quede fuera de la pantalla."""

from __future__ import annotations

import streamlit as st

_PENDIENTE = "_desplazar_hacia"
_CONTADOR = "_desplazar_numero"

# `destino` es la clave de un st.container; Streamlit la publica como clase `st-key-<clave>`
_SCRIPT = """<script>
(() => {{
    // pedido {numero}
    const mostrar = () => {{
        const zona = document.querySelector(".st-key-{destino}");
        if (!zona) return;
        const margen = 72;  // alto de la barra superior de Streamlit
        const caja = zona.getBoundingClientRect();
        if (caja.top >= margen && caja.bottom <= window.innerHeight) return;
        zona.style.scrollMarginTop = margen + "px";
        zona.style.scrollMarginBottom = "16px";
        const entra = caja.height + margen + 16 <= window.innerHeight;
        const sinAnimacion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        zona.scrollIntoView({{ behavior: sinAnimacion ? "auto" : "smooth", block: entra ? "nearest" : "start" }});
    }};
    setTimeout(mostrar, 150);
}})();
</script>"""


def pedir_desplazamiento(destino: str) -> None:
    """Anota que, al volver a dibujar la pantalla, hay que mostrar el contenedor `destino`."""
    st.session_state[_PENDIENTE] = destino


def desplazar_si_corresponde(destino: str) -> None:
    """Se llama dentro del contenedor `destino`, después de su contenido. Actúa una sola vez."""
    if st.session_state.get(_PENDIENTE) != destino:
        return
    del st.session_state[_PENDIENTE]
    # El número cambia el contenido para que el navegador vuelva a ejecutar el script
    numero = st.session_state.get(_CONTADOR, 0) + 1
    st.session_state[_CONTADOR] = numero
    st.html(_SCRIPT.format(numero=numero, destino=destino), unsafe_allow_javascript=True)
