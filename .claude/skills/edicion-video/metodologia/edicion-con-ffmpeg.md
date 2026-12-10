# Edición con FFmpeg

FFmpeg es el **motor de referencia** para operaciones reproducibles: normalización, cortes,
color, transiciones, mezcla y exportación. Antes de usar un filtro, confirma que existe en la
versión instalada con `ffmpeg -filters` o `ffmpeg -h filter=<nombre>`.

---

## 1. Principios

- **Entradas en solo lectura:** se lee de `FinalClips/` y nunca se escribe allí.
- Intermedios en `06_edicion/trabajo/`; previsualizaciones en `renders/preview/`; final en
  `renders/final/`.
- **Cada comando se registra** en `06_edicion/logs/commands.log` con fecha, comando completo y
  código de salida. Su salida va a `logs/<paso>.log`.
- Para filtros largos, usa archivos de script (`-filter_complex_script
  06_edicion/trabajo/fc_graph.txt`) en vez de líneas interminables. Así se pueden revisar y
  reproducir.
- En PowerShell, cita las rutas y los filtros con comillas dobles y escapa `$`. En bash, usa
  comillas simples para los filtros.
- Nunca uses `-y` sobre rutas fuera de `06_edicion/`. Dentro de esa carpeta, solo para
  sobrescribir intermedios propios.

## 2. Normalización de segmentos

Cada segmento del plan se convierte en un intermedio homogéneo: misma resolución, FPS, formato
de píxel y audio. Esto evita problemas al concatenar.

```
ffmpeg -v error -ss 0.500 -to 7.250 -i "FinalClips/fc_001.mp4" ^
  -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,fps=24,format=yuv420p,<filtros de color>" ^
  -af "aresample=48000,aformat=channel_layouts=stereo" ^
  -c:v libx264 -crf 14 -preset slow -c:a pcm_s16le "06_edicion/trabajo/seg_001.mov"
```

- **Corte preciso:** con `-ss` antes de `-i` y recodificando, el corte es exacto al fotograma en
  las versiones actuales. Verifica la duración resultante con FFprobe.
- **Intermedio de alta calidad:** CRF bajo o un códec intermedio. La compresión final se hace
  una sola vez.
- **Encuadre:** prefiere `decrease` + `pad` (sin recortar) o `increase` + `crop` (llenando el
  cuadro), según el plan. Nunca deformes el aspecto.
- **Clip sin audio:** añade silencio
  (`-f lavfi -i anullsrc=r=48000:cl=stereo -shortest`) para que todos los intermedios tengan
  pista de audio.
- **Velocidad:**
  - Video: `setpts=PTS/<factor>`.
  - Audio: `atempo=<factor>`, que solo admite factores de 0,5 a 2; para valores mayores,
    encadena varios.
- **Estabilización** (si se justifica): `vidstabdetect` y `vidstabtransform`, si la versión
  instalada incluye libvidstab; si no, `deshake`. Revisa los bordes que se generan.

## 3. Ensamblado

**Solo cortes secos:** demuxer concat sobre intermedios homogéneos.

```
# 06_edicion/trabajo/concat.txt
file 'seg_001.mov'
file 'seg_002.mov'
```

```
ffmpeg -v error -f concat -safe 0 -i "06_edicion/trabajo/concat.txt" -c copy "06_edicion/trabajo/video_ensamblado.mov"
```

**Con transiciones:** `xfade` para video y `acrossfade` para audio, en el `filter_complex`. El
`offset` de cada `xfade` es la duración acumulada menos la duración de la transición.

```
[0:v][1:v]xfade=transition=fade:duration=0.5:offset=6.25[v01];
[v01][2:v]xfade=transition=fadeblack:duration=0.5:offset=11.75[v02]
```

Calcula los offsets desde `timeline.json` y verifica que la duración final coincide.

## 4. Música y mezcla

Sigue [mezcla-y-masterizacion-audio.md](mezcla-y-masterizacion-audio.md). Esquema típico:

```
[1:a]atrim=start=12.0:end=72.0,asetpts=PTS-STARTPTS,afade=t=in:d=0.5,afade=t=out:st=58.5:d=1.5,volume=0.8[mus];
[0:a]volume=1.0[orig];
[mus][orig]amix=inputs=2:normalize=0[mix];
[mix]loudnorm=I=-14:TP=-1:LRA=11:measured_I=...:measured_TP=...:measured_LRA=...:measured_thresh=...:offset=...:linear=true[aout]
```

## 5. Exportación

- **Previsualización:** resolución reducida si conviene (por ejemplo, la mitad), `-crf 23
  -preset veryfast`. Archivo `renders/preview/preview_v<plan>.mp4`.
- **Final:**

  ```
  -c:v libx264 -crf 18 -preset slow -profile:v high -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 320k -ar 48000
  ```

  Archivo `renders/final/<project_slug>_final_v<N>.mp4`. Sin datos personales en el nombre ni
  en los metadatos (`-map_metadata -1` y título neutro, si hace falta).

## 6. Comprobaciones tras cada paso

- `ffprobe` del resultado: duración, resolución, FPS, códecs y pistas.
- Decodificación completa (`-f null -`) sin errores.
- Duración del resultado = duración prevista en `timeline.json` (± 1 fotograma).

## 7. Errores frecuentes

| Síntoma | Causa probable | Solución |
| --- | --- | --- |
| Concat con saltos o audio desfasado | Intermedios no homogéneos | Renormalizar todos los segmentos |
| `xfade` falla | Entradas con distinta resolución, FPS o timebase | Normalizar y añadir `settb=AVTB` |
| Tamaño final enorme | Se exportó con CRF muy bajo o con el códec intermedio | Exportar con los parámetros de entrega |
| El audio termina antes que el video | Un intermedio sin pista de audio | Añadir silencio (`anullsrc`) |
