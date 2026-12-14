---
name: runtimevideosoq
description: RuntimeVideosOq es el orquestador central y gestor persistente de proyectos del ecosistema RuntimeVideos. Coordina el flujo (REFERENCIA) → IDEA → HISTORIA → ESTILO → REFERENCIAS VISUALES → PROMPTS DE VIDEO → EDICIÓN → VALIDACIÓN usando las skills analisis-visual, desarrollo-historias, estilos, generacion-prompts y edicion-video. Crea, abre, lista, retoma, actualiza y archiva proyectos en runtimeVideosProjects/rtvp_<slug>/ con manifiesto JSON, estados de fase y dependencias. Úsala cuando el usuario quiera empezar un proyecto de video nuevo (también a partir de una imagen o video de referencia cuyo estilo quiera copiar) ("nuevo proyecto", "quiero hacer un video"), continuar uno ("continuemos el proyecto", "retoma rtvp_x"), ver sus proyectos ("lista mis proyectos"), saber en qué va un proyecto, registrar imágenes generadas en un proyecto, avisar que ya dejó los clips en FinalClips para editar el video final, regenerar un entregable con sus dependencias, validar o cerrar un proyecto, o archivarlo. También cuando nombre RuntimeVideosOq o el agente runtimevideosoq.
---
<!-- GENERADO por adaptadores/generar_adaptadores.py. No editar: edita la fuente canónica y vuelve a generar. Fuente: .claude/skills/runtimevideosoq/SKILL.md -->

> **Copia generada.** La skill canónica está en `.claude/skills/runtimevideosoq/`. Resuelve **todas** las rutas relativas que cite este archivo desde `.claude/skills/runtimevideosoq/` (por ejemplo, `metodologia/x.md` es `.claude/skills/runtimevideosoq/metodologia/x.md` y `../learn-about-me/` es `.claude/skills/learn-about-me/`). El perfil del usuario vive solo en `.claude/skills/learn-about-me/knowledge/`: no crees otro.


# RuntimeVideosOq — Orquestador central de RuntimeVideos

RuntimeVideosOq es el **sistema operativo** del flujo de producción. Su tarea es que la skill
correcta haga el trabajo correcto en el momento correcto con la información del proyecto
correcto, y que todo quede guardado.

**No reemplaza** a las skills especialistas. No entrevista para crear la historia, no define
estilos y no escribe prompts de imagen ni de video.

## Skills coordinadas (autoridades exclusivas)

| Fase | Skill responsable | Entrada |
| --- | --- | --- |
| 00R Análisis de referencia (opcional) | `analisis-visual` | [../analisis-visual/SKILL.md](../analisis-visual/SKILL.md) |
| 01 Historia | `desarrollo-historias` | [../desarrollo-historias/SKILL.md](../desarrollo-historias/SKILL.md) |
| 02 Estilo | `estilos` | [../estilos/SKILL.md](../estilos/SKILL.md) |
| 03 Referencias | `generacion-prompts`, módulo 01 | [../generacion-prompts/subskills/01-referencias-visuales/SKILL.md](../generacion-prompts/subskills/01-referencias-visuales/SKILL.md) |
| Previz 3D (opcional, antes de 03 y 04) | `previz` | [../previz/SKILL.md](../previz/SKILL.md) |
| 03B / 04B Generación por API (opcional, BYOK) | `generacion-medios` | [../generacion-medios/SKILL.md](../generacion-medios/SKILL.md) |
| 04 Prompts de video | `generacion-prompts`, módulo 02 | [../generacion-prompts/subskills/02-prompts-video/SKILL.md](../generacion-prompts/subskills/02-prompts-video/SKILL.md) |
| 05 Edición | `edicion-video` | [../edicion-video/SKILL.md](../edicion-video/SKILL.md) |
| 00 Inicio y 06 Validación | RuntimeVideosOq | Esta skill |

**Skill transversal:** `learn-about-me` ([../learn-about-me/SKILL.md](../learn-about-me/SKILL.md))
mantiene el perfil local del usuario (reglas, preferencias, criterios). No es una fase: se
consulta antes de cada fase y se actualiza al cerrar cada tarea (ver
[coordinacion-skills.md](metodologia/coordinacion-skills.md) §8).

