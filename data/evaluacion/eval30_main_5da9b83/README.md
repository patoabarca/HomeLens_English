# Evaluación de 30 imágenes sintéticas — `main` 5da9b83

Evidencia de la evaluación final A2/A3 de HomeLens English sobre el conjunto `evaluacion_sintetica_lucas_v1` (30 imágenes sintéticas, 6 ambientes, 541 anotaciones CVAT, `exhaustiva=false`).

## Versión evaluada

- Aplicación: `main` en el commit `5da9b83` (merge del PR #39), ejecutada en un worktree aislado.
- Modelo `gemini-3.6-flash`, `temperature=0.2` enviada (igual que la app), timeout 60 s, 0 reintentos, máximo 5 objetos por imagen, google-genai 2.28.0.
- Protocolo congelado: `resultados/protocolo_eval30_main_5da9b83.json`.
- Manifiesto: `resultados/manifest_evaluacion_sintetica_lucas_v1_30_autorizado.json`. Los permisos de las 30 imágenes fueron confirmados por Lucas Centurión y registrados el 2026-12-01; la fecha exacta de la confirmación no fue informada.
- `scripts_ejecutados/` guarda una copia literal de los scripts A2/A3 usados en el worktree (adaptados a `main` y con `temperature=0.2` registrada). No reemplazan a `scripts/evaluacion/` de esta rama: se conservan para que coincidan con los `fuentes_sha256` del protocolo.

## Corridas

| Corrida | Tipo | Resultado |
|---|---|---|
| `eval30_gemini36_main_5da9b83_real` | Real (v1) | 0/30 válidas. 27 fallidas localmente: el worktree tenía solo 3 de los 30 PNG. 3 fallidas en la API: la `GEMINI_API_KEY` se cargó truncada. Se conserva sin modificar. |
| `simulacion_eval30_main_5da9b83*` | Simulaciones con fixture | Comprueban el circuito antes de cada corrida real; no miden calidad. |
| `eval30_gemini36_main_5da9b83_real_v2` | Real (v2) | 30/30 válidas, 0 fallidas. Mismo protocolo y run-id nuevo. |

## Resultados de la v2 tras la revisión humana A3

Revisión humana confirmada por Patricia el 2026-12-01 (`revision_humana.csv`). Informe: `informes/informe_32390cd93b24/`.

| Indicador | Resultado |
|---|---|
| Identificación | 150/150 correctas |
| Cobertura de referencias CVAT | 138/541 (25,5 %); techo por 5 objetos/imagen: 150/541 (27,7 %) |
| IoU promedio | 0,823 (138 pares) |
| Pares con IoU ≥ 0,50 | 130/138 |
| Detección y ubicación (IoU ≥ 0,50 / detecciones) | 130/150 (86,7 %) |
| Traducción | 149/149 (1 pendiente) |
| Gramática EN / ES | 150/150 / 150/150 |
| Pertinencia EN / ES | 132/132 / 132/132 (18 pendientes en cada idioma) |
| Tiempo de análisis | Promedio 12,9 s; mediana 12,2 s; mínimo 9,2 s; máximo 24,9 s |

Las pertinencias pendientes corresponden a afirmaciones que no se pueden verificar visualmente: comodidad (15), toallas que parecen reflejos (2) y comida dentro de la heladera (1). La traducción pendiente es «candelabro» para *chandelier*. Hay dos posibles errores de etiqueta en CVAT, que se registraron sin corregirlos: en `_10` la heladera está etiquetada como «Table» y en `_18` la cama como «Pillow».

## Límites

Son imágenes sintéticas, así que los resultados no demuestran el desempeño en fotografías reales. No es directamente comparable con la prueba de 3 imágenes, porque cambiaron el prompt, `temperature` y la versión de google-genai. La cobertura está limitada por el máximo de 5 objetos por imagen.

`revision/` contiene la ayuda usada para la revisión (`ayuda_revision_a3_eval30_v2.csv`).
