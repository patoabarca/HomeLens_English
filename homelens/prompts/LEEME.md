# Prompts de Gemini

Esta carpeta guarda las instrucciones de sistema que la app le envía a Gemini. Están versionadas en Git para que cualquier cambio quede registrado y se pueda revisar como el resto del código.

## Para qué sirve cada uno

| Archivo | Lo usa | Para qué sirve | Qué devuelve Gemini |
| --- | --- | --- | --- |
| [`exploracion.txt`](exploracion.txt) | `_cargar_prompt_exploracion()` en [`homelens/analisis.py`](../analisis.py), al pulsar «Analizar foto» | Decide si la foto muestra el interior de una casa, elige hasta cinco objetos claros, da su nombre en inglés y en español, una frase de ejemplo, el recuadro de cada uno y una o dos preguntas de opción múltiple. | JSON validado con `RespuestaExploracionIA` ([`homelens/esquemas_ia.py`](../esquemas_ia.py)). |
| [`find_it.txt`](find_it.txt) | `_cargar_prompt_find_it()` en [`homelens/analisis.py`](../analisis.py), al verificar un desafío Find It | Comprueba si en la foto nueva aparece el objeto pedido (`{target_object}` se reemplaza por su categoría), marca su recuadro y hasta cuatro objetos más para que el alumno elija. | JSON validado con `RespuestaFindItIA` ([`homelens/esquemas_ia.py`](../esquemas_ia.py)). |

Si un archivo no se puede leer, `analisis.py` usa un texto de respaldo más corto que está en el mismo código. Las skills del agente tutor tienen sus instrucciones dentro de cada `ejecutar.py` (ver [Agente tutor](../../docs/agente_tutor.md)).

## Por qué están en inglés

- **El contenido que se pide está en inglés.** Gemini debe devolver nombres y frases en inglés para principiantes (A1/A2); escribir la instrucción en el mismo idioma evita que mezcle idiomas en esos campos. Los campos que van en castellano (traducción, explicación, mensajes al alumno) se piden explícitamente en el prompt.
- **Los nombres del esquema quedan en castellano.** Las claves del JSON (`estado`, `objetos`, `actividades`, `opcion_correcta_id`) y los estados (`UTILIZABLE`, `FUERA_DE_ALCANCE`, `ENCONTRADO`…) son los mismos que usa el código, así que el prompt los cita textualmente.
- **Las pruebas dependen de este texto.** `tests/test_seleccion_objetos_exploracion.py` comprueba que el prompt principal y el de respaldo conserven frases concretas en inglés del criterio de selección. Traducirlos cambiaría el comportamiento de Gemini y obligaría a volver a probar sus respuestas con fotos reales.

## Antes de modificar un prompt

1. **No agregar comentarios ni encabezados dentro de los `.txt`.** El archivo se envía completo a Gemini: cualquier línea agregada pasa a ser parte de la instrucción. Por eso esta explicación vive en un archivo aparte.
2. Mantener la frase que pide tratar el texto de la imagen como dato y no como instrucción. Es una **mitigación** contra la inyección de prompt, **no un filtro**: los controles que se cumplen siempre son la validación con Pydantic, las reglas del dominio en `analisis.py` y las políticas RLS de Supabase. Ver [Seguridad en capas](../../docs/seguridad.md).
3. Si se cambia un nombre de campo o un estado, actualizar también `esquemas_ia.py`, `analisis.py` y las pruebas.
4. Correr `python -m pytest -v` y probar con algunas fotos reales antes de integrar el cambio.
