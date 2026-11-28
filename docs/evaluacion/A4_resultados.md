# A4 — Resultados del piloto y preparación de la evaluación definitiva

**Cierre del piloto real de Cocina: 31 de octubre de 2026.** Se completó una ejecución real y su revisión humana, con dos campos de pertinencia aún pendientes y declarados. Estos resultados corresponden a **una única fotografía sintética piloto**; no representan el desempeño general de Gemini. La evidencia local posterior incluye una simulación de 30 imágenes sintéticas, pero no una llamada real para esas imágenes ni para fotografías reales.

## Configuración, alcance y trazabilidad

Se evaluó Cocina (`cvat_piloto_v1_2`), generada por el equipo con ChatGPT (OpenAI), sin fotografías de terceros como referencia y con autorización registrada para evaluación académica, envío a Gemini y conservación de resultados. Las otras cuatro fotografías del piloto no se ejecutaron y mantienen sus permisos pendientes.

La ejecución real `gemini36_piloto_cocina_una_v2` utilizó `gemini-3.6-flash`, una imagen, una solicitud y cero reintentos. A2 reutilizó la integración, el prompt y el esquema estructurado de la aplicación. No se envió temperatura ni configuración explícita de razonamiento; el valor `medium` registrado corresponde al predeterminado documentado del proveedor. El JSON y sus coordenadas superaron las validaciones de la aplicación; ello no demuestra por sí solo que los objetos sean correctos.

La fuente de esta síntesis es el informe A3 posterior a la revisión humana: `data/evaluacion/resultados/gemini36_piloto_cocina_una_v2/informes/informe_6bc7f76a3ce9/`, generado el `2026-10-31T22:25:28.441563+00:00`. Conserva el resumen, detalles y `revision_aplicada.csv`. Los registros privados de A2 conservan configuración, versiones, hashes y respuesta original. Esta documentación publica sólo la síntesis académica; fotografías, respuestas completas, revisiones privadas, credenciales y certificados permanecen fuera de Git.

## Resultados de una fotografía piloto

| Indicador | Numerador / denominador | Resultado y alcance |
|---|---|---|
| Respuestas válidas | 1 / 1 fotografía ejecutada | Cuatro fotografías del piloto no ejecutadas |
| Precisión de identificación | 4 correctas / 4 detecciones resueltas | 100 %; ninguna identificación pendiente |
| Fracción confirmada del total | 4 / 4 detecciones devueltas | 100 % |
| Cobertura CVAT | 2 referencias emparejadas / 5 referencias de Cocina | 40 % del inventario anotado |
| IoU promedio | Suma 1,4918909407 / 2 pares confirmados | 0,7459 |
| Pares con IoU ≥ 0,50 | 2 / 2 pares confirmados | Ambos superan el umbral |
| Detección y ubicación, criterio conjunto de A3 | 2 pares con IoU ≥ 0,50 / 4 detecciones resueltas | 50 %; no es mAP |
| Nombres y traducciones | 4 correctas / 4 revisadas | 100 % |
| Gramática inglesa | 4 correctas / 4 revisadas | 100 % |
| Gramática española | 4 correctas / 4 revisadas | 100 % |
| Pertinencia inglesa | 3 correctas / 3 revisadas | 100 % entre revisadas; 1 caso pendiente |
| Pertinencia española | 3 correctas / 3 revisadas | 100 % entre revisadas; 1 caso pendiente |
| Tiempo de análisis M3 | Una respuesta exitosa | 10,40 s (valor conservado: 10,3963274 s) |

Con una sola respuesta exitosa, promedio, mediana, mínimo y máximo de tiempo coinciden; no permiten caracterizar la variabilidad de latencia. El recálculo local de A3 no añadió llamadas ni mediciones de Gemini.

## Decisiones humanas y limitaciones de las anotaciones

