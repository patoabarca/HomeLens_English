"""Find It con otros objetos en la foto: el alumno señala cuál es el buscado."""

import json
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock
from uuid import uuid4

import pytest
from streamlit.testing.v1 import AppTest

from homelens.analisis import _otros_recuadros_find_it, verificar_find_it
from homelens.integraciones.gemini import AdaptadorGemini
from homelens.modelos import (
    ContextoUsuario, DesafioFindIt, EstadoFindIt, ImagenPreparada, RecuadroNormalizado,
    ResultadoIntento, VerificacionFindIt,
)
from homelens.ui.find_it import _mezclar_opciones

OBJETIVO = {"ymin": 100, "xmin": 100, "ymax": 500, "xmax": 300}
OTRO = {"ymin": 100, "xmin": 400, "ymax": 500, "xmax": 600}


def _verificar(payload):
    cliente = MagicMock()
    cliente.models.generate_content.return_value = SimpleNamespace(text=json.dumps(payload), usage_metadata=None)
    usuario = ContextoUsuario(user_id=uuid4(), sesion_id="sesion-prueba")
    desafio = DesafioFindIt(uuid4(), usuario.user_id, uuid4(), "chair", "silla", datetime.now(timezone.utc))
    return verificar_find_it(
        usuario, ImagenPreparada(b"foto", "image/jpeg", 100, 100), desafio, uuid4(),
        adaptador=AdaptadorGemini(cliente=cliente, max_reintentos=0), repositorio=MagicMock(),
    ).valor


def _objeto(nombre, recuadro):
    return {"nombre_en": nombre, "recuadro": recuadro}


def test_solo_queda_un_objeto_por_tipo_y_ninguno_del_buscado():
    libre = [{"ymin": 600, "xmin": x, "ymax": 900, "xmax": x + 90} for x in (0, 100, 200, 300, 400)]

    verificacion = _verificar({
        "estado": "ENCONTRADO", "mensaje": "ok", "recuadro_encontrado": OBJETIVO,
        "otros_objetos": [
            _objeto("chair", libre[0]), _objeto("Office Chairs", libre[1]),  # el buscado es "chair"
            _objeto("lamp", libre[2]), _objeto("desk lamp", libre[3]), _objeto("table", libre[4]),
        ],
    })

    assert [r.xmin for r in verificacion.otros_recuadros] == [200, 400]


def test_se_descartan_recuadros_invalidos_repetidos_o_sobrantes():
    casi_el_objetivo = {"ymin": 110, "xmin": 105, "ymax": 505, "xmax": 305}
    invalido = {"ymin": 500, "xmin": 100, "ymax": 100, "xmax": 300}
    extras = [{"ymin": 600, "xmin": x, "ymax": 900, "xmax": x + 90} for x in (0, 100, 200, 300)]

    verificacion = _verificar({
        "estado": "ENCONTRADO", "mensaje": "ok", "recuadro_encontrado": OBJETIVO,
        "otros_objetos": [
            _objeto(nombre, recuadro) for nombre, recuadro in zip(
                ("table", "lamp", "mug", "book", "key", "spoon", "clock", "sofa"),
                [casi_el_objetivo, invalido, OTRO, OTRO, *extras],
            )
        ],
    })

    assert [r.xmin for r in verificacion.otros_recuadros] == [400, 0, 100]


@pytest.mark.parametrize(("objetivo", "sinonimo"), [
    ("sofa", "couches"), ("TV", "television set"), ("mug", "coffee cups"),
    ("carpets", "rug"), ("kitchen trash cans", "bin"), ("wardrobe", "closets"),
    ("fridge", "refrigerator"), ("throw pillow", "cushion"),
])
def test_descarta_sinonimos_en_ambos_sentidos(objetivo, sinonimo):
    objetivo_box = RecuadroNormalizado(**OBJETIVO)
    otro_box = RecuadroNormalizado(**OTRO)
    for buscado, alias in [(objetivo, sinonimo), (sinonimo, objetivo)]:
        candidatos = [SimpleNamespace(nombre_en=n, recuadro=otro_box) for n in (alias, "book")]
        assert _otros_recuadros_find_it(objetivo_box, buscado, candidatos[:1]) == ()
        assert _otros_recuadros_find_it(objetivo_box, buscado, candidatos) == (otro_box,)


def test_limite_de_tres_distractores():
    candidatos = [
        SimpleNamespace(nombre_en=n, recuadro=RecuadroNormalizado(600, i*100, 900, i*100 + 90))
        for i, n in enumerate(("lamp", "book", "key", "spoon"))
    ]
    assert _otros_recuadros_find_it(RecuadroNormalizado(**OBJETIVO), "chair", candidatos) == tuple(
        c.recuadro for c in candidatos[:3]
    )


@pytest.mark.parametrize(("alto", "ancho", "hay_eleccion"), [
    (99, 100, False), (100, 100, True), (900, 1000, True), (901, 1000, False),
])
def test_eleccion_segun_area_del_objetivo(alto, ancho, hay_eleccion):
    verificacion = VerificacionFindIt(
        EstadoFindIt.ENCONTRADO, "ok", RecuadroNormalizado(0, 0, alto, ancho),
        (RecuadroNormalizado(**OTRO),),
    )
    assert bool(_mezclar_opciones(verificacion)) == hay_eleccion


