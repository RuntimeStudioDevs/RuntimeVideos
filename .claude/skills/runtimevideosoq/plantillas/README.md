# __PROJECT_NAME__

> Panel del proyecto RuntimeVideos. Este archivo es un **reflejo legible** de `project.json`, que es
> la fuente de verdad. RuntimeVideosOq lo regenera en cada cambio de estado; no lo edites a mano.

| Campo | Valor |
| --- | --- |
| ID | `__PROJECT_ID__` |
| Estado del proyecto | __STATUS__ |
| Fase actual | __CURRENT_PHASE__ — __CURRENT_PHASE_NAME__ |
| Estilo | __SELECTED_STYLE__ |
| Duración de la historia | __STORY_DURATION__ |
| Duración por clip | __CLIP_DURATION__ |
| Modelo de imagen | __IMAGE_MODEL__ |
| Modelo de video | __VIDEO_MODEL__ |
| Última actualización | __UPDATED_AT__ |

## Descripción

__PROJECT_DESCRIPTION__

## Progreso por fase

| Fase | Responsable | Estado |
| --- | --- | --- |
| 00 Inicialización | RuntimeVideosOq | __PHASE_00_STATUS__ |
| 00R Análisis de referencia (opcional) | analisis-visual | __PHASE_00R_STATUS__ (o «No aplica») |
| 01 Historia | desarrollo-historias | __PHASE_01_STATUS__ |
| 02 Estilo | estilos | __PHASE_02_STATUS__ |
| 03 Referencias visuales | generacion-prompts · módulo 01 | __PHASE_03_STATUS__ |
| 04 Prompts de video | generacion-prompts · módulo 02 | __PHASE_04_STATUS__ |
| 05 Edición y montaje | edicion-video | __PHASE_05_STATUS__ |
| 06 Validación | RuntimeVideosOq | __PHASE_06_STATUS__ |

## Documentos principales

<!-- Lista solo los documentos que existen (según document_index). -->
| Documento | Ruta |
| --- | --- |
| Manifiesto | `project.json` |
| Idea original | `01_idea/idea_original.md` |
| Brief | `01_idea/brief.json` |

## Pendientes

<!-- Problemas abiertos (unresolved_issues), excepciones vigentes, imágenes por generar y preguntas al usuario. Si no hay: "Ninguno". -->
__PENDING_ITEMS__

## Cómo retomar

1. En Claude Code, dentro del repositorio RuntimeVideos, di: **«Continuemos el proyecto __PROJECT_ID__»**
   (o usa el agente `runtimevideosoq`).
2. RuntimeVideosOq leerá `project.json` y este README y continuará desde: **__NEXT_ACTION__**.

> RuntimeVideos prepara el paquete de generación (historia, estilo, referencias y prompts) y
> monta el video final a partir de los clips que deposites en `FinalClips/` (`fc_001.mp4`,
> `fc_002.mp4`…). La generación de imágenes y clips ocurre fuera del sistema; los clips
> originales nunca se modifican.
>
> Video final: __FINAL_VIDEO_PATH__
