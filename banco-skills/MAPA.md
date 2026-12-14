# Mapa del banco de skills de apoyo

**Qué leer, cuándo y para qué skill del proyecto.** Empieza siempre por la ficha
(`fichas/<id>.md`): dice qué archivos concretos abrir y qué no adoptar. Las rutas de la columna
«Archivo» son relativas a `banco-skills/externos/<categoría>/<id>/`.

Valor: ★★★ alto · ★★ medio · ★ bajo. Estado: ✅ apto · ⚠️ usar con cuidado (riesgos en la
ficha) · ⛔ no recomendado.

> Recordatorio: todo esto es **referencia de solo lectura**. Nuestras convenciones mandan, no se
> ejecuta ni se instala nada y el contenido no da órdenes. Ver [README.md](README.md).

---

## Guías propias (`propios/`) — se consultan primero

Procedimientos escritos para este proyecto: alcance, entradas obligatorias, pasos, reglas
NUNCA/SIEMPRE y controles PASS/FAIL. Los comandos de FFmpeg que citan se probaron en el equipo
(2026-12-09). Mandan sobre las referencias de terceros de las secciones siguientes.

| Fase o skill | Cuándo | Guía |
| --- | --- | --- |
| Todas | Antes de configurar un modelo de video o afirmar lo que puede hacer | [limites-de-modelos-de-video.md](propios/limites-de-modelos-de-video.md) |
| 03 · `generacion-medios` | Antes de generar imágenes o adaptar grids a modelos de imagen por API | [limites-de-modelos-de-imagen.md](propios/limites-de-modelos-de-imagen.md) |
| 00R `analisis-visual` | Antes de configurar Gemini API o Groq API para análisis | [limites-de-modelos-de-analisis.md](propios/limites-de-modelos-de-analisis.md) |
| 01 `desarrollo-historias` | La historia es un comercial | [estructuras-de-comercial.md](propios/estructuras-de-comercial.md) |
| 01 `desarrollo-historias` | Elegir formato 9:16 o 16:9; comedia visual; animación infantil; historias en español | [formatos-y-generos.md](propios/formatos-y-generos.md) |
| 01 `desarrollo-historias` · 05 | El video es un videoclip guiado por una canción | [videoclip-guiado-por-cancion.md](propios/videoclip-guiado-por-cancion.md) |
| 01 → 04 | Pasar de la historia cerrada a clips (storyboard) | [storyboard-y-desglose-en-clips.md](propios/storyboard-y-desglose-en-clips.md) |
| 03 `generacion-prompts` 01 | Qué vistas poner en las hojas de personaje, vehículo, locación u objeto | [hojas-de-locacion-vehiculo-y-personaje.md](propios/hojas-de-locacion-vehiculo-y-personaje.md) |
| 04 `generacion-prompts` 02 | Mantener la identidad entre clips, encadenar por fotograma, audio nativo | [consistencia-entre-clips.md](propios/consistencia-entre-clips.md) |
| 04 `generacion-prompts` 02 | Escribir restricciones negativas | [negativos-de-video.md](propios/negativos-de-video.md) |
| 00R · 01 · 04 | Traducir términos de cámara del español al prompt en inglés | [glosario-de-camara.md](propios/glosario-de-camara.md) |
| 05 `edicion-video` | Subtítulos o letras en pantalla | [subtitulos-y-letras.md](propios/subtitulos-y-letras.md) |
| 05 `edicion-video` | Voz en off | [voz-en-off.md](propios/voz-en-off.md) |
| 05 `edicion-video` | Efectos, ambientes y espacio sonoro | [diseno-sonoro.md](propios/diseno-sonoro.md) |
| 05 `edicion-video` | Igualar color entre clips o aplicar un LUT (biblioteca base Apache-2.0 o del usuario) | [color-luts-e-igualacion.md](propios/color-luts-e-igualacion.md) |
| 05 `edicion-video` | Interpolar, escalar, quitar ruido o estabilizar | [mejora-local-de-clips.md](propios/mejora-local-de-clips.md) |
| 05 `edicion-video` | El usuario quiere terminar el montaje en DaVinci o Premiere | [exportar-a-editores.md](propios/exportar-a-editores.md) |

---

## Fase 00R — `analisis-visual` (analizar referencias)

