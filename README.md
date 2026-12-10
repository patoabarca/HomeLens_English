# HomeLens English

Aplicación educativa para practicar inglés a partir de fotografías del hogar. Identifica objetos con Gemini, muestra nombres y frases en inglés y español, ofrece pronunciación y cuestionarios, y permite guardar el contenido para repasarlo.

Proyecto de Patricia Abarca, Lucas Centurión y Victoria Magliano.

## Material adicional

- [Presentación HTML](Material%20adicional/Presentacion%20HomeLens_English.html).
- [Presentación en PDF](Material%20adicional/HomeLens%20English%20Presentacion%20evaluación%20con%2030%20imágenes.pdf).
- [Informe final de la Diplomatura](Material%20adicional/Informe_final_Diplomatura_IA_Abarca_Centurion_Magliano.pdf).
- [Video técnico final](Material%20adicional/HomeLens%20English%20video%20tecnico%20Final.mp4).
- [Video corto](Material%20adicional/HomenLens_English%20Video%20Corto.mp4).
- [Diagrama de flujo del sistema](Material%20adicional/Flujo_del_sistema_HomeLens.png).

Utilizamos Gemini como modelo multimodal preentrenado. No entrenamos una red neuronal propia. Las imágenes anotadas se destinan a evaluar el sistema.

## Funciones y estado

Estado correspondiente a la implementación de esta rama.

| Función | Estado |
| --- | --- |
| Ingreso con Google mediante Supabase Auth | Integrado |
| Carga o captura de fotografías JPEG/PNG y preparación de imagen | Integrado |
| Análisis con Gemini y validación de la respuesta | Integrado |
| Recuadros, selección de objetos y tarjetas bilingües EN · US / ES | Integrado |
| Pronunciación de palabras y frases a pedido | Integrado |
| Cuestionarios con corrección local y explicación | Integrado |
| Guardado y recuperación del contenido educativo | Integrado |
| Desafíos Find It | Integrado: selección del desafío, foto, verificación y elección del objeto entre los recuadros |
| Mi Progreso | Integrado: resumen de vocabulario e intentos |
| Tutor de vocabulario | Integrado: práctica guiada, pistas y reintentos |
| Panel de consumo de IA | Integrado para creadores autorizados; requiere configuración y migraciones |
| Validación del modelo | En desarrollo, en la rama `HLE_Evaluacion` |

Las frases pueden escucharse a velocidad normal (1,0×), lenta (0,8×, predeterminada) o muy lenta (0,65×). Las palabras se reproducen a velocidad normal.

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

## Tecnologías y organización

Python contiene la lógica y Streamlit construye la interfaz. Pillow prepara imágenes; Gemini analiza la escena; Pydantic valida los datos recibidos; Supabase aporta autenticación y persistencia sobre PostgreSQL; Google Cloud Text-to-Speech (TTS) genera la voz. Docker permite ejecutar la aplicación en un contenedor.

| Módulo | Responsabilidad |
| --- | --- |
| M0 | Configuración y eventos técnicos |
| M1 | Acceso y sesiones |
| M2 | Captura y preparación de imágenes |
| M3 | Análisis con Gemini y validaciones |
| M4 | Exploración visual y tarjetas educativas |
| M5 | Pronunciación y caché temporal de audio |
| M6 | Cuestionarios, desafíos Find It y tutor |
| M7 | Guardado e historial |
| M8 | Progreso e intentos de práctica |

El código se organiza en `homelens/`, con componentes de interfaz en `homelens/ui/`, adaptadores de proveedores en `homelens/integraciones/`, persistencia en `homelens/datos/` y prompts en `homelens/prompts/`. Las pruebas están en `tests/`.

## Preparación del entorno

Se necesita Git y Python 3.11 o superior para la instalación local. La imagen Docker utiliza Python 3.11. Las integraciones reales requieren conexión a internet y servicios configurados.

Clonar el repositorio y entrar en su carpeta:

```bash
git clone https://github.com/patoabarca/HomeLens_English.git
cd HomeLens_English
```

