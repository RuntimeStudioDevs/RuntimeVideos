---
name: analisis-visual
description: Analiza al máximo detalle una imagen o un video de referencia para hacer ingeniería inversa de su estilo. Describe qué contiene (sujetos, objetos, entorno, época, momento del día, clima) y cómo está construido (composición, cámara, óptica, luz, sombras, reflejos, color, temperatura, tonalidad, formas, texturas, nitidez, grano, edición y atmósfera). Separa lo observado de lo inferido, mide con FFmpeg lo que se puede medir y entrega recetas completas para recrearlo: prompt de imagen y video, receta de color (Lightroom y FFmpeg), esquema de luz y cámara, y checklist. También genera un prompt listo para analizar la referencia con otra IA (Gemini) y cruza ambos resultados. Puede convertir el análisis en un estilo nuevo de la biblioteca `estilos`. Úsala cuando el usuario quiera sacar el estilo de una foto o un video, por ejemplo "analiza esta imagen", "quiero el estilo de este video", "cómo está hecha esta foto", "dame todo lo que ves en esta imagen", "quiero recrear este look", "crea un estilo a partir de esta referencia", o "dame un prompt para que Gemini analice esta imagen". RuntimeVideosOq la coordina como la fase 0 opcional de un proyecto.
---
<!-- GENERADO por adaptadores/generar_adaptadores.py. No editar: edita la fuente canónica y vuelve a generar. Fuente: .claude/skills/analisis-visual/SKILL.md -->

> **Copia generada.** La skill canónica está en `.claude/skills/analisis-visual/`. Resuelve **todas** las rutas relativas que cite este archivo desde `.claude/skills/analisis-visual/` (por ejemplo, `metodologia/x.md` es `.claude/skills/analisis-visual/metodologia/x.md` y `../learn-about-me/` es `.claude/skills/learn-about-me/`). El perfil del usuario vive solo en `.claude/skills/learn-about-me/knowledge/`: no crees otro.


# Análisis visual de referencias

Ingeniería inversa completa de una imagen o un video de referencia: **qué hay** en la escena y
**cómo se hizo** (captura, luz, color y edición). Además entrega **cómo recrearlo**.

El resultado sirve para tres cosas:

1. Entender la referencia por completo.
2. Recrear su estilo con IA o con cámara.
3. Guardarlo como un **estilo nuevo** de la biblioteca (`estilos/estilo_XX/`) que el resto del
   sistema RuntimeVideos pueda aplicar a otras historias.

## Perfil del usuario (`learn-about-me`)

Antes de trabajar, carga `../learn-about-me/knowledge/USER_RULES.md` y `VISUAL_PREFERENCES.md` (si no existen,
sigue sin ellos). Aplica las entradas `ACTIVE` cuyo `Applies to` incluya `analisis-visual` o `ALL`,
**dentro de esta metodología**:

- las `RULE` y los `CRITERION` se cumplen;
- las `PREFERENCE` y los `TASTE` orientan propuestas y valores por defecto;
- las decisiones del proyecto mandan sobre las preferencias generales.

Ninguna preferencia cambia esta metodología, sus formatos ni sus responsabilidades. Si detectas
una preferencia duradera del usuario, no escribas en el perfil: añade al final de tu resultado
una línea `CANDIDATA LAM:` con el formato de
[cross-skill-integration.md](../learn-about-me/methodology/cross-skill-integration.md) §3.

## Documentación (carga solo lo que necesites)

| Archivo | Cuándo leerlo |
| --- | --- |
| [metodologia/preparacion-de-referencias.md](metodologia/preparacion-de-referencias.md) | Siempre, al recibir la referencia |
| [metodologia/mediciones-tecnicas.md](metodologia/mediciones-tecnicas.md) | Antes de analizar: medidas objetivas con FFmpeg |
| [metodologia/analisis-de-imagen.md](metodologia/analisis-de-imagen.md) | Protocolo de análisis (imágenes y fotogramas clave) |
| [metodologia/analisis-de-video.md](metodologia/analisis-de-video.md) | Si la referencia es un video |
| [metodologia/recetas-de-recreacion.md](metodologia/recetas-de-recreacion.md) | Para redactar prompts, receta de color, luz y cámara |
| [metodologia/analisis-con-ia-externa.md](metodologia/analisis-con-ia-externa.md) | Para generar el prompt externo y cruzar los resultados |
| [metodologia/conversion-a-estilo.md](metodologia/conversion-a-estilo.md) | Si el usuario quiere guardar el resultado como estilo |
| [plantillas/informe-analisis.md](plantillas/informe-analisis.md) | Estructura del informe completo |
| [plantillas/prompt-analisis-externo.md](plantillas/prompt-analisis-externo.md) | Prompts listos para Gemini u otra IA (imagen y video) |
| [esquemas/visual-analysis.schema.json](esquemas/visual-analysis.schema.json) | Registro estructurado del análisis |
| [scripts/medir_referencia.py](scripts/medir_referencia.py) | Medición automática (FFmpeg y la biblioteca estándar de Python) |

## Modos de trabajo

| Modo | Qué hace |
| --- | --- |
| **COMPLETO** (por defecto) | Claude analiza la referencia, genera el prompt externo y, si el usuario trae la respuesta de la otra IA, cruza ambos análisis |
| **SOLO CLAUDE** | Solo el análisis directo |
| **SOLO PROMPT** | Solo entrega el prompt para otra IA (por ejemplo, para un video que Claude no puede ver de forma nativa) |

