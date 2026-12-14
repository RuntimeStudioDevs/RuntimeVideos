# Corrección de color

Se distinguen dos operaciones y se registran por separado en cada segmento del plan
(`color.technical[]` y `color.creative[]`).

| | Corrección técnica | Gradación creativa |
| --- | --- | --- |
| Objetivo | Corregir exposición, balance de blancos, contraste y diferencias entre clips | Conservar o reforzar la identidad visual del proyecto |
| Referencia | Medidas objetivas y los clips vecinos de la misma escena | Rasgos fijos del estilo (`03_estilo/estilo_seleccionado.json`) |
| Se aplica | Por clip, solo donde hay desviación | Por escena o de forma global, respetando la intención de cada escena |
| Orden | Primero | Después |

---

## 1. Diagnóstico

1. Usa las medidas de [analisis-audiovisual.md](analisis-audiovisual.md) §3 (`YAVG`, `SATAVG`,
   `HUEAVG`, mínimos y máximos) y los fotogramas de muestra.
2. Agrupa los clips por **escena** (misma locación, hora y luz según la historia). La
   coherencia se exige **dentro de cada grupo**, no entre escenas distintas: una escena de
   interior cálido no debe igualarse a una exterior fría.
3. Dentro de cada grupo, toma como referencia el clip que mejor representa el estilo y detecta
   las desviaciones en exposición, dominante de color, contraste y saturación.

## 2. Corrección técnica (FFmpeg)

Haz ajustes mínimos y medibles:

| Problema | Filtro | Ejemplo |
| --- | --- | --- |
| Exposición o contraste | `eq` | `eq=brightness=0.03:contrast=1.05` |
| Dominante o balance de blancos | `colorbalance` o `colortemperature` | `colorbalance=rs=-0.04:bs=0.03` |
| Saturación | `eq=saturation=` o `hue=s=` | `eq=saturation=0.95` |
| Curvas puntuales | `curves` | `curves=master='0/0.02 0.5/0.5 1/0.98'` |
| Parpadeo de exposición | `deflicker` | `deflicker=size=5` |

- Revisa los rangos de cada filtro en la documentación de la versión instalada
  (`ffmpeg -h filter=eq`).
- Después de corregir, vuelve a medir. La corrección se acepta si acerca las medidas a la
  referencia del grupo sin recortar las luces altas ni las sombras (`YMAX` y `YMIN`).

## 3. Gradación creativa

- Tradúcela desde el estilo. Por ejemplo, en `estilo_01`: sombras frías, luces altas cálidas,
  negros algo levantados, rojos y ámbar protegidos y grano o compresión ligeros. Las cifras de
  referencia del estilo son **puntos de partida**, no recetas.
- Herramientas posibles:
  - `colorbalance` por rangos (sombras, medios y luces).
  - `curves`.
  - `lut3d=file=...`, usando un LUT aportado por el usuario o uno de la biblioteca base Apache-2.0
    en `.claude/skills/edicion-video/assets/luts/` (ver `assets/luts/README.md`). Aplica como
    máximo **1 LUT por secuencia** y controla la intensidad por mezcla.
  - Grano con `noise=alls=4:allf=t`, solo si el estilo lo pide.
- **No apliques el mismo filtro a todos los clips sin más.** Si un clip ya tiene el aspecto del
  estilo, no lo empujes más allá.
- No conviertas una escena para que contradiga la luz que define la historia, por ejemplo
  volver «noche» una escena de día.

## 4. Espacio de color

- Mantén `yuv420p` y BT.709 en la entrega, salvo que el usuario pida otra cosa.
- Si algún clip trae otra matriz o rango (por ejemplo, rango completo frente a limitado),
  normalízalo antes de corregir (`scale=...:in_range=full:out_range=tv`, `colorspace`) y
  regístralo.

## 5. Verificación

- Compara un fotograma por segmento antes y después (en `06_edicion/trabajo/color_checks/`).
- Comprueba que los cortes dentro de una misma escena no tienen saltos de tono visibles.
- Registra en `plan_edicion.json` los filtros exactos y su justificación por segmento.
