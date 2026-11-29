"""Lectura completa y aislada de historial y progreso con PostgREST simulado."""

from unittest.mock import patch
import io
import struct
import zlib
from uuid import UUID, uuid4

import pytest
from streamlit.testing.v1 import AppTest
from PIL import Image

from homelens.datos.supabase import RepositorioSupabase
from homelens.modelos import ContextoUsuario
from homelens.progreso import obtener_progreso
from tests.test_repositorio_supabase import MockSupabaseClient


def _datos():
    usuario = ContextoUsuario(uuid4(), "token-a")
    otro = ContextoUsuario(uuid4(), "token-b")
    cliente = MockSupabaseClient()
    fecha = "2026-11-20T12:00:00+00:00"
    exploraciones, intentos = [], []
    for i in range(1, 1103):
        exp_id, obj_id, intento_id = UUID(int=i), UUID(int=5000 + i), UUID(int=10000 + i)
        objeto = {"objeto_id": str(obj_id), "exploracion_id": str(exp_id), "nombre_en": f"word{i}",
                  "nombre_es": f"palabra{i}", "frase_en": "A word", "frase_es": "Una palabra",
                  "recuadro": {"xmin": 0, "ymin": 0, "xmax": 500, "ymax": 500}}
        exploraciones.append({"id": str(exp_id), "user_id": str(usuario.user_id), "creada_en": fecha, "objetos": [objeto]})
        intentos.append({"id": str(intento_id), "user_id": str(usuario.user_id), "tipo": "CUESTIONARIO",
                         "fecha": fecha, "actividad_id": str(uuid4()), "desafio_id": None,
                         "opcion_elegida_id": "A", "resultado": "CORRECTO", "objeto_ids": [str(obj_id)]})
    exploraciones.append({**exploraciones[0], "id": str(uuid4()), "user_id": str(otro.user_id)})
    intentos.append({**intentos[0], "id": str(uuid4()), "user_id": str(otro.user_id)})
    cliente.db.update(exploraciones=exploraciones, intentos_practica=intentos)
    return usuario, otro, cliente


def test_paginas_iguales_fechas_aislamiento_y_pantalla():
    usuario, otro, cliente = _datos()
    repo = RepositorioSupabase(cliente_supabase=cliente)
    historial = repo.listar_exploraciones(usuario, limite=None)
    vocabulario = repo.listar_vocabulario(usuario)
    intentos = repo.listar_intentos(usuario)
    assert historial.ok and len(historial.valor) == 1102
    assert len({x.exploracion_id for x in historial.valor}) == 1102
    assert vocabulario.ok and len(vocabulario.valor) == 1102
    assert intentos.ok and len(intentos.valor) == 1102
    assert len(repo.listar_exploraciones(otro, limite=None).valor) == 1
    assert len(repo.listar_intentos(otro).valor) == 1
    progreso = obtener_progreso(usuario, repositorio=repo)
    assert progreso.ok and progreso.valor.total_intentos == 1102
    assert len(progreso.valor.palabras_exploradas) == 1102

    def app():
        import streamlit as st
        from homelens.ui.progreso import renderizar_pantalla_progreso
        renderizar_pantalla_progreso(repositorio=st.session_state.repo_prueba)

    at = AppTest.from_function(app, default_timeout=30)
    at.session_state.usuario = usuario
    at.session_state.repo_prueba = repo
    with patch("homelens.ui.progreso._renderizar_lista_vocabulario"):
        at.run()
    assert not at.exception
    metricas = {m.label: m.value for m in at.metric}
    assert metricas["Palabras exploradas"] == "1102"


@pytest.mark.parametrize("tabla_fallo", ["exploraciones", "intentos_practica"])
def test_error_en_pagina_posterior_no_muestra_progreso_parcial(tabla_fallo):
    usuario, _, cliente = _datos()
    table_original = cliente.table
    conteo = {"n": 0}

    def table(tabla):
        query = table_original(tabla)
        ejecutar = query.execute
        def ejecutar_con_fallo():
            if tabla == tabla_fallo:
                conteo["n"] += 1
                if conteo["n"] == 2:
                    raise ConnectionError("fallo simulado")
            return ejecutar()
        query.execute = ejecutar_con_fallo
        return query
    cliente.table = table
    repo = RepositorioSupabase(cliente_supabase=cliente)
    resultado = obtener_progreso(usuario, repositorio=repo)
    assert not resultado.ok and resultado.valor is None
    conteo["n"] = 0

    def app():
        import streamlit as st
        from homelens.ui.progreso import renderizar_pantalla_progreso
        renderizar_pantalla_progreso(repositorio=st.session_state.repo_prueba)

    at = AppTest.from_function(app, default_timeout=30)
    at.session_state.usuario = usuario
    at.session_state.repo_prueba = repo
    at.run()
    assert not at.exception and at.error and not at.metric


@pytest.mark.parametrize("limite", ["pixeles", "bytes"])
def test_foto_excesiva_se_rechaza_en_ambos_flujos_antes_de_gemini(limite):
    from types import SimpleNamespace
    buffer = io.BytesIO()
    Image.new("RGB", (10, 10)).save(buffer, format="PNG")
    contenido = bytearray(buffer.getvalue())
    contenido[16:24] = struct.pack(">II", 8000, 6000)
    contenido[29:33] = struct.pack(">I", zlib.crc32(contenido[12:29]) & 0xffffffff)
    esperado = "40 megapíxeles"
    if limite == "bytes":
        contenido = bytearray(b"x" * 10_000_001)
        esperado = "límite permitido"

    def app():
        from types import SimpleNamespace
        import streamlit as st
        from homelens.ui.estado import inicializar_estado_sesion
        from homelens.ui.captura import renderizar_pantalla_captura
        inicializar_estado_sesion()
        renderizar_pantalla_captura(SimpleNamespace(max_image_size_bytes=10_000_000))

    with patch("streamlit.file_uploader", return_value=SimpleNamespace(getvalue=lambda: bytes(contenido))), \
         patch("homelens.ui.captura.analizar_exploracion") as gemini:
        at = AppTest.from_function(app).run()
    assert not at.exception
    assert any(esperado in error.value for error in at.error)
    assert not any(b.key == "btn_iniciar_analisis" for b in at.button)
    gemini.assert_not_called()

    from tests.test_find_it import TestPantallaFindItParte12
    at_find = TestPantallaFindItParte12()._construir_apptest("ENCONTRADO", simulacion=False)
    with patch("streamlit.file_uploader", return_value=SimpleNamespace(getvalue=lambda: bytes(contenido))), \
         patch("homelens.ui.find_it.verificar_find_it") as verificador:
        at_find.run()
    assert not at_find.exception
    # El simulador de Find It configura un máximo de 5 MB, y usa la misma validación.
    assert any(esperado in error.value for error in at_find.error)
    assert not any(b.key == "btn_verificar_find_it" for b in at_find.button)
    verificador.assert_not_called()
