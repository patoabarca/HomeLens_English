"""Generador automatizado de capturas de pantalla de la interfaz rediseñada.

Inicia una instancia temporal de Streamlit y utiliza Playwright para obtener
capturas de alta resolución de:
1. Pantalla de ingreso.
2. Pantalla de inicio (Home).
3. Pantalla de exploración con foto ya analizada en 2 columnas.
4. Pantalla en modo oscuro.
5. Vista responsive móvil.
"""

from __future__ import annotations
import getpass
import io
import os
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID, uuid4
from PIL import Image, ImageDraw

from playwright.sync_api import sync_playwright

# Cada persona obtiene su propia carpeta y su nombre según la cuenta con la que inició sesión
USUARIO_SISTEMA = getpass.getuser()
DIR_SALIDA = Path.home() / "HomeLens_capturas"

# Crear imagen sintética realista para la captura de exploración
def crear_imagen_entorno() -> bytes:
    img = Image.new("RGB", (960, 720), color="#F3F0E6")
    draw = ImageDraw.Draw(img)
    # Fondo pared y piso
    draw.rectangle([0, 0, 960, 480], fill="#EAE5D9")
    draw.rectangle([0, 480, 960, 720], fill="#C2B69D")
    draw.line([0, 480, 960, 480], fill="#8D8168", width=4)
    # Heladera / Refrigerator (izq)
    draw.rectangle([100, 100, 380, 620], fill="#D1D5DB", outline="#4B5563", width=4)
    draw.line([100, 320, 380, 320], fill="#4B5563", width=3)
    draw.rectangle([340, 220, 355, 280], fill="#1F2937")
    draw.rectangle([340, 400, 355, 480], fill="#1F2937")
    # Mesa / Table (centro-der)
    draw.rectangle([440, 380, 880, 420], fill="#B45309", outline="#78350F", width=3)
    draw.rectangle([460, 420, 490, 650], fill="#92400E")
    draw.rectangle([830, 420, 860, 650], fill="#92400E")
    # Taza / Mug sobre la mesa
    draw.rectangle([560, 320, 620, 380], fill="#3B82F6", outline="#1D4ED8", width=2)
    draw.arc([605, 335, 640, 365], -90, 90, fill="#1D4ED8", width=3)
    # Planta / Plant sobre la mesa
    draw.rectangle([720, 330, 770, 380], fill="#D97706", outline="#B45309", width=2)
    draw.ellipse([700, 240, 790, 330], fill="#10B981")

    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=92)
    return buf.getvalue()


