# HomeLens English

## Especificación de módulos

Versión del 3 de octubre de 2026. Base para organizar el código, conectar sus partes y posteriormente distribuir el desarrollo entre los tres integrantes. Este documento conserva la modularización M0 a M8 trabajada en equipo; no asigna tareas ni responsabilidades a personas.

Los módulos agrupan el código por responsabilidad. Pueden funcionar dentro de una misma aplicación y un mismo contenedor Docker. Python y Streamlit se mantienen como base propuesta; Supabase Auth con ingreso mediante Google, PostgreSQL en Supabase y Google Cloud Text-to-Speech requieren validación técnica.

El detalle de estructuras y funciones está en [Diseño de datos, funciones y carpetas](HomeLens_English_Datos_funciones_y_carpetas.md). Las necesidades y condiciones de aceptación se encuentran en [Historias de usuario](HomeLens_English_Historias_de_usuario.md) y [Requisitos y restricciones](HomeLens_English_Requisitos_y_restricciones.md).

> **Resumen.** El código se divide en nueve módulos, M0 a M8, cada uno con una responsabilidad: configuración (M0), acceso (M1), imagen (M2), análisis con Gemini (M3), tarjetas (M4), audio (M5), prácticas, Find It y tutor (M6), historial (M7) y progreso (M8). La tabla de abajo dice en qué archivos está cada uno; el resto del documento es la especificación original de diseño, conservada sin cambios. Volver al [índice de la documentación](README.md).

## Mapa de módulos y archivos

Tabla de consulta rápida, verificada contra el código de `main`. Las rutas son relativas a la raíz del repositorio.

| Módulo | Lógica | Interfaz (`homelens/ui/`) | Servicios externos y datos | Pruebas principales |
| --- | --- | --- | --- | --- |
| M0 Configuración y entorno | `config.py`, `telemetria.py`, `costos.py`, `limites.py`, `errores.py` | `consumo.py` (panel de creadores) | `Dockerfile`, `compose.yaml`, `.env.example`, `sql/migracion_tarea_consumo_ia.sql`, `sql/migracion_consumo_tts.sql` | `test_config.py`, `test_costos.py`, `test_consumo_ia.py`, `test_limites_servicios_ia.py` |
| M1 Acceso y sesiones | `acceso.py` | `acceso.py`, `navegador.py` | `integraciones/autenticacion.py` (Supabase Auth) | `test_acceso.py`, `test_ui_acceso.py`, `test_aislamiento_sesiones.py` |
| M2 Captura y preparación | `imagenes.py` | `captura.py` | — | `test_imagenes.py`, `test_ui_confirmacion_imagen.py` |
| M3 Análisis con Gemini | `analisis.py`, `esquemas_ia.py`, `prompts/` | `captura.py` (botón de análisis) | `integraciones/gemini.py` | `test_analisis.py`, `test_seleccion_objetos_exploracion.py` |
| M4 Exploración y tarjetas | `exploracion.py` | `exploracion.py` | — | `test_exploracion.py`, `test_ui_texto_objetos.py` |
| M5 Audio | `audio.py` | `audio.py` | `integraciones/tts.py` (Google Cloud TTS) | `test_audio.py`, `test_ui_audio.py`, `test_consumo_tts.py` |
| M6 Prácticas, Find It y tutor | `practicas.py`, `agente_tutor/` | `cuestionarios.py`, `find_it.py`, `tablero.py`, `tutor.py`, `practicar.py` | `integraciones/gemini.py` (Find It y tutor) | `test_cuestionarios.py`, `test_find_it*.py`, `test_agente_tutor.py` |
| M7 Persistencia e historial | `datos/repositorio.py`, `datos/supabase.py` | `historial.py` | `sql/migracion_tarea_7_historial.sql`, `sql/migracion_tarea_10_intentos_practica.sql` | `test_repositorio_supabase.py`, `test_historial_*.py`, `test_intentos_practica.py` |
| M8 Progreso | `progreso.py` | `progreso.py` | — | `test_progreso.py`, `test_ui_progreso.py` |
| Transversal | `modelos.py` (entidades compartidas) | `app.py` (entrada y navegación), `estado.py`, `inicio.py`, `portada.py`, `fondo_portada.py`, `tema.py`, `texto.py`, `globos.py`, `desplazamiento.py` | — | `test_estado_ui.py`, `test_ui_navegacion.py`, `test_ui_rediseno.py` |

El detalle del agente tutor está en [Agente tutor](agente_tutor.md) y el de los prompts en [`homelens/prompts/LEEME.md`](../homelens/prompts/LEEME.md).

### Cómo se conectan

El diagrama resume la tabla «Conexiones principales» de más abajo. Las flechas indican qué módulo usa a cuál.

