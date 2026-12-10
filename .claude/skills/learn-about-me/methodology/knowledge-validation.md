# Validación antes de registrar

Una candidata se registra solo si pasa **todos** los controles.

| Control | PASS si |
| --- | --- |
| Fuente | Sale de un mensaje o decisión del propio usuario |
| Sensibilidad | No contiene secretos, credenciales, datos de clientes o internos ni datos personales sensibles |
| Duración | Tiene marcador de permanencia, es una corrección, o alcanza el umbral de repetición |
| Alcance | No es una decisión exclusiva de un proyecto |
| Novedad | No existe ya una entrada equivalente (si existe, se **actualiza** la existente) |
| Compatibilidad | No contradice `AGENTS.md`, la seguridad corporativa ni las restricciones de derechos |
| Claridad | Se puede escribir como una afirmación verificable en una o dos frases |

## Umbrales para inferencias

| Evidencia | Estado |
| --- | --- |
| 1 observación implícita | No se registra |
| 2 observaciones en tareas distintas | `HYPOTHESIS`, confianza `LOW` |
| ≥ 3 observaciones en ≥ 2 tareas o proyectos, sin contraejemplos | `HYPOTHESIS`, confianza `MEDIUM`. Se le pregunta al usuario en una línea al cerrar una tarea, nunca en medio |
| Confirmación del usuario | `ACTIVE` con `Source: EXPLICIT` |

Si el control de compatibilidad falla, no se registra: se le explica al usuario qué regla del
proyecto lo impide.
