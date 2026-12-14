# Subtítulos y letras sincronizadas

> Hueco 7 · Apoya a: `edicion-video` (pasos 4 y 6 del flujo)

## Alcance

- **Cubre:** obtener el texto, temporizarlo, darle estilo, quemarlo en el video con FFmpeg y
  entregarlo como SRT.
- **No cubre:** traducir (salvo que se pida) ni escribir letras o diálogos nuevos.

## Entradas obligatorias (si falta → PARAR)

1. **El texto**, de una de estas fuentes:
   - a) texto aportado por el usuario (preferente);
   - b) transcripción con una herramienta instalada y autorizada (faster-whisper u otra),
     marcada como `ESTIMADA` hasta que el usuario la revise.

   Si no hay texto ni herramienta, **no hay subtítulos**: se informa.

   **faster-whisper 1.2.1** está instalado en `.venv/` con el modelo `small` descargado en
   `herramientas/modelos/whisper/` (2026-12-09). Otro tamaño de modelo requiere autorización.
   Sin GPU, se usa la CPU:

   ```
   .venv/Scripts/python -c "from faster_whisper import WhisperModel; m=WhisperModel('small', device='cpu', compute_type='int8', download_root='herramientas/modelos/whisper'); segs,_=m.transcribe('06_edicion/musica/music.mp3', language='es', word_timestamps=True); [print(f'{s.start:.2f} {s.end:.2f} {s.text}') for s in segs]"
   ```

   El modelo instalado es `small`. El resultado es siempre
   `ESTIMADO` hasta su revisión. En canciones, la música reduce la precisión. En la prueba
   de instalación, `small` transcribió mal un nombre propio y una palabra de una frase limpia:
   la revisión humana es obligatoria.
2. El formato de salida del plan de edición (resolución y aspecto).

## Procedimiento

1. **Fuente:** guarda el texto en `06_edicion/subtitulos/texto_fuente.md`, con su origen.
2. **Temporización:**
   - Con transcripción por palabras: agrupa según las reglas de abajo.
   - **Texto del usuario + Whisper (lo más fiable):** si el usuario aportó el texto (guion o
     letra), el subtítulo muestra **ese texto**, no lo que Whisper entendió. Whisper solo pone
     los tiempos:
     1. Transcribe con `word_timestamps=True`.
     2. Normaliza las dos listas de palabras: minúsculas, sin signos ni tildes, solo para
        comparar.
     3. Alinéalas con `difflib.SequenceMatcher` (biblioteca estándar). Cada palabra del texto
        que coincide toma el tiempo de la palabra de Whisper. Las que no coinciden se
        interpolan entre sus vecinas con tiempo y se marcan `ESTIMADO`.
     4. Agrupa en subtítulos con las reglas de abajo, usando el texto original con su
        ortografía.
     5. Si coincide menos del 60 % de las palabras (umbral propuesto, sin calibrar), el texto y
        el audio probablemente no corresponden (otra versión de la letra, otro idioma): avisa
        y no alinees.
     6. Para voz hablada, un filtro previo `highpass=f=180,lowpass=f=3800` sobre la copia que se
        transcribe puede reducir ruido. Es una sugerencia sin medir aquí: compruébalo con el
        audio real.

     Idea tomada de `higgsfield-faceless-video/scripts/audio_to_captions.py`
     (`higgsfield-ai/skills`, MIT; revisado el 2026-12-10).
   - Sin transcripción: el usuario da los tiempos, o se aproximan con los marcadores de sección
     de `estructura_musical.json` y con `silencedetect`, marcados como `ESTIMADO` para revisar.

   ```
   ffmpeg -v info -i "06_edicion/musica/music.mp3" -af "silencedetect=noise=-35dB:d=0.25" -f null - 2> "06_edicion/logs/silencios.log"
   ```
3. **Reglas de segmentación:**

   | Parámetro | Horizontal 16:9 | Vertical 9:16 |
   | --- | --- | --- |
   | Líneas por subtítulo | ≤ 2 | ≤ 2 (preferible 1) |
   | Caracteres por línea | ≤ 42 | ≤ 25 |
   | Velocidad de lectura | ≤ 17 caracteres por segundo | ≤ 17 caracteres por segundo |
   | Duración por subtítulo | 1,0–7,0 s | 0,7–4,0 s |
   | Separación mínima entre subtítulos | 2 fotogramas | 2 fotogramas |

   - Corta en pausas naturales (≥ 150 ms) y en unidades de sentido. Nunca separes un artículo de
     su sustantivo.
   - Letras: un verso por subtítulo; si supera el límite, divídelo por la mitad en un punto de
     sentido.
4. **Archivos:**
   - `06_edicion/subtitulos/subs.srt` (entrega *sidecar* obligatoria, incluso cuando los subtítulos
     se queman en el video);
   - `subs.ass`, solo si hace falta un estilo avanzado.
5. **Estilo** (por defecto, salvo que el ADN del estilo diga otra cosa):
   - fuente sans legible;
   - blanco con contorno negro de 2–3 px, o caja semitransparente;
   - centrado abajo.

   **Zona segura:**
   - Vertical para redes: el texto queda por encima del 20 % inferior de la altura, que ocupa la
     interfaz de las apps. `MarginV` aproximado para 1920 px: 380–420 `[EST]`; comprobar en la
     previsualización.
   - Horizontal: margen inferior ≥ 5 % de la altura.
   - **Nunca** sobre caras ni sobre textos de la imagen.
6. **Quemado** (ejecuta desde la carpeta del proyecto, con rutas relativas, para evitar el
   escapado de `C:`):

   ```
   ffmpeg -v error -i "06_edicion/trabajo/video_ensamblado.mov" -vf "subtitles=06_edicion/subtitulos/subs.srt:force_style='FontName=Arial,FontSize=16,Outline=2,Shadow=0,Alignment=2,MarginV=60'" -c:a copy "06_edicion/trabajo/video_subtitulado.mov"
   ```

   `FontSize` y `MarginV` se miden en la resolución de referencia del script de subtítulos
   (`original_size`/`PlayResY`). Ajústalos a la vista previa, no a ojo. En exportaciones directas a
   MP4 (H.264), añade siempre `-profile:v high -pix_fmt yuv420p -movflags +faststart` para evitar
   reproducción rota en navegadores o mensajería.

## Reglas duras

- NUNCA inventes palabras ni completes partes ininteligibles: usa `[inaudible]` y pide revisión.
- NUNCA publiques como definitiva una transcripción `ESTIMADA` sin la revisión del usuario.
- NUNCA reproduzcas en documentos del proyecto la letra completa de una canción con derechos.
  En `informe_edicion.md` solo va la referencia al archivo de subtítulos.
- NUNCA pongas los subtítulos fuera de la zona segura ni encima de caras.

## Verificación

| Control | PASS si |
| --- | --- |
| Texto | La fuente está registrada; estado `REVISADO` por el usuario o `ESTIMADO` declarado |
| Tiempos | Ningún subtítulo incumple duración, velocidad o separación (comprobado sobre el SRT) |
| Sincronía | En la previsualización, el desfase con la voz o el canto es ≤ 2 fotogramas en una muestra de 5 subtítulos |
| Legibilidad | Fotograma de muestra a tamaño de móvil: contraste suficiente, nada tapado |
| Archivo | El SRT abre y lo interpreta FFmpeg sin error |