```mermaid
flowchart LR
    M0["M0 Configuración,<br/>límites y telemetría"]
    M1["M1 Acceso"]
    M2["M2 Imagen"]
    M3["M3 Análisis<br/>con Gemini"]
    M4["M4 Exploración<br/>y tarjetas"]
    M5["M5 Audio"]
    M6["M6 Prácticas,<br/>Find It y tutor"]
    M7[("M7 Historial")]
    M8["M8 Progreso"]

    M1 -->|identidad comprobada| M2
    M2 -->|imagen preparada| M3
    M3 -->|exploración validada| M4
    M3 -->|preguntas con solución| M6
    M4 -->|palabra o frase| M5
    M4 -->|guardar| M7
    M6 -->|objeto e imagen nueva<br/>para Find It| M3
    M6 -->|intentos| M7
    M7 -->|vocabulario e intentos| M8
    M0 -. configuración y cupos .-> M3
    M0 -. configuración y cupos .-> M5
```

## M0 Configuración y entorno

**Objetivo:** permitir que la aplicación se ejecute con una configuración consistente en las computadoras del equipo.

**Responsabilidades:**

- Definir dependencias y versión de Python.
- Preparar la ejecución con Docker.
- Leer variables de entorno y comprobar la configuración necesaria.
- Proporcionar parámetros de servicios, límites, tiempos de espera y reintentos.
- Configurar los registros técnicos de errores, duración de operaciones y consumo.

**Entradas:** variables de entorno y archivos de configuración.

**Salidas:** configuración validada y servicios de registro disponibles.

**Dependencias:** no depende de los demás módulos; los demás utilizan su configuración.

**Verificación:** la aplicación inicia siguiendo las instrucciones del proyecto. Si falta una configuración obligatoria, informa el problema sin mostrar credenciales.

**Requisitos relacionados:** RNF05, RNF16 y RNF17; soporte para RNF11 y RNF12. Docker constituye una decisión técnica adicional que deberá incorporarse a la siguiente revisión del documento integral.

## M1 Acceso de usuarios

**Objetivo:** identificar a la persona y permitirle acceder únicamente a su información.

**Responsabilidades:**

- Iniciar y cerrar sesión.
- Recuperar una identidad estable del usuario.
- Comprobar que las operaciones protegidas tengan una sesión válida.
- Proporcionar el contexto del usuario a las consultas y al guardado de datos.
- Gestionar la expiración de sesión con un mensaje comprensible.

**Entradas:** resultado del mecanismo de autenticación y estado de sesión.

**Salidas:** contexto de usuario autenticado o indicación de que debe ingresar.

**Dependencias:** M0 y el proveedor de autenticación propuesto.

**Verificación:** dos usuarios ingresan y recuperan sus respectivos historiales; ninguno accede a registros del otro. Cerrar sesión impide continuar realizando operaciones protegidas.

**Historias relacionadas:** HU01 y aspectos de HU12.

**Requisitos relacionados:** RF01 y RF18; RNF04, RNF05 y RNF06.

La separación de datos requiere trabajo conjunto con M7: ocultar información en pantalla no sustituye el control de acceso en el servidor.

## M2 Captura y preparación de imágenes

**Objetivo:** obtener una imagen válida y prepararla para el análisis.

**Responsabilidades:**

- Recibir fotografías de la cámara o archivos cargados y permitir revisión y reemplazo antes del envío.
- Admitir JPEG y PNG reales de hasta 10 000 000 bytes.
- Comprobar formato y decodificación.
- Corregir orientación y ajustar dimensiones cuando corresponda.
- Mantener correspondencia entre la imagen enviada y la mostrada.
- Gestionar limpieza de recursos temporales.

**Entradas:** archivo de imagen y confirmación del usuario.

**Salidas:** imagen preparada y dimensiones para su visualización, o error de validación.

**Dependencias:** M0. Los controles de cámara y carga pertenecen a la vista; el procesamiento de bytes no depende de Streamlit.

**Verificación:** acepta imágenes admitidas y rechaza archivos inválidos antes de llamar a Gemini. Conserva la orientación correcta. Reemplazar una fotografía no inicia automáticamente el análisis.

**Historias relacionadas:** HU02 y entrada de imagen de HU10.

**Requisitos relacionados:** RF02, RF03, RF04 y RF19; RNF07 y RNF15.

## M3 Análisis con Gemini

**Objetivo:** concentrar la comunicación con Gemini y entregar resultados estructurados utilizables por la aplicación.

| Operación | Entrada | Salida |
| --- | --- | --- |
| Analizar exploración | Imagen preparada e instrucciones educativas. | Objetos, recuadros, nombres bilingües, ejemplos y cuestionario. |
| Verificar Find it | Imagen preparada y objeto solicitado. | Encontrado, no encontrado o no se puede determinar. |

**Responsabilidades:**

- Construir instrucciones y esquema de respuesta.
- Ejecutar una llamada principal por exploración y la verificación específica de Find it.
- Validar campos, cantidad de objetos, coordenadas y estructura de preguntas.
- Controlar tiempos, solicitudes y reintentos.
- Registrar duración y consumo sin guardar fotografías ni claves en los registros.

**Entradas:** imagen preparada, contexto validado del usuario y datos del desafío cuando corresponda.

**Salidas:** exploración o verificación válida, o error controlado. Un resultado sin objetos puede ser válido; una respuesta inválida no se presenta como exploración correcta.

