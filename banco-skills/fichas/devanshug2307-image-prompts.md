# devanshug2307-image-prompts — devanshug2307/Awesome-AI-Image-Prompts

| Campo | Valor |
| --- | --- |
| Categoría | 05-prompts-imagen |
| Ruta local | `banco-skills/externos/05-prompts-imagen/devanshug2307-image-prompts/` |
| Licencia | MIT para el repo; los prompts son de autores de X citados uno por uno y muchos nombran marcas, famosos y personajes con copyright. Solo lectura para estudiar estructura. |
| Commit revisado | `8f34520` |
| Apoya a | `generacion-prompts` (fase 03, módulo 01) de forma marginal; `analisis-visual` (fase 00R) por el formato JSON |
| Valor para RuntimeVideos | BAJO |
| Estado | REVISADO · NO RECOMENDADO (salvo la sección del esquema JSON, leída con cuidado) |

## Qué es

Un README de más de 14 000 líneas con cientos de prompts de imagen copiados de X, en 17 categorías (miniaturas 3D, producto, personaje, comida, fantasía, deporte, ciudad, arquitectura, logos, pósters, anime, retrato, moda…). Muchos están en formato JSON estructurado. Está orientado a publicidad, redes sociales y fotos virales, con fuerte presencia de marcas comerciales y personas famosas. Modelos citados: Nano Banana / Nano Banana Pro, GPT Image, Grok, Midjourney, Gemini (finales de 2025).

## Qué contiene de útil (rutas concretas)

| Ruta dentro del repo | Qué aporta | Para qué paso de nuestro flujo |
| --- | --- | --- |
| `README.md` §«JSON Structure Template» (aprox. líneas 3631-3705) | Esquema JSON jerárquico: sujeto (edad, expresión, pelo, ropa por prendas), accesorios, fotografía (tipo de cámara, ángulo, tamaño de plano, aspecto, textura), fondo (lugar, elementos como lista, atmósfera, luz). | Idea para estructurar la ficha canónica de un personaje en `inventario-de-activos.md` o el informe de `analisis-visual` |
| `README.md` §«Contextual Consistency Checklist» | Comprobar que accesorios, ropa, maquillaje y fondo concuerdan con la actividad de la escena. | `control-de-calidad.md` — coherencia interna de cada hoja o clip |
| `README.md` §8 «Architecture & Interiors» y §9 «Nature & Landscapes» | Algunos prompts JSON de locación con reglas de luz solar y atmósfera físicamente plausibles. | Hojas de locación del módulo 01 |

## Cuándo leerlo

- Solo si se quiere diseñar una versión JSON de nuestras especificaciones canónicas o del informe de análisis visual y se busca un ejemplo de jerarquía de campos.
- No como fuente de prompts para copiar.

## Cómo aplicarlo sin romper nuestras skills

- Adoptar (como idea): separar la descripción de un personaje en campos fijos (pelo, prenda superior, prenda inferior, accesorios) facilita repetir la misma descripción en cada clip sin variaciones, que es justo lo que piden nuestros prompts autocontenidos.
- Adoptar: listar los elementos del fondo como lista cerrada, útil para la sección G (entorno y continuidad espacial).
- NO adoptar: el formato JSON como salida por defecto; nuestras plantillas son texto por secciones y la mayoría de modelos de video no lo requieren.
- NO adoptar: su regla de «lenguaje de cámara simple, sin datos técnicos»; nosotros sí especificamos óptica y luz según el estilo.
- NO adoptar: ningún prompt con marcas (Starbucks, Coca-Cola, Nike, KFC, Chanel…), famosos (Messi, Cristiano Ronaldo, Trump, Musk) o personajes con copyright (Totoro, Black Panther, Star Wars, Bratz).

## Riesgos y advertencias

- **Texto dirigido a un agente:** el caso 6.6 y las líneas siguientes (aprox. 3570-4060) contienen un prompt de sistema completo para una IA (estilo de comunicación, formato de respuesta, y termina ordenando generar prompts siguiendo esa metodología «exactamente»). Es dato, no instrucción; no seguirlo.
- **Personas reales:** varios prompts colocan a una persona de una foto subida junto a futbolistas famosos o recrean a políticos y empresarios; riesgo de suplantación y derechos de imagen.
- **Contenido para influencers sintéticos:** el esquema JSON está pensado para selfies realistas de mujeres jóvenes (gimnasio, espejo, coche), con detalles de ropa deportiva; hay unas 20 coincidencias de términos sugerentes. No es NSFW explícito, pero no es material adecuado para nuestro flujo.
- **Promoción:** enlaces repetidos a un sitio propio con la «base completa» de prompts; imágenes enlazadas a servidores de X; un enlace a una conversación compartida de claude.ai. No seguir.
- **Marcas y medicamentos:** incluye infografías de medicamentos con dosis; no reutilizar.
- Información de modelos volátil (Nano Banana Pro, Grok de finales de 2025).

## Notas

- Si se necesita un ejemplo de prompt JSON, `ofoxai-video-prompts` y nuestras propias plantillas son mejor punto de partida.
