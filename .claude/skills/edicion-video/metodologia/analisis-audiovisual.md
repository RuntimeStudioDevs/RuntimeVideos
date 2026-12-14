# Análisis audiovisual de cada clip

Objetivo: saber **qué contiene realmente** cada clip y en qué tramos es aprovechable. El
resultado se guarda en `06_edicion/analisis_visual/clip_###.json`, con el documento de tipo
`clip_visual_analysis` de [clips.schema.json](../esquemas/clips.schema.json).

---

## 1. Fotogramas de muestra

Extrae fotogramas en `06_edicion/analisis_visual/frames/clip_###/`:

- **Base:** 1 fotograma por segundo.

  ```
  ffmpeg -v error -i FinalClips/fc_001.mp4 -vf fps=1 06_edicion/analisis_visual/frames/clip_001/t_%03d.jpg
  ```

- **Extremos:** el primero y el último fotograma, fundamentales para la continuidad entre
  clips.

  ```
  ffmpeg -v error -i FinalClips/fc_001.mp4 -frames:v 1 .../first.jpg
  ffmpeg -v error -sseof -0.1 -i FinalClips/fc_001.mp4 -frames:v 1 .../last.jpg
  ```

- **Cambios de escena:**
  - Con PySceneDetect, si está disponible:
    `scenedetect -i FinalClips/fc_001.mp4 detect-adaptive list-scenes`.
  - Si no, con el filtro de FFmpeg:
    `-vf "select='gt(scene,0.3)',showinfo" -f null -`. Lee los tiempos en la salida de
    `showinfo`.

**Mira los fotogramas** abriéndolos como imagen. Sin inspección visual, el contenido se declara
«no verificado». Los fotogramas son material de trabajo: no los presentes como entregables.

## 2. Qué se registra

| Campo | Contenido |
| --- | --- |
| `content_summary` | Qué se ve, en orden: personajes, acciones, escenario, objetos y movimiento de cámara aparente |
| `detected_assets` | IDs del inventario (`CHARACTER_###`…) que reconoces, con su confianza |
| `scenes` | Cortes internos detectados (inicio y fin) |
| `motion` | Movimiento dominante: estático, panorámica, empuje, mano alzada, acción rápida… |
| `composition` | Encuadre aparente y posición de los sujetos |
| `color_metrics` | Medidas objetivas (§3) |
| `usable_ranges` | Tramos aprovechables (entrada y salida en segundos), sin artefactos |
| `findings` | Problemas (§4) |
| `matches_prompt` | `MATCH`, `PARTIAL`, `MISMATCH` o `UNVERIFIED` (ver [continuidad-visual-y-narrativa.md](continuidad-visual-y-narrativa.md)) |

## 3. Medidas objetivas

- **Luminancia y color**, con el filtro `signalstats` de FFmpeg: `YAVG` (exposición media),
  `YMIN` y `YMAX`, `SATAVG` y `HUEAVG` por fotograma o en promedio.

  ```
  ffmpeg -v error -i FinalClips/fc_001.mp4 -vf "signalstats,metadata=print:file=06_edicion/logs/stats_fc_001.txt" -f null -
  ```

- **Parpadeo, cortes internos, fotogramas negros o congelados, nitidez y recorte de luces:** ya
  están medidos en `06_edicion/qc/qc_clips.json` ([control-de-calidad-de-clips.md](control-de-calidad-de-clips.md)).
  Sus `measured.scenes` rellenan `scenes`, y sus hallazgos se convierten en `findings` de tipo
  `TECHNICAL` o `ARTIFACT` después de verlos.
- **Diferencias entre fotogramas** con OpenCV, si está disponible y hace falta más detalle
  (deformaciones): picos en la diferencia absoluta media o en la correlación de histogramas.

Las medidas sirven para **comparar clips entre sí** en la corrección de color
([correccion-de-color.md](correccion-de-color.md)). No son un juicio estético.

## 4. Tipos de hallazgo

| Tipo | Ejemplos |
| --- | --- |
| `CHARACTER_CHANGE` | Cambia el rostro, la ropa, el pelo o la complexión de un personaje dentro del clip o respecto a la referencia |
| `OBJECT_APPEARS` / `OBJECT_DISAPPEARS` | Un objeto surge o desaparece sin causa |
| `MOTION` | Movimiento imposible, deslizamiento, extremidades deformadas, velocidad incoherente |
| `CONTINUITY` | El inicio o el final no encajan con el clip vecino |
| `COLOR` | Dominante de color, exposición o contraste distinto a los demás clips |
| `TECHNICAL` | Fotogramas negros, congelados, parpadeo, artefactos de compresión |
| `ARTIFACT` | Artefactos de generación: texto ilegible, manos deformadas, objetos fundidos |
| `NARRATIVE` | La acción no corresponde al evento esperado |

Cada hallazgo indica su tramo (inicio y fin), su gravedad (`CRITICAL`, `MAJOR` o `MINOR`), una
descripción y la **evidencia**: el fotograma o la medida que lo respalda.

### 4.1 Apoyo cuantitativo para `matches_prompt` y anti-«slop»
Para reducir subjetividad al decidir `MATCH` / `PARTIAL` / `MISMATCH` en clips dudosos (adaptado
de `still-qa` en `mojomast/open-higgsfield-skills`, MIT), puntúa 1–5 los cinco ejes: **prompt**,
**identidad**, **artefactos**, **composición** y **estilo**. Un clip con media < 3,5 o cualquier
eje < 3 no se considera `MATCH`. Vigila en especial defectos «slop»: piel plástica, dedos extra,
texto deformado, rostros repetidos en multitudes, encuadre rígido siempre centrado o dominante
*teal-orange* ajena al estilo.

## 5. Audio original de cada clip

Para cada clip con pista de audio, registra en `analisis_audio/audio_original.json`:

- Sonoridad integrada y picos, con `ffmpeg -i ... -af ebur128=peak=true -f null -`.
- Si hay voz (con transcripción si se autorizó Whisper), ambiente o ruido.
- Si el audio es aprovechable.

Los detalles de mezcla están en [mezcla-y-masterizacion-audio.md](mezcla-y-masterizacion-audio.md).
