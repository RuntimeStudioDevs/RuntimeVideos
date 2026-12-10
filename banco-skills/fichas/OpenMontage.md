# OpenMontage — OpenMontageInc/OpenMontage

| Campo | Valor |
| --- | --- |
| Categoría | 01-edicion-y-motion |
| Ruta local | `banco-skills/externos/01-edicion-y-motion/OpenMontage/` |
| Licencia | AGPL-3.0: se puede leer y tomar ideas expresadas con nuestras palabras. Copiar texto o código obliga a licenciar la obra derivada bajo AGPL (y a ofrecer el código si se usa por red). No copiar literalmente. |
| Commit revisado | `d56b9ab` |
| Apoya a | `edicion-video` (fase 05); secundario `generacion-prompts` (fases 03-04), `analisis-visual` (00R) y `runtimevideosoq` |
| Valor para RuntimeVideos | ALTO |
| Estado | REVISADO · USAR CON CUIDADO |

## Qué es

Sistema de producción de video dirigido por agentes, con pipelines por género (cinemático,
documental, explainer, talking-head, doblaje…) definidos en YAML, «directores» por etapa
(idea, guion, escena, assets, edición, composición, publicación), esquemas JSON de artefactos
y un revisor que actúa como puerta de calidad. Se parece mucho a la arquitectura de
RuntimeVideos, por lo que es útil como contraste. Trae dos capas de skills: las propias
(`skills/`, 158 archivos `.md`) y 92 `SKILL.md` genéricas de terceros en `.agents/skills/`.

## Qué contiene de útil (rutas concretas)

| Ruta dentro del repo | Qué aporta | Para qué paso de nuestro flujo |
| --- | --- | --- |
| `skills/core/color-grading.md` | Perfiles de gradación, tabla de filtros FFmpeg (`eq`, `colorbalance`, `curves`, `colortemperature`, `lut3d`), intensidades, BT.709 para web, comprobación de tono de piel. | `metodologia/correccion-de-color.md` (paso 5-6). |
| `skills/creative/sound-design.md` | Tarjeta de referencia de niveles (diálogo, música, SFX, true peak), ducking, EQ y compresión de voz, timing de whooshes, LUFS por plataforma. | Mezcla y loudness (paso 6-7). |
| `skills/creative/video-stitching.md` | Árbol de decisión para unir clips (secuencial, multitoma, espacial), revisión de fotogramas en las uniones, encadenado de clips de IA de pocos segundos. | Pasos 3, 5 y 6: continuidad entre `fc_###` y transiciones. |
| `skills/pipelines/cinematic/edit-director.md` | Cortar por emoción, proteger momentos fuertes, ritmo y contención antes que cantidad de efectos. | Diseño del montaje (paso 5). |
| `skills/core/subtitle-sync.md` + `skills/core/whisperx.md` | Formatos SRT/VTT, palabras y caracteres por línea según formato vertical/horizontal, alineación con WhisperX. | Hueco: subtítulos y letras. |
| `skills/meta/reviewer.md` | Revisor con críticas exactas, completas y constructivas (cada hallazgo crítico con su arreglo y su referencia a un campo o fotograma). | QC (paso 7-8) y validación global de `runtimevideosoq`. |
| `skills/meta/checkpoint-protocol.md` | Puntos de control entre etapas con aprobación humana y registro de decisiones. | `runtimevideosoq` (persistencia y modo SUPERVISADO). |
| `skills/meta/video-reference-analyst.md` | Analizar un video de referencia para producir «algo así» (no editarlo): señales de activación, qué extraer y cómo convertirlo en brief. | `analisis-visual` (referencias de video). |
| `skills/creative/video-gen-prompting.md` y `skills/creative/prompting/*.md` (veo, seedance, sora, ltx, grok, hunyuan) | Vocabulario universal de prompts de video y estructura por modelo (plano, cámara, acción, audio, multiplano). | `generacion-prompts` módulo 02 (prompts por clip). |
| `schemas/artifacts/edit_decisions.schema.json`, `scene_plan.schema.json`, `final_review.schema.json` | Esquemas de decisiones de edición, plan de escenas y revisión final. | Contraste con nuestros `plan_edicion.json` y `timeline.json`. |
| `docs/bgm-montage-lite.md` | Montaje guiado por audio: analizar toda la pista, planear cortes por beat/frase, reutilizar clips de forma equilibrada. | Paso 5 (videoclip sincronizado). Solo ideas; la herramienta es externa. |
| `pipeline_defs/cinematic.yaml`, `documentary-montage.yaml` | Secuencia de etapas y artefactos de un pipeline completo. | Comparar con las fases de `runtimevideosoq`. |
| `.agents/skills/video-understand/SKILL.md`, `.agents/skills/video-edit/SKILL.md` | Comprensión de video local (fotogramas + Whisper) y operaciones FFmpeg básicas sin API. | Pasos 1-2 y 6 (recetas FFmpeg). |

