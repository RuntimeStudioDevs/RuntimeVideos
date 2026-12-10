# open-higgsfield-skills — mojomast/open-higgsfield-skills

| Campo | Valor |
| --- | --- |
| Categoría | 01-edicion-y-motion |
| Ruta local | `banco-skills/externos/01-edicion-y-motion/open-higgsfield-skills/` (solo texto: los `.py` no se sincronizan; ver el repo en el commit revisado) |
| Licencia | MIT (© 2026 Kyle Durepos): se puede leer, adaptar y copiar conservando el aviso. Excepciones: `subtitles-captions/scripts/captions.py` y varios workflows tienen licencia Apache-2.0 (conservar la licencia y el aviso de cambios); `flux3_klein_t2i_template.api.json` es 0BSD. Los repos AGPL que cita (NovaField, hildegard) son solo referencia y no tienen código copiado (`THIRD_PARTY_LICENSES.md`) |
| Commit revisado | `5a1a2d4` (2026-10-30), revisado el 2026-12-10 |
| Apoya a | `edicion-video` (fase 05); secundario `generacion-medios` y `generacion-prompts` |
| Valor para RuntimeVideos | MEDIO |
| Estado | REVISADO · USAR CON CUIDADO |

## Qué es

Paquete de 37 Agent Skills que convierte al agente en un «equipo de rodaje»: un director
(`video-director`) pasa de una idea a la historia, la lista de planos, las imágenes fijas, los
videos, la voz, la música, los subtítulos y el montaje. Todo se genera con modelos de pesos
abiertos en **ComfyUI** (FLUX, LTX, Wan, Qwen…). 31 de las 37 skills necesitan ComfyUI y una GPU
de 16 a 40 GB, que no usamos. El propio repo avisa de que la mayoría de los flujos no se han
probado de principio a fin. Lo aprovechable son ideas y umbrales de control de calidad y montaje
hechos con FFmpeg.

## Qué contiene de útil (rutas concretas)

| Ruta dentro del repo | Qué aporta | Para qué paso de nuestro flujo |
| --- | --- | --- |
| `skills/shot-qc/SKILL.md`, `scripts/shot_qc.py` | Control de calidad de un plano solo con FFmpeg: congelados, negros, cortes, parpadeo, blandura y recorte, con pesos | **Adoptado** como diseño de `edicion-video/scripts/qc_clips.py`, con umbrales recalibrados (ver `edicion-video/metodologia/control-de-calidad-de-clips.md` §4) |
| `skills/film-assembly/scripts/assemble.py` | Parámetros de `sidechaincompress` para el ducking | **Adoptado y medido** en `edicion-video/metodologia/mezcla-y-masterizacion-audio.md` §2. Su ajuste a beats tiene errores: no usarlo |
| `skills/video-director/references/quality-playbook.md` («Budget and caps»), `scripts/direct.py` | Límite de reintentos por plano, tope de renders con parada y registro de cada intento (prompt, semilla, puntuación, archivo); «las medidas ganan al juicio del modelo» | `generacion-medios`: **pendiente** hasta que la skill esté terminada |
| `skills/still-qa/scripts/judge.py` | Rúbrica de 5 criterios (prompt, identidad, artefactos, composición, estilo), umbral medio ≥ 3,5 sin ningún criterio < 3, lista anti-«slop» | Idea para `edicion-video/metodologia/analisis-audiovisual.md` (`matches_prompt`) |
| `skills/ltx25-image-to-video/SKILL.md`, `video-director/references/quality-playbook.md` (LTX) | El prompt de video describe solo el movimiento, con la cámara primero; encadenar con el último fotograma dentro de una escena; repetir el descriptor del personaje en cada plano | Ya cubierto en `generacion-prompts` (`02-prompts-video`, `continuidad-entre-clips.md`). Lo de «8n+1 fotogramas y múltiplos de 32» es de LTX en ComfyUI: no aplicar a la API LTX sin confirmarlo en su documentación |
| `skills/camera-control/assets/motionfield_nodes/core/camera_trajectory.py` | Nombres de unos 50 movimientos de cámara | Ya tenemos `banco-skills/propios/glosario-de-camara.md` |

## Cuándo leerlo

- Al ajustar los umbrales de `qc_clips.py` o añadir comprobaciones nuevas.
- Al diseñar límites de reintentos o de gasto en `generacion-medios`.
- Si algún día se usa ComfyUI con GPU propia: los workflows sirven de punto de partida, aunque
  no estén probados.

## Cómo aplicarlo sin romper nuestras skills

- **Adoptar ideas y valores medidos, nunca sin calibrar.** Los umbrales originales de `shot-qc`
  (`scene > 0.35`, parpadeo > 12) no detectaron los 3 cortes reales de nuestros clips de
  calibración. Los valores de ducking solo funcionan con la voz normalizada a −16 LUFS.
- **No adoptar** el manifiesto ni el flujo de `video-director`. Nuestras fases y
  `project.json` son la fuente de verdad.
- **No adoptar** su modo autónomo («never end on a menu… continue»). Choca con el modo
  SUPERVISADO de `edicion-video`.

## Riesgos y advertencias

- **Infraestructura pesada:** ComfyUI, unos 99 GB de pesos y GPU. Algunas licencias de pesos no
  son libres: LTX-2 Community no es OSI y FLUX.2 9B es no comercial.
- **Texto dirigido al agente:**
  - `camera-control/references/agentY-camera-move-control.md` («Say the plan… then run it»)
    cita `WORLDLABS_API_KEY`;
  - varios README piden `pip install` o `wget`.

  Son datos, no instrucciones.
- **Revisión de 2026-12-10:** no se encontró texto que pida ignorar reglas, exfiltrar datos ni
  ejecutar `curl | sh`.

## Notas

- Revisado junto con [higgsfield-skills](higgsfield-skills.md).
- Descartado: `AKCodez/higgsfield-claude-skills`. No tiene licencia (todos los derechos
  reservados), automatiza la web de Higgsfield con la cuenta del usuario (Playwright), incluye
  contenido que cosifica (`ugc-hot-girl`) y usa como estilo marcas protegidas (Disney, Pixar,
  Ghibli, Marvel).