Crear `.env` a partir de [.env.example](.env.example), si todavía no existe:

```powershell
# Windows PowerShell
Copy-Item .env.example .env
```

```bash
# Linux, macOS o Git Bash
cp .env.example .env
```

### Servicios reales

Completar en `.env`:

```dotenv
APP_ENV=development
GEMINI_API_KEY=tu_clave_gemini
GEMINI_MODEL=gemini-3.6-flash
SUPABASE_URL=https://tu-proyecto.supabase.co
SUPABASE_ANON_KEY=tu_clave_anon
AUTH_REDIRECT_URL=http://localhost:8501
ALLOW_DEMO_LOGIN=false
```

`GEMINI_MODEL` es configurable. `gemini-3.6-flash` es el valor predeterminado cuando no se define; el modelo efectivo depende del entorno y del acceso del proyecto de Google. Una instalación existente conserva el valor configurado en su `.env`.

Para configurar el acceso y el historial:

1. Crear un cliente OAuth web en Google y registrar como retorno el callback de Supabase: `https://tu-proyecto.supabase.co/auth/v1/callback`.
2. Habilitar el proveedor Google en Supabase Auth y cargar allí el Client ID y el Client Secret de Google.
3. Registrar la URL de la aplicación en la configuración de URLs de Supabase. Debe coincidir con `AUTH_REDIRECT_URL`, incluido el puerto.
   El ingreso agrega el parámetro `hle_attempt` a la URL de retorno: comprobar que la lista de redirecciones permita esa URL con su parámetro variable. Usar el patrón más restringido posible para el origen y la ruta de la aplicación y verificarlo con la herramienta de patrones de Supabase. El navegador necesita almacenamiento local y un contexto seguro (HTTPS o localhost).
4. Si el consentimiento de Google está en modo de prueba, incluir las cuentas que utilizarán la aplicación entre los usuarios de prueba.
5. Para habilitar el historial en un proyecto nuevo, revisar y aplicar [la migración SQL](sql/migracion_tarea_7_historial.sql) desde el administrador de Supabase. Crea la tabla y sus políticas de acceso.

Para persistir intentos y habilitar el panel de consumo, un administrador debe revisar y aplicar, según las funciones necesarias, [intentos de práctica](sql/migracion_tarea_10_intentos_practica.sql), [consumo de Gemini](sql/migracion_tarea_consumo_ia.sql) y luego [consumo de TTS](sql/migracion_consumo_tts.sql). La migración de Gemini crea la tabla de creadores requerida por TTS. Para el panel, configurar los UUID mediante `CREADOR_ID_PATRICIA`, `CREADOR_ID_LUCAS` y `CREADOR_ID_VICTORIA`, y registrar las cuentas autorizadas en Supabase siguiendo el [procedimiento de creadores](sql/procedimiento_registro_creadores.sql). Estas variables son opcionales para el resto de la aplicación: un UUID ausente o inválido deja a esa cuenta fuera del panel. Se requieren ambas autorizaciones: configuración de la aplicación y políticas de base de datos. El modo demo no accede al panel real.

La variable que lee la aplicación es **`SUPABASE_ANON_KEY`**, no `SUPABASE_KEY`. No utilizar una clave `service_role` para reemplazar la sesión del usuario.

`AUTH_REQUIRED` y `SUPABASE_SERVICE_ROLE_KEY` son variables heredadas: se leen en `Configuracion`, pero el código de la aplicación no utiliza esos campos. Cambiar `AUTH_REQUIRED` no desactiva el ingreso; la demo depende de `APP_ENV` y `ALLOW_DEMO_LOGIN`. La clave `service_role` no es necesaria para ejecutar la app. Antes de retirar estos campos del contrato de configuración, el equipo debe comprobar si algún despliegue o consumidor externo depende de ellos.

