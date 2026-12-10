# Mezcla y masterización de audio

Objetivo: una banda sonora clara, coherente y con una sonoridad adecuada para su destino. Las
decisiones se registran en `plan_edicion.json` → `audio`.

---

## 1. Inventario sonoro

Para cada segmento, el audio original de su clip
(`analisis_audio/audio_original.json`) puede ser:

| Clase | Tratamiento típico |
| --- | --- |
| Diálogo o voz relevante | Se conserva y tiene prioridad; la música se atenúa por debajo (*ducking*) |
| Ambiente o efecto con valor narrativo (pasos, motor, golpe) | Se conserva a un nivel adecuado o se refuerza |
| Ruido, artefacto de generación o audio incoherente | Se silencia o se reemplaza por ambiente, con justificación |
| Sin audio | Se cubre con música o ambiente |

Las pistas de audio generadas por IA pueden ser incoherentes entre clips. Evalúa si mantenerlas
mejora la historia o si distraen.

## 2. Música

- Colócala según la sincronización ([sincronizacion-musica-video.md](sincronizacion-musica-video.md)):
  desfase de inicio, tramo usado, fundidos de entrada y salida, y ediciones musicales en
  límites de sección.
- Nivel base por debajo de las voces. Atenuación de unos 8–12 dB cuando hay diálogo, por
  ejemplo con `sidechaincompress` o con automatización de volumen.
- **Valores de partida para `sidechaincompress`:** normaliza **antes** la voz a −16 LUFS
  (`loudnorm=I=-16:TP=-1.5`) y usa la voz como cadena lateral de la música:

  ```
  ffmpeg -i musica.wav -i voz.wav -filter_complex "[0:a][1:a]sidechaincompress=threshold=0.05:ratio=8:attack=20:release=400[m]" -map "[m]" musica_atenuada.wav
  ```

  - **Medido el 2026-12-10** con una voz de Piper a −16 LUFS y música a −22 LUFS:
    - `threshold=0.05:ratio=8` atenúa unos 8,5 dB;
    - `threshold=0.03:ratio=20:release=300`, unos 10,7 dB;
    - `threshold=0.02`, más de 15 dB (demasiado).
  - Con una voz más baja que −16 LUFS, `threshold=0.05` **no actúa**: en una prueba con la voz
    a unos −37 dB, la atenuación fue 0 dB.
  - **Comprueba siempre la atenuación real.** Mide con `volumedetect` el volumen medio de la
    música en un tramo sin voz y en otro con voz, y anota la diferencia en dB.
  - Origen de los valores: `film-assembly` de mojomast/open-higgsfield-skills (MIT),
    verificados aquí antes de adoptarlos.
- No cortes la música a mitad de frase musical salvo con un fundido justificado.

## 3. Silencios y efectos

- Los silencios y las pausas son decisiones expresivas: regístralos con su justificación.
- Los efectos de sonido se añaden **solo si el usuario los aporta o autoriza su origen**.
  Registra el archivo y su licencia o procedencia. No generes ni descargues efectos sin
  autorización.

## 4. Cadena de mezcla (FFmpeg)

1. **Normaliza cada fuente** a un formato común: 48 kHz, estéreo
   (`aresample=48000,aformat=channel_layouts=stereo`).
2. **Ajusta niveles** por segmento con `volume=` y automatización con
   `volume=enable='between(t,a,b)':volume=...` o fundidos `afade`.
3. **Mezcla** con `amix=inputs=N:normalize=0`, controlando las ganancias a mano.
4. **Atenuación** opcional con `sidechaincompress` (voz como cadena lateral de la música).
5. **Masterización** con normalización de sonoridad en dos pasadas:
   - Medición: `loudnorm=I=-14:TP=-1:LRA=11:print_format=json`.
   - Aplicación con los valores medidos: `measured_I`, `measured_TP`, `measured_LRA`,
     `measured_thresh` y `offset`.

   Sin una segunda pasada no se garantiza el objetivo.
6. **Limitador final** si hace falta (`alimiter=limit=0.89`), con cuidado de no aplastar la
   dinámica.

## 5. Objetivos por defecto

| Destino | Sonoridad integrada | Pico verdadero |
| --- | --- | --- |
| Redes y plataformas en línea (por defecto) | −14 LUFS | ≤ −1 dBTP |
| Emisión | −23 LUFS (EBU R128) | ≤ −1 dBTP |
| Lo que pida el usuario | Según indique | — |

## 6. Verificación

- Mide el resultado (`ebur128=peak=true`) y regístralo en `exportaciones.json`.
- Revisa que no haya clipping, saltos de nivel en los cortes ni una música que tape una voz
  relevante.
- Revisa la sincronización labial y de efectos: el desfase entre audio y video debe ser menor o
  igual a 1 fotograma.