| Detección | Decisión visual confirmada | Efecto en las métricas |
|---|---|---|
| G1 `bar stool` | Correcta; misma instancia que R8 `Chair` | Par aprobado; IoU 0,8436924979 |
| G2 `kitchen island` | Correcta; la isla no estaba anotada en CVAT. No corresponde a R9 `Cabinet` | Sin referencia: cuenta en identificación, sin aportar cobertura ni IoU |
| G3 `pendant light` | Correcta; Gemini delimitó una lámpara y R6 `Lamp` agrupaba varias | Sin correspondencia individual aprobada: cuenta en identificación, sin aportar cobertura ni IoU |
| G4 `refrigerator` | Correcta; corresponde a R10 `Refrigerator` | Par aprobado; IoU 0,6481984429 |

Quedan dos detecciones correctas sin pareja y tres referencias CVAT sin pareja: R6 `Lamp`, R7 `Window` y R9 `Cabinet`. No se asigna IoU cero a las detecciones sin referencia. La cobertura describe las cinco referencias anotadas de Cocina, no todos los objetos presentes en la escena. Las diferencias de granularidad entre una instancia y un grupo impiden comparar directamente sus recuadros y afectan qué pares pueden aportar a cobertura e IoU. No se cambiaron cajas, equivalencias ni denominadores para mejorar los valores.

La frase de G2 afirma que la encimera es de mármol. Su apariencia en la fotografía no permite confirmar el material real. Traducción y gramática fueron aprobadas; la pertinencia sigue pendiente en inglés y español. Es un mismo caso con dos campos pendientes, excluidos de los respectivos denominadores de pertinencia revisada; no se calificaron automáticamente como incorrectos.

El inventario CVAT no exhaustivo, la muestra de una sola escena sintética, el máximo de cinco detecciones por fotografía, la revisión humana y la variabilidad generativa limitan la interpretación. El piloto permitió comprobar el flujo técnico y detectar necesidades de etiquetado; no permite estimar desempeño general, comparar procedencias ni atribuir mejoras al modelo. HomeLens utiliza un modelo preentrenado: estas imágenes no entrenan ni ajustan sus pesos.

## Conservación de los intentos

El primer intento `gemini36_piloto_cocina_una_v1` falló por validación de la cadena TLS antes de obtener una respuesta válida. Sus resultados e informe permanecen separados. Tras la configuración TLS local verificada, se autorizó la nueva ejecución `gemini36_piloto_cocina_una_v2`; no se reemplazó el fallo ni se mezcló su duración con la respuesta exitosa. No hubo llamadas reales adicionales a las otras cuatro imágenes del piloto.

Dentro de v2 se conservaron el informe automático inicial `informe_b05b75b32db4`, el CSV anterior a las decisiones humanas y el nuevo informe `informe_6bc7f76a3ce9`. El cierre conserva expresamente los dos campos lingüísticos pendientes. Las ejecuciones simuladas posteriores se inventarían aparte y no se presentan como llamadas a Gemini.

## Inventario de las corridas locales

Se revisaron los registros ignorados por Git en `data/evaluacion/resultados/`, incluidos `ejecucion.json`, `respuestas.csv`, los informes A3 y las decisiones de revisión humana. Las fechas son UTC. En las filas simuladas, el modelo es el modelo objetivo registrado: no se llamó a ese modelo.