Para habilitar la voz real, configurar Google Cloud Text-to-Speech, establecer `GOOGLE_TTS_ENABLED=true` y proporcionar credenciales. Sin esa variable en `true`, la síntesis real queda deshabilitada; en `APP_ENV=test` o `testing` también permanece bloqueada. Una opción es definir `GOOGLE_APPLICATION_CREDENTIALS` con la ruta al archivo de credenciales. En Docker, ese archivo debe estar disponible dentro del contenedor mediante un montaje de solo lectura y la variable debe apuntar a la ruta interna. El `compose.yaml` actual no incluye ese montaje.

Mantener `.env` y las credenciales fuera de los archivos publicados en Git. Los secretos OAuth de Google se configuran en Supabase, no en el README.

### Acceso de demostración local

Para habilitar el ingreso con un usuario de prueba sin autenticación real, usar:

```dotenv
APP_ENV=development
ALLOW_DEMO_LOGIN=true
```

Copiar `.env.example` por sí solo **no activa la demostración**: sus valores predeterminados exigen autenticación y deshabilitan el acceso demo. El modo demo simula el usuario y conserva historial e intentos en memoria durante la sesión. Por defecto no realiza llamadas reales pagas: permite navegar y usar la práctica local con contenido disponible, pero analizar fotos, verificar desafíos y generar audio requieren servicios reales. Para habilitarlos localmente, configurar `ALLOW_DEMO_PAID_SERVICES=true` junto con `APP_ENV=development` y `GEMINI_API_KEY` para Gemini; para audio, además `GOOGLE_TTS_ENABLED=true` y credenciales de Google Cloud TTS. Estas llamadas pueden generar cargos y no aparecen en el panel de creadores.

Los límites por usuario durante los últimos 60 segundos son independientes: `RATE_LIMIT_EXPLORACIONES_POR_MINUTO` (10), `RATE_LIMIT_FIND_IT_POR_MINUTO` (10), `RATE_LIMIT_TUTOR_POR_MINUTO` (20) y `RATE_LIMIT_AUDIO_POR_MINUTO` (30). Un valor de 0 bloquea las llamadas de esa actividad; un valor inválido usa el predeterminado. Se aplican también a la demo cuando tiene servicios pagos habilitados; sus visitantes comparten la identidad y los cupos de la cuenta demo local. El cupo del tutor incluye la preparación, corrección, decisión y pistas con IA. La primera pista local, las respuestas locales y el audio en caché no consumen cupo. Los reintentos internos del proveedor cuentan como una sola operación; un nuevo intento del usuario cuenta por separado. Los contadores viven en la memoria de cada instancia, se comparten entre sus pestañas y recargas y se reinician con el proceso; no se comparten entre instancias.

## Ejecución local

Crear un entorno virtual:

```bash
python -m venv .venv
```