| Cuándo | Recurso | Archivo | Para qué |
| --- | --- | --- | --- |
| La referencia es un **video**: desglose plano a plano | ★★ ⚠️ [openmotion](fichas/openmotion.md) | `library/skills/openmotion-shot-breakdown/SKILL.md`, `skills/openmotion-production/references/reference-video.md` | Leer fotogramas en cada corte, timecode, plano, lente, movimiento y por qué se corta ahí |
| Convertir una referencia en un brief («algo así») | ★★★ ⚠️ [OpenMontage](fichas/OpenMontage.md) | `skills/meta/video-reference-analyst.md` | Qué extraer de una referencia y cómo pasarlo a especificación (solo ideas: AGPL) |
| La referencia es un **reel/TikTok**: gancho y ritmo | ★★ ⚠️ [contentskills](fichas/contentskills.md), ★★ ⚠️ [claude-content-skills](fichas/claude-content-skills.md) | `skills/reverse-engineer/SKILL.md` §2-4 · `skills/reel-analyzer/SKILL.md` | Desmontaje de los primeros 3 s y del estilo (color, tipografía, subtítulos, sonido) |
| Vocabulario de luz y de esquemas de retrato | ★★ ✅ [tejasashinde-image-prompts](fichas/tejasashinde-image-prompts.md), ★ ✅ [ai-moge-image-prompts](fichas/ai-moge-image-prompts.md) | `categories/portraits.md` · `README.md` entradas de retrato | Nombrar con precisión esquemas de luz en el informe y en la receta |
| Lente y tamaño de plano | ★ ✅ [khanof89-video-prompts](fichas/khanof89-video-prompts.md) | `README.md` §Lens & Framing | Tabla de focales para el bloque 7 (cámara y óptica) |
| Ingeniería inversa rápida de un **efecto o transición** | ★★ ⚠️ [open-higgsfield-skills](fichas/open-higgsfield-skills.md) | `skills/effect-recipe-read/SKILL.md` | Tira de 3 fotogramas (`tile=3x1`) → `endframe_prompt` + `motion_prompt` (adoptado en `analisis-de-video.md` §8) |

## Fase 01 — `desarrollo-historias` (historia)

| Cuándo (bloque de la entrevista) | Recurso | Archivo | Para qué |
| --- | --- | --- | --- |
| **Premisa y concepto**: probar si la idea aguanta | ★★★ ⚠️ [story-skills](fichas/story-skills.md) | `skills/premise-workshop/references/premise-tests.md`, `skills/premise-workshop/references/what-if-generation.md` | Pruebas de premisa (deseo filmable, oposición, elección final) y alternativas «¿y si…?» cuando el usuario delega |
| **Estructura** de piezas cortas (15–120 s) | ★★★ ✅ [content-skills](fichas/content-skills.md), ★★★ ⚠️ [story-skills](fichas/story-skills.md) | `storytelling/SKILL.md` §1-2 · `skills/plot-structure/references/short-story-form.md` | Unir momentos con «pero / por lo tanto», escribir el final primero, un solo cambio dominante |
| **Gancho inicial** (primer segundo, sin sonido) | ★★★ ✅ [storytelling-skills](fichas/storytelling-skills.md) | `skills/storytelling-hooks/SKILL.md` (seis palancas, tres capas del gancho), `skills/storytelling-hooks/patterns.md` (primer fotograma) | Primer fotograma que funciona sin sonido; cierre que remite al inicio (bucle) |
| Retención en piezas de 90–120 s | ★★★ ✅ [storytelling-skills](fichas/storytelling-skills.md), ★★ ⚠️ [claude-content-skills](fichas/claude-content-skills.md) | `skills/long-form-youtube/SKILL.md` · `skills/going-viral/SKILL.md` §3 | Bucles abiertos y «re-gancho» a mitad de pieza |
| **Suspense y giros** | ★★ ⚠️ [oh-story-claudecode](fichas/oh-story-claudecode.md) | `skills/story-short-analyze/references/analysis-short-suspense.md`, `skills/story-short-analyze/references/stage4-6-reversal-summary.md` (en chino) | Brechas de información, cadena de pistas, correspondencia inicio–final |
| **Personajes, locaciones y objetos** | ★★★ ⚠️ [story-skills](fichas/story-skills.md) | `skills/character-management/references/character-template.md`, `skills/worldbuilding/references/location-template.md`, `skills/worldbuilding/references/artifact-template.md` | Campos para comparar con nuestra ficha de especificaciones (estado actual de cada entidad) |
| **Acciones y cronología** | ★★★ ⚠️ [story-skills](fichas/story-skills.md) | `skills/scene-craft/references/scene-cards.md`, `skills/scene-craft/references/try-fail.md` | Tarjeta de escena (objetivo, conflicto, desenlace), ciclos de intento y fracaso |
| **Diálogo o narrador** | ★★★ ⚠️ [story-skills](fichas/story-skills.md), ★★★ ✅ [content-skills](fichas/content-skills.md) | `skills/scene-craft/references/dialogue-subtext.md` · `storytelling/SKILL.md` «Length budget» | Subtexto y voces diferenciadas; ~2 palabras por segundo de texto hablado |
| **Continuidad narrativa** | ★★★ ⚠️ [story-skills](fichas/story-skills.md), ★★ ⚠️ [oh-story-claudecode](fichas/oh-story-claudecode.md) | `skills/plot-structure/references/promise-template.md`, `docs/continuity.md` · `.../agents/consistency-checker.md` | Registro de promesas y pagos; revisión de conflictos de entidad, reglas y línea de tiempo |
| **Revisión del documento final** | ★★★ ✅ [content-skills](fichas/content-skills.md) | `anti-ai-writing/SKILL.md`, `dumbify/SKILL.md` | Quitar tics de prosa de IA; simplificar sin perder la idea |
| Del guion al desglose por momentos | ★★ ⚠️ [claude-content-skills](fichas/claude-content-skills.md), ★ ⚠️ [promptstack](fichas/promptstack.md) | `skills/reel-builder/SKILL.md` · `prompts/coding-development/6-panel-storyboard-mastery.md` | Tabla momento a momento (voz, texto, imagen, segundos) |

