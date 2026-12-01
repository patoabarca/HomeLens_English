"""Foto con recuadros numerados que se pueden tocar, sin revelar cuál es cada objeto."""

from __future__ import annotations

import base64
from typing import Callable

import streamlit as st

from homelens.modelos import ImagenPreparada

_CSS = """
.tablero { text-align: center; }
.marco { position: relative; display: inline-block; max-width: 100%; line-height: 0; }
.marco img { display: block; max-width: 100%; max-height: 62vh; border-radius: 12px; }
.recuadro {
    position: absolute; box-sizing: border-box; margin: 0; padding: 0; cursor: pointer;
    background: transparent; border: 2px solid #FFFFFF; outline: 3px solid #7C3AED; border-radius: 8px;
}
.recuadro span {
    position: absolute; top: 0; left: 0; box-sizing: border-box; min-width: 24px; padding: 2px 7px;
    white-space: nowrap; background: #7C3AED; color: #FFFFFF; font: 700 15px/20px sans-serif;
    border: 1px solid #FFFFFF; border-radius: 7px;
}
.recuadro:disabled { cursor: default; }
.recuadro.correcto { outline-color: #16A34A; background: rgba(22, 163, 74, 0.18); }
.recuadro.correcto span { background: #15803D; }
.recuadro.errado { outline-color: #DC2626; background: rgba(220, 38, 38, 0.18); }
.recuadro.errado span { background: #B91C1C; }
.recuadro.apagado { outline-color: rgba(124, 58, 237, 0.45); }
.recuadro.apagado span { opacity: 0.6; }
.recuadro:focus-visible { box-shadow: 0 0 0 4px #0EA5E9; }
"""

_JS = """
// Cada número va afuera de su recuadro, para no tapar el objeto: se elige el lado
// que entra en la foto y pisa menos a los otros recuadros y números.
function ubicarEtiquetas(marco, recuadros) {
  const ancho = marco.clientWidth, alto = marco.clientHeight;
  if (!ancho || !alto) return;
  const cajas = recuadros.map((r) => ({
    x: r.izquierda * ancho / 100, y: r.arriba * alto / 100,
    w: r.ancho * ancho / 100, h: r.alto * alto / 100,
  }));
  const comun = (a, b) =>
    Math.max(0, Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x)) *
    Math.max(0, Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y));
  const botones = marco.querySelectorAll("button");
  const puestas = [];
  const separacion = 3;
  // Primero los más chicos, que son los que más necesitan el lugar
  for (let i = cajas.length - 1; i >= 0; i--) {
    const caja = cajas[i];
    const etiqueta = botones[i].firstChild;
    const w = etiqueta.offsetWidth, h = etiqueta.offsetHeight;
    const dentro = (v, maximo) => Math.min(Math.max(v, 0), Math.max(maximo, 0));
    const izq = dentro(caja.x, ancho - w), der = dentro(caja.x + caja.w - w, ancho - w);
    const arriba = caja.y - h - separacion, abajo = caja.y + caja.h + separacion;
    const lados = [
      [izq, arriba], [der, arriba], [izq, abajo], [der, abajo],
      [caja.x - w - separacion, caja.y], [caja.x + caja.w + separacion, caja.y],
    ];
    let mejor = null, menor = Infinity;
    for (const [x, y] of lados) {
      if (x < 0 || y < 0 || x + w > ancho || y + h > alto) continue;
      const lugar = { x, y, w, h };
      const costo = cajas.reduce((s, c, j) => s + (j === i ? 0 : comun(lugar, c)), 0) +
        puestas.reduce((s, p) => s + 10 * comun(lugar, p), 0);
      if (costo < menor) { mejor = lugar; menor = costo; }
    }
    // Un recuadro que ocupa toda la foto no deja lugar afuera: queda en la esquina
    mejor = mejor || { x: caja.x, y: caja.y, w, h };
    puestas.push(mejor);
    etiqueta.style.left = (mejor.x - caja.x - botones[i].clientLeft) + "px";
    etiqueta.style.top = (mejor.y - caja.y - botones[i].clientTop) + "px";
  }
}

export default function ({ data, parentElement, setTriggerValue }) {
  const marco = parentElement.querySelector(".marco");
  let foto = marco.querySelector("img");
  if (!foto) {
    foto = document.createElement("img");
    foto.alt = "Tu foto con varios objetos recuadrados";
    marco.appendChild(foto);
  }
  if (foto.src !== data.imagen) foto.src = data.imagen;

  marco.querySelectorAll("button").forEach((boton) => boton.remove());
  for (const r of data.recuadros) {
    const boton = document.createElement("button");
    boton.type = "button";
    boton.className = "recuadro " + r.estado;
    boton.style.left = r.izquierda + "%";
    boton.style.top = r.arriba + "%";
    boton.style.width = r.ancho + "%";
    boton.style.height = r.alto + "%";
    boton.disabled = r.estado !== "libre";
    boton.setAttribute("aria-label", "Recuadro " + r.numero + (r.nombre ? ": " + r.nombre : ""));
    const etiqueta = document.createElement("span");
    etiqueta.textContent = r.nombre ? r.numero + " · " + r.nombre : String(r.numero);
    boton.appendChild(etiqueta);
    boton.onclick = () => setTriggerValue("elegido", r.id);
    marco.appendChild(boton);
  }
  // El tamaño de la foto cambia al cargar y al girar o redimensionar la pantalla
  const observador = new ResizeObserver(() => ubicarEtiquetas(marco, data.recuadros));
  observador.observe(marco);
  return () => observador.disconnect();
}
"""


def mostrar_tablero(
    imagen: ImagenPreparada,
    recuadros: list[dict],
    *,
    key: str,
    al_elegir: Callable[[], None],
) -> None:
    """Dibuja la foto; al tocar un recuadro deja su id en `st.session_state[key].elegido`."""
    # El registro pertenece al runtime activo (también en sesiones AppTest aisladas).
    componente = st.components.v2.component(
        "homelens_tablero_recuadros",
        html='<div class="tablero"><div class="marco"></div></div>',
        css=_CSS,
        js=_JS,
    )
    datos = base64.b64encode(imagen.contenido).decode("ascii")
    # Los más chicos van al final para que queden por encima y se puedan tocar
    ordenados = sorted(recuadros, key=lambda r: r["ancho"] * r["alto"], reverse=True)
    componente(
        key=key,
        data={"imagen": f"data:{imagen.mime_type};base64,{datos}", "recuadros": ordenados},
        on_elegido_change=al_elegir,
    )
