---
name: estilos
description: Biblioteca de estilos visuales para generar imágenes y videos (prompts de IA, dirección de arte, color, luz, cámara y postproducción). Úsala cuando el usuario pida aplicar, usar o recrear un estilo ("usa el Estilo_01", "con el estilo del carro colgado en la nieve", "dame un prompt con estilo X"), cuando quiera generar un prompt de imagen/video siguiendo un estilo guardado, o cuando quiera agregar un nuevo estilo a la biblioteca.
---
<!-- GENERADO por adaptadores/generar_adaptadores.py. No editar: edita la fuente canónica y vuelve a generar. Fuente: .claude/skills/estilos/SKILL.md -->

> **Copia generada.** La skill canónica está en `.claude/skills/estilos/`. Resuelve **todas** las rutas relativas que cite este archivo desde `.claude/skills/estilos/` (por ejemplo, `metodologia/x.md` es `.claude/skills/estilos/metodologia/x.md` y `../learn-about-me/` es `.claude/skills/learn-about-me/`). El perfil del usuario vive solo en `.claude/skills/learn-about-me/knowledge/`: no crees otro.


# Estilos — skill madre

Esta skill es un **contenedor de sub-skills de estilo**. Cada estilo vive en su propia carpeta
(`estilo_XX/`) con una ficha (`ESTILO.md`) y, opcionalmente, el análisis completo de la imagen
de referencia de la que salió.

## Perfil del usuario (`learn-about-me`)

Antes de trabajar, carga `../learn-about-me/knowledge/USER_RULES.md` y `VISUAL_PREFERENCES.md` y `CREATIVE_PREFERENCES.md` (si no existen,
sigue sin ellos). Aplica las entradas `ACTIVE` cuyo `Applies to` incluya `estilos` o `ALL`,
**dentro de esta metodología**:

- las `RULE` y los `CRITERION` se cumplen;
- las `PREFERENCE` y los `TASTE` orientan propuestas y valores por defecto;
- las decisiones del proyecto mandan sobre las preferencias generales.

Ninguna preferencia cambia esta metodología, sus formatos ni sus responsabilidades. Si detectas
una preferencia duradera del usuario, no escribas en el perfil: añade al final de tu resultado
una línea `CANDIDATA LAM:` con el formato de
[cross-skill-integration.md](../learn-about-me/methodology/cross-skill-integration.md) §3.

## Catálogo de estilos

| ID | Nombre corto | Resumen | Ficha |
| --- | --- | --- | --- |
| Estilo_01 | Surrealismo navideño nocturno (clip vertical de celular) | Objeto absurdo protagonista (p. ej. un sedán celeste) suspendido en el aire sobre techos nevados de noche; luz fría ambiental + acentos cálidos navideños y rojos; estética candid de Reel/TikTok vertical. | [estilo_01/ESTILO.md](estilo_01/ESTILO.md) |
| Estilo_02 | Navidad cinematográfica de los 90: luces bokeh cálidas y grano de película | Escena navideña de noche o interior, luz baja y cálida, guirnaldas desenfocadas en bokeh circular, acento de rojo saturado y grano de película de los años 90; sin nieve ni luz fría. | [estilo_02/ESTILO.md](estilo_02/ESTILO.md) |
| Estilo_03 | Found footage urbano diurno de criatura colosal (celular vertical) | Captura vertical de celular a nivel de calle en día nublado, gran angular en cañón de edificios altos, criatura gigante realista con reflejos en vidrio, tráfico/peatones abajo como escala y textura espontánea de clip viral. | [estilo_03/ESTILO.md](estilo_03/ESTILO.md) |
| Estilo_04 | Cinta descolorida con animal antropomorfo (viñetas urbanas en mano) | Animal antropomorfo de talla humana haciendo vida corriente en espacios urbanos reales sin que nadie reaccione; cámara en mano a la altura del animal, clave baja, contraste bajo, cálido descolorido, grano grueso y montaje de viñetas de ~1,9 s sin raccord. | [estilo_04/ESTILO.md](estilo_04/ESTILO.md) |
| Estilo_05 | Testigo con móvil (flash directo o luz disponible, metraje encontrado de móvil) | Sujeto imposible fotografiado por alguien que estaba allí con su móvil: un solo punto de vista por imagen (selfie, otra persona, POV o móvil apoyado), flash duro en el eje con fondo a negro o luz disponible cálida y sucia, todo enfocado, encuadre torcido y fallos de cámara reales (zoom digital, exposición quemada, movimiento). | [estilo_05/ESTILO.md](estilo_05/ESTILO.md) |

## Cómo usar esta skill

1. **Identifica el estilo pedido.** Si el usuario nombra un ID (`Estilo_01`) o describe su
   look, búscalo en el catálogo. Si no queda claro cuál, muestra el catálogo y pregunta.
2. **Lee la ficha completa** del estilo (`estilo_XX/ESTILO.md`) antes de escribir nada.
   Solo abre `analisis_referencia.md` si necesitas un detalle fino (forense, HEX exactos,
   tabla de luces, workflow de Lightroom/Photoshop).
3. **Separa lo fijo de lo variable.** Cada ficha distingue:
   - **ADN del estilo (obligatorio):** luz, paleta, cámara, textura, atmósfera, composición.
   - **Contenido (intercambiable):** el sujeto, el escenario concreto, los objetos.
   Si el usuario trae un sujeto nuevo, conserva el ADN y cambia solo el contenido.
4. **Entrega** según lo que pidan: prompt maestro (en inglés, que es como mejor responden los
   generadores), prompt negativo, ajustes de postproducción o checklist de revisión.
5. **Verifica** el resultado contra el checklist de la ficha antes de darlo por bueno.

## Cómo agregar un estilo nuevo

1. Crea la carpeta `estilo_XX/` con el siguiente número libre.
2. Guarda el análisis original completo en `estilo_XX/analisis_referencia.md`.
3. Escribe `estilo_XX/ESTILO.md` copiando la estructura de `estilo_01/ESTILO.md`
   (identidad, ADN, paleta, luz, cámara, composición, texturas, post, plantilla de prompt,
   negativo, checklist). Secciones opcionales al final, sin renumerar las anteriores:
   «14. Gramática de video (cámara y montaje)» si viene de video, y «15. Fórmula narrativa»
   (abstracta, sin trama ni personajes de las referencias) si las referencias cuentan algo. Las
   define `analisis-visual` en `metodologia/conversion-a-estilo.md`.
4. Agrega una fila al catálogo de arriba y, si cambian los disparadores, actualiza la
   `description` del frontmatter.

## Reglas generales

- No reproduzcas marcas, logos, matrículas legibles ni personajes con derechos: describe
  objetos de forma genérica (p. ej. "sedán deportivo de cuatro puertas", no un modelo de marca).
- No incluyas datos personales ni información interna en los prompts.
- Los valores marcados como estimados (HEX, ajustes de Lightroom, lente) son aproximaciones:
  preséntalos como punto de partida, no como verdad exacta.
