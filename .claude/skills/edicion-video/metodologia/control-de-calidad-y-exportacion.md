# Control de calidad y exportación

Ningún video se exporta como **definitivo** sin superar estos controles. Los resultados se
registran en `06_edicion/exportaciones.json`
([export.schema.json](../esquemas/export.schema.json)) y en `informe_edicion.md`
([final-report.md](../plantillas/final-report.md)).

---

## 1. Previsualización (obligatoria)

1. Renderiza `renders/preview/preview_v<plan>.mp4`.
2. Analízala como si fuera un clip más:
   - Fotogramas en cada corte (el anterior y el posterior).
   - Mediciones de color y sonoridad.
   - Detección de fotogramas negros o congelados.
3. Compárala con `plan_edicion.json` y `timeline.json`.
4. En modo **SUPERVISADO**, presenta la previsualización y el resumen de los controles, y espera
   aprobación. En modo **AUTOMÁTICO**, continúa si todos los controles críticos pasan.

## 2. Controles

| ID | Área | Control | Criterio |
| --- | --- | --- | --- |
| TECH_01 | Técnica | El archivo se decodifica sin errores | `ffmpeg -v error -f null -` sin salida |
| TECH_02 | Técnica | Formato de salida (web-safe) | Resolución, FPS, aspecto, códecs y perfil web-safe en H.264 (`-pix_fmt yuv420p -profile:v high -movflags +faststart`) iguales a `output` |
| TECH_03 | Técnica | Duración | Igual a la de `timeline.json` ± 1 fotograma |
| TECH_04 | Técnica | Sin fotogramas negros ni congelados no planificados | `blackdetect` y `freezedetect` solo en tramos intencionales |
| AUD_01 | Audio | Sonoridad | Objetivo ± 1 LU; pico verdadero ≤ límite |
| AUD_02 | Audio | Sin clipping ni saltos de nivel en los cortes | Medición y escucha de los puntos de corte |
| AUD_03 | Audio | Sincronía entre audio y video | ≤ 1 fotograma |
| SYNC_01 | Música | Las sincronías del plan caen donde deben | Cada `sync` dentro de la tolerancia |
| NAR_01 | Narrativa | Orden de eventos y cobertura | Todos los `EVENT_###` presentes en orden, o ausencias aprobadas |
| NAR_02 | Narrativa | Sin contenido inventado | Solo material de los clips y recursos autorizados |
| CONT_01 | Continuidad | Sin saltos no justificados en los cortes | Revisión de los fotogramas de cada corte |
| COL_01 | Color | Coherencia dentro de cada escena y respeto al estilo | Medidas y revisión visual |
| SRC_01 | Fuentes | Originales intactos | SHA-256 de `FinalClips/` igual al del inventario |

Resultado de cada control: `PASS`, `WARNING` (desviación menor declarada) o `FAIL`.

## 3. Reglas de decisión

- Algún `FAIL` → **no hay exportación final**. Corrige el plan o su ejecución y vuelve a hacer
  la previsualización. Si el problema viene de un clip (generación), informa y propón
  regenerarlo.
- Solo `PASS` y `WARNING` → se puede exportar (en modo supervisado, con aprobación).
- Las `WARNING` se listan en el informe con su impacto.

## 4. Exportación final

1. Renderiza con los parámetros de entrega ([edicion-con-ffmpeg.md](edicion-con-ffmpeg.md) §5)
   o con Concat, más la verificación cruzada.
2. Repite los controles TECH, AUD y SRC sobre el archivo final.
3. Calcula el SHA-256 del archivo final.
4. Regístralo en `exportaciones.json`: `RENDER_###`, tipo `FINAL`, ruta, versiones de plan y
   línea de tiempo, motor, especificaciones medidas, controles y estado `QC_PASSED`. Pasa a
   `APPROVED` si el usuario lo aprueba.
5. Si había un final anterior, márcalo como `SUPERSEDED` (no lo borres).
6. **Entregables acompañantes y reencuadre:**
   - Si el video lleva subtítulos quemados, entrega siempre el archivo `.srt` *sidecar* junto al
     video final (`film-assembly` / `subtitles-captions`, `mojomast/open-higgsfield-skills`, MIT).
   - Al adaptar aspecto (p. ej. 16:9 → 9:16), recorta solo si el sujeto principal y los textos
     quedan íntegros dentro de la zona segura; si el recorte amputa acción o encuadre clave, indica
     al usuario que conviene extender (*outpaint*) o regenerar el fotograma clave con el aspecto
     objetivo.

## 5. Informe de edición

Rellena [final-report.md](../plantillas/final-report.md) en `06_edicion/informe_edicion.md`:

- Resumen y ruta del video final.
- Clips usados, recortados y descartados, con su motivo.
- Hallazgos de continuidad y cómo se trataron.
- Análisis musical resumido y sincronías clave.
- Color (técnico y creativo) y audio (mezcla y sonoridad final).
- Resultados de los controles.
- Herramientas y versiones usadas.
- Autorizaciones registradas.
- Pendientes y recomendaciones (por ejemplo, clips que conviene regenerar).

## 6. Cierre de la fase

Devuelve a RuntimeVideosOq:

- El estado: `COMPLETED` si hay un final con controles superados, o `NEEDS_REVISION`,
  `AWAITING_USER` o `AWAITING_EXTERNAL_ASSET` (si se esperan clips regenerados).
- La lista de archivos creados.
- La ruta del video final.