| Corrida | Fecha | Origen de imágenes | Tipo y modelo registrado | Resultado, fallos y revisión |
|---|---|---|---|---|
| `gemini36_piloto_cocina_una_v1` | 2026-10-31 | Sintética, Cocina (`cvat_piloto_v1_2`) | Llamada real a `gemini-3.6-flash` | 1 imagen intentada: 0 respuestas válidas, 1 fallida por TLS; 4 del piloto no ejecutadas. El A3 no tiene denominador para métricas de calidad. |
| `gemini36_piloto_cocina_una_v2` | 2026-10-31 | Sintética, Cocina (`cvat_piloto_v1_2`) | Llamada real a `gemini-3.6-flash` | 1 válida, 0 fallidas, 4 no ejecutadas; A3 y revisión humana final disponibles. Sus métricas se detallan arriba. |
| `simulacion_piloto_a2a3_v1` | 2026-10-31 | Sintéticas, 5 imágenes | Simulación con fixtures; objetivo `gemini-2.5-flash` | 5/5 respuestas fixture válidas, 0 fallidas, 0 no ejecutadas; 5 registros de salida pendientes de revisión humana. |
| `simulacion_piloto_a2a3_verificada` | 2026-10-31 | Sintéticas, 5 imágenes | Simulación con fixtures; objetivo `gemini-2.5-flash` | 5/5 válidas, 0 fallidas, 0 no ejecutadas; 5 registros de salida pendientes de revisión humana. |
| `simulacion_piloto_gemini36_v1` | 2026-10-31 | Sintéticas, 5 imágenes | Simulación con fixtures; objetivo `gemini-3.6-flash` | 5/5 válidas, 0 fallidas, 0 no ejecutadas; 5 registros de salida pendientes de revisión humana. |
| `verificacion_una_sin_reintentos_a932f4b4` | 2026-10-31 | Sintética, `cvat_piloto_v1_1` | Simulación con fixture; objetivo `gemini-3.6-flash` | 1/1 válida, 0 fallidas; no tiene informe A3 ni CSV de revisión humana. |
| `simulacion_validacion_evaluacion_sintetica_lucas_v1` | 2026-11-10 | Sintéticas, 30 imágenes | Simulación con fixtures; objetivo `gemini-2.5-flash` | 30/30 válidas, 0 fallidas, 0 no ejecutadas; sus 30 filas de salida siguen pendientes de revisión humana. A3 cuenta 541 referencias de CVAT. |

Las ejecuciones simuladas sí tienen respuestas e informes A3, pero éstos describen datos generados por fixtures. No son precisión, cobertura, IoU ni latencia de Gemini y no se usan como resultados de calidad. Sus duraciones submilisegundo/milisegundo son de simulación. En las simulaciones de cinco imágenes, las cinco filas de revisión humana están pendientes; en la de 30, las 30 filas están pendientes. La aprobación humana del manifiesto de las fotografías no equivale a revisar las salidas del modelo.

Los registros disponibles usan el mismo prompt (`prompt_sha256`: `95ffe11fb762aab280d5a774a010a6b7c57599b644124a8a990063904a098fd7`) y esquema versión 1 (`schema_sha256`: `5aca5f9acf3db7cf105a26e908d9a12f9faf5a446ea0df19d73379672b1fdda8`). Cada `ejecucion.json` conserva hashes de 11 archivos fuente y versiones de dependencias; no guarda el SHA de commit. Por ello, la versión reproducible de cada corrida es el snapshot de fuentes registrado allí, no una etiqueta de release. La comparación actual para preparar la prueba técnica está documentada en el [protocolo](PROTOCOLO_EVALUACION_FINAL.md): `HLE_Evaluacion` (`9eee4e5`) frente a `origin/main` (`a527208`). Esos commits posteriores no deben atribuirse como revisión exacta de las llamadas reales del 31 de octubre; para el piloto, los hashes A2 son la identificación disponible. En consecuencia, el piloto no valida la versión actual de `main`.

## Prueba de tres imágenes y estado de las 30 sintéticas

La prueba técnica real de tres imágenes se ejecutó el 28 de noviembre de 2026 sobre baño (`_1`, 13 referencias), cocina (`_6`, 22) y living (`_26`, 21), 56 referencias en total. El permiso se mantuvo sólo en la copia `manifest_evaluacion_sintetica_lucas_v1_prueba3_autorizado.json`; el manifiesto original no se modificó. Antes de las imágenes se consultó con la clave local la ficha de `gemini-3.6-flash` (`models/gemini-3.6-flash`), sin enviar imágenes, y se confirmó que admite `generateContent`. La copia basada en `origin/main` omitió `temperature` únicamente para ese modelo. Una comprobación con cliente simulado confirmó que la configuración enviada y la registrada por el ejecutor coincidían exactamente; `gemini-2.5-flash` conserva `temperature=0.2`.

