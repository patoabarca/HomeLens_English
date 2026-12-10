# Agente tutor de vocabulario

> **Resumen.** El tutor es una práctica opcional sobre los objetos de la foto activa. Gemini propone cada paso (preparar la consigna, evaluar la respuesta, decidir qué sigue, dar una pista), pero el código de Python **valida cada propuesta contra `policy.json`** antes de aplicarla. Si la propuesta no cumple la política o Gemini falla, se usa una regla local de respaldo. Por eso decimos que es un agente con política fija: la IA sugiere, el código decide qué se permite.

Volver al [índice de la documentación](README.md).

## Dónde está el código

| Pieza | Archivo | Qué hace |
| --- | --- | --- |
| Política compartida | [`homelens/agente_tutor/policy.json`](../homelens/agente_tutor/policy.json) | Límites (turnos, intentos, pistas, largo de la respuesta), eventos y acciones permitidos en cada estado, y reglas de seguridad. |
| Contratos | [`homelens/agente_tutor/contratos.py`](../homelens/agente_tutor/contratos.py) | `EstadoPracticaTutor`, `ActividadTutor` y los esquemas Pydantic de lo que debe devolver Gemini. |
| Cargador | [`homelens/agente_tutor/cargador.py`](../homelens/agente_tutor/cargador.py) | Lee la política, los manifiestos `SKILL.md` y carga el `ejecutar.py` de cada skill. |
| Skill de entrada | [`skills/orquestar-practica/`](../homelens/agente_tutor/skills/orquestar-practica/SKILL.md) | Recibe el evento de la interfaz, despacha a las otras skills y decide la acción pedagógica posterior a cada evaluación. |
| Skills secundarias | [`preparar-actividad`](../homelens/agente_tutor/skills/preparar-actividad/SKILL.md), [`evaluar-respuesta`](../homelens/agente_tutor/skills/evaluar-respuesta/SKILL.md), [`dar-pista`](../homelens/agente_tutor/skills/dar-pista/SKILL.md) | Cada una tiene su `SKILL.md` (propósito, entradas, salidas, reglas) y su `ejecutar.py`. |
| Interfaz | [`homelens/ui/tutor.py`](../homelens/ui/tutor.py) | Botones «Practicar con el tutor», «Dame una pista» y «Enviar respuesta». |
| Pruebas | [`tests/test_agente_tutor.py`](../tests/test_agente_tutor.py) y `tests/test_tutor_*.py` | Límites, idempotencia, pistas y que la respuesta correcta no se muestre antes de tiempo. |

## Estados de la práctica

Los estados y los eventos permitidos en cada uno salen de `allowed_events_by_state` en `policy.json`. Un evento que no figura para el estado actual se rechaza.

```mermaid
stateDiagram-v2
    [*] --> INACTIVA
    INACTIVA --> ESPERANDO_RESPUESTA: INICIAR_PRACTICA · preparar-actividad
    ESPERANDO_RESPUESTA --> ESPERANDO_RESPUESTA: PEDIR_PISTA · dar-pista
    ESPERANDO_RESPUESTA --> EVALUADA: ENVIAR_RESPUESTA · evaluar-respuesta
    EVALUADA --> EVALUADA: PEDIR_PISTA / ENVIAR_RESPUESTA
    EVALUADA --> ESPERANDO_RESPUESTA: AVANZAR_ACTIVIDAD · nueva consigna
    EVALUADA --> FINALIZADA: sin objetos o sin turnos
    ESPERANDO_RESPUESTA --> FINALIZADA: CERRAR_PRACTICA
    EVALUADA --> FINALIZADA: CERRAR_PRACTICA
    FINALIZADA --> ESPERANDO_RESPUESTA: INICIAR_PRACTICA
    FINALIZADA --> [*]: CERRAR_PRACTICA
```

## Flujo de una respuesta

```mermaid
flowchart TD
    A(["«Practicar con el tutor»"]) --> P["preparar-actividad<br/>Gemini arma la consigna sobre un objeto de la foto<br/>(si falla: versión local)"]
    P --> R["El alumno responde o pide pista"]
    R -->|Pista| H["dar-pista<br/>1.ª pista local; después con Gemini<br/>máx. 2 por actividad y 4 en total"]
    H --> R
    R -->|Responde| ADM{"¿Respuesta admitida?<br/>no vacía, ≤ 300 caracteres,<br/>quedan turnos e intentos"}
    ADM -->|No| NA["Se pide corregirla<br/>o se avisa el límite"] --> R
    ADM -->|Sí| EV["evaluar-respuesta<br/>Gemini valora; si falla,<br/>comparación local"]
    EV --> V{"¿Cómo la valoró?"}
    V -->|CORRECTA| Q{"¿Quedan objetos<br/>y turnos?"}
    Q -->|Sí| P
    Q -->|No| FIN(["Cierra la práctica"])
    V -->|PARCIAL o INCORRECTA| D["orquestar-practica decide el paso<br/>Gemini propone; el código valida contra policy.json"]
    D --> CHK{"¿La acción está permitida<br/>y dentro de los límites?"}
    CHK -->|Sí| ACC["Aplica la acción propuesta"]
    CHK -->|No| RESP["Regla local de respaldo, en orden:<br/>1. confundió otro objeto → refuerzo<br/>2. quedan pistas e intentos → pista<br/>3. quedan intentos → otro intento<br/>4. sin turnos → cerrar"]
    ACC --> R
    RESP --> R
    ACC -.->|CERRAR| FIN
    RESP -.->|cerrar| FIN
```

## Controles que aplica el código (no la IA)

- **Pertenencia a la foto activa:** todo `objeto_id` que devuelve una skill se compara con `exploracion.objetos`; uno que no exista se descarta.
- **Límites de `policy.json`:** 5 turnos, 3 intentos y 2 pistas por actividad, 4 pistas en total, 2 refuerzos y respuestas de hasta 300 caracteres.
- **Acciones permitidas por estado:** la acción que propone Gemini se aplica solo si está en `allowed_pedagogical_actions_by_state` del estado actual.
- **Idempotencia:** cada clic tiene un `evento_id`. Si Streamlit redibuja la pantalla y llega el mismo id, se devuelve el estado existente sin volver a llamar a Gemini ni consumir turnos.
- **Entrada del alumno como no confiable:** la respuesta se trata como dato. Ver [Seguridad en capas](seguridad.md).
- **Cupo de uso:** el tutor comparte el límite `RATE_LIMIT_TUTOR_POR_MINUTO` (20 por minuto por usuario). La primera pista local y las correcciones locales no lo consumen.
