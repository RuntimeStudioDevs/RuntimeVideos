# Plantilla — Prompts de imagen y registro de referencias

Un prompt por hoja del [plan de referencias](plan-de-referencias.md). Por defecto, los prompts
van en inglés. Cada uno es autocontenido y se entrega en su propio bloque de código. Se guarda
como `producciones/<slug>/03_prompts-de-imagenes.md`.

---

## 1. Estructura del prompt (por hoja)

Los 18 elementos obligatorios están cubiertos por los bloques siguientes. Adáptalos al formato
del modelo: un solo párrafo, secciones o campo negativo aparte.

```text
[PURPOSE]
Technical visual reference sheet (asset definition, not a story scene) for <asset names>.
Used as an identity anchor for later video generation.

[SHEET]
Sheet ID: <BOARD_XXX_NN>. Image aspect ratio <W:H>.
Grid: <C> columns × <R> rows (<C×R> cells capacity), <N> occupied cells, read left to right,
top to bottom. Cells separated by thin uniform <color> gutters. Empty cells <list> are plain
flat <neutral color> with nothing in them.

[CELLS]
Cell 01 (row 1, col 1): <ASSET_ID name> — <view/angle>, <framing>, <must-show details>.
Cell 02 (row 1, col 2): …
… (every occupied cell, in reading order; merged cells stated as "cells 01–02 and 09–10 merged")

[ASSET SPECIFICATIONS]
<ASSET_ID> <name>: <canonical specification copied verbatim: physique/geometry, face/shape,
clothing or parts, exact colors with names and approx HEX, materials, textures, accessories,
distinctive marks, proportions/scale reference>.
(one paragraph per asset on the sheet)

[LIGHTING]
<even neutral studio-like light for identity readability | scene light for location sheets:
sources, color, direction, intensity>.

[BACKGROUND]
<plain seamless <color> background | location environment for location cells>.

[STYLE]
<visual DNA from the selected style translated to rendering: realism level, texture/grain,
palette treatment, material rendering>. Same style in every cell.

[CONSISTENCY & RESTRICTIONS]
- Exactly one <asset> per cell; identical identity, outfit, colors and proportions in all cells.
- Same scale for all full-body/full-vehicle views.
- No extra characters, vehicles, objects or duplicates; do not fill empty cells.
- Do not mix features between assets or between cells.
- Correct anatomy and real-world proportions; recognizable <vehicle model> geometry.
- No text, labels, logos, watermarks or legible license plates <unless requested>.
- No variations in outfit, hairstyle, color or accessories beyond those listed per cell.
```

**Prompt negativo** (solo si el modelo lo admite):

```text
extra people, duplicate <asset>, merged cells, inconsistent outfit, color shift, wrong
proportions, deformed hands, extra limbs, text, watermark, logo, cinematic scene composition
```

## 2. Entrega por hoja

````markdown
### BOARD_XXX_NN — <título>
Activos: <IDs> · Grid <C×R>, <N> ocupadas · Proporción <W:H> · Modelo: <nombre>
Archivo esperado: `referencias/BOARD_XXX_NN.png`

```text
<prompt completo>
```

Negativo (si aplica):
```text
<…>
```
````

## 3. Registro de referencias

| ID referencia | Archivo esperado | Prompt | Activos | Mapa de celdas | Uso previsto | Estado | Imagen disponible | Observaciones |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BOARD_CHAR_01 | referencias/BOARD_CHAR_01.png | §BOARD_CHAR_01 | CHARACTER_01 | C01–C20 (ver plan) | Identidad de CHARACTER_01 en todos sus clips | PROMPT_LISTO | No | — |

Estados: `PLANIFICADA` → `PROMPT_LISTO` → `GENERADA` (el usuario entregó o confirmó la imagen)
→ `VALIDADA` (aprobada), o bien `RECHAZADA` (hay que regenerarla).

La columna «Imagen disponible» solo puede decir **Sí** cuando el usuario haya entregado el
archivo o confirmado su existencia.
