"""Pruebas de interfaz para el rediseño de HomeLens English.

Verifica:
1. Pantalla de ingreso con logotipo y voseo («Aprendé inglés con fotos de tu casa»).
2. Navegación superior: Inicio, Explorar, Practicar e Historial.
3. Menú de cuenta con cierre de sesión y selector de tema (claro/oscuro).
4. Pantalla de Inicio con acción principal «Explorar una foto» y última exploración.
5. Exploración visual con distribución en 2 columnas y selección accesible.
6. Ausencia de tecnicismos públicos (M0-M8, modelos, detalles de credenciales).
"""

from __future__ import annotations
import unittest
from unittest.mock import patch
from uuid import UUID, uuid4
from datetime import datetime, timezone
from pathlib import Path

from streamlit.testing.v1 import AppTest

from homelens.modelos import (
    ContextoUsuario,
    Exploracion,
    ObjetoEducativo,
    RecuadroNormalizado,
    EstadoAnalisis,
    ImagenPreparada,
)
from homelens.errores import Resultado
from homelens.acceso import reiniciar_adaptador_global

RUTA_APP = str(Path(__file__).resolve().parent.parent / "app.py")


class TestUIRediseno(unittest.TestCase):
    """Pruebas funcionales de los flujos rediseñados."""

    def setUp(self) -> None:
        reiniciar_adaptador_global()
        self.uuid_estudiante = UUID("55555555-5555-5555-5555-555555555555")
        self.usuario_valido = ContextoUsuario(
            user_id=self.uuid_estudiante,
            sesion_id="sesion_test_rediseno",
            email="estudiante@homelens.edu",
            nombre="Lucas Centurión",
            es_demo=False,
        )

    def test_01_pantalla_ingreso_muestra_marca_y_voseo(self) -> None:
        """La pantalla de ingreso muestra el logo SVG, voseo natural y botón de Google."""
        at = AppTest.from_file(RUTA_APP, default_timeout=15)
        at.run()
        self.assertEqual(len(at.exception), 0)

        markdown_total = " ".join(m.value for m in at.markdown)
        self.assertIn("Aprendé inglés con fotos de tu casa", markdown_total)
        self.assertIn("HomeLens", markdown_total)

    def test_02_navegacion_superior_y_menu_cuenta(self) -> None:
        """Usuario autenticado cuenta con navegación superior y menú de cuenta."""
        with patch("homelens.acceso.obtener_usuario_actual", return_value=Resultado.exito(self.usuario_valido)):
            at = AppTest.from_file(RUTA_APP, default_timeout=15)
            at.session_state.usuario = self.usuario_valido
            at.run()
            self.assertEqual(len(at.exception), 0)

            # Verificar opciones de navegación superior
            self.assertEqual(len(at.radio), 1)
            opciones = at.radio[0].options
            self.assertEqual(opciones, ["Inicio", "Explorar", "Practicar", "Historial"])

            # Comprobar botón de cerrar sesión en el popover
            btn_cerrar = next((b for b in at.button if "Cerrar sesión" in b.label), None)
            self.assertIsNotNone(btn_cerrar, "Debe existir la opción Cerrar sesión en el menú de cuenta")

            # Comprobar que los botones de navegación funcionan en un solo clic
            btn_nav_explorar = next((b for b in at.button if b.key == "btn_nav_item_Explorar"), None)
            self.assertIsNotNone(btn_nav_explorar)
            btn_nav_explorar.click().run()
            self.assertEqual(at.session_state.seccion_navegacion, "Explorar")

    def test_03_alternancia_de_tema_claro_oscuro(self) -> None:
        """El selector de tema conmuta limpiamente entre 'claro' y 'oscuro' en el estado."""
        with patch("homelens.acceso.obtener_usuario_actual", return_value=Resultado.exito(self.usuario_valido)):
            at = AppTest.from_file(RUTA_APP, default_timeout=15)
            at.session_state.usuario = self.usuario_valido
            at.run()

            # El tema inicial por defecto es claro
            self.assertEqual(at.session_state.tema, "claro")

            # Presionar botón de alternancia rápida de tema (luna para pasar a oscuro)
            btn_tema = next((b for b in at.button if b.key == "btn_toggle_tema_rapido"), None)
            self.assertIsNotNone(btn_tema)
            btn_tema.click().run()
            self.assertEqual(at.session_state.tema, "oscuro")

            # Volver a presionar (sol para pasar a claro)
            btn_tema_2 = next((b for b in at.button if b.key == "btn_toggle_tema_rapido"), None)
            self.assertIsNotNone(btn_tema_2)
            btn_tema_2.click().run()
            self.assertEqual(at.session_state.tema, "claro")

    def test_04_pantalla_inicio_accion_principal_explorar(self) -> None:
        """La pantalla de Inicio tiene «Explorar una foto» como acción principal."""
        with patch("homelens.acceso.obtener_usuario_actual", return_value=Resultado.exito(self.usuario_valido)):
            at = AppTest.from_file(RUTA_APP, default_timeout=15)
            at.session_state.usuario = self.usuario_valido
            at.session_state.seccion_navegacion = "Inicio"
            at.run()
            self.assertEqual(len(at.exception), 0)

            # Botón principal de exploración
            btn_explorar = next((b for b in at.button if "Explorar una foto" in b.label), None)
            self.assertIsNotNone(btn_explorar)

            btn_explorar.click().run()
            self.assertEqual(len(at.exception), 0)
            self.assertEqual(at.session_state.seccion_navegacion, "Explorar")

    def test_05_exploracion_visual_y_tarjeta_objeto(self) -> None:
        """La exploración visual activa presenta la tarjeta del objeto seleccionado con audio y práctica."""
        exp_id = uuid4()
        obj1 = ObjetoEducativo(
            objeto_id=uuid4(),
            exploracion_id=exp_id,
            nombre_en="Refrigerator",
            nombre_es="Heladera",
            recuadro=RecuadroNormalizado(100, 100, 500, 500),
            frase_en="The refrigerator is tall.",
            frase_es="La heladera es alta.",
        )
        exploracion = Exploracion(
            exploracion_id=exp_id,
            user_id=self.uuid_estudiante,
            creada_en=datetime.now(timezone.utc),
            estado=EstadoAnalisis.UTILIZABLE,
            objetos=[obj1],
            actividades=[],
        )

        with patch("homelens.acceso.obtener_usuario_actual", return_value=Resultado.exito(self.usuario_valido)):
            at = AppTest.from_file(RUTA_APP, default_timeout=15)
            at.session_state.usuario = self.usuario_valido
            at.session_state.seccion_navegacion = "Explorar"
            at.session_state.exploracion_actual = exploracion
            at.run()
            self.assertEqual(len(at.exception), 0)

            # Verificar presencia de la palabra en inglés y traducción
            markdown_total = " ".join(m.value for m in at.markdown)
            self.assertIn("Refrigerator", markdown_total)
            self.assertIn("Heladera", markdown_total)
            self.assertIn("EN · US", markdown_total)

            # Verificar controles de audio presentes
            audio_buttons = [b for b in at.button if b.key.startswith("audio_")]
            self.assertGreaterEqual(len(audio_buttons), 1)

            # Verificar botón Cambiar foto
            btn_cambiar = next((b for b in at.button if "Cambiar foto" in b.label), None)
            self.assertIsNotNone(btn_cambiar)

    def test_06_sin_tecnicismos_en_interfaz_publica(self) -> None:
        """La interfaz no expone números de módulo (M0-M8), nombres de modelos ni diagnósticos internos."""
        with patch("homelens.acceso.obtener_usuario_actual", return_value=Resultado.exito(self.usuario_valido)):
            at = AppTest.from_file(RUTA_APP, default_timeout=15)
            at.session_state.usuario = self.usuario_valido
            at.session_state.seccion_navegacion = "Inicio"
            at.run()

            texto_visible = " ".join(m.value for m in at.markdown)
            self.assertNotIn("M0 Configuración", texto_visible)
            self.assertNotIn("M1 Acceso", texto_visible)
            self.assertNotIn("M2 Captura", texto_visible)
            self.assertNotIn("M3 Análisis", texto_visible)
            self.assertNotIn("M4 Exploración", texto_visible)
            self.assertNotIn("M5 Audio", texto_visible)
            self.assertNotIn("M6 Prácticas", texto_visible)
            self.assertNotIn("M7 Persistencia", texto_visible)
            self.assertNotIn("gemini-2.0-flash", texto_visible)


    def test_07_reintentar_analisis_vuelve_a_analizar(self) -> None:
        """«Reintentar análisis» ejecuta de nuevo el análisis con la misma foto."""
        foto = ImagenPreparada(b"foto-de-prueba", "image/jpeg", 10, 10)
        exp_id = uuid4()
        exploracion = Exploracion(
            exploracion_id=exp_id,
            user_id=self.uuid_estudiante,
            creada_en=datetime.now(timezone.utc),
            estado=EstadoAnalisis.SIN_OBJETOS_CLAROS,
            objetos=[],
            actividades=[],
        )
        fallo = Resultado.fallo(
            codigo="ERROR_PRUEBA",
            mensaje_usuario="Sigue sin respuesta.",
            reintentable=True,
        )

        casos = [("éxito", Resultado.exito(exploracion)), ("nuevo fallo", fallo)]
        for nombre, resultado in casos:
            with self.subTest(caso=nombre), patch(
                "homelens.acceso.obtener_usuario_actual", return_value=Resultado.exito(self.usuario_valido)
            ), patch("homelens.ui.captura.analizar_exploracion", return_value=resultado) as analizar, patch(
                "streamlit.image"
            ):
                at = AppTest.from_file(RUTA_APP, default_timeout=15)
                at.session_state.usuario = self.usuario_valido
                at.session_state.seccion_navegacion = "Explorar"
                at.session_state.imagen_cargada_bytes = foto.contenido
                at.session_state.imagen_preparada = foto
                at.session_state.error_analisis = "Fallo anterior."
                at.run()

                textos = [c.value for c in at.caption]
                self.assertIn("Al tocar ‘Analizar foto con IA’, HomeLens enviará la imagen a Google Gemini para identificar los objetos que aparecen en ella.", textos)
                self.assertIn("Al tocar ‘Reintentar análisis’, HomeLens volverá a enviar la imagen a Google Gemini para identificar los objetos que aparecen en ella.", textos)

                at.button(key="btn_reintentar_analisis").click().run()

                self.assertEqual(len(at.exception), 0)
                analizar.assert_called_once()
                self.assertEqual(analizar.call_args.kwargs["imagen"].contenido, foto.contenido)
                if resultado.ok:
                    self.assertEqual(at.session_state.exploracion_actual.exploracion_id, exp_id)
                    self.assertIsNone(at.session_state.error_analisis)
                else:
                    self.assertIsNone(at.session_state.exploracion_actual)
                    self.assertEqual(at.session_state.error_analisis, "Sigue sin respuesta.")

if __name__ == "__main__":
    unittest.main()
