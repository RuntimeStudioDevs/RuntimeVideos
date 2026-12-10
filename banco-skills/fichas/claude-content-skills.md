# claude-content-skills — Ootto-AI/claude-content-skills

| Campo | Valor |
| --- | --- |
| Categoría | 03-contenido |
| Ruta local | `banco-skills/externos/03-contenido/claude-content-skills/` |
| Licencia | MIT (permite leer, adaptar ideas y copiar fragmentos conservando el aviso; `agent-reach` y `humanizer` son copias de otros repos MIT con su propia atribución) |
| Commit revisado | `691875a` |
| Apoya a | `edicion-video` (fase 05, gancho y texto en pantalla); secundariamente `desarrollo-historias` (fase 01) y `analisis-visual` (fase 00R) |
| Valor para RuntimeVideos | MEDIO |
| Estado | REVISADO · USAR CON CUIDADO |

## Qué es

Colección de unas 60 skills para hacer crecer una cuenta de Instagram con reels: análisis de reels virales,
ganchos, guiones, construcción beat a beat, subtítulos, calendario, captación de leads por comentarios y una
"memoria" en Obsidian. Es marketing de creador, pero la skill `virality` contiene observaciones concretas y
medidas sobre qué ocurre en los primeros 3 segundos de un video corto que retiene.

## Qué contiene de útil (rutas concretas)

| Ruta dentro del repo | Qué aporta | Para qué paso de nuestro flujo |
| --- | --- | --- |
| `skills/virality/SKILL.md` § "Rule 1" (patrones y checklist de 8 puntos) | Comparación de ganchos ganadores y fallidos: el fotograma 0 ya se mueve, el elemento principal ocupa ≥40 % del cuadro, algo extraordinario antes de 3 s, la frase clave aterriza hacia 1,2-1,6 s, funciona sin sonido | `edicion-video` "gancho inicial/retención"; `generacion-prompts` fase 04 (qué debe pasar en el primer clip); `desarrollo-historias` momento 1 |
| `skills/virality/SKILL.md` § "Rule 3" | Cada línea se muestra, no solo se dice; si dos fotogramas separados un segundo son iguales, falta movimiento | `edicion-video` ritmo de cortes; `generacion-prompts` acción continua por clip |
| `skills/reel-builder/SKILL.md` | Tabla beat a beat: línea hablada / texto en pantalla / visual / segundos | Puente `desarrollo-historias` → `generacion-prompts` (formato de desglose por momento) |
| `skills/on-screen-text-writer/SKILL.md` | Textos superpuestos breves para quien ve sin sonido | `edicion-video` textos y subtítulos |
| `skills/reel-analyzer/SKILL.md` | Desmontaje de un reel: gancho, estructura de beats, ritmo, visuales | `analisis-visual` cuando la referencia es un reel |
| `skills/going-viral/SKILL.md` § "Step 3" y "Step 3.5" | Retener después del gancho y la "espera incentivada" hasta el final | `desarrollo-historias` estructura de piezas de 30-60 s |
| `skills/b-roll-shot-list/SKILL.md` | Lista de tomas en orden de rodaje a partir de un guion | Inspiración para el desglose por clips de `generacion-prompts` |
| `skills/humanizer/SKILL.md` | Catálogo de tics de prosa de IA y cómo reescribirlos | Revisión del documento final de historia |

## Cuándo leerlo

- Al decidir qué ocurre en el primer clip o los primeros 3 s del montaje de una pieza para redes.
- En el QC de `edicion-video`, para revisar si hay tramos estáticos o un inicio lento.
- Cuando el usuario aporte un reel como referencia de ritmo.
- No leerlo para personajes, locaciones, continuidad ni historias sin intención de redes.

## Cómo aplicarlo sin romper nuestras skills

- Convertir el checklist de 8 puntos de `virality` en criterios de revisión del primer clip y del montaje, adaptando lo que es propio de su nicho (logos de apps, "tu cuenta") a ficción: "algo reconocible y en movimiento en el fotograma 0".
- La tabla beat a beat es compatible con nuestro desglose si se separa: la columna "visual" pertenece a `generacion-prompts`; texto y voz a `edicion-video`; en `desarrollo-historias` solo se registra la acción.
- NO adoptar: el pipeline `content-factory` (encuentra formato → copia → publica 3 veces al día), captación de leads por DM, hashtags, calendarios ni la memoria en Obsidian (`ai-brain`): nuestra persistencia es la de `runtimevideosoq`.
- NO adoptar las cifras de vistas como verdad general: provienen de una sola cuenta y un solo nicho.

## Riesgos y advertencias

- **Publicación y automatización externas**: `skills/content-factory/SKILL.md` exige conectar Apify MCP y Composio MCP → Instagram para publicar y responder comentarios con DMs 24/7; `skills/comment-responder/SKILL.md` propone ejecutarlo sin supervisión con cron o GitHub Actions. No usar con cuentas corporativas.
- **Scraping y cookies**: `skills/agent-reach/` (copiado de Panniantong/Agent-Reach) obliga al agente a usarlo ("MUST USE") ante cualquier búsqueda o URL, remite a instalar desde una URL raw de GitHub, usa `yt-dlp`, `curl` con cookies, `pipx install` y plataformas que requieren cookies de sesión. Texto que intenta dirigir al agente y riesgo de exposición de credenciales.
- **Auto-disparo**: descripciones amplias en casi todas las skills; `agent-reach` captura cualquier URL o petición de investigación.
- **Promoción**: enlaces constantes a ootto.ai (servicio de pago) y a una cuenta de Instagram concreta; datos de rendimiento no verificables.
- **Derechos**: el flujo propone modelar reels virales ajenos y descargar videos de terceros.
- No hay scripts ejecutables en la copia local.

## Notas

- `virality/SKILL.md` es lo único que justifica leer el repo; el resto es redundante con `storytelling-skills` y `content-skills`.
- Única cita breve útil del repo, sobre el gancho: "something extraordinary has to happen on screen" (`skills/virality/SKILL.md`).