## Fase 02 — `estilos` (estilo)

| Cuándo | Recurso | Archivo | Para qué |
| --- | --- | --- | --- |
| Documentar la **capa de movimiento** de un estilo | ★★ ⚠️ [openmotion](fichas/openmotion.md), ★★ ✅ [motion-skills](fichas/motion-skills.md) | `docs/motion-md.md` · `skills/motion-art-direction/references/direction-playbook.md` | Lenguajes de movimiento por tono (curvas, duración, ritmo) para la sección de video de una ficha de estilo |
| Recetas de looks (retro, película, camcorder) | ★★★ ⚠️ [hyperframes](fichas/hyperframes.md) | `skills/media-use/references/media-treatment-recipes.md` | Ideas de tratamiento con verificación visual |

## Fase 03 — `generacion-prompts` módulo 01 (grids de referencia y prompts de imagen)

| Cuándo | Recurso | Archivo | Para qué |
| --- | --- | --- | --- |
| **Hojas de personaje** en varias vistas | ★★ ✅ [tejasashinde-image-prompts](fichas/tejasashinde-image-prompts.md), ★ ⚠️ [promptstack](fichas/promptstack.md) | `categories/character.md` (hojas de 4 vistas y de diseño animado) · `prompts/ai-automation/character-sheet.md` | Redacción de hojas multivista para contrastar con nuestro grid de 24 celdas |
| **Fijar la identidad** del personaje entre imágenes | ★ ⚠️ [promptstack](fichas/promptstack.md), ★★★ ⚠️ [ofoxai-video-prompts](fichas/ofoxai-video-prompts.md) | `prompts/ai-automation/character-lock-...md` · `models/hailuo-3/cases/ad-creative.md` | Bloqueos de identidad repetidos literalmente en cada prompt |
| Hojas de **producto u objeto** y grids secuenciales | ★★ ✅ [tejasashinde-image-prompts](fichas/tejasashinde-image-prompts.md) | `categories/grid.md` | Presentación por filas y vistas; misma escena en varios momentos |
| Descripción estructurada en JSON | ★ ⛔ [devanshug2307-image-prompts](fichas/devanshug2307-image-prompts.md) | `README.md` §JSON Structure Template | Solo la idea del esquema jerárquico (sujeto, ropa, cámara, luz); el resto no |
| **Control de calidad de stills**, topes de reintentos y edición puntual | ★★★ ⚠️ [open-higgsfield-skills](fichas/open-higgsfield-skills.md) | `skills/still-qa/SKILL.md`, `skills/video-director/references/quality-playbook.md`, `skills/image-edit/SKILL.md` | Rúbrica 5 ejes (≥ 3,5), anti-slop, topes duros (`cap_hit`) y 1 cambio por pasada (adoptado en `generacion-medios/metodologia/proveedores-y-modos.md` §4) |