**Dependencias:** M0 y Gemini; recibe imágenes preparadas por M2.

**Verificación:** admite uno, varios o ningún objeto; rechaza respuestas mal estructuradas y recuadros fuera de rango; admite incertidumbre en Find it y no exige que el objeto buscado sea uno de los cinco predominantes.

**Historias relacionadas:** HU03, HU04, HU06, HU10 y HU12.

**Requisitos relacionados:** RF05, RF15, RF16 y RF20; RNF11 a RNF14 y RNF17; RT01 a RT04 y RT07.

La validación automática comprueba estructura y reglas de datos. La precisión visual y la calidad educativa requieren evaluación con el conjunto de pruebas acordado. No se utiliza una confianza inventada por el modelo como medición real.

## M4 Exploración y contenido educativo

**Objetivo:** presentar de forma clara el resultado de una exploración.

**Responsabilidades:**

- Mostrar fotografía y recuadros adaptados al tamaño de visualización.
- Asociar cada recuadro con su tarjeta.
- Mostrar nombres, traducciones y ejemplos.
- Mantener el resultado al cambiar de tarjeta.
- Informar cuando no se identifiquen objetos.

**Entradas:** resultado validado de M3 e imagen temporal activa.

**Salidas:** vista de exploración y selección del contenido que el usuario quiere consultar.

**Dependencias:** resultados de M2 y M3; ofrece acciones para M5 y M6.

**Verificación:** los recuadros mantienen su ubicación al cambiar el tamaño de pantalla y se corresponden con las tarjetas. Navegar no llama nuevamente a Gemini. El historial puede mostrar tarjetas de texto sin la foto original.

**Historias relacionadas:** HU03 y HU04.

**Requisitos relacionados:** RF05, RF06 y RF07; RNF01 a RNF03 y RNF12.

## M5 Audio

**Objetivo:** permitir escuchar palabras y frases en inglés bajo demanda.

**Responsabilidades:**

- Recibir texto válido del contenido seleccionado.
- Buscar un audio reutilizable o solicitar su generación.
- Identificar audios por texto, idioma, voz y velocidad.
- Gestionar la caché temporal y los errores de generación.

**Entradas:** texto, configuración de voz y solicitud explícita.

**Salidas:** audio para reproducir o error comprensible.

**Dependencias:** M0 y Google Cloud Text-to-Speech como servicio propuesto.

**Verificación:** mostrar una tarjeta no genera audio. Pulsar el botón puede generarlo; repetir un audio disponible reutiliza el resultado. Un fallo no impide consultar texto ni realizar actividades.

**Historias relacionadas:** HU05 y aspectos de HU12.

**Requisitos relacionados:** RF08 y RF18; RNF10 a RNF12; RT05.

La especificación técnica propone caché temporal por sesión de usuario, con límites y caducidad configurables. La vista reproduce el audio recibido.

## M6 Prácticas y Find it

**Objetivo:** gestionar las actividades y sus resultados.

| Parte | Responsabilidad |
| --- | --- |
| Cuestionarios | Presentar preguntas, recibir y corregir respuestas y repetir actividades anteriores. |
| Find it | Seleccionar desafíos del vocabulario propio, recibir fotografías y gestionar verificaciones. |

**Responsabilidades:**

- Mantener la solución oculta hasta confirmar y corregir con la respuesta canónica guardada.
- Mostrar explicaciones sin nuevas llamadas a Gemini para corregir cuestionarios.
- Seleccionar y cambiar desafíos sin llamar al modelo.
- Solicitar a M3 la verificación de Find it.
- Tratar la incertidumbre como resultado neutral, sin penalización.
- Guardar intentos mediante M7 y evitar duplicados.

**Entradas:** actividad, opción elegida, vocabulario anterior y nueva imagen cuando corresponda.

**Salidas:** resultado de práctica y registro del intento.

**Dependencias:** M1, M3 y M7; utiliza M2 para imágenes de Find it.

**Verificación:** corrige localmente, conserva intentos anteriores al repetir y no duplica una confirmación. Los casos indeterminables no se contabilizan como errores. Reintentar un guardado fallido reutiliza el resultado obtenido y no vuelve a verificar la fotografía.

**Historias relacionadas:** HU06, HU08, HU09, HU10 y HU12.

**Requisitos relacionados:** RF09, RF10 y RF13 a RF18; RNF09 y RNF12; RT06 y RT07.

Cada práctica voluntaria nueva genera una nueva clave de intento. Doble pulsación o reintento de la misma operación mantiene su clave. Los errores técnicos no se guardan como resultados educativos.

## M7 Persistencia e historial

**Objetivo:** guardar y recuperar información propia de cada usuario entre sesiones.

**Responsabilidades:**

- Guardar exploraciones utilizables, objetos, traducciones, ejemplos y actividades con sus soluciones.
- Registrar fechas y resultados de intentos.
- Recuperar historial y vocabulario para repaso.
- Aplicar controles de acceso y pertenencia de registros.
- Evitar duplicados y guardados parciales.
- Mantener datos tras reinicios.