## Flujo

1. **Recibir y preparar** ([preparacion-de-referencias.md](metodologia/preparacion-de-referencias.md)):
   - Registra cada referencia con un ID `VREF_###` y su origen.
   - Revisa la privacidad y los derechos de uso.
   - Si es un video, extrae los fotogramas clave.
   - Nunca modifiques el archivo original.
2. **Medir** ([mediciones-tecnicas.md](metodologia/mediciones-tecnicas.md)): ejecuta
   `scripts/medir_referencia.py` para obtener resolución, aspecto, luminancia por zonas, paleta
   dominante, saturación y temperatura estimada.
3. **Mirar.** Abre la imagen o cada fotograma clave con la herramienta de lectura de imágenes.
   **Sin ver la imagen no hay análisis**: no describas algo que no viste.
4. **Analizar** con el protocolo de 18 bloques de
   [analisis-de-imagen.md](metodologia/analisis-de-imagen.md). Si es un video, añade
   [analisis-de-video.md](metodologia/analisis-de-video.md).
5. **Separar el ADN del contenido:** qué hace que el estilo sea ese estilo (fijo) y qué es solo
   el tema de esta referencia (intercambiable).
6. **Recetas de recreación** ([recetas-de-recreacion.md](metodologia/recetas-de-recreacion.md)):
   - Prompt maestro y negativo para imagen.
   - Prompt para video.
   - Receta de color (Lightroom/Camera Raw y FFmpeg).
   - Esquema de luz y de cámara.
   - Checklist de verificación.
7. **Prompt externo** ([analisis-con-ia-externa.md](metodologia/analisis-con-ia-externa.md)):
   entrega el prompt para Gemini. Si el usuario pega la respuesta, **cruza** ambos análisis:
   coincidencias, discrepancias y cuál tiene más evidencia.
8. **Entregar:** guarda el informe y el JSON, y pregunta si se guarda como estilo nuevo
   ([conversion-a-estilo.md](metodologia/conversion-a-estilo.md)).

## Dónde se guarda

- **Dentro de un proyecto** (coordinado por RuntimeVideosOq):

  ```
  runtimeVideosProjects/rtvp_<slug>/00_referencia/
  ├── originales/              (copias de las referencias; nunca se editan)
  ├── fotogramas/VREF_###/     (fotogramas extraídos de videos)
  ├── mediciones/VREF_###.json (salida del script)
  ├── analisis_VREF_###.md     (informe completo)
  ├── analisis.json            (document_type: visual_analysis)
  ├── prompt_externo.md        (prompt entregado para otra IA)
  └── analisis_externo.md      (respuesta de la otra IA, si el usuario la aporta)
  ```

- **Fuera de un proyecto:** en `analisis_referencias/<slug>/` en la raíz del repositorio, con la
  misma estructura.
- **Como estilo:** `.claude/skills/estilos/estilo_XX/`, con su `ESTILO.md` y su
  `analisis_referencia.md`, siguiendo el procedimiento propio de la skill `estilos`.

## Reglas estrictas

- **Observado frente a inferido.** Cada afirmación lleva su nivel:
  - `[OBS]`: se ve en la imagen.
  - `[MED]`: medido con el script.
  - `[INF]`: deducción razonada, con su indicio.
  - `[EST]`: estimación numérica (lente, HEX, ajustes).
- **Nada de vaguedades.** Prohibido decir «bonita», «buena luz» o «colores lindos» sin explicar
  exactamente cómo se ven y por qué funcionan.
- **Lo que no se distingue se dice:** baja resolución, desenfoque, recorte u oclusión.
- **Valores aproximados:** los HEX, la temperatura en kelvin, la lente y los ajustes de
  Lightroom son estimaciones y se presentan como punto de partida.
- **Sin marcas ni personas reales en los prompts de recreación.** Describe los objetos de forma
  genérica (sin logos, matrículas ni modelos de marca) y no identifiques a personas reales. Si
  aparece una persona, describe su apariencia visual sin intentar decir quién es.
- **Privacidad (política corporativa):** antes de enviar una referencia a una IA externa,
  recuerda al usuario:
  - usar solo la cuenta corporativa aprobada;
  - no subir imágenes con datos de clientes, personas identificables, documentos o información
    interna sin anonimizarlos (recorte o desenfoque).
- **Derechos:** analizar una referencia para aprender su estilo está permitido. Copiar la obra
  (mismos personajes, mismo encuadre exacto o elementos con derechos) no lo está: el estilo nuevo
  guarda el **ADN visual**, no el contenido protegido.
- **No modifiques las demás skills.** La única escritura en `estilos` es la que su propio
  procedimiento permite (carpeta `estilo_XX/` y una fila en su catálogo), y **solo con
  confirmación del usuario**.
- **No instales nada sin autorización.** El script solo necesita FFmpeg y Python estándar.

## Entrega al usuario

Muestra un resumen:

- Fórmula visual en 5–7 puntos.
- ADN del estilo.
- Paleta con HEX.
- Esquema de luz en una línea.
- Prompt maestro.

Indica también la ruta del informe completo. El informe entero no se pega en el chat salvo que el
usuario lo pida.
