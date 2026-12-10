# storytelling-skills — yaxeen/storytelling-skills

| Campo | Valor |
| --- | --- |
| Categoría | 02-historias |
| Ruta local | `banco-skills/externos/02-historias/storytelling-skills/` |
| Licencia | MIT (permite leer, adaptar ideas y copiar fragmentos conservando el aviso de copyright y la licencia) |
| Commit revisado | `24ef3c1` |
| Apoya a | `desarrollo-historias` (fase 01); secundariamente `edicion-video` (fase 05) y `generacion-prompts` (fases 03-04) |
| Valor para RuntimeVideos | ALTO |
| Estado | REVISADO · APTO COMO REFERENCIA |

## Qué es

Suite de nueve skills de Claude Code construidas sobre un mismo motor de seis "palancas" psicológicas
(brecha de curiosidad, espejo emocional, conflicto, identificación, patrón + sorpresa y tres actos).
La skill central está pensada para guiones de video corto (Reels/Shorts/TikTok) y el resto la aplica a
YouTube largo, miniaturas, carruseles, email y páginas web. Es texto puro: no trae scripts ni dependencias.

## Qué contiene de útil (rutas concretas)

| Ruta dentro del repo | Qué aporta | Para qué paso de nuestro flujo |
| --- | --- | --- |
| `skills/storytelling-hooks/SKILL.md` § "The Six Levers" | Definición operativa de las seis palancas, con su porqué y su "movimiento" | `desarrollo-historias` bloque "concepto y tono" y §6 "Evaluación y mejora de la historia" (diagnosticar qué palanca falta en una idea plana) |
| `skills/storytelling-hooks/SKILL.md` § "The Three Hook Layers" | El gancho como tres capas simultáneas en 0:00: primer fotograma visual, línea hablada y texto en pantalla; asume reproducción sin sonido | `desarrollo-historias` bloque "estructura" (momento 1); `generacion-prompts` prompt del primer clip; `edicion-video` "gancho inicial/retención" |
| `skills/storytelling-hooks/SKILL.md` § "Building a Full Hook or Script" y "Bookend Technique" | Orden de palancas en un guion de 20-45 s y el cierre que repite una frase o número del inicio (efecto de cierre de ciclo) | `desarrollo-historias` bloque "estructura y final" (tipos de final) |
| `skills/storytelling-hooks/patterns.md` § "Visual First-Frame Patterns" | Cinco patrones de primer fotograma que funcionan sin sonido (acción interrumpida, objeto fuera de lugar, antes/después, prueba visible, punto de vista del problema) | `desarrollo-historias` bloque "acciones detalladas" del momento 1; `generacion-prompts` fase 04 clip inicial |
| `skills/storytelling-hooks/SKILL.md` § "Common Mistakes" y "Pre-Publish Checklist" | Lista de control de gancho (no cerrar el bucle en la primera línea, una sola idea, pagar lo que se promete) | `desarrollo-historias` validación final (complemento de `continuidad_y_coherencia.md` §5) |
| `skills/retention-audit/SKILL.md` § "The Five Zones" y "Audit Workflow" | Diagnóstico de retención por zonas y el "triángulo del clic" (miniatura–título–primer fotograma) | `edicion-video` QC y revisión posterior a la publicación; idea de "picos = momentos que funcionaron" |
| `skills/long-form-youtube/SKILL.md` | Cadena de bucles abiertos y "re-gancho" a mitad de pieza | `desarrollo-historias` para piezas de 90-120 s (evitar la caída del medio) |
| `skills/titles-and-thumbnails/SKILL.md` | Título y miniatura como pareja complementaria, no redundante | Entrega/publicación (fuera del pipeline actual); útil si `edicion-video` exporta portada |

## Cuándo leerlo

- Cuando el usuario de `desarrollo-historias` pida un video para redes ("reel", "short", "TikTok") o diga que la idea "no engancha".
- Al cerrar el bloque "estructura y final" de una pieza de 15-45 s: revisar que el momento 1 abra una pregunta y que el final la cierre (bookend).
- Cuando `generacion-prompts` tenga que decidir qué muestra el primer clip y si debe entenderse sin audio.
- En `edicion-video`, al decidir el primer segundo del montaje o al revisar por qué un corte final "pierde" al espectador.

## Cómo aplicarlo sin romper nuestras skills

- Adoptar las seis palancas como **criterios de evaluación** dentro de §6 de `construccion_narrativa.md`, no como fórmula de guion: nuestra skill entrevista; no genera variantes de gancho por su cuenta.
- Las tres capas del gancho encajan como pregunta de entrevista ("¿qué se ve en el primer segundo si el video está en silencio?"), registrando la respuesta como CONFIRMADO/PROPUESTO/PENDIENTE.
- El texto en pantalla y la línea hablada son instrucciones de edición/audio: en `desarrollo-historias` solo se registran como **idea narrativa**; su ejecución corresponde a `edicion-video`.
- NO adoptar: el enfoque de "calificar a la audiencia" y los CTA de seguidores/guardados (marketing de creador, no narrativa audiovisual); los umbrales de retención calibrados para YouTube de 10-12 min; la estructura de carpetas `skills/` + `patterns.md` instalada en `~/.claude/skills/`.
- NO copiar las descripciones de las skills: usan disparo automático amplio ("Use when writing any short-form video script…") que competiría con nuestras skills si se instalaran.

## Riesgos y advertencias

- El README indica instalar con `install.sh` / `install.ps1` en `~/.claude/skills/` (los scripts no están en la copia local). No ejecutar ni instalar; solo lectura.
- Las descripciones `description:` están redactadas para auto-activarse ante casi cualquier petición de guion corto; si se instalaran, interferirían con `desarrollo-historias`.
- `.github/workflows/package-skills.yml` empaqueta y hace push con el token de GitHub del propio repo; no afecta a la copia local, pero confirma que el repo no debe usarse como plugin.
- No se encontraron llamadas de red, APIs de pago, telemetría ni texto que intente dar órdenes a un agente fuera del propio rol de skill.

## Notas

- Contenido en inglés y orientado a creadores de contenido de nicho; los ejemplos son de negocio/productividad, hay que traducir la idea a ficción audiovisual.
- Complementa bien a `content-skills` (técnica "pero/por lo tanto") y a `claude-content-skills/skills/virality` (primer fotograma en movimiento).
