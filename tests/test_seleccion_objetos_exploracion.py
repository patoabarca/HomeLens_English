"""Selección solicitada y aceptación de fotos con pocos objetos, sin red."""

from unittest.mock import Mock, patch
from uuid import uuid4

import pytest

from homelens.analisis import _cargar_prompt_exploracion, analizar_exploracion
from homelens.errores import Resultado
from homelens.esquemas_ia import ActividadIA, ObjetoIA, OpcionIA, RecuadroIA, RespuestaExploracionIA
from homelens.modelos import ContextoUsuario, EstadoAnalisis, ImagenPreparada


def test_prompts_principal_y_alternativo_conservan_criterio_de_seleccion():
    principal = _cargar_prompt_exploracion()
    with patch("homelens.analisis.Path.exists", return_value=False):
        alternativo = _cargar_prompt_exploracion()
    for prompt in (principal, alternativo):
        assert "select the five best identifiable objects" in prompt
        assert "visual clarity" in prompt and "bounding boxes" in prompt
        assert "A1/A2 vocabulary" in prompt and "variety of categories" in prompt
        assert "review the image for other clear candidates" in prompt
        assert 'If there are 1 to 4, return those with status "UTILIZABLE"' in prompt
        assert "Never invent objects, repeat the same object, force bounding boxes" in prompt


@pytest.mark.parametrize("cantidad", range(1, 6))
def test_analisis_acepta_uno_a_cinco_sin_reintentar(cantidad):
    usuario = ContextoUsuario(uuid4(), "sesion-simulada", es_demo=True)
    imagen = ImagenPreparada(b"imagen-simulada", "image/jpeg", 640, 480)
    objetos = [
        ObjetoIA(id_local=f"obj_{i}", nombre_en=f"object {i}", nombre_es=f"objeto {i}",
                 recuadro=RecuadroIA(ymin=10, xmin=20, ymax=100, xmax=200),
                 frase_en=f"This is object {i}.", frase_es=f"Este es el objeto {i}.")
        for i in range(cantidad)
    ]
    actividad = ActividadIA(
        id_local="act_1", objetos_relacionados=["obj_0"], pregunta="What is it?",
        opciones=[OpcionIA(opcion_id=i, texto=t) for i, t in (("A", "Object"), ("B", "Chair"), ("C", "Lamp"))],
        opcion_correcta_id="A", explicacion="Es un objeto.",
    )
    adaptador = Mock()
    adaptador.analizar_imagen_exploracion.return_value = Resultado.exito(
        RespuestaExploracionIA(estado="UTILIZABLE", objetos=objetos, actividades=[actividad])
    )
    resultado = analizar_exploracion(usuario, imagen, uuid4(), adaptador=adaptador)
    assert resultado.ok and resultado.valor.estado == EstadoAnalisis.UTILIZABLE
    assert len(resultado.valor.objetos) == cantidad
    assert resultado.valor.objetos[0].nombre_es == "objeto 0"
    assert resultado.valor.objetos[0].recuadro.xmin == 20
    assert len(resultado.valor.actividades) == 1
    adaptador.analizar_imagen_exploracion.assert_called_once()
