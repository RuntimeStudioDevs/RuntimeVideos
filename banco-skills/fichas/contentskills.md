# contentskills — blotato/contentskills

| Campo | Valor |
| --- | --- |
| Categoría | 03-contenido |
| Ruta local | `banco-skills/externos/03-contenido/contentskills/` |
| Licencia | MIT (permite leer, adaptar ideas y copiar fragmentos conservando el aviso; ver también `THIRD_PARTY_NOTICES.md` y las licencias de fuentes/modelos en `library/`) |
| Commit revisado | `5a5e131` |
| Apoya a | `edicion-video` (fase 05); secundariamente `analisis-visual` (fase 00R) y `generacion-prompts` (fase 04) |
| Valor para RuntimeVideos | MEDIO |
| Estado | REVISADO · USAR CON CUIDADO |

## Qué es

Producto de Blotato para que un agente haga videos verticales cortos (narrados sin rostro o edición de
"talking head") con un servidor local, una app web de revisión y un servidor MCP, más skills de escritura para
redes (brief de marca, redactor, evaluador, ganchos, reutilización y programación de publicaciones). La copia
local solo trae texto y JSON (catálogos de temas, storyboards de ejemplo); el motor no está. Lo útil son las
reglas de edición y control de calidad, escritas con mucho detalle.

## Qué contiene de útil (rutas concretas)

| Ruta dentro del repo | Qué aporta | Para qué paso de nuestro flujo |
| --- | --- | --- |
| `skills/quality-check/SKILL.md` § "The loop" y "Checks" | Bucle de QC con criterios PASS/FAIL: subtítulos sobre el rostro, zona segura de apps en 1080×1920 (márgenes concretos), texto ilegible, hoja de contactos para revisión visual, límite de 5 rondas | `edicion-video` QC y exportación |
| `docs/VIDEO-RULES.md` § "Timing", "Captions and the quality check", "Pace, camera and sound on shot videos", "Sound effects follow the picture", "House mix" | Reglas de ritmo (énfasis cada 0,4-0,8 s, efecto de transición justo antes del corte), subtítulos que no cruzan cortes, densidad de efectos de sonido, voz normalizada a -14 LUFS como elemento dominante | `edicion-video` sincronía, audio, subtítulos y mezcla |
| `docs/VIDEO-RULES.md` § "Storyboard first, then the user's approval, then the video" | Aprobación del storyboard por el usuario antes de renderizar | Coincide con nuestra validación por fases en `runtimevideosoq` |
| `skills/reverse-engineer/SKILL.md` § 2-4 | Método de desmontaje fotograma a fotograma del gancho (qué se ve, se dice y pasa en 3 s) y del estilo (color, tipografía, subtítulos, transiciones, sonido, ritmo) | `analisis-visual` análisis de video de referencia; `edicion-video` "gancho inicial/retención" |
| `skills/generate/presets/story.md`, `problem-solution.md`, `pov.md`, `before-after.md` | Plantillas de formato corto: fragmento de prompt fijo + parámetros + prompt de movimiento | `generacion-prompts` fase 04 (consistencia de serie) y `desarrollo-historias` como catálogo de formatos |
| `skills/generate/models/*.md` | Fichas de modelos imagen→video (Seedance, Wan, GPT Image, Nano Banana) con parámetros | `generacion-prompts` como referencia de parámetros (no de proveedor) |
| `skills/viral-hooks/SKILL.md` | Biblioteca de 100 marcos de gancho en 13 categorías | `desarrollo-historias` momento 1 (solo como inspiración) |
| `examples/faceless-ai-voice/script.md` y `storyboard.json` | Ejemplo real de guion + storyboard estructurado | Comparar con nuestro formato de plan de edición |

## Cuándo leerlo

- Al definir o revisar los criterios de QC de `edicion-video` (subtítulos, zonas seguras, legibilidad, niveles de audio).
- Al sincronizar efectos o cortes con la voz o la música.
- Cuando `analisis-visual` reciba un video de redes como referencia y haya que desmontar los primeros 3 s.
- Para elegir un formato corto recurrente (problema-solución, antes/después, POV).

## Cómo aplicarlo sin romper nuestras skills

- Traducir las reglas de QC y mezcla a comprobaciones con FFmpeg/FFprobe dentro de `edicion-video`; los valores numéricos (zonas seguras, LUFS) son un buen punto de partida.
- Adoptar la idea de hoja de contactos con anotaciones como evidencia del QC.
- NO adoptar: el servidor MCP, la app web, el storyboard JSON propietario, los temas/Lottie ni los "jobs" `contentskills_*`.
- NO adoptar los flujos de marketing (brief de marca, calificación de viralidad, programación de posts): fuera del alcance del pipeline.
- NO adoptar el criterio de `reverse-engineer` de reproducir de cerca un video ajeno; en `analisis-visual` extraemos estilo, no copiamos estructura y textos de terceros.

## Riesgos y advertencias

- **Servicio externo Blotato**: `skills/post-scheduler/SKILL.md` publica en redes vía el conector MCP de Blotato (requiere clave API y cuentas conectadas en blotato.com) y sube medios a sus servidores. `skills/personal-brand-os/references/blotato-workflows.md` amplía ese flujo. No usar con cuentas corporativas.
- **APIs de pago**: `skills/generate/` usa kie.ai con `KIE_API_KEY` (cobro por generación); la voz ElevenLabs se factura a la clave del usuario.
- **Instalación automática**: el README y `skills/setup/SKILL.md` piden al agente clonar, instalar Node/FFmpeg/uv con winget/brew, ejecutar `npm run setup` (descarga ~2,5 GB), `npm start` y registrar un servidor MCP (`claude mcp add …`). Texto dirigido a un agente; no ejecutar.
- **Configuración MCP**: `.vscode/mcp.json` apunta a `http://localhost:4100/mcp`; el README menciona además `.mcp.json`, `.cursor/`, `.gemini/` y `.codex/` que se auto-conectarían al abrir la carpeta en un agente. No abrir el repo como directorio de trabajo de Claude Code.
- **Instrucciones a agentes**: `AGENTS.md`, `GEMINI.md` y `skills/reverse-engineer/SKILL.md` (que pide no rechazar peticiones de recrear videos ajenos) contienen órdenes al agente.
- **Auto-disparo**: `skills/content-coach/SKILL.md` ejecuta en cadena otras skills ante peticiones amplias ("help me post something").
- **CI**: `.github/workflows/daily-maintenance.yml` corre a diario con `OPENAI_API_KEY`; no afecta a la copia local.
- **Descargas**: uso opcional de `yt-dlp` para bajar videos de terceros (derechos y términos de plataforma).

## Notas

- Las reglas están escritas para su propio motor, pero los umbrales son transferibles.
- `library/themes/*/RULES.md` documentan estilos de motion graphics; pueden interesar a la categoría 01-edicion-y-motion.
