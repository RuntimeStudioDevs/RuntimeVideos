# tejasashinde-image-prompts — tejasashinde/awesome-image-prompts

| Campo | Valor |
| --- | --- |
| Categoría | 05-prompts-imagen |
| Ruta local | `banco-skills/externos/05-prompts-imagen/tejasashinde-image-prompts/` |
| Licencia | Apache-2.0 — se puede leer, adaptar y copiar conservando el aviso de licencia y anotando cambios. Los prompts de la comunidad vienen de posts de X con su enlace; su autoría es de terceros, así que conviene usarlos como estudio y no copiarlos. |
| Commit revisado | `3a6d61b` |
| Apoya a | `generacion-prompts` (fase 03, módulo 01 — hojas de referencia); secundariamente `estilos` (fase 02) |
| Valor para RuntimeVideos | MEDIO |
| Estado | REVISADO · APTO COMO REFERENCIA |

## Qué es

Una biblioteca de prompts de imagen ordenada por categoría (personaje, grid, ilustración, infografía, mockups, paisaje, retrato) y, dentro de cada categoría, por modelo. Cubre modelos muy recientes (Midjourney V8/V8.2, GPT Image 2/2.5/2.6, Nano Banana 2, Seedream 5.0/5.5, FLUX.2, Qwen Image, Z-Image). Se declara solo apta para todo público. Lo relevante para nosotros son las hojas de personaje multivista y los grids de varias celdas con consistencia.

## Qué contiene de útil (rutas concretas)

| Ruta dentro del repo | Qué aporta | Para qué paso de nuestro flujo |
| --- | --- | --- |
| `categories/character.md` §GPT Image 2.5 «Multi-panel studio character reference sheet» | Hoja de cuatro vistas (frente, tres cuartos, perfil, espalda) sobre fondo neutro, con la consigna de mantener misma luz, piel y vestuario en todos los paneles. | Módulo 01, Paso 5 — redacción de hojas de personaje (`especificacion-de-referencias.md` §5) |
| `categories/character.md` §«Animated character design sheet» | Hoja 16:9 con frente, lado, espalda, acción, expresión y detalle de equipo; usa un marcador entre corchetes para el tipo de personaje y pide «sin símbolos con copyright». | Plantilla de hoja de personaje; ejemplo de marcador tipo [SUBJECT] |
| `categories/character.md` §«Anime short-film development board» | Una sola imagen con hoja de personajes arriba y storyboard de ocho paneles abajo, manteniendo cinco personajes consistentes. | Idea para una hoja combinada personaje + guion gráfico |
| `categories/character.md` §Qwen Image 2.1 «Transfer a pose while preserving the character» | Edición que cambia la pose conservando la identidad. | Generar vistas adicionales de un personaje ya aprobado |
| `categories/grid.md` §«Industrial Design Presentation Sheet» | Hoja de producto organizada en filas (vistas cenitales y macro, tres variantes de color, composición dinámica) con la consigna de bloquear detalles de la imagen subida. | Hojas de props y vehículos en el módulo 01 |
| `categories/grid.md` §Nano Banana 2 «One cityscape transitioning from sunrise to midnight» y «4-Part Story» | Grids que muestran la misma escena en varios momentos o una historia en cuatro paneles. | Hojas de locación con variaciones de luz y hora |
| `categories/portraits.md` §Midjourney V8 «Single-Softbox…» y «Butterfly Lighting…» | Prompts que nombran esquemas de iluminación clásicos de retrato. | Vocabulario de luz para `estilos` y `analisis-visual` |

## Cuándo leerlo

- Al escribir el prompt de una hoja de personaje y querer comparar cómo otros piden consistencia entre vistas en un modelo concreto (GPT Image, Nano Banana, Seedream, Qwen).
- Al diseñar hojas de producto, vehículo o locación con varias variantes en la misma imagen.
- Al buscar cómo nombrar un esquema de luz de retrato.

## Cómo aplicarlo sin romper nuestras skills

- Adoptar: las consignas de consistencia entre paneles («misma luz, misma textura de piel, mismo vestuario en cada panel») dentro de nuestras restricciones de hoja (`especificacion-de-referencias.md` §5.3).
- Adoptar: el fondo neutro y la iluminación pareja para hojas de identidad, frente a la luz dramática del estilo, que va en otras celdas.
- Adaptar: sus hojas tienen de 4 a 9 paneles; nuestro estándar es el grid de 24 celdas (`sistema-grid-24.md`). Tomar la redacción, no la distribución.
- Mantener los prompts en inglés y con nuestros marcadores ([SUBJECT]/[LOCATION]); varios ejemplos ya usan corchetes compatibles.
- NO adoptar: prompts de personajes con copyright (hay casos de Persona 5, Pikachu y de un videojuego comercial), prompts que transforman la foto del propio usuario ni los de «foto de documento de identidad».

## Riesgos y advertencias

- Prompts de terceros tomados de X, con enlace a la fuente; derechos no claros fuera de la licencia del repo.
- Contiene casos de fotos tipo documento de identidad y retratos de jóvenes con descripción étnica y de edad: no usar para generar documentos ni personas reales.
- Volatilidad: los prompts están agrupados por versión de modelo (GPT Image 2.6, Midjourney V8.2, Seedream 5.5); lo que funciona en una versión puede no hacerlo en la siguiente.
- Sin instalación, sin APIs, sin texto dirigido a agentes y sin NSFW detectado.

## Notas

- Las imágenes del repo no se descargaron; los prompts se leen bien sin ellas.
