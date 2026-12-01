"""Recuperación y presentación del historial de cuestionarios."""

from datetime import datetime, timezone
from unittest.mock import patch
from uuid import UUID, uuid4

import pytest
from streamlit.testing.v1 import AppTest

from homelens.datos.supabase import RepositorioSupabase
from homelens.errores import Resultado
from homelens.modelos import (
    Actividad, ContextoUsuario, EstadoAnalisis, Exploracion, IntentoPractica,
    ObjetoEducativo, Opcion, RecuadroNormalizado, TipoIntento,
)
from tests.test_repositorio_supabase import MockSupabaseClient


def _datos(usuario, sufijo):
    exp_id, obj_id, act_id = uuid4(), uuid4(), uuid4()
    objeto = ObjetoEducativo(obj_id, exp_id, f"Object {sufijo}", f"Objeto {sufijo}",
                             RecuadroNormalizado(0, 0, 500, 500), "", "")
    actividad = Actividad(act_id, exp_id, [obj_id], f"Pregunta {sufijo}",
                          [Opcion("id-a", f"Respuesta {sufijo}"), Opcion("id-b", "Otra"), Opcion("id-c", "Tercera")],
                          "id-a", "Explicación")
    exp = Exploracion(exp_id, usuario.user_id, datetime.now(timezone.utc), EstadoAnalisis.UTILIZABLE, [objeto], [actividad])
    intento = IntentoPractica(uuid4(), usuario.user_id, TipoIntento.CUESTIONARIO, datetime.now(timezone.utc),
                             actividad_id=act_id, opcion_elegida_id="id-a", objeto_ids=[obj_id])
    return exp, intento


def _pantalla(usuario, repo, exploracion=None):
    def app():
        import streamlit as st
        from homelens.ui.cuestionarios import _renderizar_repaso_intentos_cuestionario
        _renderizar_repaso_intentos_cuestionario(st.session_state.usuario, st.session_state.repo, st.session_state.exploracion)

    at = AppTest.from_function(app, default_timeout=20)
    at.session_state.usuario = usuario
    at.session_state.repo = repo
    at.session_state.exploracion = exploracion
    return at.run()


@pytest.mark.parametrize("activa", ["ninguna", "otra", "misma"])
def test_historial_recupera_pregunta_y_opcion(activa):
    usuario = ContextoUsuario(uuid4(), "demo", es_demo=True)
    exp, intento = _datos(usuario, "guardada")
    otra, _ = _datos(usuario, "otra")
    repo = RepositorioSupabase(almacen_demo={exp.exploracion_id: exp}, almacen_intentos_demo={intento.intento_id: intento})
    abierta = {"ninguna": None, "otra": otra, "misma": exp}[activa]
    with patch.object(repo, "buscar_datos_cuestionarios", wraps=repo.buscar_datos_cuestionarios) as buscar:
        at = _pantalla(usuario, repo, abierta)
    assert not at.exception
    assert any("Pregunta guardada" in m.value for m in at.markdown)
    assert any("Respuesta guardada" in c.value and "Object guardada" in c.value for c in at.caption)
    assert not any("id-a" in c.value for c in at.caption)
    assert buscar.call_count == (0 if activa == "misma" else 1)


def test_varias_exploraciones_y_texto_externo_literal():
    usuario = ContextoUsuario(uuid4(), "demo", es_demo=True)
    entradas = [_datos(usuario, s) for s in ("uno", "dos", "[enlace](https://ejemplo.invalid) <b>texto</b>")]
    repo = RepositorioSupabase(almacen_demo={e.exploracion_id: e for e, _ in entradas},
                              almacen_intentos_demo={i.intento_id: i for _, i in entradas})
    with patch.object(repo, "buscar_datos_cuestionarios", wraps=repo.buscar_datos_cuestionarios) as buscar:
        at = _pantalla(usuario, repo)
    assert not at.exception and buscar.call_count == 1
    assert all(any(f"Pregunta {s}" in m.value for m in at.markdown) for s in ("uno", "dos"))
    texto = " ".join(m.value for m in at.markdown) + " ".join(c.value for c in at.caption)
    assert "&lt;b&gt;texto&lt;/b&gt;" in texto
    assert r"\[enlace\]" in texto and "https\u2060&#58;\u2060" in texto


def test_actividad_u_opcion_inexistente_no_muestra_identificadores():
    usuario = ContextoUsuario(uuid4(), "demo", es_demo=True)
    exp, intento = _datos(usuario, "uno")
    from dataclasses import replace
    inexistente = replace(intento, intento_id=uuid4(), actividad_id=uuid4(), opcion_elegida_id="id-secreto")
    opcion_borrada = replace(intento, opcion_elegida_id="id-borrado")
    repo = RepositorioSupabase(almacen_demo={exp.exploracion_id: exp},
                              almacen_intentos_demo={i.intento_id: i for i in (inexistente, opcion_borrada)})
    at = _pantalla(usuario, repo)
    texto = " ".join(x.value for x in [*at.caption, *at.markdown])
    assert not at.exception and "No disponible" in texto and "Opción no disponible" in texto
    assert "id-secreto" not in texto and "id-borrado" not in texto and str(inexistente.actividad_id) not in texto


@pytest.mark.parametrize("lanza", [False, True])
def test_falla_de_consulta_no_rompe_pantalla(lanza):
    usuario = ContextoUsuario(uuid4(), "demo", es_demo=True)
    _, intento = _datos(usuario, "uno")
    repo = RepositorioSupabase(almacen_intentos_demo={intento.intento_id: intento})
    error = RuntimeError("dato interno") if lanza else Resultado.fallo(codigo="error", mensaje_usuario="dato interno")
    with patch.object(repo, "buscar_datos_cuestionarios", side_effect=error if lanza else None,
                      return_value=None if lanza else error):
        at = _pantalla(usuario, repo)
    assert not at.exception and any("No se pudieron recuperar" in w.value for w in at.warning)
    assert all("dato interno" not in w.value for w in at.warning)
    assert any("No disponible" in c.value for c in at.caption)