El protocolo nuevo `protocolo_prueba3_origin_main_gemini36_real.json` fija `gemini-3.6-flash`, timeout de 60 s, cero reintentos y `temperatura_enviada=false` (config SHA-256 `3e7ca13c7641b4aaed530740bcb9df2f903586fd523e95354251b4d4e9477950`). La corrida nueva `prueba3_gemini36_origin_main_real_20261128` realizó un intento/llamada por cada imagen: 3 respuestas válidas, 0 fallidas y 27 no ejecutadas; las tres reportaron `gemini-3.6-flash`. Se conservaron sin cambios la corrida fallida `prueba3_gemini_origin_main_real_20261127` y su protocolo anterior de `gemini-2.5-flash`.

A3 se regeneró desde las respuestas guardadas y la revisión humana en `informe_977ddd666fb5`. Las 13 identificaciones quedaron correctas y emparejadas, incluida la asignación manual de Baño `obj_4` a CVAT `#8 Curtain`. La cobertura confirmada es 13/56 (23,2 %). El IoU promedio es 0,8708 (suma 11,3207240246 / 13 pares); los 13 pares tienen IoU ≥ 0,50. No quedan detecciones sin pareja; 43 referencias CVAT no quedaron cubiertas. Son resultados de estas tres imágenes, no una estimación representativa de desempeño.

| Criterio humano | Correctas / revisadas | Pendientes |
|---|---:|---:|
| Identificación | 13 / 13 | 0 |
| Traducción de nombres | 13 / 13 | 0 |
| Gramática en inglés | 13 / 13 | 0 |
| Pertinencia en inglés | 11 / 11 | 2 |
| Gramática en español | 13 / 13 | 0 |
| Pertinencia en español | 11 / 11 | 2 |

Las dos pertinencias pendientes en ambos idiomas corresponden a Baño `obj_2` (la toalla azul aparece reflejada) y Living `obj_1` (la comodidad del sofá no se puede comprobar visualmente). El resumen y los detalles aplicados se conservan en [A3 `informe_977ddd666fb5`](../../../HomeLens_English_prueba3_origin_main/data/evaluacion/resultados/prueba3_gemini36_origin_main_real_20261128/informes/informe_977ddd666fb5/resumen.json), junto con la [revisión aplicada](../../../HomeLens_English_prueba3_origin_main/data/evaluacion/resultados/prueba3_gemini36_origin_main_real_20261128/informes/informe_977ddd666fb5/revision_aplicada.csv) y el [CSV de revisión humana](../../../HomeLens_English_prueba3_origin_main/data/evaluacion/resultados/prueba3_gemini36_origin_main_real_20261128/revision_humana.csv).

Como preflight local, en un worktree separado basado en `origin/main` actualizado (`d4aa17a`) se reutilizaron los scripts A2/A3 de HLE. La corrida vigente `simulacion_prueba3_origin_main_20261127_demo` fijó `es_demo=True` en el contexto de usuario del runner aislado, retiró las variables Gemini/Supabase y sustituyó el transporte por fixtures. Resultado: 3/3 respuestas fixture válidas, 0 fallidas, 27 no ejecutadas; A3 produjo `informe_f71c2bcc83cc` sobre 56 referencias CVAT, con las 3 salidas pendientes de revisión humana. La cobertura fixture fue 0/56 y la identificación quedó pendiente en 3/3; estos valores no miden calidad del modelo. El tiempo de fixture fue 0,00298 s promedio (3 respuestas), no latencia de Gemini. Esto valida el flujo actual de análisis/esquema, evita persistencia externa y comprueba la generación del informe; no se hicieron llamadas a Gemini. La corrida previa `simulacion_prueba3_origin_main_20261127` se conserva como preflight histórico, supersedido por esta validación explícita de contexto demo.

El snapshot anterior de HLE (`data/evaluacion/resultados/protocolo_evaluacion_sintetica_lucas_v1_prueba3_preautorizacion.json`) y los snapshots iniciales de `origin/main` se conservan como antecedentes. El protocolo `protocolo_prueba3_origin_main_real.json` y la corrida fallida con `gemini-2.5-flash` también se conservan; el nuevo protocolo y la corrida de `gemini-3.6-flash` no los sobrescribieron. El [protocolo](PROTOCOLO_EVALUACION_FINAL.md) documenta la ejecución completada y la revisión A3: identificación, traducción y gramática completas; pertinencia aún pendiente en dos objetos.

