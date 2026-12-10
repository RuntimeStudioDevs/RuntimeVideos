# awesome-claude-video-skills — zhuyansen/awesome-claude-video-skills

| Campo | Valor |
| --- | --- |
| Categoría | 01-edicion-y-motion |
| Ruta local | `banco-skills/externos/01-edicion-y-motion/awesome-claude-video-skills/` |
| Licencia | GitHub la marca como NOASSERTION, pero el `LICENSE` declara la lista (selección, agrupación y textos propios) en dominio público CC0 1.0. Cada repo listado conserva su propia licencia; las vistas previas de `assets/previews/` son de sus autores. Se puede leer y reutilizar la selección libremente; lo listado hay que revisarlo uno por uno. |
| Commit revisado | `4244ef4` |
| Apoya a | `edicion-video` (fase 05) y, de forma indirecta, a todo el banco de skills (búsqueda de fuentes) |
| Valor para RuntimeVideos | MEDIO |
| Estado | REVISADO · APTO COMO REFERENCIA |

## Qué es

Un catálogo («awesome list») de unos 650 repositorios de skills, plugins, servidores MCP y kits
para que agentes de código produzcan o editen video. No contiene skills ejecutables: es un
directorio clasificado por tipo (frameworks, promo, explainers, edición, shorts, avatares,
historias, motion graphics, guion y videoclips musicales) con estrellas y una calificación de
seguridad hecha por un sitio externo. Incluye además una prueba comparativa de 16 skills sobre
el mismo encargo.

## Qué contiene de útil (rutas concretas)

| Ruta dentro del repo | Qué aporta | Para qué paso de nuestro flujo |
| --- | --- | --- |
| `README.md` § «Tested end to end» (líneas ~75-105) | Comparativa de 16 skills con el mismo brief: tiempo, si añaden sonido y si el resultado tiene «look propio» o se parece al de Claude sin skill. | Elegir qué repos externos vale la pena estudiar para `edicion-video` (paso 5-6). |
| `README.md` § «✂️ Editing» (~línea 518) | 74 repos de edición: agentes de montaje conversacional, MCP de Premiere, shorts desde material largo, efectos sobre talking-head. | Fuentes para ampliar `edicion-video` (montaje, subtítulos, exportación a NLE). |
| `README.md` § «🎵 Music videos» (~línea 869) | 22 repos de videoclips: análisis de rejilla de beats, kits de letras «palabra a palabra», pipelines de MV con QC y listas de errores frecuentes. | Paso 4-5 de `edicion-video` (análisis musical y sincronización). Candidatos a clonar para el banco. |
| `README.md` § «📖 Stories & animation» y «📝 Scripts & learning» | Repos de cortos narrativos, análisis de planos y descomposición de videos virales. | Fuentes para `desarrollo-historias` y `analisis-visual`. |
| `data/skills.json` | El mismo catálogo en JSON (repo, estrellas, descripción, tipo, calificación). | Filtrar candidatos de forma programática al ampliar el banco (lectura local, sin red). |
| `assets/previews/NOTICE.md` | Origen y licencia de cada imagen de vista previa. | Solo para verificar licencias antes de reutilizar una imagen. |

## Cuándo leerlo

- Cuando el usuario quiera sumar skills nuevas al banco y haya que decidir cuáles repos clonar
  (por ejemplo, subtítulos, doblaje, videoclips con letra).
- Cuando `edicion-video` encuentre un hueco (exportar a DaVinci/Premiere, subtítulos animados,
  sincronización con letras) y se busque un repo especializado que lo cubra.
- Al evaluar si una skill externa aporta algo frente a «Claude sin skill»: la comparativa muestra
  que para un promo simple la skill casi no suma; vale la pena por look, flujo o manejo de
  material propio.

## Cómo aplicarlo sin romper nuestras skills

- Usarlo solo como **mapa de búsqueda**: cada candidato se clona, se revisa y recibe su propia
  ficha antes de usarlo.
- Adoptar la idea de la comparativa: probar con un mismo encargo y medir criterios objetivos
  (reproduce, duración, textos legibles, movimiento) más un juicio de look. Encaja con el QC de
  `edicion-video`.
- **No** tomar la calificación «SAFE/CAUTION» como garantía: la emite un modelo leyendo el
  README, no una auditoría del código.
- **No** instalar nada directamente desde la lista; muchos repos traen comandos de instalación
  y dependen de APIs de pago (Suno, MiniMax, Midjourney, ElevenLabs).

## Riesgos y advertencias

- Enlaces constantes a un sitio externo (agentskillshub.top) que se actualiza cada pocas horas;
  el contenido local puede estar desfasado. No consultar la web desde el agente sin permiso.
- La calificación de seguridad es automática y superficial.
- No se encontró texto que intente dar órdenes al agente.
- Las imágenes de vista previa pertenecen a terceros (ver `NOTICE.md`); no redistribuirlas.

## Notas

- Repos citados aquí que también están en el banco: hyperframes, OpenMontage, remotion-dev/skills,
  iart-ai/motion-skills. La URL de OpenMontage en la lista apunta a otra organización
  (`calesthio/OpenMontage`); el banco usa `OpenMontageInc/OpenMontage`.
- Candidatos interesantes para huecos del proyecto (sin revisar): repos de videoclip con letra y
  rejilla de beats en la sección «Music videos», y los de exportación a NLE en «Editing».
