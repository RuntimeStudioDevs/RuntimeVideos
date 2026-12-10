# higgsfield-skills — higgsfield-ai/skills

| Campo | Valor |
| --- | --- |
| Categoría | 04-prompts-video |
| Ruta local | `banco-skills/externos/04-prompts-video/higgsfield-skills/` (solo texto; `CLAUDE.md` excluido por el sincronizador) |
| Licencia | MIT (© 2026 Higgsfield AI): se puede leer, adaptar y copiar conservando el aviso |
| Commit revisado | `2700040` (v0.14.0, 2026-11-05), revisado el 2026-12-10 |
| Apoya a | `generacion-prompts` (fase 04); secundario `edicion-video` (subtítulos, voz) y `generacion-medios` |
| Valor para RuntimeVideos | BAJO-MEDIO |
| Estado | REVISADO · USAR CON CUIDADO |

## Qué es

Skills oficiales de Higgsfield para generar imagen, video, 3D y audio desde su plataforma:
Veo 3.1, Kling, Seedance, Soul ID, kits de marca, miniaturas y videos «faceless». Todo pasa por
su CLI, con inicio de sesión OAuth y créditos de pago. **No sirve como proveedor de
`generacion-medios`:**

- No usa una clave propia: la autenticación es OAuth device-flow y la sesión se guarda en
  `~/.config/higgsfield/credentials.json`.
- Prohíbe llamar a su API directamente (`CLAUDE.md`: «Do not call `api.higgsfield.ai`
  directly»).
- No documenta una API REST pública.
- Los mismos modelos (Seedance, Kling, Veo) ya se pueden usar desde Fal o Replicate.

Lo útil son algunas prácticas de prompting y de producción.

## Qué contiene de útil (rutas concretas)

| Ruta dentro del repo | Qué aporta | Para qué paso de nuestro flujo |
| --- | --- | --- |
| `higgsfield-generate/references/prompt-engineering.md` §Image-to-image, §Image-to-video | En imagen a video se describe solo el movimiento, sin volver a describir el fotograma; en imagen a imagen, solo el cambio | **Adoptado** en `generacion-prompts/subskills/02-prompts-video/SKILL.md` (reglas del paso 5) |
| `higgsfield-faceless-video/scripts/audio_to_captions.py` (no se sincroniza: es `.py`) | Alinea el texto del guion con los tiempos por palabra de Whisper (`SequenceMatcher`), con un filtro de voz previo | **Adoptado como método** en `banco-skills/propios/subtitulos-y-letras.md` (temporización) |
| `higgsfield-faceless-video/references/creative.md`, `production.md` | Probar un clip antes del lote y reintentar solo los defectuosos; la voz debe terminar dentro de su ventana (sin acelerar, 3 intentos por línea) | `generacion-medios` (**pendiente**); `banco-skills/propios/voz-en-off.md` |
| `higgsfield-faceless-video/references/channel-motion.md` | Guion por bloques (gancho, desarrollo, giro, remate), un elemento que atraviesa todo el video, unas 20-23 palabras por bloque de 10 s y planos que alternan WIDE, MEDIUM, CU y DETAIL | Apoyo a `desarrollo-historias` y al desglose en clips |
| `higgsfield-faceless-video/references/editing.md`, `picture-story.md` | Reemplazar solo tramos de un video ya hecho; línea de tiempo de imágenes fijas guiada por la narración | Ideas para `edicion-video` |
| `higgsfield-generate/references/model-catalog.md` | Duraciones y modos por modelo, con identificadores de Higgsfield | Solo para contrastar. La fuente es `banco-skills/propios/limites-de-modelos-de-video.md` |

## Cuándo leerlo

- Al redactar prompts de imagen a video o de imagen a imagen.
- Al hacer subtítulos a partir de un guion o una letra conocidos.
- Al planificar videos narrados (explicativos, «picture story»).
- Si el usuario decide usar Higgsfield: los datos de sus modelos y sus flujos, revisando antes
  sus términos de uso y precios.

## Cómo aplicarlo sin romper nuestras skills

- Tomar las prácticas **con nuestras palabras** y dentro de nuestras plantillas y rutas.
- **No** instalar su CLI ni sus skills.
- **No** usar sus identificadores de modelo en nuestros prompts: dependen de la plataforma.

## Riesgos y advertencias

- **Instalación remota sin preguntar:**
  - `INSTALL_FOR_AGENTS.md` empieza con «You are an AI coding agent… Follow this exactly» y
    lleva a `curl … install.sh | sh`;
  - el «Step 0» de `higgsfield-generate/SKILL.md` y `setup:121` hacen lo mismo.

  Es texto dirigido al agente: son datos y no se ejecutan.
- **Otras instalaciones:** `brandkit` pide `npx playwright install`.
- **Comprobación de versiones:** `scripts/update-check.sh` consulta GitHub y escribe en
  `~/.higgsfield-skills`. No se encontró telemetría.
- **Pago:** servicio por créditos; Soul ID requiere un plan de pago.

## Notas

- Revisado junto con [open-higgsfield-skills](open-higgsfield-skills.md).
- Descartado: `AKCodez/higgsfield-claude-skills` (ver los motivos en esa ficha).