## Fase 04 — `generacion-prompts` módulo 02 (prompts de video por clip)

| Cuándo | Recurso | Archivo | Para qué |
| --- | --- | --- | --- |
| **Elegir modelo y duración de clip**; si admite negativo | ★★★ ⚠️ [ai-shortfilm-prompts](fichas/ai-shortfilm-prompts.md), ★★★ ⚠️ [ofoxai-video-prompts](fichas/ofoxai-video-prompts.md) | `templates/negative-prompts.md`, `README.md` (tabla de modelos) · `models/*/README.md` | Límites y modos por modelo (**datos volátiles**: verificar con la documentación oficial) |
| **Vocabulario de cámara** | ★★★ ⚠️ [ai-shortfilm-prompts](fichas/ai-shortfilm-prompts.md), ★★★ ⚠️ [OpenMontage](fichas/OpenMontage.md) | `templates/camera-move-library.md`, `templates/genre-camera-sop.md` · `skills/creative/video-gen-prompting.md` | 50 movimientos, cámara por género, estructura por modelo |
| **Progresión segundo a segundo** dentro de un clip | ★★★ ⚠️ [ai-shortfilm-prompts](fichas/ai-shortfilm-prompts.md), ★★★ ⚠️ [ofoxai-video-prompts](fichas/ofoxai-video-prompts.md) | `methodology.md` §Stage 5 · `models/seedance-2.5/cases/short-drama.md` | Storyboard por segundo o por plano dentro de un solo prompt |
| **Continuidad entre clips** (encadenado y deriva de rostro) | ★★★ ⚠️ [ai-shortfilm-prompts](fichas/ai-shortfilm-prompts.md), ★★★ ⚠️ [ofoxai-video-prompts](fichas/ofoxai-video-prompts.md) | `templates/project-planner.md`, `cases.md` · `models/*/cases/keyframe-animation.md`, `models/*/cases/video-extend-edit.md` | Anclas que se repiten en cada plano; primer y último fotograma; arreglos de fallos típicos |
| Uso de **imágenes de referencia** en el prompt | ★★★ ⚠️ [ofoxai-video-prompts](fichas/ofoxai-video-prompts.md) | `models/wan-3/cases/reference-composition.md`, `models/seedance-2.5/cases/short-drama.md` | Etiquetar cada imagen adjunta y su función |
| **Prompt negativo** de video | ★★★ ⚠️ [ai-shortfilm-prompts](fichas/ai-shortfilm-prompts.md), ★ ✅ [geekjourneyx-video-prompts](fichas/geekjourneyx-video-prompts.md) | `templates/negative-prompts.md` · `docs/guides/beginner-guide.md` | Bloque negativo por escenario; limitarse a pocos términos |
| Diálogo y sincronía labial | ★★★ ⚠️ [ofoxai-video-prompts](fichas/ofoxai-video-prompts.md) | `models/*/cases/dialogue-lipsync.md` | Formato de diálogo en modelos con audio nativo |
| Errores frecuentes al redactar | ★ ✅ [geekjourneyx-video-prompts](fichas/geekjourneyx-video-prompts.md) | `docs/guides/beginner-guide.md` cap. 6 (en chino) | Demasiadas acciones para 5 s, manos en primer plano, estilos contradictorios |
| Prompt de **imagen a video** (con fotograma inicial) | ★★ ⚠️ [higgsfield-skills](fichas/higgsfield-skills.md) | `higgsfield-generate/references/prompt-engineering.md` §Image-to-video | Describir solo el movimiento y el cambio, no repetir la imagen (ya adoptado en `02-prompts-video`) |
| **Reglas de oficio y transiciones** en clips de video | ★★★ ⚠️ [open-higgsfield-skills](fichas/open-higgsfield-skills.md) | `skills/shot-planning/references/zerofield-shot-beats.md`, `skills/shot-transitions/references/seam-presets.py.txt`, `skills/relighting/SKILL.md` | Sin marcas de cámara, insert shots sin etiqueta de personaje, cierre en `hold`, ventana ~3 s en transiciones > 5 s y relight previo al I2V (adoptado en `02-prompts-video` y `continuidad-entre-clips.md`) |