**Entradas:** contexto del usuario y datos validados de exploraciones y prácticas.

**Salidas:** confirmaciones de guardado, historial y datos para actividades y progreso.

**Dependencias:** M0, identidad de M1 y base seleccionada.

**Verificación:** cerrar sesión o reiniciar no borra historial. Un usuario no consulta ni modifica datos de otro. La exploración y sus componentes se guardan atómicamente; el reintento no duplica registros. Las fotografías no forman parte del historial.

**Historias relacionadas:** HU07 y soporte para HU01, HU06 y HU08 a HU11.

**Requisitos relacionados:** RF11 a RF14 y RF17; RNF04 y RNF07 a RNF09; RT09.

Se propone PostgreSQL en Supabase. SQLite queda como contingencia de demostración con revisión independiente del acceso y del alcance. El contrato del repositorio permite cambiar el almacenamiento sin trasladar consultas a la interfaz.

## M8 Progreso

**Objetivo:** mostrar vocabulario explorado y resultados de prácticas.

**Responsabilidades:**

- Consultar vocabulario e intentos.
- Distinguir palabras exploradas y practicadas.
- Mostrar fechas y resultados.
- Separar cuestionarios y Find it.
- Excluir casos indeterminables del cómputo de errores y aciertos evaluables.
- Mostrar un estado inicial cuando no hay actividad.

**Entradas:** vocabulario e historial recuperados con M7.

**Salidas:** resumen de progreso.

**Dependencias:** M1 y M7.

**Verificación:** el resumen coincide con los registros. Una palabra solo mostrada permanece explorada. Repetir prácticas mantiene resultados anteriores. No se declara una palabra aprendida por verla o practicarla una sola vez.

**Historias relacionadas:** HU11.

**Requisitos relacionados:** RF17 y RF18; RNF01 a RNF04.

Una palabra se considera practicada si está relacionada explícitamente con una pregunta confirmada o un desafío evaluable. INDETERMINABLE no cambia por sí solo ese estado. Si no hay intentos evaluables, se muestra sin datos de aciertos.

## Interfaz y responsabilidades transversales

La interfaz Streamlit recoge acciones y presenta resultados. Las pantallas delegan llamadas, correcciones y consultas a los módulos; el estado temporal de sesión no sustituye la base de datos ni los controles de autorización.

HU12, privacidad, seguridad y consumo atraviesan varios módulos. Cada operación devuelve un resultado utilizable o un error comprensible; las claves permanecen protegidas; los fallos de una operación no borran datos previos y las llamadas externas ocurren únicamente cuando el recorrido las necesita.

La imagen se conserva temporalmente para visualizar la exploración activa y se libera al salir, reemplazarla o cerrar sesión. Los temporales de procesamiento se limpian al finalizar, también ante fallos. Debe verificarse el comportamiento ante abandono o desconexión. La aplicación no promete controlar la retención que realicen servicios externos.

## Conexiones principales

| Conexión | Acuerdo |
| --- | --- |
| M2 a M3 | Imagen preparada con orientación y dimensiones coherentes. |
| M3 a M4 | Exploración validada, objetos y recuadros vinculados. |
| M3 a M6 | Preguntas con solución canónica para corrección local. |
| M6 a M3 | Objeto específico e imagen nueva para Find it. |
| M6 a M7 | Intentos con clave estable para evitar duplicados. |
| M7 a M8 | Vocabulario e intentos para calcular progreso. |
| M1 a operaciones protegidas | Identidad comprobada y control de pertenencia. |

## Orden inicial de desarrollo

| Etapa | Resultado |
| --- | --- |
| 1 Entorno y contratos | M0 y estructuras compartidas. |
| 2 Exploración mínima | M2, M3 y M4 conectados; primero con datos ficticios y después con Gemini. |
| 3 Acceso y datos | M1 y M7: guardar y recuperar con separación entre dos usuarios. |
| 4 Audio y cuestionarios | M5 y primera parte de M6, con registro de intentos. |
| 5 Find it y repaso | Completar M6 con vocabulario e historial persistidos. |
| 6 Progreso y evaluación | M8 y pruebas de calidad, privacidad, compatibilidad, tiempos y consumo. |

El entorno con Docker y los contratos se preparan primero. La prueba temprana de autenticación y persistencia permitirá confirmar las tecnologías propuestas antes de ampliar las funcionalidades.


## Estado de implementación y separación entre la aplicación (`main`) y la evaluación (`HLE_Evaluacion`)

**Actualización revisada sobre `origin/main` (`d4aa17a`) y `origin/HLE_Evaluacion` (`9eee4e5`).**

