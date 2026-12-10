# story-skills — danjdewhurst/story-skills

| Campo | Valor |
| --- | --- |
| Categoría | 02-historias |
| Ruta local | `banco-skills/externos/02-historias/story-skills/` |
| Licencia | MIT (permite leer, adaptar ideas y copiar fragmentos conservando el aviso de copyright y la licencia) |
| Commit revisado | `5176568` |
| Apoya a | `desarrollo-historias` (fase 01); secundariamente `runtimevideosoq` (persistencia) y `generacion-prompts` (fase 03, fichas de personaje/locación) |
| Valor para RuntimeVideos | ALTO |
| Estado | REVISADO · USAR CON CUIDADO |

## Qué es

Paquete de 24 skills para escribir ficción en Markdown con frontmatter YAML (biblia de historia, personajes,
mundo, tramas, escenas, estado de continuidad, promesas y pagos), más una CLI `story` en Node que valida la
continuidad. Está pensado para novelas y relatos, pero sus referencias de oficio (premisa, escena, diálogo,
continuidad, adaptación a guion y cómic) son de las más sólidas del banco.

## Qué contiene de útil (rutas concretas)

| Ruta dentro del repo | Qué aporta | Para qué paso de nuestro flujo |
| --- | --- | --- |
| `skills/premise-workshop/references/premise-tests.md` | Pruebas de estrés de la premisa (protagonista activo, deseo filmable, oposición capaz de ganar, elección final) y apuestas en tres niveles | `desarrollo-historias` bloque "concepto" (§1 de `construccion_narrativa.md`) y §6 mejora activa |
| `skills/premise-workshop/references/what-if-generation.md` | Técnicas para generar variantes "¿y si…?" | `desarrollo-historias` cuando el usuario delega ("decide tú") y hay que proponer 2-4 alternativas |
| `skills/plot-structure/references/short-story-form.md` | Física de la pieza corta: un solo cambio dominante, efecto único, reparto y locaciones mínimos | `desarrollo-historias` bloque "duración y formato" (refuerza la tabla de densidad §2.1) |
| `skills/plot-structure/references/structure-models.md`, `mice-quotient.md` | Modelos de estructura y los hilos MICE (milieu, inquiry, character, event) para saber qué bucle se abre y cómo se cierra | `desarrollo-historias` bloque "estructura y final" |
| `skills/plot-structure/references/promise-template.md` y `docs/continuity.md` | Registro de promesas/pagos y preguntas abiertas; detección de pagos antes de su preparación, personajes muertos que reaparecen | `desarrollo-historias` "continuidad" (`continuidad_y_coherencia.md` §1-§4) |
| `skills/scene-craft/references/scene-cards.md`, `try-fail.md`, `openings.md` | Tarjeta de escena (objetivo, conflicto, desenlace), ciclos intento/fracaso, aperturas | `desarrollo-historias` "acciones" y "cronología" (cada momento con objetivo y resultado) |
| `skills/scene-craft/references/dialogue-subtext.md` | Subtexto, diálogo como negociación, receta de diferenciación de voces | `desarrollo-historias` cuando hay diálogo o narrador (hueco actual del pipeline) |
| `skills/character-management/references/character-template.md` | Plantilla de personaje (apariencia, voz y habla, motivaciones, arco, línea de tiempo) | `desarrollo-historias` "personajes" (`definicion_visual.md` §1); `generacion-prompts` hojas de referencia |
| `skills/worldbuilding/references/location-template.md`, `artifact-template.md` | Plantillas de locación y de objeto con "estado actual" | `desarrollo-historias` "locaciones" y "objetos/utilería" (§2 y §4) |
| `skills/genre-craft/references/comedy.md` | Escalada, reversiones, preparación y remate cómico, auditoría de comedia | `desarrollo-historias` cuando el tono es comedia |
| `skills/adaptation/references/comics-script.md`, `picture-book.md`, `fountain.md` | Partir una historia en páginas/viñetas o dobles páginas con notas de arte; formato de guion Fountain | Puente `desarrollo-historias` → `generacion-prompts` (de momentos a cuadros/clips) |
| `examples/bo-and-the-missing-moon/` | Ejemplo completo de proyecto (personajes, locaciones, continuidad, plan de paginación) | Referencia de cómo organizar fichas por entidad en `runtimevideosoq` |

## Cuándo leerlo

- Al empezar la entrevista de `desarrollo-historias` si la premisa es floja o no hay conflicto claro (aplicar `premise-tests.md`).
- Cuando la historia tiene diálogo, narrador o varios personajes con voz propia.
- Cuando el tono es comedia o un género concreto (misterio, terror, thriller: `skills/genre-craft/references/`).
- Al diseñar la validación de continuidad o un registro de promesas/pagos para piezas de 60-120 s con varios momentos.
- Si `runtimevideosoq` quiere separar personajes/locaciones/objetos en archivos individuales con frontmatter.

## Cómo aplicarlo sin romper nuestras skills

- Traducir las pruebas de premisa y la tarjeta de escena a **preguntas de entrevista** y a criterios de §6 "Evaluación y mejora"; el usuario sigue decidiendo.
- Tomar de las plantillas de personaje/locación/objeto solo los campos que faltan en `definicion_visual.md` (p. ej. "voz y forma de hablar", "estado actual del objeto"), manteniendo nuestra regla de describir el mundo y no la cámara.
- El registro de promesas/pagos encaja como sección del "registro de continuidad" ya existente.
- NO adoptar: la estructura de carpetas `chapters/`, `scenes/`, `plot/`, la CLI `story`, el esquema YAML ni el conteo de palabras: nuestro proyecto persiste en JSON + Markdown propio de `runtimevideosoq`.
- NO adoptar el enfoque de novela (capítulos, arcos de 5 giros, subtramas, publicación, cartas a agentes): no cabe en 15-120 s.
- NO adoptar `fountain.md`/`comics-script.md` como instrucciones de planos en `desarrollo-historias` (planos y cámara están fuera de su alcance); sirven como inspiración para `generacion-prompts`.

## Riesgos y advertencias

- `AGENTS.md` (y `CLAUDE.md` como enlace simbólico) contiene instrucciones para agentes que trabajen en el repo (ejecutar `bun install`, `bun run …`, scripts de release). Es texto dirigido a un agente: no ejecutarlo; no abrir Claude Code con el repo como directorio de trabajo.
- `templates/github/draft-next-chapter.yml` es un workflow programado que usa `anthropics/claude-code-action` y pide un secreto `ANTHROPIC_API_KEY` para redactar capítulos automáticamente. No copiar a ningún repo.
- La skill `story-maintenance` depende de una CLI Node (`story`, paquete npm `story-skills`) que en la copia local no está (solo `package.json`). No instalar.
- El README promociona Plothold, una app de pago del mismo autor que guarda el libro en sus servidores; irrelevante para nosotros.
- Las 24 descripciones `description:` enumeran decenas de frases disparadoras ("I have an idea for a story", "brainstorm a story idea"…) que solaparían con `desarrollo-historias` si se instalaran como plugin (`.claude-plugin/`, `.codex-plugin/`).

## Notas

- Muy buen material de oficio, pero disperso en 24 skills: leer solo las referencias citadas.
- Los ejemplos en francés, japonés y árabe muestran cómo manejar idioma; no hay ejemplos en español.
