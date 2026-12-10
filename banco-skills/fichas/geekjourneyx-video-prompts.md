# geekjourneyx-video-prompts — geekjourneyx/awesome-ai-video-prompts

| Campo | Valor |
| --- | --- |
| Categoría | 04-prompts-video |
| Ruta local | `banco-skills/externos/04-prompts-video/geekjourneyx-video-prompts/` |
| Licencia | MIT — se puede leer, adaptar y copiar con atribución. |
| Commit revisado | `d40be83` |
| Apoya a | `generacion-prompts` (fase 04, módulo 02) |
| Valor para RuntimeVideos | BAJO |
| Estado | REVISADO · APTO COMO REFERENCIA |

## Qué es

Un índice «awesome» que promete guías de Veo, Sora, Runway, Pika y Kling, vocabulario cinematográfico y sincronía audio-video, pero casi todo está vacío: 25 de los 26 documentos de `docs/` son plantillas de cuatro líneas con «pendiente de completar». El único contenido real es una guía de iniciación en chino con fórmulas de prompt y trucos por modelo (Kling 2.1, Hailuo, Wan 2.2 Plus, Veo 3.1, Sora 2), de finales de 2025 aproximadamente.

## Qué contiene de útil (rutas concretas)

| Ruta dentro del repo | Qué aporta | Para qué paso de nuestro flujo |
| --- | --- | --- |
| `docs/guides/beginner-guide.md` §第三章 | Fórmulas de prompt: básica (sujeto + escena + acción), de director (+ cámara + luz), una específica de Veo (cámara → sujeto → acción → entorno → estilo) y una de Sora (estilo primero, escena, cámara, beats de acción, diálogo, sonido). | Orden de las secciones del prompt de clip (D, E, H) según modelo |
| `docs/guides/beginner-guide.md` §第四章 4-5 | Trucos por modelo: storyboard con marcas de tiempo en un solo prompt, primer/último fotograma, consistencia con varias fotos del personaje, línea `SFX:`, `Dialogue:` separado, beats numerados, edición tipo Remix. | Sección E (marcas de tiempo) y `continuidad-entre-clips.md` §3.1 |
| `docs/guides/beginner-guide.md` §第五章 | Para Kling: en imagen-a-video no describir la escena, solo el movimiento; vocabulario de cámara (push in, pull out, pan, track, crane up/down) y de ritmo; Kling con campo negativo propio. | Clips que parten de una imagen aprobada; sección H |
| `docs/guides/beginner-guide.md` §第六章 | Errores típicos: demasiadas acciones para 5 s, manos en primer plano, estilos contradictorios, saturación excesiva, olvidar el negativo. | `segmentacion-temporal.md` (una acción por clip corto) y `control-de-calidad.md` |
| `docs/guides/beginner-guide.md` §分场景避雷指南 | Listas cortas de negativos por escenario (producto, retrato, paisaje) y el consejo de limitarse a 3-5 términos. | Prompt negativo de video |

## Cuándo leerlo

- Solo si se necesita una visión rápida y en lenguaje sencillo de las diferencias de redacción entre Veo 3.1 y Sora 2, o el consejo de imagen-a-video de Kling.
- No sirve como guía por modelo: los archivos `veo-guide.md`, `sora-guide.md`, `kling-guide.md`, etc. están vacíos.

## Cómo aplicarlo sin romper nuestras skills

- Adoptar: «en imagen-a-video, describir el movimiento y no la escena» como nota de adaptación en el módulo 02 cuando el clip parte de un fotograma de referencia (sin eliminar nuestras secciones de estado inicial, que siguen sirviendo como control).
- Adoptar: limitar los negativos a los fallos más probables del clip, en línea con nuestra regla de que la sección K solo lleve restricciones relevantes.
- Adoptar con cautela: el orden «estilo primero» para Sora y «cámara primero» para Veo es una pista de redacción, no una regla verificada.
- NO adoptar: los modelos y versiones citados como vigentes (Kling 2.1, Wan 2.2) sin comprobar; ya hay versiones posteriores.

## Riesgos y advertencias

- El README enlaza «herramientas online» y una extensión de navegador a `example.com`: son marcadores falsos, no seguirlos.
- Enlaces a Discussions/Issues de un usuario de GitHub distinto al del repo (`geekjourney` vs `geekjourneyx`): posible repo copiado o renombrado; no afecta al uso como lectura.
- Contenido en chino; las citas de prompts traen la versión inglesa entre paréntesis.
- Información por modelo muy volátil (finales de 2025). Sin texto dirigido a agentes, sin APIs de pago, sin NSFW.

## Notas

- Si el repo completa sus guías en el futuro, conviene revisarlo de nuevo; hoy su valor es casi nulo frente a `ai-shortfilm-prompts`.