def generar_script_demo() -> Path:
    """Genera un script temporal de Streamlit precargado con datos para capturas inmediatas."""
    DIR_SALIDA.mkdir(parents=True, exist_ok=True)
    img_bytes = crear_imagen_entorno()
    img_path = DIR_SALIDA / "foto_ejemplo_entorno.jpg"
    img_path.write_bytes(img_bytes)

    script_code = f"""
import io
import streamlit as st
from PIL import Image
from datetime import datetime, timezone
from uuid import UUID, uuid4

from homelens.config import cargar_configuracion
from homelens.modelos import (
    ContextoUsuario, Exploracion, ObjetoEducativo, RecuadroNormalizado, EstadoAnalisis, ImagenPreparada
)
from homelens.ui.estado import inicializar_estado_sesion, cambiar_tema
from homelens.ui.tema import inyectar_estilos, obtener_logo_svg
from homelens.ui.acceso import renderizar_pantalla_acceso
from homelens.ui.inicio import renderizar_pantalla_inicio
from homelens.ui.captura import renderizar_pantalla_captura
from homelens.ui.practicar import renderizar_pantalla_practicar
from homelens.ui.historial import renderizar_pantalla_historial
from homelens.ui.exploracion import mostrar_exploracion

st.set_page_config(page_title="HomeLens English", page_icon="🔍", layout="wide", initial_sidebar_state="collapsed")
inicializar_estado_sesion()

res_config = cargar_configuracion()
config = res_config.valor

# Parámetros para forzar vistas específicas en las capturas
params = st.query_params
vista = params.get("vista", "ingreso")
tema_param = params.get("tema", "claro")
st.session_state.tema = tema_param
tema_actual = tema_param
inyectar_estilos(tema_actual)

if vista == "ingreso":
    st.session_state.usuario = None
    renderizar_pantalla_acceso(config)

else:
    # Usuario autenticado
    usr = ContextoUsuario(
        user_id=UUID("aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee"),
        sesion_id="sesion_demo_capturas",
        nombre={USUARIO_SISTEMA!r},
        email={USUARIO_SISTEMA.replace(" ", ".") + "@homelens.local"!r},
        es_demo=True,
    )
    st.session_state.usuario = usr

    # 1. Encabezado Superior: Logotipo Destacado y Menú de Cuenta
    with st.container():
        col_logo, col_espacio, col_cuenta = st.columns([4, 2, 3], vertical_alignment="center")
        with col_logo:
            st.markdown(f"<div>{{obtener_logo_svg(tema_actual, ancho=260, alto=54)}}</div>", unsafe_allow_html=True)
        with col_cuenta:
            nombre_btn = usr.nombre.split()[0] if usr.nombre else "Mi Cuenta"
            with st.container(horizontal=True, horizontal_alignment="right"):
                with st.popover(f"👤 {{nombre_btn}}", width=240):
                    st.markdown(f"**{{usr.nombre}}**")
                    st.caption(f"📧 {{usr.email}}")
                    st.caption("🧪 Modo Demostración Local")
                    st.divider()
                    st.markdown("**🎨 Tema visual:**")
                    col_t1, col_t2 = st.columns(2)
                    with col_t1:
                        if st.button("☀️ Claro", key="btn_tema_claro_popover", use_container_width=True):
                            cambiar_tema("claro")
                            st.rerun()
                    with col_t2:
                        if st.button("🌙 Oscuro", key="btn_tema_oscuro_popover", use_container_width=True):
                            cambiar_tema("oscuro")
                            st.rerun()
                    st.divider()
                    st.button("🚪 Cerrar sesión", use_container_width=True)

    st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)

    # 2. Barra de Navegación de Actividades sola en su propia fila completa
    with st.container():
        opciones_nav = ["Inicio", "Explorar", "Practicar", "Historial", "Consumo de IA"]
        nav_cols = st.columns(len(opciones_nav), gap="small")
        iconos_nav = {{
            "Inicio": "🏠",
            "Explorar": "📸",
            "Practicar": "📝",
            "Historial": "📖",
            "Consumo de IA": "⚙️",
        }}
        seccion_activa = "Inicio" if vista == "inicio" else "Explorar"
        for i, opt in enumerate(opciones_nav):
            with nav_cols[i]:
                es_activa = (seccion_activa == opt)
                tipo_btn = "primary" if es_activa else "secondary"
                icono = iconos_nav.get(opt, "")
                label_btn = f"{{icono}} {{opt}}".strip()
                st.button(
                    label_btn,
                    key=f"btn_demo_nav_{{opt}}",
                    type=tipo_btn,
                    use_container_width=True,
                )

    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

    if vista == "inicio":
        renderizar_pantalla_inicio(config)
    elif vista == "exploracion":
        # Cargar exploración y fotografía preparada
        img_data = open(r"{str(img_path)}", "rb").read()
        prep = ImagenPreparada(contenido=img_data, mime_type="image/jpeg", ancho=960, alto=720)
        eid = uuid4()
        obj1 = ObjetoEducativo(
            objeto_id=UUID("00000000-0000-0000-0000-000000000001"),
            exploracion_id=eid,
            nombre_en="Refrigerator",
            nombre_es="Heladera",
            recuadro=RecuadroNormalizado(ymin=138, xmin=104, ymax=861, xmax=395),
            frase_en="The refrigerator keeps our food cold and fresh.",
            frase_es="La heladera mantiene nuestra comida fría y fresca.",
        )
        obj2 = ObjetoEducativo(
            objeto_id=UUID("00000000-0000-0000-0000-000000000002"),
            exploracion_id=eid,
            nombre_en="Dining Table",
            nombre_es="Mesa de comedor",
            recuadro=RecuadroNormalizado(ymin=527, xmin=458, ymax=902, xmax=916),
            frase_en="We sit at the dining table for dinner.",
            frase_es="Nos sentamos a la mesa de comedor para cenar.",
        )
        obj3 = ObjetoEducativo(
            objeto_id=UUID("00000000-0000-0000-0000-000000000003"),
            exploracion_id=eid,
            nombre_en="Blue Mug",
            nombre_es="Taza azul",
            recuadro=RecuadroNormalizado(ymin=444, xmin=583, ymax=527, xmax=645),
            frase_en="There is hot coffee in the blue mug.",
            frase_es="Hay café caliente en la taza azul.",
        )
        exp = Exploracion(
            exploracion_id=eid,
            user_id=usr.user_id,
            creada_en=datetime.now(timezone.utc),
            estado=EstadoAnalisis.UTILIZABLE,
            objetos=[obj1, obj2, obj3],
            actividades=["act1", "act2"],
        )
        st.session_state.exploracion_actual = exp
        st.session_state.imagen_preparada = prep
        if "objeto_seleccionado_id" not in st.session_state or st.session_state.objeto_seleccionado_id is None:
            st.session_state.objeto_seleccionado_id = obj1.objeto_id

        mostrar_exploracion(exp, prep)
"""
    ruta_script = DIR_SALIDA / "app_capturas_temp.py"
    ruta_script.write_text(script_code, encoding="utf-8")
    return ruta_script


