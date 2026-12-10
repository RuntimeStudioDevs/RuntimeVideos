# Planificación de la edición

Antes de renderizar, se escribe un **plan verificable**: `06_edicion/plan_edicion.json`
([edit-plan.schema.json](../esquemas/edit-plan.schema.json),
plantilla [edit-plan.json](../plantillas/edit-plan.json)) y su traducción a pistas,
`06_edicion/timeline.json` (plantilla [timeline.json](../plantillas/timeline.json)).

---

## 1. Contenido obligatorio del plan

| Bloque | Contenido |
| --- | --- |
| `output` | Resolución, FPS, relación de aspecto, contenedor, códecs, frecuencia de audio y sonoridad objetivo |
| `segments[]` | Orden definitivo. Para cada segmento: clip de origen, acción (`KEEP`, `TRIM`), entrada y salida en el clip, duración, posición en la línea de tiempo, velocidad, estabilización, color (técnico y creativo), transición de entrada, sincronización, eventos narrativos y justificación |
| `discarded[]` | Clips o tramos descartados, con su motivo y referencia al hallazgo |
| `audio` | Tratamiento del audio original por segmento, música (archivo, desfase, ganancia, fundidos, automatización), efectos de sonido y silencios |
| `approval` | Modo (supervisado o automático), si se requiere aprobación, quién la dio y cuándo |
| `risks` | Riesgos conocidos: artefactos residuales, cambios de velocidad, sincronizaciones aproximadas |

## 2. Formato de salida

- Por defecto, el formato del proyecto: aspecto y orientación del estilo (por ejemplo, 9:16
  vertical en `estilo_01`) y resolución y FPS más frecuentes entre los clips válidos.
- **No escales hacia arriba** más allá de la resolución de origen sin avisar: no añade detalle.
- **FPS común:** elige el más frecuente. La conversión de 30 a 24 fps (o al revés) se declara.
- Códecs por defecto para la entrega: H.264 (`libx264`, `yuv420p`, CRF 16–20) con AAC a
  320 kbps y 48 kHz en contenedor MP4. H.265 o ProRes solo si el usuario los pide.
- Sonoridad por defecto: −14 LUFS integrados para redes y plataformas en línea, pico verdadero
  ≤ −1 dBTP. El usuario puede pedir otro objetivo.

## 3. Transiciones

- **El corte seco es la opción por defecto.**
- Cualquier otra transición necesita una justificación:
  - **Fundido a negro:** cierre o salto temporal.
  - **Encadenado (crossfade):** tiempo transcurrido o ensoñación.
  - **Corte sincronizado:** golpe musical.
  - **Barrido o *whip*:** solo si el estilo y la energía lo justifican.
- La duración de la transición se expresa en fotogramas o segundos y se descuenta de la
  duración total.

## 4. Coherencia del plan

- La suma de duraciones (descontando los solapes de las transiciones) es igual a la duración de
  la línea de tiempo, que coincide con la música o con la duración prevista.
- Cada entrada y salida está dentro de la duración del clip y dentro de un tramo utilizable.
- Ningún segmento usa un tramo con un hallazgo `CRITICAL` sin una decisión explícita.
- Todos los `EVENT_###` de la historia quedan cubiertos o figuran como ausentes con su causa.
- Los tiempos están redondeados a fotogramas del FPS de salida.

## 5. Aprobación

- **SUPERVISADO:** presenta al usuario un resumen del plan (tabla de segmentos, sincronías
  clave, color, audio y riesgos) y espera su aprobación **antes** de renderizar. Registra la
  aprobación. Si pide cambios, actualiza el plan e incrementa su versión.
- **AUTOMÁTICO:** puedes ejecutar sin esperar, pero sigues registrando el plan y su
  justificación. Al final presentas el plan junto con el render.
- En ambos modos, los descartes de clips con hallazgos `NARRATIVE` o `CRITICAL` que dejan un
  evento sin cubrir **requieren decisión del usuario**.

## 6. Motor de ejecución

| Tipo de montaje | Motor recomendado |
| --- | --- |
| Cortes, concatenación, color por segmento, mezcla de música y transiciones simples | **FFmpeg** ([edicion-con-ffmpeg.md](edicion-con-ffmpeg.md)) |
| Varias pistas, keyframes, títulos, rampas de velocidad o un proyecto que el usuario quiera abrir y retocar en un editor | **Concat** ([automatizacion-con-concat.md](automatizacion-con-concat.md)), con FFmpeg para preparar y verificar |
| Concat no disponible | FFmpeg, con las limitaciones declaradas |

`timeline.json` es la representación neutral del montaje, independiente del motor: pistas,
elementos, tiempos de origen y de destino, y efectos. Se genera desde el plan y se traduce al
motor elegido. Así el montaje se puede reconstruir con cualquiera de los dos.

## 7. Versionado

- `plan_edicion.json` y `timeline.json` llevan `version`. Cada cambio aprobado la incrementa.
- Cada render apunta a la versión del plan y de la línea de tiempo que lo generaron
  (`exportaciones.json`).
- Las versiones anteriores se conservan en `06_edicion/trabajo/historial/`.
