# Storyboard y desglose de la historia en clips

> Hueco 14 · Apoya a: el paso de `desarrollo-historias` (fase 01) a `generacion-prompts` módulo 02
> (fase 04) · Complementa `generacion-prompts/metodologia/segmentacion-temporal.md`.

## Alcance

- **Cubre:**
  - convertir los eventos de una historia ya cerrada en una lista de planos verificable;
  - agrupar esos planos en clips del largo que admite el modelo.
- **No cubre:** crear o cambiar la historia, ni escribir los prompts finales (eso es del módulo
  02).

## Entradas obligatorias (si falta alguna → PARAR)

1. `02_historia/historia.json` en estado `FINAL`, con los eventos y sus tiempos.
2. La duración de clip y el modelo, en `05_videos/configuracion.json`.
3. Los límites del modelo, en [limites-de-modelos-de-video.md](limites-de-modelos-de-video.md):
   si admite varios planos o marcas de tiempo dentro de un clip.

## Procedimiento

1. **Momentos.** Divide cada `EVENT_###` en momentos visibles. Un momento es una sola acción
   observable con un sujeto, un verbo y un resultado.
   - Lo que no se ve (pensamientos, intenciones) no es un momento: se traduce a gesto o acción
     **solo si la historia ya lo describe**.
2. **Planos.** Asigna a cada momento:
   - el tamaño de plano y el ángulo;
   - el movimiento de cámara, tomado del ADN del estilo;
   - la duración estimada.

   La duración mínima es la que hace legible la acción. Como guía: 2 s para una acción simple y
   3–5 s para una acción con resultado.
3. **Agrupar en clips** de duración ≤ máximo del modelo:
   - **Un clip = una acción principal** (o una cadena continua sin corte).
   - Corta entre clips en los cambios de locación, de tiempo o de plano. Nunca a mitad de una
     acción.
   - Si el modelo **no** admite varios planos dentro de un clip (dato verificado), cada plano es
     un clip.
4. **Tabla de storyboard**, guardada en `05_videos/storyboard.md`:

   | Clip | Plano | Evento | Momento (acción visible) | Plano y ángulo | Movimiento | Duración | Entidades visibles | Estado final |
   | --- | --- | --- | --- | --- | --- | --- | --- | --- |

5. **Revisión con el usuario** antes de escribir los prompts: el usuario aprueba el storyboard.
   Los cambios se hacen aquí, no en los prompts.

## Reglas duras

- NUNCA añadas momentos, personajes, objetos ni locaciones que no estén en la historia.
- NUNCA metas en un clip más acciones de las que caben en su duración. Si no caben, se divide el
  clip o se pregunta.
- NUNCA pongas un corte de plano dentro de un clip si el modelo no lo admite de forma verificada.
- SIEMPRE: la suma de las duraciones es igual a la duración total de la historia, sin huecos ni
  solapes.

## Verificación

| Control | PASS si |
| --- | --- |
| Cobertura | Cada `EVENT_###` tiene al menos un momento; ningún momento sin evento |
| Duración | Cada clip ≤ máximo del modelo; la suma es igual a la duración total |
| Una acción por clip | Ningún clip tiene dos acciones principales independientes |
| Entidades | Todas las entidades visibles existen en la ficha de especificaciones |
| Aprobación | El storyboard está aprobado por el usuario antes del módulo 02 |

## Salida

`05_videos/storyboard.md` (tabla aprobada). El módulo 02 lo usa como entrada de la segmentación.