Activarlo con `.venv\Scripts\Activate.ps1` en PowerShell o `source .venv/bin/activate` en Linux/macOS. Luego instalar y ejecutar:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Abrir [http://localhost:8501](http://localhost:8501).

`requirements.txt` contiene las dependencias de ejecución fijadas; `requirements-local.txt` agrega `psutil` para `iniciar.bat` en Windows. El lanzador instala este último archivo. `requirements-dev.txt` agrega las herramientas de prueba. Los tres archivos se generan desde `uv.lock`, que contempla Python 3.11 o superior y marcadores por plataforma. Para actualizarlos deliberadamente con `uv` 0.13.10:

```bash
uv lock
uv export --locked --no-hashes --no-emit-project --no-header -o requirements.txt
uv export --locked --no-hashes --no-emit-project --no-header --extra launcher -o requirements-local.txt
uv export --locked --no-hashes --no-emit-project --no-header --extra test --extra launcher -o requirements-dev.txt
```

## Ejecución con Docker

Con Docker y Docker Compose v2 disponibles, y `.env` preparado:

```bash
docker compose up --build
```

Abrir [http://localhost:8501](http://localhost:8501). Para detener el servicio:

```bash
docker compose down
```

Compose publica el puerto solo en `127.0.0.1`. Si se cambia el puerto publicado, actualizar también la URL de retorno de autenticación y las URLs permitidas en Supabase. Cambiar `APP_PORT` por sí solo no modifica el mapeo de Compose.

## Pruebas

Desde el entorno virtual con las dependencias instaladas:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -v
```

En Windows, si las pruebas de interfaz fallan al interpretar archivos temporales, ejecutar antes `$env:PYTHONUTF8="1"` en PowerShell. La suite cubre reglas, validaciones, estado de interfaz e integraciones con servicios simulados. Las verificaciones de proveedores reales se realizan por separado y necesitan configuración.

El [PR #6](https://github.com/patoabarca/HomeLens_English/pull/6) registra 178 pruebas aprobadas y la comprobación manual de las tres velocidades de audio. Es un registro de esa versión, no una medición de precisión de Gemini ni una nueva ejecución de la suite.

## Evaluación del sistema

La validación del modelo está en curso y no forma parte de la auditoría funcional de esta rama. El bloque A1–A4 está en [HLE_Evaluacion](https://github.com/patoabarca/HomeLens_English/tree/HLE_Evaluacion). Comprende preparación y validación del dataset, ejecución reproducible, métricas y revisión humana, e informe de resultados.

Según la documentación de esa rama, hay 30 imágenes sintéticas aceptadas y 541 anotaciones de referencia realizadas con CVAT. La nueva prueba técnica de tres imágenes está preparada, pero no ejecutada. La validación del dataset y las simulaciones no equivalen a resultados reales de Gemini.

La rama de evaluación tiene diferencias respecto de `main`; debe identificarse qué código y configuración se evalúan. Los resultados sobre imágenes sintéticas tampoco demuestran por sí solos el desempeño con fotografías reales ni mejoras en el aprendizaje.

- [Dataset y revisión](https://github.com/patoabarca/HomeLens_English/blob/HLE_Evaluacion/docs/evaluacion/ENTREGA_DATASET_EVALUACION_FINAL.md).
- [Protocolo y pendientes](https://github.com/patoabarca/HomeLens_English/blob/HLE_Evaluacion/docs/evaluacion/PROTOCOLO_EVALUACION_FINAL.md).

## Datos y límites

- La foto se conserva temporalmente en memoria y se envía a Gemini para analizarla; la aplicación no la guarda en el historial.
- Supabase conserva el contenido educativo cuando el usuario lo solicita. Las políticas RLS (seguridad a nivel de fila) restringen los registros por usuario.
- El historial presenta fecha y hora de Argentina (ART).
- El análisis devuelve hasta cinco objetos por imagen. La validación del formato y de las coordenadas no garantiza que la detección sea correcta.
- La voz se sintetiza a pedido; la aplicación no graba ni califica la pronunciación del usuario.

## Problemas frecuentes

| Situación | Qué revisar |
| --- | --- |
| No permite ingresar con Google | Variables `SUPABASE_URL` y `SUPABASE_ANON_KEY`, proveedor Google y URLs de retorno |
| El análisis no está disponible | Clave de Gemini, acceso al modelo, cuota y conectividad |
| El historial no guarda o no carga | Sesión real, migración aplicada y políticas de acceso de Supabase |
| No se genera audio | Servicio TTS, permisos y credenciales disponibles en el entorno de ejecución |
| El puerto 8501 está ocupado | Detener la otra instancia o cambiar el puerto y ajustar las URLs de autenticación |
| Docker no inicia | Docker en ejecución y archivo `.env` presente |

## Documentación adicional

- [Propuesta del proyecto](HomeLens_English_Propuesta.md).
- [Historias de usuario](HomeLens_English_Historias_de_usuario.md).
- [Requisitos y restricciones](HomeLens_English_Requisitos_y_restricciones.md).
- [Diseño de módulos](HomeLens_English_Modulos.md).
- [Audio bajo demanda](docs/TAREA8_AUDIO_BAJO_DEMANDA.md).

Los documentos de propuesta y diseño describen también funciones previstas. Para conocer el avance integrado, consultar la tabla de estado de este README y el código de la rama correspondiente.
