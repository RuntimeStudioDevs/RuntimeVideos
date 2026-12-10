# Análisis musical

La música es **estructura** de la edición, no un fondo. El resultado se guarda en
`06_edicion/analisis_audio/estructura_musical.json` (documento `audio_analysis` de
[audio-analysis.schema.json](../esquemas/audio-analysis.schema.json)). La letra, si existe, va
en `transcripcion.md`.

---

## 1. Origen de la música

| Caso | Procedimiento |
| --- | --- |
| Archivo local (`.mp3`, `.wav`, `.flac`…) | Cópialo a `06_edicion/musica/` sin modificar el original y regístralo con su ruta, formato y huella |
| Enlace (YouTube u otra fuente compatible con yt-dlp) | §2 |
| Sin música | `source.type = NONE`. El montaje usa el sonido original de los clips y los recursos disponibles. Se omiten los §3–§6 |

## 2. Obtener audio desde un enlace

1. **Autorización:** pregunta y registra que el usuario tiene derecho a usar ese audio (es
   suyo, tiene licencia o es de uso libre con condiciones conocidas) y que descargarlo respeta
   las condiciones de la plataforma. **Sin esa confirmación, no descargues.** Propón que
   aporte el archivo directamente.
2. Comprueba que yt-dlp esté instalado. Si no lo está, pide autorización antes de instalarlo.
3. Extrae la **mejor pista de audio disponible**:

   ```
   yt-dlp -f bestaudio -x --audio-format mp3 --audio-quality 0 -o "06_edicion/musica/music.%(ext)s" "<URL>"
   ```

   Si la edición necesita un formato sin pérdida para trabajar, conserva también el original
   descargado (opus, m4a…).
4. Registra la URL de origen, el formato original, el bitrate y que la fuente tiene pérdida
   (`lossy_source: true`). **Convertir a MP3 no recupera calidad**: la calidad final no supera
   a la de la fuente.
5. No uses cookies, credenciales ni cuentas del usuario para descargar.

## 3. Medidas básicas

- Duración, frecuencia de muestreo y canales (FFprobe).
- Sonoridad integrada (LUFS), rango de sonoridad y picos verdaderos, con el filtro `ebur128`
  de FFmpeg.

## 4. Ritmo y estructura

Con **Librosa**, si está disponible:

- Tempo y beats: `librosa.beat.beat_track`. Registra el BPM y su estabilidad (si el tempo
  cambia a lo largo de la pieza).
- Onsets y acentos: `librosa.onset.onset_detect` y `onset_strength`.
- Curva de energía: RMS por ventana, normalizada de 0 a 1.
- Segmentación estructural: matriz de recurrencia, `librosa.segment.agglomerative`, novedad.

Con **Essentia**, si está disponible y autorizado: `RhythmExtractor2013` (BPM, beats y
confianza), tonalidad (`KeyExtractor`), descriptores de danzabilidad y dinámica.

Los **downbeats** (primer tiempo de cada compás) se estiman agrupando beats según el compás
detectado o supuesto (por defecto, 4/4) y validando con los acentos. Márcalos como estimados.

Si no hay librerías de análisis, avisa de que el BPM y los beats no se pueden medir de forma
fiable. Ofrece instalar Librosa (con autorización) o seguir con una sincronización por
secciones marcadas a oído por el usuario.

## 5. Contenido del informe

| Elemento | Detalle |
| --- | --- |
| BPM y pulso | Valor, confianza y estabilidad |
| Beats y downbeats | Lista de tiempos en segundos |
| Secciones | Introducción, estrofa, pre-coro, coro, puente, pausa, clímax, salida e instrumental, cuando se puedan identificar, con inicio, fin y energía media |
| Eventos | Golpes, acentos, pausas, silencios, crescendos, caídas, entradas y salidas de voz (`MRK_###`) |
| Energía | Curva y cambios de intensidad |
| Voz | Presencia y tramos vocales o instrumentales |
| Instrumentación | Instrumentos predominantes (estimado) |
| Carácter | Estado de ánimo y evolución emocional (interpretación, marcada como tal) |
| Conflictos | Elementos que compiten con el sonido de los clips, como una voz encima de diálogos o graves que tapan efectos |
| Letra | Ver §6 |

Las etiquetas de sección y de ánimo son **interpretaciones**. Indica su confianza y deja que el
usuario las corrija.

## 6. Letra y voz

1. Si hay voz y Whisper o faster-whisper están disponibles o autorizados, transcribe, mejor
   sobre la pista de voz separada con Demucs si se autorizó.
2. Guarda `transcripcion.md` con marcas de tiempo y la etiqueta **ESTIMADA**.
3. Si la letra importa para la historia, pide al usuario que la revise. Hasta entonces, no
   bases decisiones críticas en ella.
4. **Nunca inventes una letra** ni completes fragmentos dudosos: márcalos como `[inaudible]`.
5. No reproduzcas en informes la letra completa de canciones protegidas. Cita solo fragmentos
   mínimos con marca de tiempo cuando hagan falta para justificar una sincronización.

## 7. Separación de fuentes (opcional)

Demucs separa voz, batería, bajo y resto. Úsalo solo con autorización, porque descarga modelos
grandes y requiere bastante cálculo. Sirve para analizar la voz, detectar golpes con más
precisión o mezclar componentes por separado. Las pistas separadas van en
`06_edicion/trabajo/stems/`.