| Bloque / Módulo | Estado actual | Rama donde se encuentra | Archivos principales |
| --- | --- | --- | --- |
| **M0** Configuración, telemetría y costos | **Implementado e integrado** | `main` | `homelens/config.py`, `homelens/telemetria.py`, `homelens/costos.py`, `homelens/ui/consumo.py` |
| **M1** Acceso de usuarios (Google / Supabase Auth y modo demo) | **Implementado e integrado** | `main` | `homelens/acceso.py`, `homelens/integraciones/autenticacion.py`, `homelens/ui/acceso.py` |
| **M2** Captura y preparación de imágenes | **Implementado e integrado** | `main` | `homelens/imagenes.py`, `homelens/ui/captura.py` |
| **M3** Análisis visual y verificación Find It con Gemini | **Implementado e integrado** | `main` | `homelens/analisis.py`, `homelens/integraciones/gemini.py`, `homelens/esquemas_ia.py`, `homelens/prompts/` |
| **M4** Exploración visual, visor responsivo y tarjetas bilingües | **Implementado e integrado** | `main` | `homelens/exploracion.py`, `homelens/ui/exploracion.py` |
| **M5** Audio bajo demanda (TTS) y caché por sesión | **Implementado e integrado** | `main` | `homelens/audio.py`, `homelens/integraciones/tts.py`, `homelens/ui/audio.py` |
| **M6** Cuestionarios interactivos y juego Find It | **Implementado e integrado** | `main` | `homelens/practicas.py`, `homelens/ui/cuestionarios.py`, `homelens/ui/find_it.py` |
| **M7** Persistencia e historial en Supabase (PostgreSQL + RLS) | **Implementado e integrado** | `main` | `homelens/datos/repositorio.py`, `homelens/datos/supabase.py`, `homelens/ui/historial.py`, `sql/` |
| **M8** Cálculo y pantalla «Mi Progreso» | **Implementado e integrado** | `main` | `homelens/progreso.py`, `homelens/ui/progreso.py` |
| **M9** Evaluación académica (etapas A1, A2, A3 y A4) | **Implementado en rama separada** | Solo en `origin/HLE_Evaluacion` | `scripts/evaluacion/`, `docs/evaluacion/`, `data/evaluacion/`, `tests/test_evaluacion_*.py` |

### A. Recorrido del usuario en la aplicación (`main`)

Cuando un estudiante utiliza la aplicación ejecutando `streamlit run app.py` en `main`:

1. **Ingreso (M0 y M1):** `app.py` carga la configuración (`cargar_configuracion` en `homelens/config.py`) e inicializa el estado de sesión (`inicializar_estado_sesion` en `homelens/ui/estado.py`). El usuario ingresa con su cuenta de Google mediante Supabase Auth (`homelens/ui/acceso.py` y `homelens/acceso.py`) o con el usuario de demostración local si `ALLOW_DEMO_LOGIN=true`.
2. **Carga y preparación de la fotografía (M2):** en la sección «Exploración Visual» (`renderizar_pantalla_captura` en `homelens/ui/captura.py`), el usuario sube un archivo JPEG/PNG o toma una foto con la cámara y pulsa «Preparar Imagen». `preparar_imagen` (`homelens/imagenes.py`) verifica el tamaño (hasta 10 MB) y el formato real, corrige la orientación EXIF, elimina metadatos y ajusta la dimensión máxima a 1280 px en memoria.
3. **Análisis con Gemini (M3):** al pulsar «Analizar Fotografía con Gemini», `analizar_exploracion` (`homelens/analisis.py`) envía la imagen preparada junto con `homelens/prompts/exploracion.txt` y el esquema `RespuestaExploracionIA` (`homelens/esquemas_ia.py`) mediante `AdaptadorGemini.analizar_imagen_exploracion` (`homelens/integraciones/gemini.py`). Python valida que la escena sea un interior doméstico (`UTILIZABLE`, `SIN_OBJETOS_CLAROS`, `REPETIR_CAPTURA` o `FUERA_DE_ALCANCE`), que haya entre 1 y 5 objetos con coordenadas `[ymin, xmin, ymax, xmax]` válidas entre 0 y 1000, y que cada pregunta tenga 3 opciones distintas y solución válida. `registrar_evento` (`homelens/telemetria.py`) calcula el costo estimado con `Decimal` (`homelens/costos.py`) y, si el usuario es un creador autorizado, lo persiste en `public.consumo_gemini`.
4. **Exploración visual, audio y guardado (M4, M5 y M7):** `mostrar_exploracion` (`homelens/ui/exploracion.py`) dibuja los recuadros numerados sobre la imagen (`dibujar_recuadros` en `homelens/exploracion.py`), la presenta en un visor responsivo centrado con opción de ampliación y muestra las tarjetas educativas `EN · US` / `ES`. En cada tarjeta el estudiante puede escuchar la palabra o la frase a velocidad normal (1,0×), lenta (0,8×) o muy lenta (0,65×) (`mostrar_controles_audio` en `homelens/ui/audio.py` -> `obtener_audio` en `homelens/audio.py`). Si pulsa «Guardar», la exploración se almacena en `public.exploraciones` (`RepositorioSupabase.guardar_exploracion` en `homelens/datos/supabase.py`) y queda disponible en «Historial de Exploraciones» (`homelens/ui/historial.py`) sin conservar la fotografía.
5. **Prácticas: Cuestionarios y Find It (M6, M3 y M7):**
   - En «Prácticas y Cuestionarios» (`renderizar_pantalla_cuestionarios` en `homelens/ui/cuestionarios.py`), el estudiante responde las preguntas de opción múltiple corregidas localmente sin llamar a Gemini (`validar_y_responder_actividad` en `homelens/practicas.py`), y al finalizar se persisten los intentos de forma idempotente en `public.intentos_practica` (`guardar_intentos_cuestionario_finalizado`).
   - En «Desafíos Find It» (`renderizar_pantalla_find_it` en `homelens/ui/find_it.py`), elige un desafío (de sus exploraciones o del catálogo doméstico base), sube o toma una foto y pulsa «Verificar Desafío». `verificar_find_it` (`homelens/analisis.py`) consulta a Gemini con `homelens/prompts/find_it.txt` y `RespuestaFindItIA`, devolviendo `ENCONTRADO`, `NO_ENCONTRADO` o `INDETERMINABLE`. Con `ENCONTRADO`, la aplicación conserva además como máximo 3 recuadros de otros objetos, uno por tipo y ninguno del tipo buscado (los sinónimos, como *couch* y *sofa*, cuentan como el mismo tipo): la foto se muestra con los recuadros numerados y sin nombres (`homelens/ui/tablero.py`) y el estudiante señala cuál es el buscado. Esa elección es solo una retroalimentación: el resultado del intento lo define la verificación de Gemini, de modo que si elige otro recuadro el intento queda `CORRECTO` y se muestra «Casi, era el recuadro N», marcado en verde. La elección se omite, y se dibuja directamente el recuadro encontrado, cuando no hay otros objetos o cuando el recuadro buscado ocupa menos del 1 % o más del 90 % de la foto. La aplicación registra el intento en `public.intentos_practica` (`guardar_intento_find_it_pendiente`).