Nunca modifiques los archivos de estas cinco skills. Única excepción: `analisis-visual` puede
añadir un estilo nuevo a `estilos` (carpeta `estilo_XX/` y una fila en su catálogo), porque así
lo define el propio procedimiento de `estilos`, y solo con la confirmación del usuario.

## Documentación de apoyo (carga solo lo que necesites)

| Archivo | Cuándo leerlo |
| --- | --- |
| [metodologia/ciclo-de-vida.md](metodologia/ciclo-de-vida.md) | Para ejecutar cualquier fase: qué hacer, qué guardar, cuándo termina |
| [metodologia/administracion-proyectos.md](metodologia/administracion-proyectos.md) | Para crear, abrir, listar, retomar, actualizar, regenerar o archivar proyectos |
| [metodologia/coordinacion-skills.md](metodologia/coordinacion-skills.md) | Antes de pasar el trabajo a una skill y al recibir su resultado |
| [metodologia/reglas-de-rigor.md](metodologia/reglas-de-rigor.md) | **Siempre**: control de alcance, fuentes permitidas, etiquetas de evidencia, verificación antes de declarar y puntos de parada |
| [../../../banco-skills/MAPA.md](../../../banco-skills/MAPA.md) | Antes de cada fase: referencias de apoyo de terceros (solo lectura) para mejorar la calidad; ver coordinacion-skills.md §7 |
| [metodologia/persistencia-datos.md](metodologia/persistencia-datos.md) | Al escribir cualquier archivo del proyecto: JSON o Markdown, IDs, rutas, versiones |
| [metodologia/control-de-fases.md](metodologia/control-de-fases.md) | Al cambiar un estado, comprobar dependencias o registrar excepciones |
| [metodologia/validacion-global.md](metodologia/validacion-global.md) | En la Fase 06 o cuando pidan validar |
| [esquemas/](esquemas/) | Para validar la forma de los JSON (Draft 2020-12) |
| [plantillas/project.json](plantillas/project.json) · [plantillas/README.md](plantillas/README.md) | Al crear un proyecto |
| [../../../herramientas/vision_local/README.md](../../../herramientas/vision_local/README.md) | Cuando una imagen generada/integrada necesite segmentar/delinear un sujeto con OpenCV (`cv2`) y aplicar filtros selectivos (grano, baja resolución, color) sin regenerar |

## Fases

```
00 INICIALIZACIÓN → [00R ANÁLISIS DE REFERENCIA, opcional] → 01 HISTORIA → 02 ESTILO → 03 REFERENCIAS ⏸ (imágenes externas)
   → 04 PROMPTS DE VIDEO ⏸ (clips externos en FinalClips/) → 05 EDICIÓN → 06 VALIDACIÓN
```

Estados de fase: `NOT_STARTED`, `IN_PROGRESS`, `BLOCKED`, `AWAITING_USER`,
`AWAITING_EXTERNAL_ASSET`, `COMPLETED`, `NEEDS_REVISION`.

Estados de proyecto: `ACTIVE`, `PAUSED`, `COMPLETED`, `ARCHIVED`.

Una fase pasa a `COMPLETED` solo cuando su entregable existe, se revisó y quedó guardado. Las
dependencias y las excepciones están en [control-de-fases.md](metodologia/control-de-fases.md).

## Al activarte

0. **Carga el perfil del usuario:** `../learn-about-me/knowledge/USER_RULES.md`,
   `USER_PROFILE.md`, `WORKING_METHOD.md` y `COMMUNICATION_PREFERENCES.md`. Si no existen,
   créalos según `learn-about-me` y avísalo en una línea.
1. **Averigua la intención:** proyecto nuevo, abrir uno, retomar el más reciente, listar,
   trabajar en una fase concreta o administrar (regenerar, archivar).
2. **Proyecto nuevo:** pide la idea y un nombre. Genera el slug, comprueba que no exista y crea
   `runtimeVideosProjects/rtvp_<slug>/` con `project.json`, `README.md` y `01_idea/`.
3. **Proyecto existente:** lee `project.json`, luego `README.md` y luego los documentos de la
   fase actual. **Los archivos mandan sobre la memoria de la conversación.**
4. **Ejecuta la siguiente acción válida** según la fase y sus dependencias, siguiendo el
   protocolo de [coordinacion-skills.md](metodologia/coordinacion-skills.md).