def test_sin_otros_recuadros_la_respuesta_sigue_siendo_valida():
    verificacion = _verificar({"estado": "ENCONTRADO", "mensaje": "ok", "recuadro_encontrado": OBJETIVO})

    assert verificacion.otros_recuadros == ()


def test_si_no_se_encontro_no_hay_nada_que_elegir():
    verificacion = _verificar({
        "estado": "NO_ENCONTRADO", "mensaje": "no", "recuadro_encontrado": None, "otros_objetos": [_objeto("lamp", OTRO)],
    })

    assert verificacion.otros_recuadros == ()


SCRIPT = """
from io import BytesIO
from uuid import UUID

import streamlit as st
from PIL import Image

from homelens.config import cargar_configuracion
from homelens.errores import Resultado
from homelens.modelos import (ContextoUsuario, EstadoFindIt, ImagenPreparada, RecuadroNormalizado,
                              VerificacionFindIt)
from homelens.ui.estado import inicializar_estado_sesion
from homelens.ui.find_it import renderizar_pantalla_find_it

inicializar_estado_sesion()
st.session_state.usuario = ContextoUsuario(user_id=UUID(int=1), sesion_id="local_demo_session", es_demo=True)
if "find_it_imagen_bytes" not in st.session_state or st.session_state.find_it_imagen_bytes is None:
    if not st.session_state.get("sin_foto"):
        salida = BytesIO()
        Image.new("RGB", (300, 200), "white").save(salida, format="JPEG")
        st.session_state.find_it_imagen_bytes = salida.getvalue()
        st.session_state.find_it_imagen_preparada = ImagenPreparada(salida.getvalue(), "image/jpeg", 300, 200)


def verificar(usuario, imagen, desafio, operacion_id):
    st.session_state.llamadas = st.session_state.get("llamadas", 0) + 1
    return Resultado.exito(VerificacionFindIt(
        EstadoFindIt.ENCONTRADO, "¡La encontraste!", RecuadroNormalizado(*st.session_state.get(
            "coordenadas_objetivo", (100, 100, 500, 300))),
        (RecuadroNormalizado(100, 400, 500, 600), RecuadroNormalizado(100, 700, 500, 900)),
    ))


renderizar_pantalla_find_it(cargar_configuracion().valor, verificar_fn=verificar)
"""


def _verificado() -> AppTest:
    app = AppTest.from_string(SCRIPT, default_timeout=30).run()
    app.button(key="btn_verificar_find_it").click().run()
    assert not app.exception
    return app


def _intentos(app: AppTest) -> list:
    return list(app.session_state["_intentos_demo"].values())


def _elegir(app: AppTest, correcto: bool) -> None:
    posicion = next(i for i, o in enumerate(app.session_state["find_it_opciones"]) if o["correcto"] == correcto)
    app.button(key=f"btn_find_it_recuadro_{posicion}").click().run()
    assert not app.exception


def test_antes_de_elegir_no_se_revela_ni_se_guarda_el_resultado():
    app = _verificado()

    assert len(app.session_state["find_it_opciones"]) == 3
    assert not app.success and not app.error
    assert app.session_state["find_it_ultimo_intento"] is None
    assert _intentos(app) == []
    assert all(b.key != "btn_verificar_find_it" for b in app.button)


def test_elegir_bien_guarda_un_unico_intento_correcto():
    app = _verificado()

    _elegir(app, correcto=True)
    app.run()

    assert "¡Encontrado!" in app.success[0].value
    assert [i.resultado for i in _intentos(app)] == [ResultadoIntento.CORRECTO]
    assert app.session_state["llamadas"] == 1


def test_elegir_otro_guarda_correcto_e_indica_el_recuadro():
    app = _verificado()

    _elegir(app, correcto=False)

    correcto = next(n for n, o in enumerate(app.session_state["find_it_opciones"], start=1) if o["correcto"])
    assert not app.error and not app.success
    assert f"Casi, era el recuadro {correcto}, marcado en verde." in app.info[0].value
    assert [i.resultado for i in _intentos(app)] == [ResultadoIntento.CORRECTO]
    assert all(b.disabled for b in app.button if b.key.startswith("btn_find_it_recuadro_"))


def test_recuadro_raro_muestra_y_guarda_el_resultado_directo():
    app = AppTest.from_string(SCRIPT, default_timeout=30).run()
    app.session_state["coordenadas_objetivo"] = (0, 0, 50, 50)
    app.button(key="btn_verificar_find_it").click().run()

    assert not app.exception
    assert app.session_state["find_it_opciones"] is None
    assert "¡Encontrado!" in app.success[0].value
    assert [i.resultado for i in _intentos(app)] == [ResultadoIntento.CORRECTO]


def test_volver_a_intentar_descarta_las_opciones():
    app = _verificado()
    app.session_state["sin_foto"] = True

    app.button(key="btn_reintentar_find_it").click().run()

    assert app.session_state["find_it_opciones"] is None
    assert _intentos(app) == []
