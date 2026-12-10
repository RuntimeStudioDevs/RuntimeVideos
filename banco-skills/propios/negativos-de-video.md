# Restricciones negativas en prompts de video

> Hueco 5 · Apoya a: `generacion-prompts` módulo 02 (sección K) y `analisis-visual` (prompt
> negativo de la receta).

## Alcance

- **Cubre:** qué poner en las restricciones negativas y cómo expresarlas según el modelo admita o
  no un campo negativo.
- **No cubre:** la lista de qué modelo admite qué. Eso está en
  [limites-de-modelos-de-video.md](limites-de-modelos-de-video.md).

## Procedimiento

1. **Mira el dato verificado del modelo:** ¿tiene campo negativo?
   - **Sí:** las restricciones van en el campo negativo, como una lista corta de términos.
   - **No o `DESCONOCIDO`:** van en positivo, dentro de la sección K («the coat stays red for the
     whole clip», «only one person in frame»). Nunca escribas «no X» suponiendo que el modelo lo
     entiende.
2. **Elige solo restricciones con causa.** Cada término debe proteger algo concreto de este clip:
   - una invariante de la sección I;
   - un fallo típico ya visto en un clip anterior;
   - un rasgo opuesto al ADN del estilo.
3. **Máximo 5–8 términos** (o 2–4 frases en positivo). Las listas largas diluyen el efecto.
4. **Orden:** primero la identidad y las cantidades (personaje duplicado, objeto que aparece o
   desaparece), luego la física (deformación de manos, objetos que se atraviesan) y después el
   estilo (por ejemplo, luz de día en una escena nocturna).

## Catálogo base (se elige, no se copia entero)

| Riesgo | Término en el campo negativo | Equivalente en positivo (sección K) |
| --- | --- | --- |
| Personaje duplicado | `duplicate person, clone` | `exactly one <ASSET> in frame` |
| Cambio de vestuario | `outfit change` | `<ASSET> wears the same <prenda> throughout` |
| Objeto que aparece o desaparece | `objects appearing, objects vanishing` | `exactly <n> <objetos>, count unchanged` |
| Manos deformadas | `deformed hands, extra fingers` | `hands stay partly out of frame or relaxed` |
| Texto inventado | `text, letters, watermark, logo` | `no readable text anywhere` (si el modelo respeta las negaciones) o encuadre sin superficies con texto |
| Corte no pedido | `scene cut, jump cut` | `single continuous shot, no cuts` |
| Cambio de luz o de hora | `daylight` (en una escena nocturna) | `night lighting stays constant` |
| Música no pedida | `music` | `ambient sound only` (si el modelo genera audio) |

## Reglas duras

- NUNCA añadas restricciones genéricas «por si acaso» sin causa en este clip.
- NUNCA uses la sección negativa para cambiar el contenido de la historia.
- NUNCA incluyas trucos para evadir los filtros de moderación o de propiedad intelectual de un
  modelo (por ejemplo, alterar nombres u ortografía). Si un contenido choca con la política del
  modelo, se informa al usuario.

## Verificación

| Control | PASS si |
| --- | --- |
| Formato | El campo negativo solo se usa si el modelo lo admite (dato verificado); si no, todo va en positivo |
| Causa | Cada término está ligado a una invariante, un fallo observado o el ADN del estilo |
| Tamaño | ≤ 8 términos o ≤ 4 frases |
