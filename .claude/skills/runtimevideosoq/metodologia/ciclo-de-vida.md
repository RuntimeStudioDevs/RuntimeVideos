# Ciclo de vida del proyecto

Flujo completo de la idea al paquete de generación validado. Para cada fase: quién la ejecuta,
qué recibe, qué se guarda y cuándo termina. Los estados y las dependencias están en
[control-de-fases.md](control-de-fases.md), y los formatos de archivo en
[persistencia-datos.md](persistencia-datos.md).

Rutas relativas a `runtimeVideosProjects/rtvp_<slug>/`.

---

## FASE 00 — Inicialización (RuntimeVideosOq)

1. Confirma que se trata de un proyecto **nuevo** y no de uno ya existente (ver
   [administracion-proyectos.md](administracion-proyectos.md) §2).
2. Pide la **idea inicial** si el usuario todavía no la ha dado.
3. Pide un **nombre** si no lo hay. Puedes proponer uno a partir de la idea, pero el usuario lo
   confirma.
4. Genera el **slug** y comprueba que `runtimeVideosProjects/rtvp_<slug>/` no exista. Si existe,
   pregunta si abrir ese proyecto o usar otro nombre.
5. Crea la carpeta del proyecto y `01_idea/`.
6. Escribe `project.json` desde [plantillas/project.json](../plantillas/project.json),
   sustituyendo cada `__MARCADOR__` por un valor real. Las fechas salen del sistema.
7. Escribe `README.md` desde [plantillas/README.md](../plantillas/README.md).
8. Guarda en `01_idea/idea_original.md` la idea **literal** del usuario, con fecha.
9. Crea `01_idea/brief.json` con nombre, idea resumida y datos ya dados (duración, modelos,
   estilo deseado). Solo incluye lo que el usuario dijo.
10. Pregunta si el usuario tiene una **imagen o un video de referencia** del que quiera sacar el
    estilo. Si la tiene, ve a la Fase 00R. Si no, marca `phase_00` como `COMPLETED`, pon
    `current_phase` en `PHASE_01` y `phase_01` en `IN_PROGRESS`.

**Se completa cuando** existen y son válidos `project.json`, `README.md`,
`01_idea/idea_original.md` y `01_idea/brief.json`.

---

## FASE 00R — Análisis de referencia (`analisis-visual`, opcional)

Solo si el usuario aporta imágenes o videos de referencia para tomar su estilo (o la idea).

1. Añade `PHASE_00R` a `phases` en `IN_PROGRESS` (la clave solo existe en los proyectos que usan
   esta fase) y crea `00_referencia/`.
2. Lee `../analisis-visual/SKILL.md` y sigue su flujo:
   1. Registro de referencias (`VREF_###`), revisión de privacidad.
   2. Mediciones con FFmpeg.
   3. Análisis de 18 bloques.
   4. ADN frente a contenido.
   5. Recetas de recreación.
   6. Prompt para la IA externa y, si el usuario trae la respuesta, el cruce de resultados.
3. Guarda en `00_referencia/`:
   - `originales/`, `fotogramas/` y `mediciones/`;
   - `analisis_VREF_###.md` y `analisis.json`;
   - `prompt_externo.md` y `analisis_externo.md` (si existe).
4. Si el usuario confirma guardarlo como estilo, `analisis-visual` crea
   `.claude/skills/estilos/estilo_XX/` con el procedimiento propio de `estilos`. Registra el ID
   en `analisis.json` → `style_output` y en `brief.json` como estilo deseado.
5. Si la referencia también aporta **contenido** (qué pasa, quién aparece) y el usuario quiere
   usarlo como idea, añádelo a `01_idea/idea_original.md` como «Idea derivada de la referencia
   VREF_###». La historia sigue siendo trabajo de `desarrollo-historias`.

**Se completa cuando:**

- Hay al menos un informe con `visually_inspected: true`, o un prompt externo entregado y su
  respuesta cruzada, en el modo `PROMPT_ONLY`.
- `analisis.json` es válido.
- Se resolvió la pregunta de guardarlo como estilo (creado o rechazado).

Después pasa a la Fase 01. En la Fase 02, el estilo creado aquí se propone como primera opción,
pero el usuario sigue eligiendo.

---

## FASE 01 — Historia (`desarrollo-historias`)

1. Lee `../desarrollo-historias/SKILL.md` y sigue el protocolo de
   [coordinacion-skills.md](coordinacion-skills.md) §2.
2. Entrega a la skill la idea original y el brief como punto de partida, para que no repita
   preguntas ya respondidas.
3. La skill conduce **su propia** entrevista: análisis inicial, bloques de preguntas y ficha de
   trabajo. RuntimeVideosOq no interviene en lo creativo.
4. **Guardado intermedio:** al cerrar cada etapa de la entrevista, guarda la ficha de trabajo
   vigente en `02_historia/ficha_trabajo.md` para que se pueda retomar. Este archivo es un
   borrador de trabajo de la fase y no es entregable final.