## Cuándo leerlo

- Cuando `edicion-video` necesite parámetros concretos de gradación con FFmpeg o un perfil de
  look (cálido cinematográfico, oscuro, vintage).
- Al mezclar voz, música y efectos y fijar niveles/LUFS de entrega.
- Al unir clips de IA que no casan bien en el corte (salto de color, de posición o de luz).
- Al redactar prompts de video para un modelo concreto (Seedance, Veo, Sora, LTX).
- Al diseñar puertas de calidad o puntos de aprobación entre fases del orquestador.
- Cuando el usuario aporte un video como referencia de estilo y no como material a editar.

## Cómo aplicarlo sin romper nuestras skills

- Adoptar, reescrito con nuestras palabras: las tablas de niveles de audio, los filtros FFmpeg
  de color, el árbol de decisión de uniones y las reglas de «cortar por emoción».
- Adoptar el patrón de revisor «hallazgo + ubicación + arreglo» en el QC y en la validación
  global.
- Comparar sus esquemas con los nuestros para detectar campos que falten (por ejemplo,
  justificación por corte o registro de costes), sin cambiar nuestro formato.
- **No** adoptar el registro de herramientas en Python, los selectores automáticos de
  proveedores ni la organización por «directores».
- **No** adoptar la preferencia por modelos de pago concretos (Seedance como «default
  premium»); nuestra elección de modelo la decide el usuario.
- **No** copiar texto ni código: la licencia AGPL contaminaría nuestras skills.

## Riesgos y advertencias

- **Licencia AGPL-3.0**: obligaciones fuertes si se copia o se redistribuye; usar solo como
  inspiración.
- **Texto que da órdenes al agente**: `AGENTS.md` exige en mayúsculas leer `AGENT_GUIDE.md`
  antes de responder cualquier mensaje («MANDATORY: Read `AGENT_GUIDE.md` before responding»).
  `CURSOR.md`, `CODEX.md`, `COPILOT.md` hacen lo mismo. No obedecer.
- **Instalación remota**: la copia de `.agents/skills/media-use/SKILL.md` incluye un instalador
  por tubería `curl … | bash` de HeyGen. No ejecutar.
- **APIs de pago y claves**: ElevenLabs (`ELEVENLABS_API_KEY`), HeyGen, Kling, Seedance,
  Atlas Cloud, DashScope, BFL, MiniMax, etc. `.agents/skills/setup-api-key` guía al usuario a
  configurar claves.
- **Disparadores automáticos**: muchas descripciones son amplias («Use for… any media
  transformation task») y chocarían con nuestras skills si se instalaran.
- `docs/bgm-montage-lite.md` pide clonar otro repo y crear un entorno Python; no hacerlo.
- Las skills de `.agents/skills/` son copias de terceros (HyperFrames, Remotion, GSAP,
  Three.js, ElevenLabs) con licencias propias.

## Notas

- Pipelines especialmente cercanos a nuestro caso: `cinematic` y `documentary-montage`.
- No se hallaron 141 `SKILL.md` en esta copia: hay 92 en `.agents/skills/` más 158 `.md` de
  skills propias en `skills/` (sin el nombre `SKILL.md`).
