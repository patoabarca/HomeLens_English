"""Identificador privado del navegador para vincular el retorno OAuth."""

import streamlit as st

_JS = """
export default function({setStateValue}) {
  try {
    const clave = 'homelens_oauth_browser_v1';
    let valor = localStorage.getItem(clave);
    if (!/^[0-9a-f]{64}$/.test(valor || '')) {
      const bytes = new Uint8Array(32);
      crypto.getRandomValues(bytes);
      valor = Array.from(bytes, b => b.toString(16).padStart(2, '0')).join('');
      localStorage.setItem(clave, valor);
    }
    setStateValue('identificador', valor);
  } catch (_) {
    setStateValue('identificador', 'no-disponible');
  }
}
"""


def identificar_navegador():
    # El registro pertenece al runtime activo (también en sesiones AppTest aisladas).
    _componente = st.components.v2.component(
        "homelens_vinculo_navegador", html="<span></span>", js=_JS,
    )
    resultado = _componente(key="vinculo_oauth", on_identificador_change=lambda: None)
    return getattr(resultado, "identificador", None)
