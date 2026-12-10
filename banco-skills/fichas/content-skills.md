# content-skills — artemnovitckii/content-skills

| Campo | Valor |
| --- | --- |
| Categoría | 03-contenido |
| Ruta local | `banco-skills/externos/03-contenido/content-skills/` |
| Licencia | MIT (permite leer, adaptar ideas y copiar fragmentos conservando el aviso de copyright y la licencia) |
| Commit revisado | `1c6e909` |
| Apoya a | `desarrollo-historias` (fase 01); secundariamente `edicion-video` (fase 05, ritmo y final en bucle) |
| Valor para RuntimeVideos | ALTO |
| Estado | REVISADO · APTO COMO REFERENCIA |

## Qué es

Cinco skills cortas, solo texto, para mejorar la escritura de guiones hablados y posts: lenguaje simple,
estructura narrativa del cuerpo del video, auditoría de ganchos, eliminación de tics de IA y una guía para
construir un perfil de voz propio. Todas tienen modo redacción y modo auditoría. Pensadas para "talking head",
pero la técnica narrativa central sirve para cualquier pieza corta.

## Qué contiene de útil (rutas concretas)

| Ruta dentro del repo | Qué aporta | Para qué paso de nuestro flujo |
| --- | --- | --- |
| `storytelling/SKILL.md` § 1 "The Dance" | Alternar contexto y conflicto; entre momentos, conectar con "pero" o "por lo tanto", nunca con "y entonces" | `desarrollo-historias` bloque "estructura" y "cronología" (§3 y §5 de `construccion_narrativa.md`): prueba rápida de causalidad entre momentos |
| `storytelling/SKILL.md` § 2 "Direction" | Escribir primero el final; en video corto el final debe enlazar con el inicio porque el video se repite en bucle | `desarrollo-historias` "estructura y final"; `edicion-video` decisión del último plano y del bucle |
| `storytelling/SKILL.md` § 3 "Story Lens" | Movimientos para encontrar un ángulo no obvio (invertir al villano, cambiar el punto de vista, efecto de segundo orden) | `desarrollo-historias` §6 mejora activa y propuestas de alternativas |
| `storytelling/SKILL.md` § "Length budget" | Presupuesto de ~2 palabras por segundo para texto hablado | `desarrollo-historias` "duración y formato" cuando hay narrador o diálogo |
| `viral-hooks/SKILL.md` § "The Four Hook Killers" | Cuatro fallos del gancho: retraso, confusión, irrelevancia, desinterés (sin contraste A/B) | `desarrollo-historias` momento 1; `edicion-video` "gancho inicial/retención" |
| `anti-ai-writing/SKILL.md` | Detección de tics de prosa de IA (paralelismo negativo, palabras recicladas, exceso de guiones) con prioridad de reglas | Revisión del documento final de historia y de cualquier texto en pantalla |
| `dumbify/SKILL.md` | Simplificar lenguaje sin simplificar la idea | Textos en pantalla o voz en off |
| `voice-dna/README.md` | Cómo extraer un perfil de voz desde ~20 textos del autor | Idea para un futuro perfil de voz de marca/narrador |

## Cuándo leerlo

- Cuando la secuencia de momentos de una historia se lea como lista ("pasa esto y luego esto") sin tensión.
- Al definir el final de piezas para redes que se reproducen en bucle.
- Cuando la historia tiene narrador o voz en off y hay que verificar que el texto cabe en la duración.
- Al revisar el documento final para que no suene a texto generado.

## Cómo aplicarlo sin romper nuestras skills

- Incorporar la prueba "pero / por lo tanto" como chequeo en la validación cronológica (`continuidad_y_coherencia.md` §4) y en §6 de mejora.
- El "final primero" encaja como pregunta temprana de la etapa "estructura y final".
- Las reglas anti-IA están en inglés; adaptar la idea (especificidad, evitar fórmulas) en español, no las listas de palabras.
- NO adoptar: el enfoque "talking head" de creador/fundador, el CTA de seguidores, ni la regla de "nunca inventar biografía" tal cual (es para cuentas reales; en ficción aplica nuestra regla de no inventar sin aprobación).
- NO adoptar la activación automática: `storytelling/SKILL.md` declara que se aplica "siempre" a cualquier contenido narrativo.

## Riesgos y advertencias

- El README sugiere pegar en Claude Code una orden para que el agente instale las skills desde la URL del repo en `~/.claude/skills/`. Es texto pensado para que un agente lo ejecute: no hacerlo.
- El README también pide activar ejecución de código y subir las skills al perfil de Claude; no aplicar en la cuenta corporativa sin aprobación.
- Descripciones con disparo automático amplio ("any piece where someone talks to camera or tells a story").
- No hay scripts, red, APIs ni telemetría. Enlaces promocionales a Instagram y Skool del autor.

## Notas

- Repositorio pequeño y de alta densidad: es de las fuentes más fáciles de aprovechar.
- La técnica "pero / por lo tanto" se atribuye en el repo a los guionistas de South Park.
