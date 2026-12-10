# Exportar el montaje a editores profesionales (EDL / OTIO)

> Hueco 13 · Apoya a: `edicion-video` (entrega). Solo si el usuario lo pide.

## Alcance

- **Cubre:** generar una EDL (CMX3600) a partir de `timeline.json`, para continuar el montaje en
  DaVinci Resolve o Premiere.
- **No cubre:**
  - transferir efectos, color ni mezcla: la EDL solo lleva cortes, orden, entradas, salidas y
    transiciones simples;
  - OpenTimelineIO, que requiere instalar `opentimelineio` (no está instalado) y por tanto
    autorización.

## Entradas obligatorias

1. `06_edicion/timeline.json` válido y aprobado.
2. Los FPS de la línea de tiempo (de `timeline.json`).
3. Los clips de origen accesibles para el editor de destino. La EDL referencia los
   **originales** de `FinalClips/` por nombre, para conservar la calidad.

## Procedimiento

1. Convierte cada elemento de la pista V1 a un evento con timecode `HH:MM:SS:FF` en los FPS de
   la línea de tiempo (no drop-frame salvo a 29,97 o 59,94):
   - fotogramas = redondeo(segundos × fps);
   - el resultado se formatea como timecode.
2. Escribe `06_edicion/exportaciones/montaje.edl`:

   ```
   TITLE: <project_slug>
   FCM: NON-DROP FRAME

   001  AX       V     C        00:00:00:12 00:00:06:06 00:00:00:00 00:00:05:18
   * FROM CLIP NAME: fc_001.mp4

   002  AX       V     C        00:00:01:00 00:00:04:00 00:00:05:18 00:00:08:18
   * FROM CLIP NAME: fc_002.mp4
   ```

   Columnas: evento, carrete (`AX`), pista (`V`), transición (`C` = corte; `D` = disolvencia, con
   su duración en fotogramas), entrada de origen, salida de origen, entrada de grabación y salida
   de grabación.
3. La música y el audio van en una EDL aparte (`A`) o se entregan como pista mezclada. Se indica
   en el informe.
4. Nota de entrega: el editor importa la EDL y vincula los medios a la carpeta `FinalClips/`.

## Reglas duras

- NUNCA prometas que la EDL lleva color, efectos, velocidad variable o subtítulos: no los lleva.
- NUNCA referencies intermedios de `trabajo/` si el usuario va a terminar con los originales:
  usa los nombres de `FinalClips/` y los tiempos de origen del plan.
- NUNCA instales OTIO sin autorización.

## Verificación

| Control | PASS si |
| --- | --- |
| Continuidad | La salida de grabación del evento N es igual a la entrada de grabación del evento N+1 (sin huecos ni solapes, salvo disolvencias declaradas) |
| Duración | La suma de las duraciones de grabación es igual a la duración de `timeline.json` (± 1 fotograma) |
| Origen | Las entradas y salidas de origen coinciden con `plan_edicion.json` (± 1 fotograma) |
| Formato | Una línea por evento más su comentario `FROM CLIP NAME` |