5. Cuando la skill entrega el documento final:
   - Guarda el Markdown completo en `02_historia/historia_final.md`, sin recortes.
   - Normaliza los datos estructurados en `02_historia/historia.json` (eventos, duración,
     formato) y `02_historia/ficha_especificaciones.json` (personajes, locaciones, vehículos y
     objetos con sus IDs estables y el estado de cada dato).
6. Comprueba los criterios de cierre.

**Criterios de cierre:**

- Narrativa definida.
- Duración establecida, o marcada como pendiente de forma explícita.
- Personajes, locaciones, vehículos (si los hay) y objetos importantes documentados.
- Acciones y cronología coherentes.
- Continuidad revisada por la skill.
- `historia_final.md` existe.

Si falta algo, la fase sigue en `IN_PROGRESS` o pasa a `AWAITING_USER`.

---

## FASE 02 — Estilo (`estilos`)

1. Lee el catálogo `../estilos/SKILL.md` y lista los estilos disponibles. Si la Fase 00R creó un
   estilo, propónlo primero.
2. Si el usuario no eligió uno, muestra las opciones con su resumen y pregunta. **No elijas por
   el usuario**, salvo que te lo delegue de forma explícita; en ese caso, regístralo.
3. Lee la ficha completa del estilo (`estilo_XX/ESTILO.md`). Lee `analisis_referencia.md` solo
   si hace falta un detalle fino.
4. Separa tres cosas:
   - **Rasgos fijos** (el ADN del estilo).
   - **Rasgos variables** que el estilo permite cambiar.
   - **Adaptación a esta historia:** cómo se aplica el ADN a sus personajes y locaciones sin
     copiar el contenido de ejemplo del estilo.
5. Guarda:
   - `03_estilo/estilo_seleccionado.json`: ID, ruta de origen, versión, rasgos fijos y
     variables.
   - `03_estilo/estilo_aplicado.md`: explicación legible de cómo se aplica el estilo a esta
     historia.
6. Si hay conflicto entre historia y estilo (por ejemplo, la historia ocurre de día y el estilo
   exige noche), registra un `unresolved_issue` y pregunta qué prevalece. No resuelvas por tu
   cuenta.

**Se completa cuando** existen los dos archivos y no hay conflictos bloqueantes abiertos.

Si se cambia el estilo después, aplica [administracion-proyectos.md](administracion-proyectos.md) §7.

---

## FASE 03 — Referencias visuales (`generacion-prompts`, módulo 01)

1. Comprueba las dependencias: Fase 01 y Fase 02 en `COMPLETED`, o una excepción registrada.
2. Prepara el paquete de entrada ([coordinacion-skills.md](coordinacion-skills.md) §4).
3. Sigue el módulo 01: inventario, IDs, hojas, grids de 24, prompts de imagen y matriz de
   cobertura.
4. Guarda en `04_referencias/`:
   - `inventario.json`
   - `plan_grids.json`
   - `prompts_imagenes.md`
   - `registry.json`, con todas las referencias en `GENERATION_PENDING`.
5. Marca `phase_03` como `AWAITING_EXTERNAL_ASSET` y ofrece al usuario dos caminos:
   - **Modo manual (por defecto):** generar cada imagen con su modelo (p. ej. apps web o Hugging Face Spaces), guardarla en `04_referencias/imagenes/` con el nombre esperado y avisar para registrarla.
   - **Modo API opcional (`generacion-medios`, BYOK):** si el usuario tiene claves configuradas en `herramientas/panel/panel.pyw` (Cloudflare Workers AI, Gemini Image, Fal.ai, Replicate o Pollinations), ejecutar primero `generar_imagen.py estimar` y, tras confirmar privacidad/costo, generar en modo grid o vistas individuales (+ `montar-hoja` con FFmpeg). Luego pasar igualmente por el registro y revisión visual.

**Registro de imágenes** (cuando el usuario avise):

1. Comprueba que el archivo existe en la ruta indicada. Nunca inventes rutas.
2. Asócialo a su `REFERENCE_###`. Si hay ambigüedad, pregunta.
3. Revísalo contra el plan de su grid con el procedimiento del módulo 01, sección «Registro de
   imágenes recibidas».
4. Actualiza el estado en `registry.json`: `GENERATED` → `REGISTERED` → `VALIDATED`, o
   `REJECTED`.

**Se completa cuando** todas las referencias requeridas están en `REGISTERED` o `VALIDATED`, o
cuando el usuario autoriza seguir sin ellas (excepción registrada).

---

## FASE 04 — Prompts de video (`generacion-prompts`, módulo 02)

1. Recoge o confirma:
   - Duración total.
   - Duración por clip.
   - Modelo de video, o salida independiente del modelo aceptada de forma explícita.
   - Límites del modelo y su fuente.
   - Disponibilidad de las referencias.
   - Restricciones de generación.

   Guárdalo en `05_videos/configuracion.json`.
2. Prepara el paquete de entrada: historia, estilo, inventario, registro real de imágenes,
   prompts de imagen, cronología, continuidad y capacidades del modelo.
