# Uso, datos y alcance

> **Resumen.** Qué hace la persona usuaria paso a paso, qué datos se guardan y cuáles no, los límites conocidos del análisis y el estado de la evaluación del modelo. Este contenido estaba antes en el README principal y se movió sin cambios.

Volver al [índice de la documentación](README.md).

## Recorrido de uso

1. Ingresar con Google.
2. Cargar una fotografía o tomarla con la cámara. El límite predeterminado es de 10 MB.
3. Preparar la imagen y solicitar el análisis con Gemini.
4. Explorar los recuadros y las tarjetas con vocabulario y frases.
5. Escuchar la pronunciación, practicar con el tutor o resolver los cuestionarios. En **Practicar** también están Find It y Mi Progreso.
6. Pulsar **Guardar** para conservar el contenido y recuperarlo desde el historial. Los intentos de práctica se registran al completar las actividades cuando el repositorio está disponible.

Las fotos JPEG o PNG, subidas o tomadas con cámara tanto en Exploración como en Find It, admiten hasta 10 MB por defecto (`MAX_IMAGE_SIZE_BYTES`) y 40 megapíxeles originales. El límite de píxeles admite resoluciones habituales de 12 y 24 MP; una foto de 48 MP debe reducirse antes de cargarla. Las fotos válidas se ajustan a un máximo de 1280 píxeles por lado para el análisis.

El guardado es una acción del usuario. Recuperar una exploración no vuelve a analizarla con Gemini. La fotografía original no se recupera porque no se guarda en el historial.

Si la foto queda fuera del alcance del hogar, la pantalla pide elegir otra y no ofrece guardarla. La migración versionada de Supabase tampoco admite `FUERA_DE_ALCANCE`; el repositorio demo en memoria no aplica esa restricción. Guardar estos resultados requeriría una decisión de producto y alinear ambos repositorios y el esquema.

## Datos y límites

- La foto se conserva temporalmente en memoria y se envía a Gemini para analizarla; la aplicación no la guarda en el historial.
- Supabase conserva el contenido educativo cuando el usuario lo solicita. Las políticas RLS (seguridad a nivel de fila) restringen los registros por usuario.
- El historial presenta fecha y hora de Argentina (ART).
- El análisis devuelve hasta cinco objetos por imagen. La validación del formato y de las coordenadas no garantiza que la detección sea correcta.
- La voz se sintetiza a pedido; la aplicación no graba ni califica la pronunciación del usuario.

## Evaluación del sistema

La validación del modelo está en curso y no forma parte de la auditoría funcional de esta rama. El bloque A1–A4 está en [HLE_Evaluacion](https://github.com/patoabarca/HomeLens_English/tree/HLE_Evaluacion). Comprende preparación y validación del dataset, ejecución reproducible, métricas y revisión humana, e informe de resultados.

Según la documentación de esa rama, hay 30 imágenes sintéticas aceptadas y 541 anotaciones de referencia realizadas con CVAT. La nueva prueba técnica de tres imágenes está preparada, pero no ejecutada. La validación del dataset y las simulaciones no equivalen a resultados reales de Gemini.

La rama de evaluación tiene diferencias respecto de `main`; debe identificarse qué código y configuración se evalúan. Los resultados sobre imágenes sintéticas tampoco demuestran por sí solos el desempeño con fotografías reales ni mejoras en el aprendizaje.

- [Dataset y revisión](https://github.com/patoabarca/HomeLens_English/blob/HLE_Evaluacion/docs/evaluacion/ENTREGA_DATASET_EVALUACION_FINAL.md).
- [Protocolo y pendientes](https://github.com/patoabarca/HomeLens_English/blob/HLE_Evaluacion/docs/evaluacion/PROTOCOLO_EVALUACION_FINAL.md).
