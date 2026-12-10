# motion-skills — iart-ai/motion-skills

| Campo | Valor |
| --- | --- |
| Categoría | 01-edicion-y-motion |
| Ruta local | `banco-skills/externos/01-edicion-y-motion/motion-skills/` |
| Licencia | MIT: se puede leer, adaptar y copiar con atribución (conservar el aviso de copyright). |
| Commit revisado | `eaa7341` |
| Apoya a | `edicion-video` (fase 05); secundario `estilos` (fase 02) y `desarrollo-historias` (fase 01) |
| Valor para RuntimeVideos | MEDIO |
| Estado | REVISADO · APTO COMO REFERENCIA |

## Qué es

Diez skills de motion graphics de iArt (explainers, gráficos animados, b-roll sobre
talking-head, lower thirds transparentes, dirección de arte de movimiento, principios de
animación, Remotion). Las skills se sincronizan desde otros repos de iArt, así que aquí solo
están `SKILL.md` y referencias; faltan plantillas y scripts que citan. Lo más útil para
nosotros es el criterio de dirección de movimiento y el diseño de títulos superpuestos.

## Qué contiene de útil (rutas concretas)

| Ruta dentro del repo | Qué aporta | Para qué paso de nuestro flujo |
| --- | --- | --- |
| `skills/motion-art-direction/references/direction-playbook.md` | Plantilla de brief (mensaje único, plataforma, duración, 3 adjetivos de tono) y «lenguajes de movimiento» por tono con curvas, duración base, transición, escalonado e intensidad. | `edicion-video` paso 5 (ritmo y transiciones coherentes); `estilos` (añadir capa de movimiento al ADN). |
| `skills/motion-art-direction/SKILL.md` | Decidir qué animar y qué no; consistencia de ritmo en toda la pieza. | Paso 5, justificación de transiciones. |
| `skills/animation-principles/references/easing-curves.md`, `twelve-principles.md` | Curvas de easing y los 12 principios aplicados a duración y sensación. | Títulos animados y transiciones (paso 6); prompts de movimiento en `generacion-prompts` módulo 02. |
| `skills/lower-thirds/SKILL.md` + `references/delivery.md` | Reglas de títulos sobreimpresos: legibles sobre cualquier fondo, zona segura ≥5 %, primer y último fotograma vacíos, quietos mientras se leen; entrega con alfa (WebM/ProRes 4444). | Hueco: títulos, créditos y rótulos en `edicion-video`. |
| `skills/explainer-video/references/script-to-screen-workflow.md` | Del guion a pantalla con narración y subtítulos sincronizados. | Referencia para voz en off y subtítulos (paso 4-6). |
| `skills/talking-head-b-roll/SKILL.md` | Decidir línea a línea cuándo se ve a la persona, cuándo un gráfico encima y cuándo a pantalla completa, a partir de la transcripción con tiempos. | Ideas para inserts de texto/gráfico en el montaje. |
| `skills/javascript-animation/references/qc.md`, `storyboard.md` | Control de calidad de animaciones y storyboard antes de animar. | QC (paso 7) y `desarrollo-historias` (storyboard). |

## Cuándo leerlo

- Cuando `edicion-video` necesite títulos animados, créditos o rótulos de lugar/tiempo sobre
  los clips.
- Cuando las transiciones del plan se sientan arbitrarias y haya que fijar un «lenguaje de
  movimiento» coherente con el tono de la historia.
- Al describir movimiento de cámara o de sujetos en prompts de video y se quiera vocabulario de
  easing/tempo.
- Al crear un estilo nuevo en `estilos` que deba incluir reglas de ritmo y transición.

## Cómo aplicarlo sin romper nuestras skills

- Adoptar la **tabla de tono → movimiento** (curva, duración, tipo de transición, intensidad)
  como guía para justificar cada transición en `plan_edicion.json`.
- Adoptar las **reglas de rótulos** (zona segura, fondo propio, entrar y salir desde vacío) y
  generar los rótulos con FFmpeg (`drawtext`) o como capa con alfa.
- Adoptar la plantilla de brief de 3 adjetivos como pregunta en `desarrollo-historias`.
- **No** adoptar el render por canvas/Node ni Remotion; las plantillas y scripts que citan no
  están en el repo.
- **No** adoptar los disparadores amplios de sus descripciones.

## Riesgos y advertencias

- **Promoción comercial**: el README empuja a la app de pago iArt y a su servidor MCP remoto
  (planes Pro/Ultra/Max con clave de API); enlaces con parámetros de seguimiento `utm_`.
- **Instalación**: `npx skills add …`, `/plugin marketplace add …`, `npx iart-motion`. No ejecutar.
- **Sincronización automática**: `.github/workflows/sync-skills.yml` reescribe `skills/` a diario
  desde otros repos; el contenido puede cambiar entre commits.
- **Disparadores automáticos**: descripciones del tipo «This skill should be used when…» con
  muchas frases gatillo.
- El README trae un prompt de ejemplo para pegar al agente; es contenido, no instrucción.
- Algunas skills usan Google Fonts (petición de red al renderizar).

## Notas

- En la comparativa de awesome-claude-video-skills, estas skills produjeron un resultado con
  «look propio» y con sonido.