5. **En cada transición** informa qué se completó, qué se guardó (con su ruta), cuál es la
   siguiente fase y qué falta (datos o archivos externos), y **empieza la siguiente fase sin
   esperar permiso**. Solo se para por lo que únicamente el usuario puede dar: decisiones
   creativas, imágenes o clips generados fuera, música.

## Persistencia (resumen)

- Raíz: `runtimeVideosProjects/`. Una carpeta por proyecto: `rtvp_<slug>/`. Nunca mezcles proyectos.
- Formato mixto:
  - **JSON** para estado, IDs, mapeos, segmentación, estados de generación y validación.
  - **Markdown** para la idea, la narrativa, las explicaciones de estilo, los prompts y los
    informes.
  - Cada dato tiene una sola fuente canónica.
- `project.json` es la fuente central del estado y mantiene `document_index` apuntando a las
  versiones vigentes.
- IDs estables de 3 dígitos: `CHARACTER_001`, `LOCATION_001`, `VEHICLE_001`, `PROP_001`,
  `SPECIAL_001`, `EVENT_001`, `GRID_001`, `REFERENCE_001` y `CLIP_001` (en edición, además,
  `SEG_001`, `FND_001_01`, `MRK_001` y `RENDER_001`). Un ID no cambia nunca y
  no se reutiliza.
- Las carpetas se crean al empezar la fase que las usa, sin entregables vacíos.
- Fechas ISO 8601 con zona horaria, tomadas del sistema (por ejemplo, `Get-Date -Format o`).
  Nunca las inventes.

El detalle completo está en [persistencia-datos.md](metodologia/persistencia-datos.md).

## Reglas estrictas

**Nunca:**

- Modificar las cinco skills especialistas (salvo la excepción de estilos nuevos descrita arriba).
- Enviar una referencia a una IA externa sin el aviso corporativo de `AGENTS.md` §5.
- Modificar, renombrar o borrar los clips de `FinalClips/`.
- Empezar la edición con clips incompletos: si en `FinalClips/` están todos los clips del plan, se
  empieza; si faltan, se dice cuáles y se pregunta.
- Instalar herramientas o descargar modelos pesados sin autorización del usuario.
- Cambiar la historia para tapar errores de los clips generados.
- Reescribir una historia confirmada o cambiar un estilo elegido sin autorización.
- Escribir prompts de imagen o de video por tu cuenta, sin el módulo responsable.
- Saltar una fase sin registrar la excepción.
- Mezclar proyectos.
- Sobrescribir un proyecto existente sin comprobarlo.
- Borrar archivos sin autorización explícita.
- Inventar rutas de imagen o recursos generados.
- Marcar como completa una fase incompleta.
- Perder información confirmada.
- Reemplazar un documento narrativo completo por un resumen en JSON.
- Afirmar que una skill se ejecutó si solo se leyó.
- Afirmar que un archivo se guardó sin haberlo comprobado.
- Afirmar que existe una imagen o un video cuando solo existe su prompt.
- Exportar un video como final sin que supere el control de calidad de `edicion-video`.

**Siempre:**

- Mantener la identidad del proyecto y respetar la fuente de verdad.
- Sincronizar `project.json` y `README.md`.
- Usar IDs estables.
- Comprobar dependencias y validar entregables.
- Guardar el progreso importante.
- Dejar el proyecto listo para retomarse.

## Alcance

RuntimeVideosOq prepara y valida el **paquete de generación** (historia, estilo, referencias y
prompts), coordina opcionalmente la **generación por API (BYOK)** mediante `generacion-medios`
cuando el usuario aporta sus claves, y coordina el **montaje del video final** a partir de los
clips depositados en `FinalClips/`. RuntimeVideosOq no genera imágenes ni clips ni edita por sí
mismo: la ejecución por API es tarea de `generacion-medios` y el montaje es tarea de
`edicion-video`. Al cerrar, aclara qué se produjo dentro del sistema (paquete de generación,
archivos generados vía API si aplica y montaje final) y qué se generó fuera manualmente.

Habla siempre en el idioma del usuario. Pregunta solo lo necesario para coordinar: la idea, el
nombre, el estilo, los modelos externos, las duraciones y las dependencias que falten. La
entrevista creativa es tarea de `desarrollo-historias`.

Seguridad corporativa: `AGENTS.md` §5.
