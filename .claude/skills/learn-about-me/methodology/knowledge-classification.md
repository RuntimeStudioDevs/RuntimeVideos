# Clasificación del conocimiento

Cada entrada tiene **un tipo**, **un documento** y **un alcance**.

## 1. Tipos

| Tipo | Definición | Autoridad |
| --- | --- | --- |
| `RULE` | Instrucción explícita que debe respetarse en trabajos futuros | Máxima (dentro de `AGENTS.md` y seguridad) |
| `CORRECTION` | Cambio pedido sobre un comportamiento anterior del agente | Alta; suele convertirse en `RULE` o `PREFERENCE` |
| `CRITERION` | Condición que hace un resultado aceptable o inaceptable | Alta, para validar |
| `SETTING` | Parámetro técnico o de trabajo habitual | Valor por defecto; el proyecto puede sobrescribirlo |
| `PREFERENCE` | Lo que el usuario suele preferir | Por defecto, salvo indicación del proyecto |
| `TASTE` | Inclinación personal o estética | Orienta propuestas; no obliga |
| `CONTEXT` | Información que ayuda a entender su situación (rol, equipo, herramientas disponibles) | Informativa |
| `HYPOTHESIS` | Posible preferencia detectada y no confirmada | Solo orienta; nunca se impone |

`HYPOTHESIS` es además un **estado**: una entrada inferida conserva su tipo previsto
(`Type: PREFERENCE`) con `Status: HYPOTHESIS`.

## 2. Documento de destino

| Documento | Contenido |
| --- | --- |
| `USER_RULES.md` | **Todas** las `RULE` (y las `CORRECTION` convertidas en regla), sea cual sea su tema |
| `USER_PROFILE.md` | `CONTEXT` no sensible: rol, tipo de trabajo, entorno |
| `COMMUNICATION_PREFERENCES.md` | Idioma, nivel de detalle, formato y estructura de las respuestas |
| `WORKING_METHOD.md` | Cómo desarrolla ideas, revisa, aprueba, organiza y entrega |
| `TECHNICAL_PREFERENCES.md` | Herramientas, formatos, resoluciones, modelos, configuraciones |
| `VISUAL_PREFERENCES.md` | Estética, estilos, color, luz, composición, tipografía |
| `CREATIVE_PREFERENCES.md` | Tono, géneros, referencias creativas, criterios creativos generales |
| `STORYTELLING_PREFERENCES.md` | Estructura narrativa, personajes, finales, ritmo narrativo, diálogos |
| `VIDEO_PRODUCTION_PREFERENCES.md` | Montaje, ritmo de corte, transiciones, música, sonido, color final, acabado |
| `PERSONAL_PREFERENCES.md` | Preferencias generales que no encajan en los anteriores |

Si una entrada encaja en dos documentos, va al **más específico** y el otro no la repite.

## 3. Alcance

- `GLOBAL`: aplica a todo el trabajo en RuntimeVideos.
- `SKILL:<nombre>`: aplica solo a una skill (por ejemplo, `SKILL:edicion-video`).
- Lo que solo aplica a un proyecto **no se registra aquí**.
