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
10. Marca `phase_00` como `COMPLETED`, pon `current_phase` en `PHASE_01` y `phase_01` en
    `IN_PROGRESS`.

**Se completa cuando** existen y son válidos `project.json`, `README.md`,
`01_idea/idea_original.md` y `01_idea/brief.json`.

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

1. Lee el catálogo `../estilos/SKILL.md` y lista los estilos disponibles.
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
5. Marca `phase_03` como `AWAITING_EXTERNAL_ASSET` y explica al usuario que debe:
   - generar cada imagen con su modelo;
   - guardarla en `04_referencias/imagenes/` con el nombre esperado, o indicar su ruta dentro
     del proyecto;
   - avisar para registrarla.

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

## FASE 05 — Validación y cierre (RuntimeVideosOq)

1. Ejecuta [validacion-global.md](validacion-global.md).
2. Escribe `06_validacion/informe.md` (para leer) y `06_validacion/resultado.json` (estructurado).
3. Si hay errores críticos, marca como `NEEDS_REVISION` las fases afectadas y devuelve cada
   problema a la skill responsable.
4. Sin errores críticos: `phase_05` pasa a `COMPLETED` y el proyecto a `COMPLETED`.
5. Mensaje de cierre obligatorio: el **paquete de generación** está listo y validado; la
   generación y el montaje del video ocurren fuera del sistema.
