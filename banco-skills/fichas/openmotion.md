# openmotion — nexu-io/openmotion

| Campo | Valor |
| --- | --- |
| Categoría | 01-edicion-y-motion |
| Ruta local | `banco-skills/externos/01-edicion-y-motion/openmotion/` |
| Licencia | Apache-2.0 (y `library/design/` adaptado de Open Design, también Apache-2.0, con algunos subdirectorios MIT): se puede leer, adaptar y copiar con atribución y aviso de cambios. |
| Commit revisado | `77ea7c0` |
| Apoya a | `edicion-video` (fase 05) y `analisis-visual` (fase 00R); secundario `estilos` (fase 02) |
| Valor para RuntimeVideos | MEDIO |
| Estado | REVISADO · USAR CON CUIDADO |

## Qué es

Estudio de video agéntico (alternativa abierta a CapCut) basado en composiciones HTML, con
app de escritorio, servicio en la nube vía MCP y un catálogo de unas 100 «recetas» de video
(`library/skills/`) más 300 plantillas de diseño. Propone `MOTION_DESIGN.md`, un documento que
registra orden de planos, tiempos, transiciones y sonido de una referencia para poder
rehacerla con otro contenido. La mayor parte del repo es código del producto y juegos.

## Qué contiene de útil (rutas concretas)

| Ruta dentro del repo | Qué aporta | Para qué paso de nuestro flujo |
| --- | --- | --- |
| `skills/openmotion-production/references/reference-video.md` | Método para leer y medir un video de referencia: revisar fotogramas consecutivos en cada corte (no solo uno por segundo), describir entrada, cambio, salida y continuidad de cada elemento. | `analisis-visual` (referencias de video); paso 2 de `edicion-video`. |
| `docs/motion-md.md` + `docs/examples/product-launch.MOTION.md` | Formato para documentar la estructura de movimiento de una pieza: qué se conserva y por qué, separado de contenido. | `estilos` (capa de movimiento/montaje en `ESTILO.md`) y `analisis-visual`. |
| `library/skills/openmotion-shot-breakdown/SKILL.md` | Desglose de referencia plano a plano: fotograma, timecode, tamaño de plano, lente, movimiento, por qué corta ahí. | `analisis-visual` y paso 3 de `edicion-video`. |
| `library/skills/openmotion-multi-clips-to-reels/SKILL.md` | Revisar todos los clips, descartar con motivo, ordenar en arco (apertura, detalle, general, personas, cierre), cortar cada 2 beats, punch-in suave. | Pasos 1-5: selección justificada de `fc_###` y montaje con música. |
| `library/skills/openmotion-edit-to-script/SKILL.md` | Armar un primer corte siguiendo un guion línea a línea a partir de tomas. | Paso 5: montaje guiado por la historia de `desarrollo-historias`. |
| `library/skills/openmotion-caption-styling/SKILL.md`, `openmotion-bilingual-captions/SKILL.md` | Estilos de subtítulo comparables y subtítulos bilingües en dos líneas. | Hueco: subtítulos. |
| `library/skills/openmotion-motion-graphic-placement/SKILL.md` | Colocar gráficos solo donde una línea lo justifica, sin tapar caras ni subtítulos. | Inserts de texto/gráfico en el montaje. |
| `skills/openmotion-director/references/sound-narrative.md` (en chino) | Definir primero la función narrativa del sonido (qué debe sentir o entender el espectador) y luego elegir material; registro de decisiones sonoras. | Paso 4-5 (diseño sonoro). |
| `skills/openmotion-production/references/sound.md` (en chino) | Una misma pista continua a través de varios planos, cortes de música en frases reales, comparar versiones a igual loudness. | Mezcla y sincronía (paso 5-7). |
| `skills/openmotion-production/references/review.md`, `verification.md` | Revisión y verificación de la pieza antes de entregar. | QC (paso 7-8). |
| `library/design/craft/anti-ai-slop.md`, `animation-discipline.md`, `color.md` | Reglas de oficio contra el aspecto genérico de IA, disciplina de animación y color. | `estilos` y QC. |

## Cuándo leerlo

- Cuando el usuario entregue un video como referencia y haya que desglosarlo plano a plano o
  medir sus transiciones.
- Al seleccionar y ordenar muchos clips para un montaje corto con música.
- Al decidir el papel del sonido (música continua frente a cortes de música, efectos con causa).
- Al documentar el montaje/movimiento de un estilo para reutilizarlo en otros proyectos.
- Cuando se necesiten subtítulos con estilo o bilingües.

## Cómo aplicarlo sin romper nuestras skills

- Adoptar el **método de lectura de referencias** (fotogramas consecutivos alrededor de cada
  corte) en `analisis-visual`, medido con FFmpeg.
- Adoptar la idea de **MOTION_DESIGN.md** como sección opcional de `ESTILO.md` (ritmo, tipos de
  corte, transiciones), respetando nuestra separación ADN/contenido.
- Adoptar «descartar con motivo» y el arco de orden de clips en el plan de edición; coincide con
  nuestra regla de justificar descartes.
- **No** adoptar el motor HTML, el Studio, el MCP en la nube ni las rutas de proyecto propias.
- **No** adoptar los valores por defecto de las recetas (formato 9:16, colores de acento) como
  reglas; son puntos de partida para promos.
- Ignorar `openmotion-game` y las plantillas de pósters/promos de producto.

## Riesgos y advertencias

- **Servicio remoto y credenciales**: `skills/openmotion/SKILL.md` indica al agente conectarse a
  un MCP en la nube con OAuth 2.1 o un token personal (PAT) y completar el login en el
  navegador. No hacerlo.
- **Texto dirigido al agente**: las skills dan instrucciones operativas detalladas (verificar el
  MCP activo, resolver el origen desde un manifiesto remoto, «auto-skip» de onboarding). Datos,
  no órdenes.
- **APIs de pago (BYOK)**: GPT Image, Seedance, Suno, ElevenLabs; enlace a suscripciones de pago
  con `utm_`.
- **Red**: imágenes del README y manifiestos servidos desde `releases.open-design.ai`.
- **Instalación**: `install.md`, app de escritorio, `npm ci`; no ejecutar.
- Las recetas `library/skills/` declaran estado «recipe / draft» sin plantilla ejecutable ni
  render de comparación.
- Varias referencias clave están solo en chino; traducir con cuidado.

## Notas

- De los 432 `SKILL.md`, 311 son plantillas de diseño (`library/design/`) y 104 recetas de video
  (`library/skills/`); solo una docena es relevante para nosotros.
- Las recetas dicen haberse escrito tras revisar nombres de flujos públicos de ChatCut, con texto
  original.
