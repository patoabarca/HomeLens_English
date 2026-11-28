# Protocolo de evaluación final HomeLens English

**Estado al 28 de noviembre de 2026: se verificó el cliente simulado, se consultó la ficha del modelo con la clave local sin enviar imágenes, y se ejecutó una llamada por cada una de las tres imágenes sintéticas autorizadas con `gemini-3.6-flash`. Las tres respuestas fueron válidas; A3 se generó y sus 13 filas de salida siguen pendientes de revisión humana. La evaluación de 30 imágenes continúa pendiente.**

La prueba técnica usa el ejecutor A2 de `HLE_Evaluacion` y el análisis/A3 de `origin/main`, en la copia aislada `C:\Users\Asus\Documents\Vicky\HomeLens_English_prueba3_origin_main`, worktree detached en `d4aa17af8570e496940dfe7b6fc15fcf9c725d21`. Se trasladó únicamente la regla del adaptador que omite `temperature` para el identificador exacto `gemini-3.6-flash`; la simulación confirmó que la configuración enviada y la registrada por el ejecutor coinciden. El manifiesto original permanece intacto y sólo la copia autorizada selecciona `_1`, `_6` y `_26`. La clave no se copió al worktree ni se guardó en los resultados. El preflight anterior con fixtures y el lookup de metadatos no enviaron fotografías.

## Conjunto y selección reproducible

- Versión: `evaluacion_sintetica_lucas_v1`, 30 imágenes sintéticas aceptadas, 541 anotaciones, 6 ambientes.
- Fuente de evaluación: `annotations/instances_normalized.json` y las anotaciones normalizadas de A1 en `anotaciones.csv`. Se conserva `instances_default.json` como COCO original.
- El importador convirtió una vez los cuadros COCO `[x, y, ancho, alto]` en píxeles a `[ymin, xmin, ymax, xmax]` en `[0,1000]`; A2/A3 compara esos cuadros con las coordenadas predichas en ese mismo formato.
- La selección fija está en `data/evaluacion/cvat/finales/evaluacion_sintetica_lucas_v1/seleccion_prueba_3.csv`: la primera imagen, en orden del manifiesto, de baño, cocina y living. Los IDs y SHA-256 hacen reproducible la selección: `_1` (13 referencias), `_6` (22) y `_26` (21). La selección suma 56 referencias.
- Se comprobaron los tres archivos PNG, que sus SHA-256 coincidan con el CSV y el manifiesto, y que A1 tenga respectivamente 13, 22 y 21 filas de anotación. El manifiesto original `manifest_evaluacion_sintetica_lucas_v1_revision_humana.json` se conservó intacto con permisos pendientes. La copia `manifest_evaluacion_sintetica_lucas_v1_prueba3_autorizado.json` confirma permisos únicamente para `_1` (baño), `_6` (cocina) y `_26` (living); las otras 27 entradas siguen pendientes. La autorización registrada cubre envío a Gemini API y conservación de respuestas para evaluación académica. En las tres imágenes `origen="sintetica"`, `revision_humana="aprobada"` y `exhaustiva=false`.

Tres imágenes sólo comprueban el circuito en tres ambientes; no son una muestra representativa para estimar desempeño.

## Etiquetas, cajas y correspondencias A3

El código usa `VERSION_CRITERIOS = "a3-v1"`. Normaliza etiquetas por `casefold`, eliminación de diacríticos y espacios repetidos, y aplica únicamente estas equivalencias predefinidas:

- `sofa`, `couch`, `settee` → `sofa`
- `television`, `tv`, `television set` → `television`
- `refrigerator`, `fridge` → `refrigerator`
- `cabinet`, `cupboard` → `cabinet`
- `drapes`, `curtain`, `curtains` → `drapes`
- `rug`, `carpet` → `rug`
- `lamp`, `light fixture` → `lamp`
- plural `chairs` → `chair`
- `picture`, `painting`, `framed picture` → `picture`
- `plant`, `potted plant`, `houseplant` → `plant`
- `cushion`, `throw pillow` → `cushion`

No se propone ninguna equivalencia nueva. `Table`/`Dining Table`, `Cabinet`/`Kitchen Cabinet` y `Cabinet`/`Bathroom Cabinet` permanecen distintos; no se fusionan automáticamente.

`emparejar` exige igualdad de las etiquetas canónicas y hace una asignación uno a uno que maximiza primero el número de pares y después la suma de IoU. El umbral **0.5 no decide si dos cajas se emparejan**: se usa en A3 sólo para contar localizaciones con IoU ≥ 0.5. Para una categoría única en las referencias, el código puede emparejar incluso con IoU 0; con instancias repetidas requiere IoU positivo, y empates o referencias indistinguibles quedan pendientes de revisión. La revisión humana A3 puede confirmar o descartar identificaciones y asignar una referencia una sola vez.

## Omisiones, detecciones adicionales y errores