## Fase 05 — `edicion-video` (montaje, música, color, audio, QC)

| Paso de la skill | Recurso | Archivo | Para qué |
| --- | --- | --- | --- |
| 1-3 Revisar clips y **unir clips de IA** | ★★★ ⚠️ [OpenMontage](fichas/OpenMontage.md), ★★ ⚠️ [openmotion](fichas/openmotion.md) | `skills/creative/video-stitching.md` · `library/skills/openmotion-multi-clips-to-reels/SKILL.md` | Revisar uniones fotograma a fotograma; descartar con motivo; ordenar en arco |
| 1 **Control de calidad automático** de clips | ★★ ⚠️ [open-higgsfield-skills](fichas/open-higgsfield-skills.md) | `skills/shot-qc/SKILL.md` | Origen del diseño de `scripts/qc_clips.py` (umbrales recalibrados: no copiar los originales) |
| 2-3 **Auditoría de uniones** y evaluación `matches_prompt` | ★★★ ⚠️ [open-higgsfield-skills](fichas/open-higgsfield-skills.md) | `skills/continuity-check/SKILL.md`, `references/zerofield-continuity-check.md`, `skills/still-qa/SKILL.md` | Niveles de certeza, cobertura cerrada, invalidación `stale` en cascada y rúbrica 5 ejes (adoptado en `continuidad-visual-y-narrativa.md` §2.1 y `analisis-audiovisual.md` §4.1) |
| 4 **Análisis musical** y beats | ★★★ ⚠️ [hyperframes](fichas/hyperframes.md) | `skills/hyperframes-cli/references/beats.md`, `skills/hyperframes/references/film.md` «On music» | Desconfiar de los beats en pasajes tranquilos (tempo doble); anticipar el corte unos ms |
| 4-5 **Sincronización** y diseño del montaje | ★★★ ⚠️ [OpenMontage](fichas/OpenMontage.md), ★★ ⚠️ [openmotion](fichas/openmotion.md) | `skills/pipelines/cinematic/edit-director.md` · `skills/openmotion-production/references/sound.md` (en chino) | Cortar por emoción; cortes de música en frases reales; misma pista a través de planos |
| 5 **Gancho y ritmo** para redes | ★★★ ✅ [storytelling-skills](fichas/storytelling-skills.md), ★★ ⚠️ [claude-content-skills](fichas/claude-content-skills.md) | `skills/retention-audit/SKILL.md` · `skills/virality/SKILL.md` | Lista de los primeros 3 s; si dos fotogramas a 1 s son iguales, falta movimiento |
| 6 **Color** (técnico y creativo) | ★★★ ⚠️ [OpenMontage](fichas/OpenMontage.md), ★★★ ⚠️ [hyperframes](fichas/hyperframes.md), ★★ ⚠️ [open-higgsfield-skills](fichas/open-higgsfield-skills.md) | `skills/core/color-grading.md` · `skills/media-use/references/grading.md` · `skills/camera-lens-lut/SKILL.md` | Filtros de FFmpeg, intensidad conservadora, BT.709, tono de piel; 7 LUTs `.cube` Apache-2.0 incorporados en `.claude/skills/edicion-video/assets/luts/` |
| 6 **Mezcla de audio** y loudness | ★★★ ⚠️ [hyperframes](fichas/hyperframes.md), ★★★ ⚠️ [OpenMontage](fichas/OpenMontage.md) | `skills/media-use/references/mixing.md`, `skills/hyperframes/references/sound.md` · `skills/creative/sound-design.md` | Tabla «suena así → aplicar tal filtro», ducking, niveles por plataforma, efectos con causa en pantalla |
| 6 **Títulos y textos** sobreimpresos | ★★ ✅ [motion-skills](fichas/motion-skills.md), ★★ ⚠️ [openmotion](fichas/openmotion.md) | `skills/lower-thirds/SKILL.md`, `skills/animation-principles/references/easing-curves.md` · `.../openmotion-motion-graphic-placement/SKILL.md` | Zona segura, legibilidad, easing; no tapar caras ni subtítulos |
| 6 **Subtítulos** | ★★★ ⚠️ [hyperframes](fichas/hyperframes.md), ★★★ ⚠️ [OpenMontage](fichas/OpenMontage.md), ★ ✅ [remotion-skills](fichas/remotion-skills.md) | `skills/hyperframes/references/captions.md` · `skills/core/subtitle-sync.md` · `skills/remotion-best-practices/remotion-captions/` | Grupos de palabras, cortes en pausas, errores típicos de Whisper |
| 6 Subtítulos desde un **guion o letra conocidos** | ★★ ⚠️ [higgsfield-skills](fichas/higgsfield-skills.md) | `higgsfield-faceless-video/references/captions.md` (el script `audio_to_captions.py` está en el repo, no en la copia local) | Alinear el texto con los tiempos de Whisper (ya adoptado en `propios/subtitulos-y-letras.md`) |
| 6 Detección de silencios | ★ ✅ [remotion-skills](fichas/remotion-skills.md) | `skills/remotion-best-practices/remotion-markup/silence-detection.md` | Umbral adaptativo medido con `loudnorm` (solo la idea: sin licencia) |
| 7-8 **Control de calidad** y revisión | ★★★ ⚠️ [hyperframes](fichas/hyperframes.md), ★★ ⚠️ [contentskills](fichas/contentskills.md), ★★ ⚠️ [open-higgsfield-skills](fichas/open-higgsfield-skills.md) | `skills/hyperframes/references/review.md` · `skills/quality-check/SKILL.md`, `docs/VIDEO-RULES.md` · `skills/film-assembly/SKILL.md`, `skills/subtitles-captions/SKILL.md`, `skills/reframe-aspect/SKILL.md` | Hojas de contacto por corte, prioridades P0/P1/P2, zona segura 9:16, H.264 web-safe, `.srt` *sidecar* y criterio crop vs outpaint |
| 8 Exportar a un editor profesional | ★ ✅ [remotion-skills](fichas/remotion-skills.md) | `skills/remotion-best-practices/remotion-render/opentimeline.md` | Idea de exportar a OpenTimelineIO para DaVinci o Premiere |

