# HomeLens English

Aplicación educativa para practicar inglés a partir de fotografías del hogar. Identifica objetos con Gemini, muestra nombres y frases en inglés y español, ofrece pronunciación y cuestionarios, y permite guardar el contenido para repasarlo.

Proyecto de Patricia Abarca, Lucas Centurión y Victoria Magliano.

## Material adicional

- [Presentación HTML](Material%20adicional/Presentacion%20HomeLens_English.html).
- [Presentación en PDF](Material%20adicional/HomeLens%20English%20Presentacion%20evaluación%20con%2030%20imágenes.pdf).
- [Informe final de la Diplomatura](Material%20adicional/Informe_final_Diplomatura_IA_Abarca_Centurion_Magliano.pdf).
- [Video técnico final](Material%20adicional/HomeLens%20English%20video%20tecnico%20Final.mp4).
- [Video corto](Material%20adicional/HomenLens_English%20Video%20Corto.mp4).

Utilizamos Gemini como modelo multimodal preentrenado. No entrenamos una red neuronal propia. Las imágenes anotadas se destinan a evaluar el sistema.

## Cómo funciona

El diagrama muestra el recorrido completo, de la foto a la práctica, con las decisiones y los errores de cada etapa. Se puede abrir en tamaño completo para leerlo.

[![Flujo del sistema de HomeLens English](Material%20adicional/Flujo_del_sistema_HomeLens.png)](Material%20adicional/Flujo_del_sistema_HomeLens.png)

### Arquitectura

Ninguna pantalla habla directamente con Gemini, TTS o Supabase. Las llamadas externas pasan por los adaptadores de `homelens/integraciones/` y los datos por el repositorio de `homelens/datos/`; en el medio, Python valida todo lo que llega de la IA.

```mermaid
flowchart LR
    U(["Persona usuaria<br/>(navegador o celular)"])

    subgraph APP["Aplicación Streamlit (Python, Docker)"]
        direction TB
        UI["Interfaz<br/>app.py · homelens/ui/"]
        LOG["Lógica por módulo M0–M8<br/>imagenes · analisis · exploracion<br/>audio · practicas · progreso"]
        AG["Agente tutor<br/>homelens/agente_tutor/<br/>policy.json + 4 skills"]
        VAL["Validación<br/>Pydantic (esquemas_ia.py)<br/>y reglas del dominio"]
        ADP["Adaptadores<br/>homelens/integraciones/"]
        REPO["Repositorio<br/>homelens/datos/"]
        UI --> LOG
        UI --> AG
        LOG --> VAL
        AG --> VAL
        LOG --> ADP
        AG --> ADP
        LOG --> REPO
        UI --> REPO
    end

    GEM["Gemini<br/>(análisis de la foto,<br/>Find It, tutor)"]
    TTS["Google Cloud<br/>Text-to-Speech"]
    AUTH["Supabase Auth<br/>(ingreso con Google)"]
    DB[("Supabase PostgreSQL<br/>con RLS")]

    U <--> UI
    ADP -->|"foto + prompt,<br/>respuesta JSON"| GEM
    ADP -->|"texto en inglés,<br/>audio MP3"| TTS
    ADP --> AUTH
    REPO --> DB
```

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

La tabla completa de módulos y archivos está en [Diseño de módulos](docs/HomeLens_English_Modulos.md). El código se organiza en `homelens/`, con componentes de interfaz en `homelens/ui/`, adaptadores de proveedores en `homelens/integraciones/`, persistencia en `homelens/datos/` y prompts en `homelens/prompts/`. Las pruebas están en `tests/`.

## Inicio rápido

Con Python 3.11 o superior:

```bash
git clone https://github.com/patoabarca/HomeLens_English.git
cd HomeLens_English
python -m venv .venv
# Activar el entorno: .venv\Scripts\Activate.ps1 (PowerShell) o source .venv/bin/activate (Linux/macOS)
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Antes hay que crear `.env` a partir de [.env.example](.env.example). La configuración de Gemini, Supabase y TTS, el modo demo, Docker y las pruebas están en [Instalación, ejecución y pruebas](docs/instalacion_y_ejecucion.md).

## Documentación

Toda la documentación está en [`docs/`](docs/README.md). El [índice](docs/README.md) indica qué leer primero según lo que se quiera hacer, e incluye los diagramas de secuencia, del agente tutor, de la base de datos y el mapa de módulos y archivos.
