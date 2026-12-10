# Confianza y procedencia

## Procedencia (`Source`)

| Valor | Significado |
| --- | --- |
| `EXPLICIT` | El usuario lo dijo de forma directa o lo confirmó |
| `CORRECTION` | Surge de una corrección del usuario a un comportamiento del agente |
| `INFERRED` | Deducido de un patrón de decisiones; se indica el número de observaciones |
| `PROJECT_RULE` | Coincide con una regla del repositorio que el usuario confirmó como propia |

## Confianza (`Confidence`)

| Valor | Cuándo |
| --- | --- |
| `HIGH` | `EXPLICIT`, `CORRECTION` o `PROJECT_RULE` confirmada |
| `MEDIUM` | `INFERRED` con ≥ 3 observaciones en ≥ 2 tareas, sin contraejemplos |
| `LOW` | `INFERRED` con 2 observaciones |

## Evidencia (`Evidence`)

- Paráfrasis breve o cita corta del usuario (≤ 20 palabras), con su fecha.
- Si la cita contiene datos sensibles, se parafrasea sin ellos.
- Las inferencias listan sus observaciones de forma resumida (fecha y tarea).

## Antigüedad

Las entradas `PREFERENCE` y `TASTE` con más de 180 días sin refuerzo se marcan en la siguiente
revisión del perfil como «por confirmar»; no se borran solas.
