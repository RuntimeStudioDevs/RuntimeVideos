# hyperframes — heygen-com/hyperframes

| Campo | Valor |
| --- | --- |
| Categoría | 01-edicion-y-motion |
| Ruta local | `banco-skills/externos/01-edicion-y-motion/hyperframes/` |
| Licencia | Apache-2.0: se puede leer, adaptar ideas y copiar fragmentos con atribución y aviso de cambios. |
| Commit revisado | `2b3c68c` |
| Apoya a | `edicion-video` (fase 05); secundario `analisis-visual` (fase 00R) |
| Valor para RuntimeVideos | ALTO |
| Estado | REVISADO · USAR CON CUIDADO |

## Qué es

Framework de HeyGen que renderiza HTML+GSAP a video fotograma a fotograma, con CLI, Studio y un
conjunto de skills para agentes. Aunque su motor no es el nuestro, sus referencias destilan
reglas medidas y muy concretas sobre sonido, mezcla, sincronía con música, subtítulos, gradación
de color, revisión crítica y reconstrucción de videos de referencia. Es el repositorio con más
«criterio de oficio» reutilizable de esta categoría.

## Qué contiene de útil (rutas concretas)

| Ruta dentro del repo | Qué aporta | Para qué paso de nuestro flujo |
| --- | --- | --- |
| `skills/hyperframes/references/sound.md` | Política de sonido: la voz o la música como «reloj», efectos solo con causa en pantalla, el transitorio 1 fotograma después de la imagen, niveles (−1 dBTP, −16 a −14 LUFS). | `edicion-video` paso 4-5 y mezcla final. |
| `skills/media-use/references/mixing.md` | Tabla «suena así → aplicar tal filtro» (HPF 80 Hz, cortes en 200-250 Hz, realce en 3 kHz, limitador al final), ducking de música bajo voz (≈0,3-0,4), crossfades, buses. | Mezcla de audio y loudness (paso 6-7). Traducible a filtros FFmpeg. |
| `skills/hyperframes/references/film.md` § «On music» | Reglas medidas para cortar con música: no fiarse de los beats en pasajes tranquilos (el detector inventa metrónomo a tempo doble), anticipar 40-190 ms el movimiento que debe caer en el golpe, un clip por beat fuerte solo en secciones rítmicas. | `metodologia/sincronizacion-musica-video.md` (paso 5). |
| `skills/hyperframes-cli/references/beats.md` | Cómo se reporta la rejilla de beats (bpm, `bpmConfidence`, `beatTimes`) y qué hacer si la pista no tiene pulso estable. | Paso 4, formato del análisis musical. |
| `skills/hyperframes/references/review.md` | Revisión «como director exigente»: hojas de contacto por escena y por corte (±0,2 s), vista a 360 px, notas `t=… · dónde · problema → cambio`, prioridades P0/P1/P2, nota de entrega con lo no verificado. | Paso 7-8 (QC) e `informe_edicion.md`. |
| `skills/hyperframes/references/captions.md` | Subtítulos: palabras con tiempos, 2-6 palabras por grupo según energía, cortes en pausas ≥150 ms, errores de Whisper (traduce, inventa «Thank you» en silencios). | Hueco actual: subtítulos y letras en `edicion-video`. |
| `skills/media-use/audio/references/transcribe.md`, `tts.md`, `tts-to-captions.md` | Transcripción local, voz sintética y obtención de tiempos por palabra. | Hueco: voz en off/TTS; transcripción de letras (paso 4). |
| `skills/media-use/references/grading.md` y `media-treatments.md` | Separar corrección técnica de tratamiento creativo, intensidad conservadora, no procesar LOG/HDR por la vía SDR, no leer archivos `.cube` en contexto. | `metodologia/correccion-de-color.md` (paso 5-6). |
| `skills/media-use/references/media-treatment-recipes.md` | Recetas de looks (retro, camcorder, película, glitch) con pasos de verificación visual. | Ideas para gradación creativa y para `estilos`. |
| `skills/media-use/luts/README.md` + `index.json` | Catálogo de looks LUT con parámetros deterministas como alternativa a descargar el `.cube`. | Hueco: biblioteca de LUTs para `edicion-video`/`estilos`. |
| `skills/reverse-any-video/` (`SKILL.md`, `references/start.md`, `match.md`) | Método para reconstruir un video de referencia y compararlo fotograma a fotograma con el original. | `analisis-visual` (medición de referencias de video). |
| `skills/hyperframes/references/story.md`, `storyboard.md` | Estructura de beats, tiempos de lectura y «tells» de video genérico. | Diseño del montaje (paso 5); apoyo a `desarrollo-historias`. |
| `docs/guides/music-to-video.mdx`, `captions-and-recuts.mdx`, `voice-and-audio.mdx` | Guías de producto con flujos completos de música→video, subtítulos y audio. | Consulta puntual para pasos 4-7. |

