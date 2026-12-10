# khanof89-video-prompts — khanof89/awesome-video-prompts

| Campo | Valor |
| --- | --- |
| Categoría | 04-prompts-video |
| Ruta local | `banco-skills/externos/04-prompts-video/khanof89-video-prompts/` |
| Licencia | MIT — se puede leer, adaptar y copiar con atribución. |
| Commit revisado | `6c110d9` |
| Apoya a | `generacion-prompts` (fase 04, módulo 02); `estilos` (fase 02) |
| Valor para RuntimeVideos | BAJO |
| Estado | REVISADO · APTO COMO REFERENCIA |

## Qué es

Un único `README.md` con una estructura de prompt de cinco líneas (escena, movimiento de cámara, estilo visual, efectos, duración), una tabla de focales y una veintena de ejemplos genéricos por categoría (producto, documental, terror, anime…). Está pensado para Runway Gen-2 y Pika, modelos ya superados; los ejemplos son cortos y no tratan continuidad, referencias ni límites de modelo.

## Qué contiene de útil (rutas concretas)

| Ruta dentro del repo | Qué aporta | Para qué paso de nuestro flujo |
| --- | --- | --- |
| `README.md` §Lens & Framing Cheat Sheet | Tabla de focales (14-24 mm, 28-35, 50, 85, 100 macro, 135-200+, ojo de pez) con uso típico y aspecto; consejo de combinar siempre tamaño de plano + focal y mantener una sola focal por plano. | Sección H del prompt de clip; `estilos` al definir la óptica del ADN; `analisis-visual` al inferir focal |
| `README.md` §Prompt Structure | Orden mínimo escena → cámara → estilo → efectos → duración. | Comprobación rápida de que un prompt corto no omite cámara ni duración |

## Cuándo leerlo

- Al redactar la línea de cámara y dudar qué focal asociar a un tamaño de plano.
- Como tabla de apoyo en `analisis-visual` para traducir lo observado (compresión, distorsión) a una focal aproximada.

## Cómo aplicarlo sin romper nuestras skills

- Adoptar: la regla «tamaño de plano + focal, una focal por plano» dentro de la sección H; encaja con nuestro prompt autocontenido.
- Tratar las focales como pista de estilo, no como control exacto (el propio README lo advierte).
- NO adoptar: la estructura de cinco líneas como plantilla; nuestra plantilla A–K es mucho más completa.
- NO adoptar: los ejemplos con marcas o colores corporativos, ni la lista de herramientas (Synthesia, D-ID son de avatares, no de nuestro flujo).

## Riesgos y advertencias

- Información de modelos obsoleta (Runway Gen-2, Pika Labs, 2024).
- Sin APIs, sin instalación, sin texto dirigido a agentes, sin NSFW. Enlaces externos solo a páginas de herramientas.
- Un ejemplo tiene una duración duplicada (error menor del repo).

## Notas

- Su tabla de focales es lo único que vale la pena; el resto lo cubre mejor `ai-shortfilm-prompts`.