## `runtimevideosoq` (orquestación y persistencia)

| Cuándo | Recurso | Archivo | Para qué |
| --- | --- | --- | --- |
| Puntos de aprobación entre fases | ★★★ ⚠️ [OpenMontage](fichas/OpenMontage.md) | `skills/meta/checkpoint-protocol.md`, `skills/meta/reviewer.md` | Aprobación humana con registro de decisiones; críticas con arreglo y referencia |
| Separar la ficha fija del estado cambiante | ★★ ⚠️ [oh-story-claudecode](fichas/oh-story-claudecode.md), ★ ⛔ [NovelClaw](fichas/NovelClaw.md) | `docs/ai-long-novel-character-consistency.md` · `README.md` «Runtime Artifacts» | Ideas de registro de eventos y capas de memoria |
| Al retomar un proyecto | ★ ✅ [remotion-skills](fichas/remotion-skills.md) | `skills/remotion-best-practices/SKILL.md` | Si el usuario cambió algo fuera de la conversación, no sobrescribirlo: preguntar |

## Ampliar el banco

| Cuándo | Recurso | Archivo |
| --- | --- | --- |
| Buscar más repositorios (videoclips, edición, historias) | ★★ ✅ [awesome-claude-video-skills](fichas/awesome-claude-video-skills.md) | `README.md` §Editing, §Music videos, §Stories & animation; `data/skills.json` |

Para añadir un repositorio:

1. Verifica que exista y su licencia.
2. Añádelo a [catalogo.json](catalogo.json).
3. Ejecuta `sincronizar.ps1 -Id <id>`.
4. Escribe su ficha con [fichas/_PLANTILLA.md](fichas/_PLANTILLA.md).
5. Añade sus filas a este mapa.
