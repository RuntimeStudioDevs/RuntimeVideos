# Color: LUTs e igualación entre clips de IA

> Hueco 11 · Apoya a: `edicion-video` (corrección de color) y `estilos` · Complementa
> `edicion-video/metodologia/correccion-de-color.md`

## Alcance

- **Cubre:**
  - igualar medidas de color entre clips de una misma escena;
  - aplicar LUTs con intensidad controlada (biblioteca base Apache-2.0 en
    `.claude/skills/edicion-video/assets/luts/` o LUTs `.cube` aportados por el usuario).
- **No cubre:** crear LUTs propios ni descargar paquetes externos sin autorización.

## Entradas obligatorias

1. Los clips normalizados en `06_edicion/trabajo/` (nunca los originales).
2. Los grupos de escena del plan de edición.
3. LUTs (opcional): archivos `.cube` de la biblioteca base en
   `.claude/skills/edicion-video/assets/luts/` (7 looks 33³ Rec.709/sRGB, licencia Apache-2.0,
   origen `Trenchplanet/mogfield` vía `mojomast/open-higgsfield-skills`) o aportados por el
   usuario con su licencia. No se descargan otros LUTs sin autorización.

## Procedimiento

1. **Medir** cada segmento con `signalstats` (media de `YAVG`, `UAVG`, `VAVG` y `SATAVG`), o con
   `analisis-visual/scripts/medir_referencia.py` para obtener la temperatura por zonas.
2. **Referencia por escena:** elige el segmento que mejor representa el estilo (`[INF]`, con su
   motivo).
3. **Igualar** cada segmento a la referencia de su escena, en este orden:
   - exposición con `eq=brightness`/`gamma`;
   - dominante con `colorbalance` (`rm`/`bm` en medios; `rs`/`bs` en sombras);
   - saturación con `eq=saturation`.

   Iterar: aplicar, volver a medir y ajustar. **Tolerancia:**
   - `YAVG` ± 3 % (en escala 0–255: ± 8);
   - `UAVG` y `VAVG` ± 2;
   - `SATAVG` ± 10 %.

   Tras **3 iteraciones** sin alcanzarla, se acepta como `WARNING` y se anota.
4. **LUT creativo** (opcional, de `assets/luts/` o aportado por el usuario), después de la
   igualación técnica. Regla práctica: **máximo 1 LUT por secuencia** para mantener coherencia.
   Intensidad por mezcla:

   ```
   -filter_complex "[0:v]format=gbrp,split[a][b];[b]lut3d=file=06_edicion/luts/look.cube:interp=tetrahedral[l];[a][l]blend=all_mode=normal:all_opacity=0.6,format=yuv420p[v]"
   ```

   `all_opacity` (0–1) es la intensidad. Por defecto 0,5–0,7 `[EST]`; se valida en la vista
   previa.
5. **Comprobar el tono de piel** (si hay personas): debe quedar cerca de la línea de piel del
   vectorscopio (`vectorscope=mode=color3`, revisado como imagen).

## Reglas duras

- NUNCA iguales escenas distintas entre sí: solo se iguala dentro de cada escena.
- NUNCA apliques un LUT a los originales ni uno cuyo espacio de entrada no coincida con el
  material (LUT de LOG sobre material Rec.709). Si el LUT no declara su espacio, pregunta.
- NUNCA recortes las altas luces o las sombras para igualar: si `YMAX`/`YMIN` llegan al límite,
  se reduce el ajuste.
- NUNCA declares un clip igualado sin la medición posterior.

## Verificación

| Control | PASS si |
| --- | --- |
| Igualación | Cada segmento está dentro de la tolerancia de su referencia, o hay `WARNING` anotado |
| Recorte | Sin aumento de píxeles en 0 o 255 respecto al material de origen |
| LUT | Origen y licencia registrados; intensidad declarada en `plan_edicion.json` |
| Visual | Fotograma antes y después por segmento en `06_edicion/trabajo/color_checks/` |
