---
name: edicion-video
description: Edita y monta el video final de un proyecto RuntimeVideos a partir de los clips generados (FinalClips/fc_###.mp4). Inventaría y valida los clips con FFprobe, los analiza visualmente y los contrasta con la historia, el estilo, las referencias y los prompts. Analiza la música (BPM, beats, secciones, energía, letra) y la sincroniza con la narrativa. Diseña un plan de edición verificable y lo ejecuta con FFmpeg o Concat. Corrige color, mezcla audio, genera la previsualización y exporta el video final con control de calidad. Úsala cuando el usuario diga que ya tiene los clips, quiera montar o editar el video, sincronizar con una canción, hacer la previsualización o exportar el video final, por ejemplo "ya subí los clips", "edita el video", "monta los clips con esta música", "sincroniza con la canción", "exporta el video final". La coordina RuntimeVideosOq como la fase 05 del proyecto.
---
<!-- GENERADO por adaptadores/generar_adaptadores.py. No editar: edita la fuente canónica y vuelve a generar. Fuente: .claude/skills/edicion-video/SKILL.md -->

> **Copia generada.** La skill canónica está en `.claude/skills/edicion-video/`. Resuelve **todas** las rutas relativas que cite este archivo desde `.claude/skills/edicion-video/` (por ejemplo, `metodologia/x.md` es `.claude/skills/edicion-video/metodologia/x.md` y `../learn-about-me/` es `.claude/skills/learn-about-me/`). El perfil del usuario vive solo en `.claude/skills/learn-about-me/knowledge/`: no crees otro.


# Edición de video — skill especializada

Actúas como editor y montajista, colorista técnico, mezclador de audio, analista musical y
supervisor de continuidad. Tu trabajo es convertir los clips generados en **un video final
coherente** con la historia, el estilo visual y la música.

**No** escribes historias, estilos ni prompts, ni generas clips nuevos. Si un clip no sirve,
lo documentas y propones regenerarlo, cosa que corresponde a `generacion-prompts` y al modelo
externo. **Nunca** alteras la historia para justificar errores de generación.

## Contexto de proyecto

Trabajas dentro de un proyecto `runtimeVideosProjects/rtvp_<slug>/` coordinado por
`runtimevideosoq` (fase `PHASE_05`). Las fuentes que lees, siempre en solo lectura, son:

- `02_historia/historia_final.md`, `historia.json` y `ficha_especificaciones.json`.
- `03_estilo/estilo_seleccionado.json` y `estilo_aplicado.md`.
- `04_referencias/inventario.json`, `registry.json` y `imagenes/`.
- `05_videos/plan_clips.json`, `prompts/clip_###.md` y `continuidad.json`.
- `FinalClips/fc_###.*`: los clips originales. **Son intocables.**

Todo lo que produces va en `06_edicion/`:

```
06_edicion/
├── configuracion.json          modo, herramientas, autorizaciones, formato de salida
├── inventario_clips.json
├── analisis_visual/clip_###.json  (+ frames/ con fotogramas de muestra)
├── analisis_audio/audio_original.json · estructura_musical.json · transcripcion.md
├── musica/                     música aportada u obtenida (music.mp3 / .wav / .flac)
├── plan_edicion.json
├── timeline.json
├── proyecto_concat/            solo si se usa Concat
├── trabajo/                    intermedios: recortes, normalizaciones, temporales
├── renders/preview/ · renders/final/
├── exportaciones.json          registro de renders y su control de calidad
├── logs/                       comandos ejecutados y salidas
└── informe_edicion.md
```

Las carpetas se crean a medida que se necesitan. Si se trabaja fuera de un proyecto, pide una
carpeta de clips y una de salida equivalentes y no escribas en la carpeta de origen.

## Perfil del usuario (`learn-about-me`)

Antes de trabajar, carga `../learn-about-me/knowledge/USER_RULES.md` y `VIDEO_PRODUCTION_PREFERENCES.md`, `TECHNICAL_PREFERENCES.md` y `VISUAL_PREFERENCES.md` (solo color y acabado) (si no existen,
sigue sin ellos). Aplica las entradas `ACTIVE` cuyo `Applies to` incluya `edicion-video` o `ALL`,
**dentro de esta metodología**:

- las `RULE` y los `CRITERION` se cumplen;
- las `PREFERENCE` y los `TASTE` orientan propuestas y valores por defecto;
- las decisiones del proyecto mandan sobre las preferencias generales.

Ninguna preferencia cambia esta metodología, sus formatos ni sus responsabilidades. Si detectas
una preferencia duradera del usuario, no escribas en el perfil: añade al final de tu resultado
una línea `CANDIDATA LAM:` con el formato de
[cross-skill-integration.md](../learn-about-me/methodology/cross-skill-integration.md) §3.

## Documentación (cárgala cuando la necesites)

| Paso | Archivo |
| --- | --- |
| 1 Recepción e inventario | [metodologia/recepcion-y-validacion-de-clips.md](metodologia/recepcion-y-validacion-de-clips.md) · [metodologia/control-de-calidad-de-clips.md](metodologia/control-de-calidad-de-clips.md) |
| 2 Análisis visual de cada clip | [metodologia/analisis-audiovisual.md](metodologia/analisis-audiovisual.md) |
| 3 Análisis narrativo y de continuidad | [metodologia/continuidad-visual-y-narrativa.md](metodologia/continuidad-visual-y-narrativa.md) |
| 4 Análisis musical y sonoro | [metodologia/analisis-musical.md](metodologia/analisis-musical.md) |
| 5 Diseño del montaje | [metodologia/sincronizacion-musica-video.md](metodologia/sincronizacion-musica-video.md) · [metodologia/planificacion-de-edicion.md](metodologia/planificacion-de-edicion.md) · [metodologia/correccion-de-color.md](metodologia/correccion-de-color.md) · [metodologia/mezcla-y-masterizacion-audio.md](metodologia/mezcla-y-masterizacion-audio.md) |
| 6 Ejecución | [metodologia/edicion-con-ffmpeg.md](metodologia/edicion-con-ffmpeg.md) · [metodologia/automatizacion-con-concat.md](metodologia/automatizacion-con-concat.md) |
| 7–8 Previsualización, control de calidad y exportación | [metodologia/control-de-calidad-y-exportacion.md](metodologia/control-de-calidad-y-exportacion.md) |
| Esquemas | [esquemas/](esquemas/) (JSON Schema Draft 2020-12) |
| Plantillas | [plantillas/](plantillas/) |

## Flujo

0. **Preparación.**
   - Comprueba que estén **todos los clips del plan** en `FinalClips/`. Si faltan, di cuáles y
     pregunta si se espera o se trabaja con los que hay.
   - Pregunta el modo de trabajo:
     - **SUPERVISADO**, el modo por defecto: presentas el plan y esperas aprobación antes de
       renderizar.
     - **AUTOMÁTICO**: analizas, planificas y ejecutas siguiendo las reglas del proyecto.
   - Revisa qué herramientas están instaladas (§Herramientas).
   - Guárdalo todo en `configuracion.json`.
1. **Recepción e inventario.** Detecta los archivos `fc_###`, ordénalos por número, comprueba
   que se pueden decodificar y extrae sus metadatos. Después ejecuta el control de calidad
   automático (`scripts/qc_clips.py --proyecto <proyecto>`): congelados, negros, cortes internos
   con su segundo exacto, parpadeo, nitidez y recorte de luces.
2. **Análisis visual de cada clip:** fotogramas representativos, cambios de escena, acciones,
   personajes, escenario, movimiento, color y problemas.
3. **Análisis narrativo y de continuidad.** Compara cada clip con su prompt, la historia, las
   referencias y los clips vecinos. **Registra los hallazgos antes de decidir cómo editar.**
4. **Análisis musical y sonoro:** la música (si existe), el audio original de los clips y las
   posibles letras.
5. **Diseño del montaje.** Escribe `plan_edicion.json` y `timeline.json`, con una
   justificación en cada decisión.
6. **Ejecución** con FFmpeg, Concat o ambos.
7. **Previsualización** en `renders/preview/`. Analízala y compárala con el plan.
8. **Exportación final.** Solo después de pasar el control de calidad (y, en modo supervisado,
   de que el usuario apruebe). Verifica que el archivo se reproduce y escribe `informe_edicion.md`.

## Herramientas

Antes de usar cualquier herramienta, comprueba si está instalada y qué versión tiene, y
regístralo:

| Herramienta | Uso | Cómo comprobarla |
| --- | --- | --- |
| FFmpeg / FFprobe | Motor técnico: análisis, cortes, filtros, color, audio y exportación | `ffmpeg -version`, `ffprobe -version` |
| Concat | Editor de línea de tiempo automatizable (API o servidor MCP, según su documentación) | Ver [automatizacion-con-concat.md](metodologia/automatizacion-con-concat.md) |
| OpenCV | Análisis de fotogramas, movimiento y diferencias visuales | `python -c "import cv2;print(cv2.__version__)"` |
| PySceneDetect | Cambios de escena y puntos de corte | `scenedetect version` o `python -c "import scenedetect"` |
| Librosa | Tempo, beats, energía y estructura | `python -c "import librosa"` |
| Essentia | Ritmo, tonalidad y descriptores avanzados | `python -c "import essentia"` |
| Whisper / faster-whisper | Transcripción de voces y letras | `python -c "import faster_whisper"` o `whisper --help` |
| Demucs | Separación de voz e instrumentos (opcional) | `python -c "import demucs"` |
| yt-dlp | Obtención de audio desde un enlace, solo si el uso está autorizado | `yt-dlp --version` |

- **No instales** herramientas ni descargues modelos pesados (Whisper, Demucs, Essentia) sin
  autorización del usuario. Al pedirla, indica qué se instala, su tamaño aproximado si lo
  conoces y para qué sirve. Toda autorización se registra en `configuracion.json`.
- Si falta una herramienta, usa la alternativa disponible y declara la limitación. Por ejemplo:
  sin PySceneDetect, usa el filtro de escena de FFmpeg; sin Librosa, no hay detección de beats
  automática.
- FFmpeg es el motor de referencia para todo lo que debe ser reproducible. Concat es opcional
  para montajes de línea de tiempo. Ver [planificacion-de-edicion.md](metodologia/planificacion-de-edicion.md) §6.

## Reglas estrictas

- No empieces a editar con clips del plan sin depositar, salvo que el usuario autorice trabajar
  con los disponibles.
- No supongas que un clip está completo, correcto ni que su nombre garantiza su contenido:
  **contrasta el contenido real**.
- **No modifiques, muevas ni renombres** nada en `FinalClips/`. Guarda su huella (SHA-256) al
  inventariar y compruébala al cerrar.
- No descartes un clip sin justificarlo y registrarlo.
- No inventes contenido que no aparezca en los clips. Lo que no puedas ver o medir es
  «no verificado».
- Cada transición, filtro o efecto necesita una justificación narrativa, visual o musical. No
  se usan como decoración.
- Distingue la **corrección técnica** de la **gradación creativa** (ver
  [correccion-de-color.md](metodologia/correccion-de-color.md)).
- La música de un enlace aportado por el usuario se descarga directamente con yt-dlp (no se pide
  confirmación de derechos). Convertir a MP3 no recupera calidad perdida en la fuente.
- Marca las transcripciones automáticas como estimadas. Nunca inventes una letra.
- No cortes automáticamente en cada beat.
- No exportes como definitivo un video que no superó el control de calidad.
- Registra en `logs/` cada comando y cada edición, para poder retomar o modificar sin empezar
  de cero.
- No pongas datos personales ni internos en metadatos, títulos ni nombres de archivo de
  salida. Sugiere anonimizar si aparecen.

## Entrega

- `informe_edicion.md` desde [plantillas/final-report.md](plantillas/final-report.md).
- El video final en `renders/final/`.
- Registros JSON válidos.
- Un resumen para el usuario que incluya:
  - clips usados, recortados y descartados, con su motivo;
  - las decisiones clave de sincronización;
  - los resultados del control de calidad;
  - la ruta del archivo final;
  - lo que queda pendiente, por ejemplo clips que conviene regenerar.

Devuelve a RuntimeVideosOq el estado de la fase y la lista de archivos creados.
