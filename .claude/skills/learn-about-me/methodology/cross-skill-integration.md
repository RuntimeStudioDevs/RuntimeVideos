# Integración con las demás skills

## 1. Mapa de entrega (qué carga cada skill)

`USER_RULES.md` se carga **siempre**. Además:

| Skill o tarea | Documentos adicionales |
| --- | --- |
| `runtimevideosoq` (orquestación, INIT) | `USER_PROFILE.md`, `WORKING_METHOD.md`, `COMMUNICATION_PREFERENCES.md` |
| `analisis-visual` | `VISUAL_PREFERENCES.md` |
| `desarrollo-historias` | `STORYTELLING_PREFERENCES.md`, `CREATIVE_PREFERENCES.md` |
| `estilos` | `VISUAL_PREFERENCES.md`, `CREATIVE_PREFERENCES.md` |
| `generacion-prompts` | `VISUAL_PREFERENCES.md`, `VIDEO_PRODUCTION_PREFERENCES.md`, `TECHNICAL_PREFERENCES.md` |
| `generacion-medios` | `TECHNICAL_PREFERENCES.md`, `VIDEO_PRODUCTION_PREFERENCES.md` |
| `edicion-video` | `VIDEO_PRODUCTION_PREFERENCES.md`, `TECHNICAL_PREFERENCES.md`, `VISUAL_PREFERENCES.md` (solo color y acabado) |
| Tareas fuera de las skills (mantenimiento del repositorio, documentación) | `WORKING_METHOD.md`, `COMMUNICATION_PREFERENCES.md`, `TECHNICAL_PREFERENCES.md` |

De cada documento solo se usan las entradas cuyo `Applies to` incluye la skill (o `ALL`) y cuyo
estado es `ACTIVE`. Las `HYPOTHESIS` pueden mencionarse como sugerencia.

## 2. Cómo se aplica en el paquete de entrada

El orquestador añade al paquete de cada fase un bloque **«Preferencias del usuario»** con las
entradas aplicables (ID y enunciado), separado de las «Referencias de apoyo» del banco. La skill
responsable:

- aplica las `RULE`, los `CRITERION` y los `SETTING` dentro de su metodología;
- usa las `PREFERENCE` y los `TASTE` para orientar propuestas y valores por defecto;
- nunca cambia su metodología, sus formatos ni sus responsabilidades por una preferencia.

Si una skill se usa sola, sin el orquestador, carga ella misma los documentos del mapa.

## 3. Aprendizaje bidireccional

Cuando una skill detecta durante su trabajo una señal de conocimiento duradero (por ejemplo, el
usuario rechaza otra vez un tratamiento visual), **no escribe en el perfil**: anota al final de
su resultado una candidata:

```text
CANDIDATA LAM: <tipo> · <enunciado> · evidencia: <paráfrasis, fecha> · alcance: <GLOBAL|SKILL:x>
```

`learn-about-me` la valida ([knowledge-validation.md](knowledge-validation.md)) y la registra o
la descarta. Las decisiones del proyecto siguen en los archivos del proyecto.