def main():
    script_path = generar_script_demo()
    puerto = "8522"

    print(f"Iniciando Streamlit en puerto {puerto}...")
    proceso = subprocess.Popen(
        [
            "python", "-m", "streamlit", "run", str(script_path),
            "--server.port", puerto,
            "--server.headless", "true",
            "--browser.gatherUsageStats", "false",
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )

    try:
        # Esperar inicio de Streamlit
        time.sleep(4)

        with sync_playwright() as p:
            browser = p.chromium.launch()

            # 1. Captura de Ingreso (Escritorio - Claro)
            page = browser.new_page(viewport={"width": 1280, "height": 820})
            page.goto(f"http://localhost:{puerto}/?vista=ingreso&tema=claro")
            page.wait_for_timeout(2000)
            p1 = DIR_SALIDA / "captura_01_ingreso.png"
            page.screenshot(path=str(p1))
            print(f"Captura guardada: {p1}")

            # 2. Captura de Inicio (Escritorio - Claro)
            page.goto(f"http://localhost:{puerto}/?vista=inicio&tema=claro")
            page.wait_for_timeout(2000)
            p2 = DIR_SALIDA / "captura_02_inicio.png"
            page.screenshot(path=str(p2))
            print(f"Captura guardada: {p2}")

            # 3. Captura de Foto Analizada (Escritorio - 2 columnas con objeto seleccionado y audio)
            page.goto(f"http://localhost:{puerto}/?vista=exploracion&tema=claro")
            page.wait_for_timeout(2500)
            p3 = DIR_SALIDA / "captura_03_foto_analizada.png"
            page.screenshot(path=str(p3))
            print(f"Captura guardada: {p3}")

            # 4. Captura en Modo Oscuro
            page.goto(f"http://localhost:{puerto}/?vista=exploracion&tema=oscuro")
            page.wait_for_timeout(2000)
            p4 = DIR_SALIDA / "captura_04_modo_oscuro.png"
            page.screenshot(path=str(p4))
            print(f"Captura guardada: {p4}")

            # 5. Captura Móvil (390 x 844 px)
            page_m = browser.new_page(viewport={"width": 390, "height": 844})
            page_m.goto(f"http://localhost:{puerto}/?vista=exploracion&tema=claro")
            page_m.wait_for_timeout(2000)
            p5 = DIR_SALIDA / "captura_05_movil.png"
            page_m.screenshot(path=str(p5))
            print(f"Captura guardada: {p5}")

            browser.close()

    finally:
        proceso.terminate()
        try:
            proceso.wait(timeout=3)
        except Exception:
            proceso.kill()
        print("Servidor de capturas finalizado.")


if __name__ == "__main__":
    main()