- La cobertura usa como denominador todas las anotaciones de las imágenes con respuesta válida y como numerador los pares que tienen referencia e IoU calculado. Referencias no emparejadas quedan como omisiones/no cubiertas. Un estado válido sin objetos también aporta sus referencias al denominador, sin pares.
- La preparación del manifiesto deja `exhaustiva=false`. Por ello, una detección adicional sin referencia no se cuenta automáticamente como falsa positiva: queda como identificación pendiente, salvo adjudicación humana. La precisión de identificaciones revisadas excluye pendientes; no debe interpretarse como precisión completa sin revisar esas detecciones.
- `respuesta_invalida`, `fallida_api` y `fallida_local` se informan como fallidas y no aportan detecciones ni referencias a las métricas de reconocimiento/cobertura. Las imágenes no ejecutadas tampoco forman parte de ese denominador. Se informan por separado y no deben ocultarse al interpretar el resumen.
- Una asociación de clase correcta no implica localización correcta: el IoU medio y el conteo IoU ≥ 0.5 informan la localización por separado. Los errores lingüísticos requieren la revisión humana A3; no se califican automáticamente como exactos por el parser.

## Límite del producto e interpretación de cobertura

El prompt pide 3–5 objetos claros cuando la escena lo permite, permite 1–2 si son los únicos identificables y prohíbe inventar objetos. `analizar_exploracion` y A3 imponen un máximo de cinco objetos por imagen. El conjunto tiene 541 anotaciones en 30 imágenes (18,0 por imagen en promedio): aun con cinco predicciones emparejables en cada foto, la cobertura de referencias no podría superar 150/541 (27,7%) para las 30 fotos. En las tres imágenes seleccionadas hay 56 referencias y el techo correspondiente es 15/56 (26,8%). Es un techo aritmético, no un resultado esperado. La cobertura no representa exhaustividad de todos los objetos de la escena.

Las imágenes son sintéticas generadas con ChatGPT. Un resultado sólo describe esta muestra y esta versión del circuito; no demuestra desempeño en fotografías reales. El lote tiene seis ambientes y cinco imágenes por ambiente, y la prueba de tres imágenes es aún más limitada. Las etiquetas y su exhaustividad condicionan las métricas.

## Versión de aplicación comparada y fijación

Se ejecutó `git fetch origin` y se actualizó explícitamente el ref local porque el refspec configurado sólo seguía otras ramas. La comparación repetida usa `HLE_Evaluacion` `9eee4e53cfc78479ac6323341533b284f38a0984` y `origin/main` actualizado a `d4aa17af8570e496940dfe7b6fc15fcf9c725d21` (27 de noviembre), que incluye el merge del PR #9 (`9a52105`) y cambios posteriores. La ejecución aislada usó exactamente ese commit de `origin/main`.

