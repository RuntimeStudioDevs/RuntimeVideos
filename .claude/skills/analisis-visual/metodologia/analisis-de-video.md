# Análisis de video

Un estilo de video no es solo su imagen: también es **cómo se mueve, cómo corta y cómo
evoluciona**. Claude analiza el video mediante fotogramas extraídos
([preparacion-de-referencias.md](preparacion-de-referencias.md) §5) y mediciones. **No ve el
movimiento de forma nativa**: lo deduce de la secuencia de fotogramas. Por eso, en video, el
análisis externo con Gemini, que procesa el video completo, es especialmente útil para
contrastar ([analisis-con-ia-externa.md](analisis-con-ia-externa.md)).

## 1. Ficha técnica y planos `[MED]`

Los da `scripts/preparar_referencia.py` (ver [preparacion-de-referencias.md](preparacion-de-referencias.md) §5):
duración, resolución, aspecto, FPS, audio, lista de planos con entrada y salida, duración media
de plano, cortes por minuto, sonoridad (LUFS) y transcripción. No se recalculan a mano.

Todo lo de este documento se registra en la ficha común
([criterio-comun.md](criterio-comun.md)): secciones `camera`, `editing`, `audio`,
`on_screen_text` y `narrative`. Las tablas de abajo son la forma de mirar; la ficha es donde se
anota.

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
  de forma descriptiva. La voz y las letras salen de la transcripción de Whisper (`speech`); no
  identifiques la canción ni el artista y no copies letras completas en los entregables.
- Texto en pantalla: ábrelo en los fotogramas de detalle si es pequeño y anótalo en
  `on_screen_text.items` con sus tiempos.

## 6. Síntesis para video

Además de los bloques 16–17 del protocolo de imagen:

- **Gramática de cámara del estilo:** movimientos permitidos y prohibidos.
- **Gramática de montaje:** duración típica de plano, tipo de transiciones y relación con la
  música.
- **Lo que debe heredar cada clip** generado con este estilo (la sección de video del prompt de
  recreación).

## 7. Historia y fórmula narrativa

Un video de redes también es una forma de contar. Rellena la sección `narrative` de la ficha:

- **Gancho:** qué retiene la atención en los primeros segundos y cuánto dura.
- **Beats con tiempos:** cada tramo con su función (`HOOK`, `SETUP`, `ESCALATION`, `TWIST`,
  `CLIMAX`, `PAYOFF`, `RESOLUTION`, `CTA`, `LOOP_POINT`), apoyándote en los planos, la
  transcripción y el texto en pantalla.
- **Estructura, arco, giro, cierre, tono, universo y contexto de plataforma.**
- **Premisa abstracta:** una frase reutilizable con otro contenido.

Todo se describe **en abstracto**: es la fórmula para crear historias similares, no un resumen
de la obra. Nada de trama, personajes, nombres ni diálogos de la referencia. La fórmula pasa a la
sección «15. Fórmula narrativa» del estilo ([conversion-a-estilo.md](conversion-a-estilo.md)) y
la usa `desarrollo-historias` como punto de partida.

## 8. Ingeniería inversa rápida de un efecto o transición (3 fotogramas)

Cuando el usuario quiera recrear un **efecto visual o transición puntual** (sin analizar un video
largo entero), se puede aplicar el método de 3 fotogramas (adaptado de `effect-recipe-read` /
`marciano71/forkfield` en `mojomast/open-higgsfield-skills`, MIT; revisado el 2026-12-14):

1. Extrae una tira horizontal `INICIO | MEDIO | FIN` del tramo del efecto con FFmpeg:

   ```powershell
   ffmpeg -v error -ss <t_inicio> -to <t_fin> -i "<video>" `
     -vf "fps=3/<duracion_tramo>,scale=512:-2,tile=3x1" -frames:v 1 "efecto_3frames.jpg"
   ```

2. Abre `efecto_3frames.jpg` (con el motor elegido: Claude, Gemini o Groq) y separa lo observado
   `[OBS]` de lo inferido `[INF]` en dos salidas concretas listas para `generacion-prompts`:
   - **`endframe_prompt`:** qué cambia exactamente entre el fotograma inicial y el final (estado de
     llegada, luz, encuadre y elementos persistentes).
   - **`motion_prompt`:** cómo ocurre la transformación en el fotograma intermedio (velocidad,
     dirección de cámara, partículas, *blur* o deformación) y qué permanece estático.
