# Voz en off: escritura, grabación o TTS y mezcla

> Hueco 9 · Apoya a: `desarrollo-historias` (si la historia tiene narrador) y `edicion-video`
> (mezcla)

## Alcance

- **Cubre:** escribir el texto de la voz en off ajustado al tiempo, obtener el audio (grabado por
  el usuario o TTS autorizado) y mezclarlo.
- **No cubre:** decidir si la historia lleva narrador (lo define la historia).

## Entradas obligatorias

1. La historia con narrador o voz en off **confirmada** en `historia.json`. Si la historia no
   tiene narrador, esta guía no aplica.
2. La duración de cada tramo de voz, según el storyboard o el plan de edición.
3. La fuente de la voz, una de estas:
   - a) grabación del usuario;
   - b) TTS **ya instalado** y autorizado;
   - c) servicio externo autorizado por el usuario.

   Hoy no hay ningún TTS instalado: instalarlo requiere autorización.

## Procedimiento

1. **Presupuesto de palabras:** como máximo 2,3 palabras por segundo de tramo en español
   (≈ 140 palabras por minuto), y 2 palabras por segundo si el tono es pausado. Si el texto no
   cabe, se recorta con la aprobación del usuario; no se acelera la voz más de 1,1×.
2. **Escritura:**
   - Frases de 6–14 palabras.
   - Una idea por frase.
   - La voz no describe lo que ya se ve: aporta lo que la imagen no dice.
   - Se guarda en `06_edicion/voz/guion_voz.md`, con los tiempos de entrada de cada frase.
3. **Obtención del audio:**
   - Grabación del usuario: WAV a 48 kHz, en un lugar silencioso; una toma por frase o una toma
     continua con pausas.
   - TTS autorizado: se registran la herramienta, la versión y la voz en `configuracion.json` →
     `authorizations`.
4. **Limpieza y mezcla** (filtros verificados en FFmpeg):

   ```
   -af "highpass=f=80,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3000:t=q:w=1:g=2,acompressor=threshold=-18dB:ratio=3:attack=10:release=150"
   ```

   - La música baja bajo la voz con `sidechaincompress` o con automatización de volumen (ver
     `edicion-video/metodologia/mezcla-y-masterizacion-audio.md`).
   - Objetivo de diálogo: inteligible por encima de la música en un altavoz de móvil.

## Reglas duras

- NUNCA clones ni imites la voz de una persona real sin su consentimiento documentado.
- NUNCA instales TTS ni uses servicios externos de voz sin autorización.
- NUNCA metas en la voz información que contradiga la historia ni datos nuevos.
- NUNCA ajustes la voz acelerándola por encima de 1,1× para que quepa el texto: se reescribe.

## Verificación

| Control | PASS si |
| --- | --- |
| Tiempo | Palabras por tramo ≤ presupuesto; ningún tramo de voz se pisa con otro |
| Origen | Fuente de la voz registrada (grabación o TTS autorizado) |
| Inteligibilidad | En la previsualización, la voz se entiende con la música; sin saturación (pico verdadero ≤ −1 dBTP en la mezcla final) |
| Fidelidad | El texto coincide con `guion_voz.md` aprobado |
