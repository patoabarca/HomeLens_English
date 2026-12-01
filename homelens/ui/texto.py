"""Utilidades para presentar texto externo como contenido literal."""

import html
import re


def _texto_literal_markdown(texto: str) -> str:
    """Evita que texto externo se interprete como formato o genere enlaces."""
    texto = html.escape(texto).replace(":", "&#58;").replace("@", "&#64;")
    texto = re.sub(r"([\\`*_{}\[\]()+\-.!|>~$])", r"\\\1", texto)
    # El separador invisible U+2060 impide los enlaces automáticos.
    texto = texto.replace("&#58;", "\u2060&#58;\u2060").replace("&#64;", "\u2060&#64;\u2060")
    return re.sub(r"(?i)(www)", "\\1\u2060", texto)
