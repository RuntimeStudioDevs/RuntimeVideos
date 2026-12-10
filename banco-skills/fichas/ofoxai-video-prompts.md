# ofoxai-video-prompts — ofoxai/awesome-ai-video-prompts

| Campo | Valor |
| --- | --- |
| Categoría | 04-prompts-video |
| Ruta local | `banco-skills/externos/04-prompts-video/ofoxai-video-prompts/` |
| Licencia | CC0-1.0 para la recopilación (dominio público: se puede leer, adaptar y copiar). Ojo: cada caso reproduce el prompt de un autor tercero (ByteDance, Alibaba, MiniMax, usuarios de X/Reddit/bilibili) con crédito; la CC0 del repo no garantiza los derechos de esos textos. Usar como estudio de estructura, no copiar prompts. |
| Commit revisado | `fd86cc7` |
| Apoya a | `generacion-prompts` (fase 04, módulo 02; también módulo 01 por el uso de hojas de referencia) |
| Valor para RuntimeVideos | ALTO |
| Estado | REVISADO · USAR CON CUIDADO |

## Qué es

Un catálogo de unos 449 casos reales de prompts de video para tres modelos recientes (Seedance 2.5 de ByteDance, MiniMax Hailuo 3 y Alibaba Wan 3.0), cada uno con el prompt completo, la línea de parámetros (modo, duración, resolución, relación de aspecto, audio) y la fuente. Lo mantiene Ofox, un revendedor de API de video, así que es también material comercial. Su valor está en ver cómo están escritos los prompts oficiales y de la comunidad para modelos de última generación: storyboards con marcas de tiempo, referencias etiquetadas por imagen, bloques de exclusión y bloqueo de identidad.

## Qué contiene de útil (rutas concretas)

| Ruta dentro del repo | Qué aporta | Para qué paso de nuestro flujo |
| --- | --- | --- |
| `models/seedance-2.5/README.md` | Ficha del modelo: clips de 4 a 30 s, hasta 1080p, relaciones de aspecto de 21:9 a 9:16 más modo adaptativo, audio sincronizado activado por defecto (datos a 2026-08). | `analisis-de-entradas.md` §6 (capacidades del modelo) y `plan-de-clips.md` (duración máxima) |
| `models/wan-3/README.md`, `models/hailuo-3/README.md` | Modos que ofrece cada modelo (texto, imagen, referencia, primer/último fotograma, editar, extender). | Etapa 0 — decidir si se usa encadenado por fotograma |
| `models/seedance-2.5/cases/short-drama.md` (casos 1, 2, 65 y 1001-1004) | Ejemplos oficiales de clip de hasta 30 s con: lista de imágenes adjuntas y su función, ficha de cada sujeto referida a su imagen, estilo global, lista de exclusiones y storyboard por planos con rangos de segundos y diálogo. Muy parecido a nuestras secciones C, D, E, H y K. | Módulo 02, pasos 3-5 (mapeo de referencias y redacción del prompt) |
| `models/wan-3/cases/reference-composition.md` | Uso de una hoja de storyboard o de varias imágenes clave como referencia; casos de «referencia de movimiento» y «referencia de cámara» (copiar el movimiento de un video a otro sujeto). | Módulo 01 (qué hojas sirven luego como referencia) y módulo 02 §C |
| `models/*/cases/keyframe-animation.md` | Prompts de primer y último fotograma con parámetros. | `continuidad-entre-clips.md` §3.1 |
| `models/*/cases/video-extend-edit.md` | Cómo redactar extensiones y ediciones de un clip existente. | Regenerar o alargar un clip sin romper continuidad |
| `models/hailuo-3/cases/ad-creative.md` (caso alrededor de la línea 1381) | Redacción en inglés de bloqueo de identidad a partir de una imagen de referencia (una sola persona, misma cara, proporciones, edad). | Sección C/I — redactar la consigna de identidad |
| `models/*/cases/dialogue-lipsync.md` | Formato de diálogo y sincronía labial en modelos con audio nativo. | Clips con diálogo (si la historia lo pide) |
| `CASE_TEMPLATE.md` | Formato de un caso: prompt, parámetros, material de entrada, crédito. | Idea para documentar nuestros clips aprobados |

## Cuándo leerlo

- Cuando el modelo elegido sea Seedance, Hailuo o Wan: para fijar duración máxima, modos disponibles y estilo de redacción que el modelo entiende.
- Cuando un clip necesite varias referencias a la vez (personaje + locación + objeto) y haya que decidir cómo nombrarlas dentro del prompt.
- Cuando se quiera usar una hoja de storyboard o de grid como imagen de referencia de un clip.
- Antes de diseñar clips largos (15-30 s) con varios planos internos.

## Cómo aplicarlo sin romper nuestras skills

- Adoptar: el patrón «imagen N → función» al inicio del prompt; equivale a nuestra sección C con IDs de referencia (`BOARD_CHAR_01 → CHARACTER_01`).
- Adoptar: el bloque explícito de exclusiones al final, como inspiración para la sección K y el prompt negativo.
- Adoptar: la línea de parámetros por clip (modo · duración · resolución · aspecto · audio) en las notas fuera del prompt.
- Traducir al inglés: buena parte de los prompts oficiales están en chino; nuestros prompts van en inglés. Algunos modelos chinos rinden igual o mejor en chino; si el usuario lo pide, es una opción a documentar, no un cambio por defecto.
- NO adoptar: el formato «@图片 N» o «@Image1» tal cual; la sintaxis de referencias depende de la interfaz de cada proveedor.
- NO adoptar: casos con personas reales o famosos, chistes sobre políticos (hay uno en `hailuo-3/cases/dialogue-lipsync.md`), estilos de estudios con marca (Pixar, Ghibli, Disney aparecen varias veces) ni personajes con copyright.

## Riesgos y advertencias

- **Comercial y de pago:** el README promociona la API de Ofox (`POST /v1/videos`), con ejemplos `curl` que usan una API key, tabla de precios por segundo y enlaces con parámetros UTM. No ejecutar ni contratar nada; los precios son volátiles.
- **Texto que empuja a un agente:** el README enlaza un repo de skills de Ofox que permitiría a «un agente de IA (Claude Code, Codex…)» escribir el prompt, llamar a la API de pago, descargar el video y reportar el gasto. No instalar ni seguir.
- **Archivos generados:** los casos de `hailuo-3` y `wan-3` se regeneran desde la galería de Ofox y pueden cambiar o desaparecer; fijar siempre el commit.
- **Contenido:** prompts con rostros de personas a partir de fotos subidas, alguna mención a políticos reales, estética «idol» con maquillaje; no se detectó NSFW explícito en los archivos en inglés revisados, pero el volumen (más de 30 000 líneas) no se revisó caso por caso.
- **Volatilidad:** Seedance 2.5, Hailuo 3 y Wan 3.0 son modelos de 2026; sus límites (duración, aspecto, audio) cambiarán. Verificar con la documentación oficial enlazada en el README.

## Notas

- Las versiones `.ja.md` y `.zh-CN.md` son traducciones; basta con leer las `.md` en inglés (los prompts originales siguen en su idioma).
- Las imágenes de vista previa no se descargaron; los casos se pueden leer sin ellas.