- **Preparación de imagen:** `homelens/imagenes.py` se mantiene idéntico. A2 prepara cada archivo con límite de 10 000 000 bytes y dimensión máxima de 1280 px, conserva proporción y valida orientación/dimensiones antes de enviarlo.
- **Prompt:** #9 cambia `homelens/prompts/exploracion.txt` para identificar primero interiores domésticos; exteriores y escenas fuera de alcance deben devolver `FUERA_DE_ALCANCE` con objetos/actividades vacíos, y escenas ambiguas requieren repetir captura. La prueba usa el prompt actual de `origin/main`, SHA-256 `ffac46314f618160d89fa139121f64280477b04de55cd79ded05a0a1c96f609a`.
- **Esquema y validación semántica:** #9 hace `estado` un `Literal` con `UTILIZABLE`, `SIN_OBJETOS_CLAROS`, `REPETIR_CAPTURA` y `FUERA_DE_ALCANCE`; el esquema actual tiene SHA-256 `1b8cf05c163ef4c705754cbb5d40083eeb70ce753761e0ab97333f9e53fdfd41`. `analizar_exploracion` rechaza objetos/actividades en estados que exigen salida vacía, incluido `FUERA_DE_ALCANCE`. A2 conserva la respuesta y la vuelve a validar contra este esquema.
- **Modelo y payload:** el protocolo nuevo fija `gemini-3.6-flash`. La ficha consultada autenticadamente devolvió `models/gemini-3.6-flash`, nombre visible `Gemini 3.6 Flash`, límites de 1 048 576 tokens de entrada y 65 536 de salida, y `generateContent` entre las acciones soportadas. No se envía `temperature` para este modelo; para `gemini-2.5-flash` se mantiene `temperature=0.2`. El registro del ejecutor confirma la configuración efectiva. El lookup consultó sólo metadatos, sin imágenes.
- **Requisitos del flujo actual:** `origin/main` restaura la validación de usuario/sesión y persistencia de telemetría que faltan en `HLE_Evaluacion`. El preflight simulado usó fixture y no llamó a Gemini. Para la ejecución real se cargó `GEMINI_API_KEY` sólo en memoria desde el `.env` local y se retiraron las variables `SUPABASE_*` del proceso; la clave no quedó en la copia ni en los resultados. La copia aislada también mantiene la compatibilidad del runner con `cargar_configuracion()` actual. Fuera de la regla de `temperature`, no se modificó el adaptador ni otros módulos de la aplicación.
- **Comprobación de simulación vigente:** `simulacion_prueba3_origin_main_20261127_demo` recorrió los tres IDs seleccionados a través de `analizar_exploracion` de `origin/main`: 3/3 respuestas fixture válidas, 0 fallidas, 27 del conjunto no ejecutadas y 3 salidas pendientes de revisión humana. A3 generó `informe_f71c2bcc83cc`, con 56 referencias CVAT y 3 detecciones fixture. Las métricas del fixture (0/56 de cobertura; identificación no revisada en 3/3) no son resultados del modelo ni se interpretan como calidad. El tiempo de ejecución de fixture fue 0,00298 s promedio (3 respuestas; mínimo 0,00107 s, máximo 0,00487 s), no es latencia de Gemini. La corrida previa `simulacion_prueba3_origin_main_20261127` se conserva como evidencia histórica, pero la corrida `_demo` valida explícitamente el contexto seguro.
- **Protocolos conservados:** `protocolo_prueba3_origin_main_real.json` permanece ligado a `gemini-2.5-flash` y a la corrida fallida `prueba3_gemini_origin_main_real_20261127`; no se sobrescribió. El nuevo `protocolo_prueba3_origin_main_gemini36_real.json` está ligado al mismo manifiesto autorizado (SHA-256 `c2a967c0aca18350b39ee0236f2d34f7cfd9abac1d3afc319fb97f4980511878`), con config SHA-256 `3e7ca13c7641b4aaed530740bcb9df2f903586fd523e95354251b4d4e9477950`, `temperature` omitida, timeout 60 s y cero reintentos de HomeLens. Usa el prompt y esquema con los hashes indicados arriba y registra `google-genai 1.29.0`, `pydantic 2.11.7` y `Pillow 11.3.0`.

Para que la futura evaluación de 30 represente la versión que se defenderá, decidir el commit exacto después de la revisión final de cámara, recuadros y navegación en escritorio/celular. Un cambio sólo de diseño puede reutilizar la evaluación si mantiene estables imagen/preparación, prompt, modelo/configuración, esquema y validación, A2/A3 y criterios CVAT. Si cambia cualquiera de esos componentes, generar nuevo snapshot/protocolo antes de las llamadas. Si la defensa usa un commit posterior de `main`, portar o reconciliar A2 contra ese mismo flujo; no atribuir mediciones de `d4aa17a` a código distinto.

## Ejecución técnica completada; revisión humana y lote final pendientes

El protocolo nuevo se congeló antes de las solicitudes: `protocolo_prueba3_origin_main_gemini36_real.json`, con modelo `gemini-3.6-flash`, timeout 60 s, cero reintentos, máximo 10 MB/1280 px y configuración de generación sin `temperature`. La comparación simulada probó el payload del adaptador frente a lo registrado por `ClienteRegistrado`, y el lookup de `models.get` se limitó a metadatos. Ninguna de esas dos comprobaciones envió imágenes.

La corrida real `prueba3_gemini36_origin_main_real_20261128` seleccionó individualmente sólo baño (`cvat_evaluacion_sintetica_lucas_v1_1`), cocina (`..._6`) y living (`..._26`). Se registró un intento y una llamada por imagen: 3 respuestas válidas, 0 fallidas y 27 del conjunto sin ejecutar. El modelo reportado en las tres respuestas fue `gemini-3.6-flash`. El intento fallido anterior `prueba3_gemini_origin_main_real_20261127` con `gemini-2.5-flash` y su protocolo se conservaron; no se reutilizaron ni sobrescribieron.

A3 quedó en `data/evaluacion/resultados/prueba3_gemini36_origin_main_real_20261128/informes/informe_3821e4669aab/`. Su resumen informa 13 detecciones, 12 emparejamientos automáticos con referencias (cobertura 12/56 = 21,4 %, IoU promedio 0,873; 12 emparejamientos con IoU ≥ 0,50) y una detección sin emparejar. Las 13 filas de revisión humana están pendientes en `revision_humana.csv`; por tanto, esos emparejamientos no son una adjudicación humana ni estiman desempeño representativo. La muestra son tres imágenes sintéticas y no reemplaza la evaluación completa de 30 imágenes ni permite afirmar desempeño con fotografías reales.

No ejecutar otra llamada ni reintentar fallos sin autorización explícita y un protocolo/run-id nuevos. Para continuar, completar primero la revisión humana de las 13 salidas; la evaluación de 30 imágenes sigue pendiente de permisos, protocolo y autorización específicos.
