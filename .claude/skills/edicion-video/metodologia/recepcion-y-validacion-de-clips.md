# Recepción y validación de clips

Objetivo: obtener un inventario fiable de los clips de `FinalClips/` antes de cualquier
análisis creativo. El resultado es `06_edicion/inventario_clips.json`, que sigue
[clips.schema.json](../esquemas/clips.schema.json) y parte de
[clip-inventory.json](../plantillas/clip-inventory.json).

---

## 1. Condición de inicio

- Compara `FinalClips/` con el plan de clips. Si están **todos**, empieza sin preguntar y marca
  `deposit_status.user_confirmed_complete = true` (nota: comprobado contra el plan).
- Si faltan, di cuáles y pregunta si se espera o se trabaja con los que hay (`authorized_partial`,
  registrado como excepción).

## 2. Detección

1. Lista `FinalClips/` sin entrar en subcarpetas.
2. Nombre esperado: `fc_###.<ext>`, con 3 dígitos. Extensiones aceptadas: `mp4`, `mov`, `mkv`
   y `webm`.
   - El nombre no cumple el patrón (por ejemplo `fc_1.mp4` o `clip final.mp4`): va a
     `unexpected_files` y se pregunta al usuario. **No renombres nada.**
   - Hay dos archivos con el mismo número (por ejemplo `fc_003.mp4` y `fc_003.mov`): se trata
     como conflicto y se pregunta cuál usar.
3. **Orden:** por el número de secuencia (`fc_001` < `fc_002` < `fc_010`), nunca por fecha de
   modificación ni por orden de subida.
4. **Correspondencia esperada:** `fc_NNN` corresponde en principio a `CLIP_NNN` de
   `05_videos/plan_clips.json`. Esto es solo una **hipótesis** y se confirma en el análisis
   visual ([analisis-audiovisual.md](analisis-audiovisual.md)).
5. **Huecos:** números de `CLIP_###` del plan sin su archivo `fc_###` (van a
   `missing_sequences`) y archivos sin clip en el plan (van a `unexpected_files`).

## 3. Integridad y huella

Para cada archivo:

1. **Huella SHA-256**, con `certutil -hashfile <archivo> SHA256` en Windows o
   `sha256sum <archivo>`. Sirve para demostrar al cerrar que los originales no se tocaron.
2. **Tamaño** en bytes. Un tamaño de 0 o anormalmente pequeño ya es una alerta.
3. **Decodificación completa** (detecta archivos corruptos o truncados):

   ```
   ffmpeg -v error -i FinalClips/fc_001.mp4 -f null - 2> 06_edicion/logs/decode_fc_001.log
   ```

   Si el log está vacío, el archivo se decodifica sin errores (`decodable: true`). Si tiene
   errores, copia las primeras líneas en `decode_errors`.

## 4. Metadatos técnicos (FFprobe)

```
ffprobe -v error -print_format json -show_format -show_streams FinalClips/fc_001.mp4
```

Extrae y guarda:

- **Video:**
  - Duración.
  - Ancho y alto.
  - FPS: usa `avg_frame_rate` y `r_frame_rate`; si difieren, la tasa de fotogramas es
    variable.
  - Relación de aspecto: muestra (SAR) y visualización (DAR).
  - Códec, perfil y `pix_fmt`.
  - Bitrate.
  - Rotación, si existe.
  - Espacio de color: `color_primaries`, `color_transfer` y `color_space`, si existen.
- **Audio:** si hay pista o no, códec, canales, frecuencia de muestreo y duración.

Guarda la salida completa en `06_edicion/logs/ffprobe_fc_001.json` como evidencia.

## 5. Comprobaciones por clip

| Comprobación | Problema si… |
| --- | --- |
| Decodifica | Hay errores de decodificación |
| Duración | Se aleja más de ±10 % de la duración prevista en `plan_clips.json` |
| Resolución y aspecto | No coinciden con el formato del proyecto (estilo o configuración de video) |
| FPS | Difiere de los demás clips o la tasa es variable |
| Códec y `pix_fmt` | Son incompatibles entre clips: habrá que normalizar antes de concatenar |
| Audio | Falta en unos clips y está en otros: habrá que decidir cómo tratarlo |
| Rotación | Tiene metadatos de rotación que alteran la orientación |

El estado de cada clip es uno de estos: `RECEIVED` (inventariado), `VALID` (sin problemas
técnicos), `ISSUES` (utilizable con correcciones), `UNUSABLE` (no se puede usar) o `DISCARDED`
(descartado después de forma justificada).

## 5 bis. Control de calidad automático

Ejecuta [control-de-calidad-de-clips.md](control-de-calidad-de-clips.md):

```
python -I .claude/skills/edicion-video/scripts/qc_clips.py --proyecto runtimeVideosProjects/rtvp_<slug> --aspecto 9:16
```

Copia `technical_issues` de cada clip del informe a su entrada del inventario y usa
`proposed_status` como propuesta de estado. El estado final lo confirma el análisis visual.

## 6. Resultado

- `inventario_clips.json` escrito y validado contra el esquema.
- Un resumen para el usuario con:
  - los clips detectados y su orden;
  - los huecos y archivos inesperados;
  - los problemas técnicos;
  - la normalización que hará falta (por ejemplo, «2 clips a 24 fps y 4 a 30 fps: se
    unificará a 24 fps»).
- Los clips `UNUSABLE` o ausentes se reportan con su `CLIP_###` y su evento narrativo, para que
  el usuario decida si regenerarlos.