6. **Consulta de avance (M8):** en «Mi Progreso» (`renderizar_pantalla_progreso` en `homelens/ui/progreso.py`), `obtener_progreso` y `calcular_progreso` (`homelens/progreso.py`) consolidan el vocabulario explorado y practicado y los porcentajes de aciertos separados por Cuestionarios y Find It (conservando los intentos indeterminables fuera del conteo de errores y del denominador).

### B. Trabajo del equipo para evaluar las detecciones (`origin/HLE_Evaluacion`)

De manera separada al uso cotidiano de la app por los estudiantes, el equipo desarrolló en la rama **`origin/HLE_Evaluacion`** un flujo reproducible por línea de comandos (`scripts/evaluacion/`) para medir qué tan bien detecta, ubica y describe Gemini los objetos frente a anotaciones humanas realizadas en **CVAT**. Este flujo no entrena el modelo y consta de las etapas **A1**, **A2** y **A3** (con síntesis de resultados en **A4**):

| Etapa en `origin/HLE_Evaluacion` | Qué entra | Qué se hace | Qué resultado produce |
| --- | --- | --- | --- |
| **A1 — Preparación y curación del dataset** (`importar_cvat.py`, `validar_dataset.py`, `generar_galeria_revision.py`, `importar_revision.py`) | Fotografías domésticas (5 fotos sintéticas del piloto `piloto_v1` y 30 fotos sintéticas finales en `evaluacion_sintetica_lucas_v1`), el archivo de anotaciones manuales exportado desde CVAT en formato COCO (`instances_default.json`) y el CSV de revisión visual humana (`seleccion_revision.csv`). | Comprueba integridad de archivos, dimensiones y hashes SHA-256 (sin duplicados ni solapamiento entre piloto y final), convierte una única vez los recuadros de CVAT `[x, y, ancho, alto]` en píxeles al formato normalizado `[ymin, xmin, ymax, xmax]` (0 a 1000) de HomeLens y genera una galería HTML para aprobar cada imagen. | Tablas curadas y validadas (`candidatos.csv`, `seleccion.csv`, `anotaciones.csv`, `procedencia.json` y `revision_visual.html`) con las cajas humanas de referencia listas para comparar. |
| **A2 — Ejecución reproducible de experimentos** (`dataset_experimento.py`, `ejecutar_experimento.py`) | El manifiesto de imágenes aprobadas en A1 (`manifest_*.json`), el protocolo experimental congelado (modelo, prompt `exploracion.txt`, esquema `RespuestaExploracionIA`, parámetros) y las funciones `preparar_imagen` (M2) y `analizar_exploracion` (M3). | Procesa cada imagen con la misma preparación y validación de la app, ya sea en **modo simulado** (con `fixtures/respuesta_simulada.json` para probar el software sin costo) o en **modo real autorizado** llamando a Gemini, envolviendo el cliente para capturar tiempos, tokens y respuestas crudas. | Una carpeta de corrida (`data/evaluacion/resultados/<run-id>/`, excluida de Git) con `ejecucion.json`, `respuestas.csv` y un archivo `intento_0001.json` por imagen con las detecciones devueltas y la latencia medida. |
| **A3 — Cálculo de métricas y revisión humana** (`metricas.py`, `informe_metricas.py`) | Los JSON de respuestas generados en A2, las cajas manuales de CVAT normalizadas en A1 y la planilla `revision_humana.csv` completada por el equipo. | Empareja cada objeto detectado por Gemini con a lo sumo una caja de CVAT (usando un diccionario de sinónimos controlados y decisiones humanas), calcula el IoU (superposición geométrica entre la caja de Gemini y la caja de CVAT, identificando pares con $\text{IoU} \ge 0{,}50$) y agrega precisión de identificación, cobertura sobre referencias CVAT, calidad de traducciones/frases EN y ES, y tiempos. | Un directorio de informe (`informes/informe_<id>/`) con `resumen.json`, `resumen.csv`, `por_fotografia.csv`, `por_objeto.csv`, `referencias.csv` y `revision_aplicada.csv`, cuyas conclusiones se sintetizan en `docs/evaluacion/A4_resultados.md`. |