Sí existe un conjunto local de 30 imágenes sintéticas (`evaluacion_sintetica_lucas_v1`), con 541 anotaciones y seis ambientes, y la corrida `simulacion_validacion_evaluacion_sintetica_lucas_v1` del 10 de noviembre. Esa corrida fue exclusivamente de fixtures: 30 imágenes procesadas por el simulador, 30 respuestas fixture válidas, ninguna falla ni imagen sin ejecutar. No es una prueba real de Gemini. Además, es anterior al manifiesto actualizado `data/evaluacion/resultados/manifest_evaluacion_sintetica_lucas_v1_revision_humana.json` (12 de noviembre): las 30 imágenes son sintéticas, la revisión de las imágenes está aprobada, pero los permisos siguen pendientes y `exhaustiva=false`. Las 30 decisiones de revisión de las salidas simuladas también siguen pendientes.

El máximo de cinco objetos por imagen limita la cobertura posible: para las 30 imágenes, el techo aritmético es 150/541 (27,7 %); para la selección de tres, 15/56 (26,8 %). Son límites del protocolo, no resultados. Para cerrar la evaluación de 30 hacen falta permisos confirmados, protocolo congelado, llamadas reales autorizadas, registro de respuestas y errores, y revisión humana A3 de cada salida. La evaluación final sigue pendiente.

## Fotografías reales: evaluación pendiente

No se encontró ninguna corrida de Gemini con fotografías reales. Todos los `respuestas.csv` identifican el origen como sintético: la corrida de 30 imágenes es simulada y la nueva corrida real de tres imágenes usa las imágenes sintéticas autorizadas. La presencia de imágenes candidatas locales no acredita que hayan sido seleccionadas ni evaluadas. Para cerrar esta evidencia falta un manifiesto de fotografías reales con IDs, procedencia, permisos y anotaciones revisadas, además de una corrida real bajo `data/evaluacion/resultados/<run_fotografias_reales>/` con `ejecucion.json`, respuestas/intentos, informe A3 y revisión humana. Hasta entonces, los resultados no permiten afirmar desempeño en fotografías reales.

## Preparación de la evaluación final

Lucas dispone de la [guía de etiquetado y entrega](GUIA_LUCAS_ETIQUETADO_FINAL.md). El conjunto local de 30 imágenes sintéticas ya existe y fue revisado como conjunto; no debe confundirse esa revisión con permisos aprobados ni con evaluación del modelo. Antes de ejecutar la evaluación definitiva corresponde:

1. Conservar este lote separado del piloto por ID y hash; validar categorías, cajas, procedencia y permisos por imagen. El manifiesto actualizado registra la revisión de las imágenes, pero no confirma permisos.
2. Revisar específicamente la exhaustividad de las anotaciones antes de cambiar el valor `exhaustiva=false`; no asumir que las 541 referencias cubren todos los objetos de escena.
3. Preparar un manifiesto final versionado y congelar prompt, modelo, esquema, configuración y criterios mediante el protocolo de [A2](A2_experimentos.md). Resolver los acuerdos metodológicos con el piloto antes de usar el conjunto reservado; no ajustar el prompt repetidamente con las imágenes finales.
4. Obtener autorización expresa antes de nuevas llamadas. La evaluación final completa exige las 30 imágenes, procedencia y permisos confirmados de todo el lote ejecutado, y protocolo válido. Los resultados finales todavía están pendientes.
5. Aplicar la revisión humana de [A3](A3_metricas.md) y publicar numeradores, denominadores, pendientes, fallos, casos sin pareja y tiempos, conservando cada ejecución. Segmentar por procedencia cuando los datos lo permitan, sin mezclar piloto y final.

El informe definitivo deberá identificar ejecución, protocolo, fecha UTC, versión reportada del modelo, hashes de prompt/esquema/código/datos, dependencias, timeout, reintentos, parámetros enviados y no fijados. Mantendrá resultados por fotografía y objeto y declarará cualquier cambio o repetición, sin seleccionar silenciosamente la mejor respuesta.