def test_aislamiento_entre_usuarios_y_exploracion_activa_ajena():
    usuario = ContextoUsuario(uuid4(), "demo", es_demo=True)
    otro = ContextoUsuario(uuid4(), "otro", es_demo=True)
    exp, intento = _datos(usuario, "propia")
    ajena, intento_ajeno = _datos(otro, "privada")
    repo = RepositorioSupabase(almacen_demo={e.exploracion_id: e for e in (exp, ajena)},
                              almacen_intentos_demo={i.intento_id: i for i in (intento, intento_ajeno)})
    at = _pantalla(usuario, repo, ajena)
    texto = " ".join(x.value for x in [*at.markdown, *at.caption])
    assert not at.exception and "Pregunta propia" in texto and "privada" not in texto
    resultado = repo.buscar_datos_cuestionarios(usuario, {ajena.actividades[0].actividad_id}, {ajena.objetos[0].objeto_id})
    assert resultado.ok and resultado.valor == ({}, {})


def test_consulta_paginas_sin_limite_de_50_y_con_filtro_usuario():
    usuario = ContextoUsuario(uuid4(), "token-a")
    otro = ContextoUsuario(uuid4(), "token-b")
    exp, intento = _datos(usuario, "antigua")
    ajena, _ = _datos(otro, "ajena")
    cliente = MockSupabaseClient()
    fecha = "2026-11-20T12:00:00+00:00"
    filas = [{"id": str(UUID(int=i)), "user_id": str(usuario.user_id), "creada_en": fecha,
              "actividades": [], "objetos": []} for i in range(2, 1003)]
    fila = {"id": str(UUID(int=1)), "user_id": str(usuario.user_id), "creada_en": fecha,
            "actividades": RepositorioSupabase._serializar_actividades(exp.actividades),
            "objetos": RepositorioSupabase._serializar_objetos(exp.objetos)}
    fila_ajena = {"id": str(uuid4()), "user_id": str(otro.user_id), "creada_en": fecha,
                  "actividades": RepositorioSupabase._serializar_actividades(ajena.actividades),
                  "objetos": RepositorioSupabase._serializar_objetos(ajena.objetos)}
    cliente.db["exploraciones"] = filas + [fila, fila_ajena]
    repo = RepositorioSupabase(cliente_supabase=cliente)
    with patch.object(cliente, "table", wraps=cliente.table) as tabla:
        resultado = repo.buscar_datos_cuestionarios(usuario, {intento.actividad_id}, set(intento.objeto_ids))
    assert resultado.ok and resultado.valor[0][intento.actividad_id].pregunta == "Pregunta antigua"
    assert resultado.valor[1][intento.objeto_ids[0]] == "Object antigua (Objeto antigua)"
    assert tabla.call_count == 2
    privado = repo.buscar_datos_cuestionarios(usuario, {ajena.actividades[0].actividad_id}, {ajena.objetos[0].objeto_id})
    assert privado.ok and privado.valor == ({}, {})


def test_cantidad_de_consultas_en_pantalla_con_varios_intentos():
    usuario = ContextoUsuario(uuid4(), "token")
    entradas = [_datos(usuario, str(i)) for i in range(3)]
    cliente = MockSupabaseClient()
    cliente.db["intentos_practica"] = [RepositorioSupabase._serializar_intento(i) for _, i in entradas]
    cliente.db["exploraciones"] = [
        {"id": str(e.exploracion_id), "user_id": str(usuario.user_id), "creada_en": e.creada_en.isoformat(),
         "actividades": RepositorioSupabase._serializar_actividades(e.actividades),
         "objetos": RepositorioSupabase._serializar_objetos(e.objetos)} for e, _ in entradas
    ]
    repo = RepositorioSupabase(cliente_supabase=cliente)
    with patch.object(cliente, "table", wraps=cliente.table) as tabla:
        at = _pantalla(usuario, repo)
    assert not at.exception
    assert all(any(f"Pregunta {i}" in m.value for m in at.markdown) for i in range(3))
    assert [c.args[0] for c in tabla.call_args_list] == ["intentos_practica", "intentos_practica", "exploraciones"]


def test_paginacion_continua_si_el_servidor_limita_el_tamano():
    usuario = ContextoUsuario(uuid4(), "token")
    exp, intento = _datos(usuario, "antigua")
    cliente = MockSupabaseClient()
    fecha = "2026-11-20T12:00:00+00:00"
    cliente.db["exploraciones"] = [
        {"id": str(UUID(int=i)), "user_id": str(usuario.user_id), "creada_en": fecha,
         "actividades": [], "objetos": []} for i in range(2, 62)
    ] + [{"id": str(UUID(int=1)), "user_id": str(usuario.user_id), "creada_en": fecha,
          "actividades": RepositorioSupabase._serializar_actividades(exp.actividades), "objetos": []}]
    original = cliente.table

    def tabla(nombre):
        query = original(nombre)
        ejecutar = query.execute

        def limitado():
            respuesta = ejecutar()
            respuesta.data = respuesta.data[:25]
            return respuesta

        query.execute = limitado
        return query

    with patch.object(cliente, "table", side_effect=tabla) as consultas:
        resultado = RepositorioSupabase(cliente_supabase=cliente).buscar_datos_cuestionarios(
            usuario, {intento.actividad_id}, set()
        )
    assert resultado.ok and intento.actividad_id in resultado.valor[0]
    assert consultas.call_count == 3
