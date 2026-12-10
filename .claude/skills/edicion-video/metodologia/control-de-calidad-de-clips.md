# Control de calidad automático de clips

Objetivo: detectar con medidas, no a ojo, los defectos técnicos habituales de los clips
generados con IA, y localizar los **cortes internos** que mete el generador. Se hace al recibir
los clips, antes del análisis visual. Solo usa FFmpeg y la biblioteca estándar de Python.

- Script: [scripts/qc_clips.py](../scripts/qc_clips.py)
- Umbrales: [esquemas/criterio-qc-clips.json](../esquemas/criterio-qc-clips.json), **v1.0 en
  BORRADOR** hasta que el usuario los apruebe
- Esquema del informe: [esquemas/qc-clips.schema.json](../esquemas/qc-clips.schema.json)

## 1. Ejecución

```
python -I .claude/skills/edicion-video/scripts/qc_clips.py --proyecto runtimeVideosProjects/rtvp_<slug> [--aspecto 9:16] [--con-audio] [--estatico CLIP_004]
```

- Analiza `FinalClips/fc_###.*` y toma la duración esperada y el número de eventos de cada clip
  de `05_videos/plan_clips.json`.
- **Opciones:**
  - `--estatico`: excluye los planos fijos intencionales de la detección de congelados.
  - `--con-audio`: marca los clips sin pista de audio.
  - `--duracion`: duración esperada para todos los clips; sustituye la del plan.
- **Salida:** `06_edicion/qc/qc_clips.json`. Nunca escribe en `FinalClips/` ni modifica los
  clips.
- **Coste:** una pasada de decodificación por clip, unos 6–7 s para un clip de 10 s a 720×1280,
  medidos el 2026-12-10.

## 2. Qué mide

| Hallazgo | Cómo se mide (FFmpeg) | Severidad |
| --- | --- | --- |
| `DECODE` | ffprobe/ffmpeg fallan | CRITICAL |
| `DURATION` | Duración frente al plan (±10 %) | MAJOR |
| `ASPECT` | Ancho/alto frente a `--aspecto` (±3 %) | MAJOR |
| `FREEZE` | `freezedetect` (n=0.003, d=0.5 s); no se marca si cae dentro de un tramo negro | MAJOR |
| `BLACK` | `blackdetect` (d=0.1 s) | MAJOR |
| `FLICKER` | p95 del salto de luminancia media entre fotogramas, sin contar los cortes | MAJOR |
| `INTERNAL_CUT` | `scdet`: puntuación > 6 | MINOR (informativo) |
| `SOFT` | Mediana de `blurdetect` > 8 | MINOR |
| `CLIPPING` | ≥ 5 % de fotogramas con YMAX ≥ 250 o YMIN ≤ 5 | MINOR |
| `AUDIO` | Sin pista de audio con `--con-audio` | MINOR |

Estado propuesto: `UNUSABLE` si hay un hallazgo CRITICAL, `ISSUES` si hay alguno MAJOR y
`VALID` en el resto de casos.

## 3. Cómo usar el resultado

- **Inventario:** `technical_issues` se copia tal cual a `inventario_clips.json`.
  `proposed_status` es una **propuesta**: el estado final se decide tras ver el clip.
- **Cortes internos:** no son un defecto en sí. Si el plan asigna varios eventos al clip, son
  probablemente intencionales (el informe lo indica). Si no, el generador partió el plano. En los
  dos casos, `measured.scenes` da los tramos exactos para el análisis visual (`scenes`,
  `usable_ranges`) y para planificar cortes en la edición.
- **Severidades:** una severidad MAJOR no descarta el clip; muchas veces basta con recortar el
  tramo afectado. Los descartes y las regeneraciones se proponen al usuario, como siempre.
- **Medidas, no estética:** `SOFT` y `CLIPPING` pueden ser intencionales en un estilo con niebla,
  desenfoque o alto contraste. Compruébalo con el estilo antes de actuar.

## 4. Calibración y límites

- **Datos de calibración:** los umbrales se calibraron el 2026-12-10 con 4 clips reales (Gemini
  / Google Flow, 720×1280, 24 fps) y se probaron con clips sintéticos con defectos conocidos
  (negro, congelado, parpadeo, desenfoque y aspecto erróneo): los detectó todos.
- **Cortes:** los cortes reales dieron una puntuación de 10,7–13,4 y el movimiento sin corte,
  hasta 3,2.
- **Pendiente:** todavía no hay ningún clip real con parpadeo ni con desenfoque para confirmar
  esos umbrales. Si un umbral falla con un clip real, se ajusta en el criterio y se sube su
  `criteria_version`.
- **Origen del diseño:** se inspira en `shot-qc` de mojomast/open-higgsfield-skills (MIT,
  © 2026 Kyle Durepos). El código es propio. Los umbrales originales (`scene > 0.35`,
  parpadeo > 12) no detectaron los 3 cortes reales de la calibración, y por eso se
  sustituyeron.
- **Lo que no detecta:** errores de contenido (manos, caras, objetos que cambian, texto
  ilegible). Para eso está el análisis visual
  ([analisis-audiovisual.md](analisis-audiovisual.md)).