3. Sigue el módulo 02: segmentación, marcas de tiempo globales, progresión segundo a segundo,
   referencias por clip, prompts autocontenidos y estados inicial y final.
4. Guarda:
   - `05_videos/plan_clips.json`: segmentación y mapeo de referencias.
   - `05_videos/prompts/clip_001.md`, `clip_002.md`, …: un archivo por clip, recuperable por
     separado.
   - `05_videos/continuidad.json`: estado inicial y final de cada clip y traspasos.
5. Si se entrega por tandas, la fase sigue en `IN_PROGRESS` hasta que existan todos los clips.

**Se completa cuando** existe un archivo por cada clip del plan, la cobertura temporal no tiene
huecos y los controles de calidad del módulo 02 pasan.

---

## Espera de clips (entre la Fase 04 y la Fase 05)

Cuando la Fase 04 se completa, el usuario puede obtener los clips de dos formas y dejarlos en
`FinalClips/` como `fc_001.mp4`, `fc_002.mp4`, etc. (el número coincide con `CLIP_###`):

- **Modo manual (por defecto):** generarlos con su modelo de video (apps web, LTX Studio, Hugging Face Spaces…) y depositarlos en `FinalClips/`.
- **Modo API opcional (`generacion-medios`, BYOK):** si el usuario tiene claves configuradas (LTX API, Fal.ai, Replicate o Pollinations), ejecutar `generar_video.py estimar` y, tras su confirmación explícita de privacidad y costo, generar y descargar los clips en `FinalClips/fc_###.mp4` (sin sobrescribir nunca archivos existentes).

1. Crea la carpeta `FinalClips/` en el proyecto si no existe. Explica al usuario la convención
   de nombres y la regla de que **los archivos depositados nunca se modificarán ni sobrescribirán**.
2. Pon `phase_05` en `AWAITING_EXTERNAL_ASSET`.
3. Cuando estén todos los clips del plan en `FinalClips/`, empieza la edición sin esperar
   permiso. Si faltan, di cuáles y pregunta; trabajar con un subconjunto se registra como
   excepción.

---

## FASE 05 — Edición y montaje (`edicion-video`)

1. Comprueba las dependencias (ver [control-de-fases.md](control-de-fases.md)): Fase 04
   completada (o excepción) y todos los clips del plan en `FinalClips/`.
2. Prepara el paquete de entrada ([coordinacion-skills.md](coordinacion-skills.md) §4.5):
   historia, estilo, inventario y registro de referencias, plan de clips, prompts, continuidad,
   `FinalClips/` y la música que aporte el usuario.
3. Lee `../edicion-video/SKILL.md` y sigue su flujo:
   1. Inventario de clips.
   2. Análisis visual.
   3. Continuidad.
   4. Análisis musical.
   5. Plan de edición.
   6. Ejecución con FFmpeg o Concat.
   7. Previsualización.
   8. Exportación final con control de calidad.

   Pregunta el modo de trabajo: **SUPERVISADO**, el modo por defecto, o **AUTOMÁTICO**.
4. Guarda en `06_edicion/` lo que define la skill:
   - `configuracion.json`, `inventario_clips.json`, `analisis_visual/`, `analisis_audio/` y
     `musica/`.
   - `plan_edicion.json`, `timeline.json` y `proyecto_concat/` (si se usa Concat).
   - `trabajo/`, `renders/preview/`, `renders/final/`, `exportaciones.json`, `logs/` e
     `informe_edicion.md`.
5. Si la skill detecta clips inservibles, de otro evento o que faltan:
   - la fase pasa a `AWAITING_USER`, para que el usuario decida si regenerar, aceptar u omitir;
   - o a `AWAITING_EXTERNAL_ASSET`, si se van a regenerar clips.

   Registra cada caso en `unresolved_issues` con `owner: edicion-video` o `user`. **La historia
   no se cambia para tapar errores de generación.**
6. Actualiza en `project.json`:
   - `edit_status`;
   - `final_video_path` (solo cuando exista un render final que superó el control de calidad);
   - `document_index`.

**Se completa cuando:**

- Hay un render `FINAL` en `exportaciones.json` con estado `QC_PASSED` o `APPROVED`.
- El archivo existe y se reproduce.
- `informe_edicion.md` está escrito.
- La comprobación SHA-256 confirma que `FinalClips/` está intacta.

---

## FASE 06 — Validación y cierre (RuntimeVideosOq)

1. Ejecuta [validacion-global.md](validacion-global.md).
2. Escribe `07_validacion/informe.md` (para leer) y `07_validacion/resultado.json` (estructurado).
3. Si hay errores críticos, marca como `NEEDS_REVISION` las fases afectadas y devuelve cada
   problema a la skill responsable.
4. Sin errores críticos: `phase_06` pasa a `COMPLETED` y el proyecto a `COMPLETED`.
5. Mensaje de cierre obligatorio: indica qué se produjo dentro del sistema (el paquete de
   generación y el **video final montado**, con su ruta) y qué fue externo (las imágenes y los
   clips generados con los modelos del usuario).
