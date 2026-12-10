# Documentación de HomeLens English

Esta carpeta reúne la documentación del proyecto. Empezá por la ruta que corresponda a lo que necesitás hacer; cada documento abre con un resumen corto para decidir si hace falta leerlo entero.

## Qué leer primero

| Si querés… | Leé, en este orden |
| --- | --- |
| Entender qué es la app y cómo funciona | 1. [README principal](../README.md) (flujo y arquitectura) · 2. [Uso, datos y alcance](uso_datos_y_alcance.md) |
| Instalarla, ejecutarla o correr las pruebas | [Instalación, ejecución y pruebas](instalacion_y_ejecucion.md) |
| Encontrar dónde está el código de una función | 1. [Diseño de módulos](HomeLens_English_Modulos.md) (tabla módulo → archivos) · 2. [Datos, funciones y carpetas](HomeLens_English_Datos_funciones_y_carpetas.md) (secuencia de un análisis y base de datos) |
| Modificar el tutor | [Agente tutor](agente_tutor.md) y los `SKILL.md` de `homelens/agente_tutor/skills/` |
| Modificar un prompt de Gemini | [Prompts de Gemini](../homelens/prompts/LEEME.md) y luego [Seguridad en capas](seguridad.md) |
| Revisar la seguridad | [Seguridad en capas](seguridad.md) |
| Conocer el diseño original y los requisitos | [Propuesta](HomeLens_English_Propuesta.md) → [Historias de usuario](HomeLens_English_Historias_de_usuario.md) → [Requisitos y restricciones](HomeLens_English_Requisitos_y_restricciones.md) |

## Todos los documentos

### Para usar y mantener la app

| Documento | De qué trata |
| --- | --- |
| [Instalación, ejecución y pruebas](instalacion_y_ejecucion.md) | Variables de entorno, servicios reales, modo demo, ejecución local y con Docker, pruebas y problemas frecuentes. |
| [Uso, datos y alcance](uso_datos_y_alcance.md) | Recorrido de la persona usuaria, qué datos se guardan, límites conocidos y estado de la evaluación del modelo. |
| [Seguridad en capas](seguridad.md) | Qué controla cada capa, desde la foto hasta la base de datos, y por qué el prompt es una mitigación y no un filtro. |
| [Agente tutor](agente_tutor.md) | Estados, flujo de una respuesta y controles de la política fija. |
| [Prompts de Gemini](../homelens/prompts/LEEME.md) | Para qué sirve cada prompt y por qué están en inglés. |

### Diseño del proyecto

Estos documentos se escribieron durante el diseño y se conservan sin reescribir. Describen también funciones previstas; el estado real de cada función está en la tabla del [README principal](../README.md#funciones-y-estado).

| Documento | De qué trata |
| --- | --- |
| [Propuesta](HomeLens_English_Propuesta.md) | Qué se quiso construir, alcance de la primera versión y decisiones técnicas iniciales. |
| [Historias de usuario](HomeLens_English_Historias_de_usuario.md) | Las doce historias HU01–HU12 con sus criterios de aceptación. |
| [Requisitos y restricciones](HomeLens_English_Requisitos_y_restricciones.md) | Requisitos funcionales y no funcionales, restricciones técnicas y trazabilidad con las historias. |
| [Diseño de módulos](HomeLens_English_Modulos.md) | Los módulos M0–M8 (y M9 de evaluación), sus responsabilidades y conexiones. |
| [Datos, funciones y carpetas](HomeLens_English_Datos_funciones_y_carpetas.md) | Estructuras compartidas, funciones públicas por módulo, tablas de Supabase y recorridos en el código. |

### Anexos

| Documento | De qué trata |
| --- | --- |
| [Tarea 8: audio bajo demanda](anexos/TAREA8_AUDIO_BAJO_DEMANDA.md) | Bitácora de la implementación del módulo M5. Registro histórico del proceso, no guía de uso. |

## Mapa de diagramas

| Diagrama | Dónde está |
| --- | --- |
| Flujo completo del sistema (imagen) | [README principal](../README.md#cómo-funciona) |
| Arquitectura: Streamlit, Gemini, Supabase, TTS y agente | [README principal](../README.md#arquitectura) |
| Módulos M0–M8 y sus archivos | [Diseño de módulos](HomeLens_English_Modulos.md#mapa-de-módulos-y-archivos) |
| Secuencia foto → Gemini → validación → tarjetas y cuestionario | [Datos, funciones y carpetas](HomeLens_English_Datos_funciones_y_carpetas.md#secuencia-de-un-análisis) |
| Tablas de la base de datos (entidad-relación) | [Datos, funciones y carpetas](HomeLens_English_Datos_funciones_y_carpetas.md#tablas-de-supabase) |
| Estados y flujo del agente tutor | [Agente tutor](agente_tutor.md) |
| Capas de seguridad | [Seguridad en capas](seguridad.md) |
| Historias de usuario sobre el recorrido | [Historias de usuario](HomeLens_English_Historias_de_usuario.md) |

Los diagramas en Mermaid se escriben como texto dentro del `.md` y GitHub los dibuja. Para cambiar uno, se edita el bloque `mermaid` en el mismo archivo; así el diagrama queda junto al texto que explica y se revisa en el mismo cambio.