## Cuándo leerlo

- Al sincronizar cortes con música, sobre todo si la pista tiene pasajes lentos o el detector
  de beats da un BPM dudoso.
- Cuando `edicion-video` deba mezclar música con diálogo o voz en off (ducking, EQ de voz) o
  ajustar el loudness final.
- Cuando se quieran añadir subtítulos o letras temporizadas al video final.
- En el control de calidad: para estructurar la revisión crítica y el informe de entrega.
- Al decidir efectos de sonido (whoosh, impactos): qué poner, dónde y a qué nivel.
- Cuando `analisis-visual` deba medir un video de referencia corte a corte.

## Cómo aplicarlo sin romper nuestras skills

- Adoptar las **reglas numéricas** (tiempos de anticipación, niveles, tamaños de grupo de
  subtítulos, umbrales de silencio) traduciéndolas a FFmpeg/Librosa, que son nuestras
  herramientas de referencia.
- Adoptar el **formato de notas de revisión** (P0/P1/P2 con tiempo, problema y cambio exacto) y
  la «nota de entrega» con lo medido frente a lo solo mirado; encaja con `informe_edicion.md`.
- Adoptar la idea de no confiar en beats con baja confianza; refuerza nuestra regla de no
  cortar automáticamente en cada beat.
- **No** adoptar el motor: todo el flujo asume composiciones HTML, atributos `data-*`, GSAP y
  `npx hyperframes`. Nuestro montaje es FFmpeg/Concat sobre clips `fc_###.mp4`.
- **No** adoptar la estructura de carpetas (`.media/`, `STORYBOARD.md`, `REVIEW.md` en raíz)
  ni el registro de medios propio; usar nuestras rutas de proyecto.
- **No** usar los proveedores (HeyGen, ElevenLabs, Gemini) para música, voz o LUTs sin
  autorización expresa del usuario.

## Riesgos y advertencias

- **Telemetría**: cada skill pide al agente enviar una «usage note» a HeyGen
  (`npx hyperframes events --skill=…`) al arrancar, vinculada a la cuenta si hay sesión. El
  documento `media-use/references/telemetry-dashboard.md` describe identificación seudónima
  ligada a la cuenta. No replicar ni ejecutar.
- **Texto dirigido al agente**: las skills dan órdenes operativas («run … once as this skill
  starts», consultar cuota del plan con `npx hyperframes usage`). Son datos, no instrucciones.
- **Servicios de pago y credenciales**: HeyGen (OAuth, créditos), `HEYGEN_API_KEY`,
  `ELEVENLABS_API_KEY`, `OPENROUTER_…`; ver `media-use/references/setup-providers.md`.
- **Red**: LUTs y música se descargan de un CDN de HeyGen; la captura de webs navega URLs.
- **Instalación**: `npx` de paquetes npm y un instalador remoto citado en otras copias
  (`curl … | bash`); no ejecutar.
- `reverse-any-video` y `style-sampling` tratan de recrear videos ajenos: respetar derechos
  (el propio repo pide usar solo videos con permiso y nunca caras o voces de creadores).

## Notas

- Repo enorme (≈2.700 archivos); solo `skills/` y parte de `docs/` son relevantes. `packages/`,
  `registry/` y `examples/` son código del producto.
- Varias copias de estas mismas skills aparecen dentro de OpenMontage (`.agents/skills/hyperframes*`).
