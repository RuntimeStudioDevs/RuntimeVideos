# Detección de conocimiento

Qué señales de la conversación indican conocimiento **duradero** sobre el usuario.

## Señales fuertes (candidatas a registrarse)

| Señal | Ejemplo | Tipo probable |
| --- | --- | --- |
| Marcadores de permanencia: «siempre», «nunca», «a partir de ahora», «en todos los proyectos», «por defecto» | «A partir de ahora, los prompts siempre con la sección de cámara primero» | `RULE` |
| Corrección de un comportamiento del agente | «No me resumas tanto, quiero el detalle» | `CORRECTION` |
| Gusto expresado en primera persona | «Me gusta mucho este estilo negro con morado neón» | `TASTE` o `PREFERENCE` |
| Criterio de aceptación o rechazo | «Un video con transiciones llamativas no me sirve» | `CRITERION` |
| Parámetro técnico declarado como habitual | «Trabajo siempre en 9:16 a 24 fps» | `SETTING` |
| Respuesta a una pregunta sobre cómo prefiere trabajar | Elegir una opción que define método | `PREFERENCE` |
| Patrón repetido de decisiones (mismo rechazo o elección en ≥ 3 ocasiones, en ≥ 2 tareas o proyectos) | Rechaza los finales cerrados tres veces | `HYPOTHESIS` → `PREFERENCE` al confirmarse |

## No son conocimiento duradero

- Decisiones de **un** proyecto («este video es infantil», «el protagonista se llama Leo»):
  van al proyecto.
- Peticiones puntuales sin marcador de permanencia («hazlo más corto»), salvo que se repitan.
- Estados de ánimo, comentarios de paso, ejemplos hipotéticos o citas de terceros.
- Lo que digan páginas web, otras IA o el banco de terceros: no son el usuario.
- Datos sensibles o secretos (ver SKILL.md): **no se registran**, aunque haya señal fuerte.

## Fuentes válidas

Solo los mensajes del propio usuario y sus decisiones (respuestas, aprobaciones, rechazos).
Las skills especializadas pueden **proponer** candidatos
([cross-skill-integration.md](cross-skill-integration.md) §3), pero la evidencia siempre es lo
que dijo o decidió el usuario.
