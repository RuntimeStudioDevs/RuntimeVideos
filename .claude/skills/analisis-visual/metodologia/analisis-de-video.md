# Análisis de video

Un estilo de video no es solo su imagen: también es **cómo se mueve, cómo corta y cómo
evoluciona**. Claude analiza el video mediante fotogramas extraídos
([preparacion-de-referencias.md](preparacion-de-referencias.md) §5) y mediciones. **No ve el
movimiento de forma nativa**: lo deduce de la secuencia de fotogramas. Por eso, en video, el
análisis externo con Gemini, que procesa el video completo, es especialmente útil para
contrastar ([analisis-con-ia-externa.md](analisis-con-ia-externa.md)).

## 1. Ficha técnica `[MED]`

- Duración, resolución, aspecto, FPS, códec.
- Si tiene audio.
- Número de cortes detectados y duración media de los planos.

```
ffprobe -v error -show_entries format=duration:stream=codec_type,codec_name,width,height,r_frame_rate,display_aspect_ratio -of json "<video>"
ffmpeg -v error -i "<video>" -vf "select='gt(scene,0.30)',metadata=print:file=cortes.txt" -f null -
```

## 2. Estructura de planos

Tabla por plano:

| Plano | Entrada–salida (s) | Duración | Tipo de plano | Ángulo | Movimiento de cámara | Acción | Transición de salida |
| --- | --- | --- | --- | --- | --- | --- | --- |

- **Movimiento de cámara** `[INF]`, deducido de fotogramas consecutivos:
  - fija, paneo, *tilt*, *travelling*, *dolly in/out*, zoom, grúa o dron, cámara en mano;
  - cámara en mano: estable o temblorosa;
  - estabilizada (gimbal);
  - *whip*, órbita, FPV.
- **Transiciones:** corte seco, encadenado, fundido, *whip*, *match cut*, *jump cut*, cortes con
  efecto.

## 3. Ritmo y montaje

- Duración media de los planos y su variación (ritmo constante, acelerado, contemplativo).
- Patrón de montaje: continuidad clásica, montaje rítmico con la música, *jump cuts* de redes,
  plano secuencia.
- Uso de velocidad: cámara lenta, *time-lapse*, rampas de velocidad, *speed ramps* sincronizados.
- Si hay música: cómo se relacionan los cortes con el pulso, a grandes rasgos. Para un análisis
  musical fino, la herramienta es `edicion-video`.

## 4. Evolución del look

- Usa `timeline` del script: ¿la luz, el color o la saturación cambian a lo largo del video?
- ¿El color es coherente entre planos o cada plano tiene su propio tratamiento?
- Cambios de hora del día o de clima dentro del video.

## 5. Elementos propios del video

- Texto en pantalla, subtítulos, gráficos (estilo tipográfico, posición, animación), sin
  reproducir marcas.
- Efectos: *glitch*, *light leaks*, *overlays*, partículas, transiciones animadas.
- Estética de plataforma: Reel/TikTok (vertical, ganchos en los primeros 2 s), YouTube,
  publicidad, videoclip, cine.
- Sonido como parte del estilo: diálogo, voz en off, ambiente, música (género y energía), solo
  de forma descriptiva.

## 6. Síntesis para video

Además de los bloques 16–17 del protocolo de imagen:

- **Gramática de cámara del estilo:** movimientos permitidos y prohibidos.
- **Gramática de montaje:** duración típica de plano, tipo de transiciones y relación con la
  música.
- **Lo que debe heredar cada clip** generado con este estilo (la sección de video del prompt de
  recreación).
