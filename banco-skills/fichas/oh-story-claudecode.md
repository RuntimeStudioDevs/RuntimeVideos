# oh-story-claudecode — zenstory-ai/oh-story-claudecode

| Campo | Valor |
| --- | --- |
| Categoría | 02-historias |
| Ruta local | `banco-skills/externos/02-historias/oh-story-claudecode/` |
| Licencia | MIT (permite leer, adaptar ideas y copiar fragmentos conservando el aviso de copyright y la licencia) |
| Commit revisado | `305561a` |
| Apoya a | `desarrollo-historias` (fase 01, continuidad y suspense); marginalmente `runtimevideosoq` |
| Valor para RuntimeVideos | MEDIO |
| Estado | REVISADO · USAR CON CUIDADO |

## Qué es

Paquete de 14 skills (casi todo en chino) para escribir novela web comercial china, larga y corta: escanear
rankings, desmontar éxitos, planificar, redactar, quitar "sabor a IA" y generar portadas. Usa el sistema de
archivos como memoria, siete subagentes especializados y hooks que vigilan cada escritura. Su enfoque es la
novela por capítulos para plataformas chinas, muy lejos de nuestras piezas de 15-120 s.

## Qué contiene de útil (rutas concretas)

| Ruta dentro del repo | Qué aporta | Para qué paso de nuestro flujo |
| --- | --- | --- |
| `skills/story-short-analyze/references/analysis-short-suspense.md` | Desmontaje del suspense: objeto del suspense, tipos de brecha de información, cadena de liberación de pistas, calidad de la resolución | `desarrollo-historias` bloque "estructura" y §6 mejora (qué sabe el espectador y cuándo) |
| `skills/story-short-analyze/references/stage4-6-reversal-summary.md` | Giros/revés, correspondencia inicio–final, patrones de estructura corta y detección de huecos de ritmo | `desarrollo-historias` "estructura y final" (tipos de final §3.1) |
| `docs/web-novel-chapter-ending-hooks.md` | Tipología de ganchos de cierre y de apertura, y cómo "pagar" el gancho en la siguiente unidad | Transición entre momentos/clips; `generacion-prompts` fase 04 (cada clip termina abriendo el siguiente) |
| `skills/story-setup/references/templates/agents/consistency-checker.md` | Método de revisión de consistencia: conflictos de entidad, de reglas del mundo y de línea de tiempo, con niveles de gravedad | `desarrollo-historias` validación (`continuidad_y_coherencia.md` §2 y §5) |
| `skills/story-setup/references/templates/agents/character-designer.md` § diferenciación del habla | Cómo separar la voz de cada personaje | `desarrollo-historias` "personajes" cuando hay diálogo |
| `docs/ai-long-novel-character-consistency.md` | Modelo de cuatro capas de archivos para que el personaje no "se rompa" entre sesiones | Idea para `runtimevideosoq` (separar ficha fija de estado cambiante) |
| `skills/story-deslop/references/deslop-guide.md` y `banned-words.md` | Detección de prosa con tics de IA (en chino) | Solo como idea para revisar el documento final; las listas no sirven en español |

## Cuándo leerlo

- Cuando una historia dependa de un misterio o revelación y haya que decidir qué información recibe el espectador en cada momento.
- Al diseñar el final con giro o con "eco" del inicio.
- Al reforzar la lista de validación de continuidad (tipos de conflicto y gravedad).
- No leerlo para estructura general, personajes visuales ni piezas sin suspense: hay mejores fuentes (`story-skills`).

## Cómo aplicarlo sin romper nuestras skills

- Tomar las categorías de brecha de información y de conflicto de consistencia como **preguntas de control**, redactadas en español en nuestra metodología.
- La separación "ficha fija / estado cambiante" puede inspirar el registro de continuidad, sin copiar su `_tracking-state.json`.
- NO adoptar: los siete subagentes, las reglas `.claude/rules/`, el `CLAUDE.md` gestionado, ni la estructura de carpetas en chino (`追踪/`, etc.).
- NO adoptar los paquetes de género (`genre-styles/`): son fórmulas de novela web china (venganza, "bofetada", CEO, etc.) con convenciones culturales propias.
- NO adoptar la mentalidad "fórmula = satisfacción emocional garantizada" de escaneo de rankings: choca con nuestra regla de autoridad creativa del usuario.

## Riesgos y advertencias

- **Hooks**: `skills/story-setup/references/templates/settings-hooks.json` registra comandos `bash` en `SessionStart`, `SessionEnd`, `PreToolUse` (incluido un aviso antes de `git commit` y un guardián en cada `Bash|Write|Edit`), `PostToolUse`, `PreCompact` y `PostCompact`, todos vía `.claude/hooks/run-story-hook.sh` (Node 18+). `deploy-claude-code.md` instruye a fusionarlos en `.claude/settings.local.json`, copiar agentes a `.claude/agents/`, reglas a `.claude/rules/`, escribir un bloque en `CLAUDE.md` y ejecutar `merge-hooks.js`. Es una reconfiguración profunda del proyecto: no aplicar nunca en RuntimeVideos. Hay plantillas equivalentes para Codex, Antigravity y ZCode.
- **Instalación**: el README pide `npx skills add … -y -g` (instalación global sin confirmación) o decirle al agente que instale el repo desde la URL. No hacerlo.
- **Robo de sesión**: `skills/browser-cdp/SKILL.md` controla Chrome por CDP para reutilizar sesiones iniciadas y describe cómo extraer tokens de autenticación (`localStorage`/`document.cookie`). Riesgo alto de exposición de credenciales; contrario a la política corporativa.
- **APIs de pago**: `skills/story-cover/references/api-fallback.md` usa `curl` contra una API de imágenes compatible con OpenAI con `GPT_IMAGE_API_KEY` y puede descargar imágenes de URLs arbitrarias.
- **Red**: `skills/story/references/dashboard-and-update.md` consulta la API de GitHub para buscar actualizaciones; la skill `story` arranca un dashboard local.
- **Auto-disparo**: descripciones con frases como "我想写小说" que se activarían ante cualquier petición de escritura.
- **Promoción**: enlaces con UTM a la app de pago zenstory.ai y a un grupo de Telegram.

## Notas

- La mayor parte del contenido está en chino; requiere traducción cuidadosa y gran parte es específica del mercado de novela web china.
- `.agents/notes/` contiene más de 120 notas internas de desarrollo; no aportan al proyecto.
