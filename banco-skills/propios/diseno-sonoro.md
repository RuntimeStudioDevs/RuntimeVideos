# Diseño sonoro (ambientes, efectos y espacio)

> Hueco 10 · Apoya a: `edicion-video` (mezcla, paso 6) · Complementa
> `edicion-video/metodologia/mezcla-y-masterizacion-audio.md`

## Alcance

- **Cubre:** ambientes continuos, efectos sincronizados con la imagen, sensación de espacio y
  distancia, y recetas de FFmpeg.
- **No cubre:** componer música ni descargar bibliotecas de efectos.

## Entradas obligatorias

1. Un plan de edición aprobado (los efectos se colocan sobre cortes ya fijados).
2. Los archivos de efectos y ambientes:
   - aportados por el usuario, con su licencia registrada;
   - o sintetizados con FFmpeg (solo sonidos simples).

   **No se descargan bibliotecas sin autorización.**

## Procedimiento

1. **Inventario sonoro por escena.** Lista los sonidos que la imagen **justifica**: una acción
   visible (pasos, puerta, motor) o el lugar (ciudad, viento, interior).
   - Sin causa en pantalla, no hay efecto. Excepción: *whooshes* o transiciones, si el ADN del
     estilo los incluye.
2. **Capas por escena:**
   - ambiente continuo de fondo, bajo y constante;
   - efectos puntuales sincronizados;
   - acentos dramáticos (solo los aprobados).
3. **Sincronía:** el ataque de un efecto cae en el fotograma del impacto visual, o 1 fotograma
   después, nunca antes. Se coloca con `adelay` (en milisegundos = segundos × 1000).
4. **Continuidad en los cortes:** dentro de una misma escena, el ambiente **no se corta** con la
   imagen. Se extiende y se funde con `acrossfade` de 0,3–1 s solo cuando cambia la locación.
5. **Espacio y distancia** (filtros verificados):

   | Efecto | Filtro (punto de partida `[EST]`) |
   | --- | --- |
   | Sonido lejano | `lowpass=f=3000,volume=-8dB` |
   | Al otro lado de una pared | `lowpass=f=800,volume=-10dB` |
   | Habitación pequeña | `aecho=0.8:0.6:30:0.25` |
   | Espacio grande | `aecho=0.8:0.7:120|240:0.3|0.2` |
   | Teléfono o radio | `highpass=f=300,lowpass=f=3400` |

6. **Síntesis simple** (sin descargas), por ejemplo un *whoosh* de ruido filtrado:

   ```
   ffmpeg -v error -f lavfi -i "anoisesrc=d=0.6:c=pink:a=0.3" -af "highpass=f=400,lowpass=f=4000,afade=t=in:d=0.25,afade=t=out:st=0.3:d=0.3" "06_edicion/trabajo/sfx_whoosh.wav"
   ```

## Reglas duras

- NUNCA uses efectos sin licencia registrada (archivo, origen y licencia en `plan_edicion.json`
  → `audio.sfx[].source_license`).
- NUNCA añadas efectos sin causa visible ni que contradigan la historia (por ejemplo, lluvia en
  una escena seca).
- NUNCA pongas un efecto antes del impacto visual.
- NUNCA tapes la voz o un diálogo con ambiente: la voz tiene prioridad.

## Verificación

| Control | PASS si |
| --- | --- |
| Justificación | Cada efecto tiene una causa en pantalla o figura en el ADN del estilo |
| Sincronía | El ataque está en el fotograma del impacto o +1 (comprobado en 5 muestras) |
| Continuidad | No hay cortes de ambiente dentro de una escena |
| Licencias | Todos los archivos tienen su origen y licencia registrados |
| Niveles | La mezcla final cumple el objetivo de loudness y el pico verdadero de `edicion-video` |
