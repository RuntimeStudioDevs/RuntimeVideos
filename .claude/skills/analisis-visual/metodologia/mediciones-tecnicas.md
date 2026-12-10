# Mediciones técnicas

Lo que se puede medir **se mide** (`[MED]`) en vez de adivinarlo. Las mediciones sirven para
afinar el análisis visual, no para sustituirlo.

## 1. Script incluido

En el flujo normal no se ejecuta a mano: lo llama `scripts/preparar_referencia.py`, que además
convierte las mediciones en escalas de la ficha con los umbrales de
`esquemas/criterio-umbrales.json` ([criterio-comun.md](criterio-comun.md) §2). En video, la
preparación usa la **mediana de un fotograma clave por plano** y la paleta de la hoja de
contactos, porque este script, en video, toma luz y color del fotograma central y la paleta del
primero. Ejecución directa:

```
python -I ".claude/skills/analisis-visual/scripts/medir_referencia.py" "<ruta imagen o video>" --out "<carpeta>/mediciones/VREF_001.json" --colors 8
```

Requisitos: FFmpeg y FFprobe en el PATH y Python 3 (solo la biblioteca estándar). Para un
video, mide un fotograma cada `--every` segundos (por defecto 1) y entrega el promedio y la
evolución.

Devuelve:

| Campo | Qué es | Uso |
| --- | --- | --- |
| `media` | Resolución, relación de aspecto, orientación, códec, FPS, duración, espacio de color | Formato del estilo (por ejemplo, 9:16 vertical) |
| `luma` | Luminancia media, percentiles p1, p5, p50, p95 y p99, porcentaje de píxeles en sombras, medios y altas | Clave tonal (high-key, low-key), negros levantados o recortados, altas quemadas |
| `zones` | Luminancia media en una cuadrícula de 3×3 | Dónde está la luz, viñeteado, dirección general |
| `palette` | Colores dominantes con HEX y porcentaje aproximado | Paleta del estilo |
| `saturation` | Saturación media y la de sombras, medios y altas | Estilo desaturado o vibrante, saturación selectiva |
| `temperature` | Balance R/B por zonas tonales y lectura cálida, fría o neutra | Split-toning (sombras frías, altas cálidas…) |
| `contrast` | Desviación de luminancia y rango p5–p95 | Contraste global |
| `sharpness` | Energía de bordes (relativa) | Nitidez frente a suavidad (comparativo, no absoluto) |
| `timeline` | (Video) evolución por fotograma de luma, saturación y temperatura | Cambios de look a lo largo del clip |

## 2. Cómo interpretar

- **Negros levantados:** p1 > 0,06 (en escala 0–1) con pocos píxeles muy oscuros → look
  *matte*/film.
- **Altas recortadas:** p99 ≥ 0,98 con un porcentaje alto de píxeles en altas → quemado
  (intencional o no).
- **Clave baja:** mediana < 0,30; **clave alta:** mediana > 0,65.
- **Split-toning:** el balance R−B de las sombras tiene un signo distinto al de las altas (por
  ejemplo, sombras frías y altas cálidas).
- **Viñeteado:** las zonas de las esquinas, claramente más oscuras que el centro (más de un 15 %
  menos).
- **Temperatura en kelvin:** el script **no** la mide. La lectura cálida o fría es relativa a la
  imagen. Las estimaciones en kelvin se marcan `[EST]` y se razonan a partir de las fuentes de
  luz visibles.
- La **paleta** es una cuantización: los porcentajes son aproximados, y los colores pequeños
  pero importantes (acentos) pueden no salir. Complétala a ojo y márcalo `[OBS]`.

## 3. Mediciones adicionales con FFmpeg (opcionales)

```
# Estadísticas por fotograma (YAVG, SATAVG, HUEAVG...)
ffmpeg -v error -i "<archivo>" -vf "signalstats,metadata=print:file=signalstats.txt" -f null -

# Histograma visual (para revisarlo como imagen)
ffmpeg -v error -i "<imagen>" -vf "histogram=display_mode=overlay" -frames:v 1 histograma.png

# Vectorscopio (para ver la distribución de tonos y la saturación)
ffmpeg -v error -i "<imagen>" -vf "vectorscope=mode=color3" -frames:v 1 vectorscopio.png
```

Puedes abrir el histograma o el vectorscopio con la herramienta de lectura de imágenes para
apoyar el análisis de color.

## 4. Limitaciones

- Las imágenes comprimidas (redes sociales) pierden detalle y color. Avisa si la referencia es
  una captura de pantalla o un archivo muy comprimido.
- Los metadatos EXIF (cámara, lente, ISO) casi siempre se pierden en las redes. Si existen,
  `ffprobe -show_entries format_tags` puede mostrar algunos. Si están, úsalos como `[MED]`; si
  no, estima.
- Una medida nunca contradice lo que se ve sin explicación: si chocan, revisa ambos.