**Qué está integrado en `main` y qué está únicamente en `origin/HLE_Evaluacion`:**
- En **`main` (`d4aa17a`)** están integrados todos los módulos de la aplicación para el usuario y los creadores (**M0 a M8** y el panel de consumo de IA), junto con la suite de pruebas automatizadas en `tests/` (que registró 257 pruebas aprobadas como resultado histórico al ejecutarse localmente sobre `origin/main` en el commit `d4aa17a`, PR #13).
- Únicamente en **`origin/HLE_Evaluacion` (`9eee4e5`)** se encuentran `scripts/evaluacion/`, `docs/evaluacion/`, `data/evaluacion/` (incluidas las 30 imágenes sintéticas finales y sus 541 anotaciones CVAT en `data/evaluacion/cvat/finales/evaluacion_sintetica_lucas_v1/`), `requirements-evaluacion.txt`, las pruebas `tests/test_evaluacion_a1.py` y `tests/test_evaluacion_a2_a3.py`, y el ajuste en `AdaptadorGemini` que omite `temperature` cuando el modelo es `gemini-3.6-flash`. Los artefactos de corridas reales sobre el subconjunto de 3 imágenes (`prueba3_gemini_origin_main_real_20261127` con `gemini-2.5-flash` y `prueba3_gemini36_origin_main_real_20261128` con `gemini-3.6-flash`) se conservan en una copia de trabajo local fuera de Git (`data/evaluacion/resultados/`).

---

## M9 (módulo anexo) Evaluación académica, dataset y reproducibilidad

**Actualización del 20 de octubre de 2026.** Este módulo es un **anexo metodológico** a la especificación M0–M8: no reemplaza ni modifica los módulos funcionales, sus contratos, las historias de usuario ni los requisitos de la aplicación. Reúne tareas necesarias para evaluar HomeLens English como trabajo final de la Diplomatura en IA. Su trabajo se realiza en paralelo al desarrollo de las partes 5 a 15.

**Objetivo:** construir un proceso verificable y reproducible para seleccionar imágenes, ejecutar experimentos comparativos con Gemini, medir la calidad y el rendimiento de HomeLens y documentar los resultados para la entrega académica.

**Distinción fundamental:** HomeLens **no entrena ni ajusta los pesos de Gemini** para aprender un conjunto cerrado de objetos. Utiliza un modelo multimodal previamente entrenado. Las fotografías constituyen un **dataset de evaluación** de reconocimiento, ubicación y generación educativa; las mejoras que se estudien se refieren al diseño de prompts, el esquema de salida, las validaciones y la integración. La comparación de prompts no equivale a entrenamiento de modelos. Esta estrategia deberá consultarse con el docente si exige específicamente entrenamiento propio.

### M9.1 Dataset de evaluación (A1)

**Fuente propuesta:** un único dataset público, **Open Images V7**. Se seleccionarán fotografías reales de objetos y, en lo posible, escenas domésticas de distintas características. Las categorías de Open Images se utilizarán para **buscar y organizar imágenes**, no como límite del vocabulario que Gemini puede reconocer.

**Procedimiento planificado:**

1. Establecer criterios de selección y buscar aproximadamente **200 fotografías candidatas**, sujetas a disponibilidad y condiciones de uso del dataset.
2. Revisar su pertinencia, diversidad, calidad, autorizaciones/licencias y anotaciones antes de seleccionar un **objetivo de 120 fotografías**.
3. Reservar **20 fotografías para desarrollo/piloto** y **100 para evaluación final**. Evitar que fotografías repetidas, casi idénticas o de una misma escena estén en ambos conjuntos.
4. Documentar ambientes, objetos observables, complejidad, iluminación, presencia de objetos parcialmente ocultos, identificadores, referencias de procedencia y anotaciones disponibles.
5. Auditar manualmente las etiquetas y los recuadros utilizados como referencia: que un objeto no aparezca anotado no demuestra que esté ausente de la fotografía. No se considerarán errores automáticamente las omisiones de objetos secundarios cuando la aplicación selecciona hasta cinco.
6. Conservar un registro de descartes y de las decisiones de selección. Si el objetivo de distribución no puede alcanzarse con las imágenes admisibles, justificar el tamaño y la composición final en lugar de forzar ejemplos inadecuados.

**Privacidad y licencias:** el repositorio público no incluirá por defecto los archivos de imágenes; conservará metadatos sin información personal, referencias e instrucciones reproducibles de obtención. Antes de reproducir o redistribuir imágenes se comprobarán las condiciones de licencia/atribución de cada caso. Las fotografías de las personas usuarias de HomeLens no forman parte del dataset académico.

### M9.2 Diseño experimental y comparación (A2)

**Alternativas propuestas:**

- **A — Baseline:** Gemini con instrucciones sencillas de reconocimiento y generación educativa, con una salida normalizada para poder comparar los resultados.
- **B — HomeLens:** el **mismo modelo** con instrucciones pedagógicas especializadas, salida estructurada y validaciones del sistema.

Se compararán las alternativas con las mismas imágenes reservadas, el modelo y versión identificados y parámetros de generación comparables. Se registrarán las diferencias de prompt y esquema; la calidad semántica del modelo se medirá por separado de las respuestas rechazadas por las validaciones de la aplicación. El piloto se utilizará para definir criterios y corregir las instrucciones; después se congelarán las configuraciones para la evaluación final. No se usará el conjunto final para iterar el prompt.

**Control operativo:** estimar cuota y costo antes de ejecutar. Comparar dos configuraciones en 100 fotografías supone al menos **200 llamadas de análisis** si se hace una llamada por imagen y alternativa, sin contar piloto, repeticiones, fallos ni reintentos. Los ensayos reales no se consideran hechos hasta ejecutarlos y guardar evidencia.

### M9.3 Métricas, análisis de errores y reporte (A3)

**Dimensiones mínimas previstas:**

| Dimensión | Qué se registrará |
| --- | --- |
| Reconocimiento | Precisión de los objetos *mostrados* (presencia y nombre correctos), resultados vacíos y capturas para repetir. |
| Localización | Revisión visual de recuadros frente a referencias verificadas; IoU solo donde la anotación sea adecuada. |
| Calidad educativa | Corrección de traducciones, naturalidad y adecuación del inglés básico; coherencia de ejemplos. |
| Cuestionarios | Tres opciones distintas, respuesta correcta inequívoca y explicación consistente. |
| Robustez | Errores por condiciones de imagen, rechazos estructurales, fallos de servicio y casos inciertos. |
| Eficiencia | Tiempo de respuesta, tokens informados, reintentos, llamadas y costo estimado bajo supuestos explícitos. |
| Find it | Encontrado / no encontrado / indeterminable, con referencia manual y análisis de falsos positivos y negativos. |

Los resultados se desagregarán por ambiente y dificultad cuando el tamaño de muestra lo permita. No se presentarán porcentajes de confianza inventados por el modelo. La evaluación humana tendrá criterios y registro de quién revisó cada caso; se conservarán desacuerdos y decisiones finales. Las pruebas unitarias de esquema y estructura se informarán **separadamente** de las métricas empíricas de reconocimiento.

### M9.4 Documentación y reproducibilidad (A4)

**Entregables del anexo:** protocolo de selección y evaluación, manifiesto del dataset, scripts/notebooks de experimentación, prompts y configuración versionados, resultados tabulados, gráficos, análisis de errores, decisiones importantes, informe académico breve y evidencias de demostración.

**Ubicación sugerida, sujeta a acuerdo del equipo (no indica carpetas ya creadas):**

```text
HomeLens_English/
├── data/
│   └── evaluacion/
│       └── metadata.csv         # identificadores y anotaciones, sin fotos privadas
├── experiments/
│   └── comparar_gemini.py       # experimento independiente de la app
└── docs/
    ├── evaluacion/
    │   ├── protocolo.md
    │   ├── resultados.md
    │   └── graficos/
    ├── decisiones.md
    └── informe_final.md
```

**Entradas:** imágenes seleccionadas y sus anotaciones auditadas, versiones de M2/M3, prompts versionados, parámetros del modelo y criterios de revisión.

**Salidas:** datos de evaluación reproducibles, resultados comparativos, métricas, evidencia de errores y documentación de la defensa.

**Dependencias:** reutiliza M0 (configuración y telemetría), M2 (preparación de imágenes) y M3 (análisis); incorpora pruebas de M4, M5, M6, M7 y M8 cuando estén implementados. **No es una dependencia obligatoria de ejecución** de la aplicación para el usuario final.

**Verificación:** otra persona puede identificar el origen y la selección de imágenes, reproducir las condiciones experimentales hasta donde lo permitan las APIs y licencias, comprender las métricas y revisar resultados y límites sin acceder a claves ni datos sensibles.

**Relación con requisitos y entregas:** no se crean códigos HU/RF/RNF nuevos ni se considera satisfecho ningún requisito funcional por existir este anexo. Los aportes se consolidarán en la **parte 15, Evaluación y entrega**. La asignación individual de actividades A1–A4 figura en el anexo de **Distribución del trabajo por entregas**.

**Estado al crear este anexo:** planificación de M9; el dataset seleccionado, los experimentos, sus métricas y el informe todavía **no se consideran ejecutados ni validados**.
