# ai-moge-image-prompts — ai-moge/awesome-image-prompts

| Campo | Valor |
| --- | --- |
| Categoría | 05-prompts-imagen |
| Ruta local | `banco-skills/externos/05-prompts-imagen/ai-moge-image-prompts/` |
| Licencia | GitHub la marca como NOASSERTION, pero el archivo `LICENSE` declara CC BY 4.0 para el texto de los prompts (permite compartir y adaptar, incluso con fines comerciales, citando la fuente y la licencia). Los prompts son de autores de X; la licencia del recopilador no garantiza los derechos de cada autor. Usar como estudio, no copiar. |
| Commit revisado | `12bc0df` |
| Apoya a | `estilos` (fase 02) y `analisis-visual` (fase 00R) de forma marginal |
| Valor para RuntimeVideos | BAJO |
| Estado | REVISADO · APTO COMO REFERENCIA |

## Qué es

El escaparate en GitHub de una biblioteca web de prompts de imagen (Moge.ai): el README muestra los 60 prompts más recientes de un total de más de 4 700, con descripción, prompt completo, imagen y autor. Se actualiza a diario (última actualización vista: 2026-12-07) y hay traducciones a nueve idiomas, incluido español. Los prompts no están atados a un modelo concreto. El contenido es sobre todo publicidad de producto, pósters, identidad de marca y retratos de moda; casi nada de personajes multivista ni de video.

## Qué contiene de útil (rutas concretas)

| Ruta dentro del repo | Qué aporta | Para qué paso de nuestro flujo |
| --- | --- | --- |
| `README.md` (60 entradas «No. N») | Cada entrada separa una descripción breve del objetivo de la imagen y el prompt; útil como modelo de «qué se busca» frente a «cómo se pide». | Redacción del objetivo en `estilos` y de la receta en `analisis-visual` |
| `README.md` §No. 1 «Levitating Ingredients Product Ad» | Prompt con marcador `[PRODUCT]` entre corchetes, compatible con nuestro sistema de marcadores. | Hojas de props del módulo 01 (como idea de composición) |
| `README.md` §No. 24, 26, 30, 42, 60 (retratos con luz y textura) | Vocabulario de luz (sombra de ventana a la hora dorada, flash directo de los 90, minimalismo en clave baja) y de textura de piel. | Biblioteca de luz y tono en `estilos` |
| `README_es.md` | Traducción al español de descripciones y también de los prompts (con marcadores como `[PRODUCTO]`). | Único ejemplo del lote de prompts redactados en español; útil si el usuario pide prompts en su idioma |

## Cuándo leerlo

- Al buscar ideas de iluminación o tratamiento fotográfico para un nuevo estilo de la biblioteca.
- No para hojas de referencia ni prompts de video: no aporta nada específico.

## Cómo aplicarlo sin romper nuestras skills

- Adoptar: la separación «descripción del objetivo» + «prompt», similar a la separación ADN/contenido de `ESTILO.md`.
- NO adoptar: prompts de logos, campañas de marca o «caricatura 3D de famoso» (No. 41); chocan con nuestras reglas de contenido.
- Tener en cuenta que el contenido del README cambia cada día; cualquier referencia debe citar el commit revisado.

## Riesgos y advertencias

- **Promocional:** casi todos los enlaces llevan a la web de Moge.ai («ver prompt completo y copiar»), con imágenes alojadas en su servidor. No seguir.
- **Licencia ambigua:** la licencia del repo no es estándar a ojos de GitHub y los prompts son de terceros; la retirada se pide por correo, lo que confirma que no son obra del recopilador.
- **Contenido:** un prompt de caricatura de famoso y algunos retratos de pareja íntimos (sin contenido explícito). Sin instalación, sin APIs, sin texto dirigido a agentes.
- Muy volátil: rotación diaria de los 60 prompts visibles.

## Notas

- `docs/FAQ.md` y `docs/CONTRIBUTING.md` solo explican la licencia y la vía de envío y retirada por correo.
