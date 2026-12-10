# Persistencia de datos

Estándar de archivos, formatos, IDs y versiones de los proyectos RuntimeVideos. Está pensado para
que más adelante scripts (Python o Node), paneles o integraciones puedan leer los proyectos sin
ambigüedad.

---

## 1. Estructura del proyecto

```
runtimeVideosProjects/
└── rtvp_<slug>/
    ├── project.json                  ← manifiesto (fase 00)
    ├── README.md                     ← panel legible (fase 00)
    ├── 00_referencia/                ← fase 00R (opcional, analisis-visual)
    │   ├── originales/               (copias de las referencias; no se editan)
    │   ├── fotogramas/VREF_###/
    │   ├── mediciones/VREF_###.json
    │   ├── analisis_VREF_###.md
    │   ├── analisis.json
    │   ├── prompt_externo.md
    │   └── analisis_externo.md       (respuesta de la IA externa, si existe)
    ├── 01_idea/                      ← fase 00
    │   ├── idea_original.md
    │   └── brief.json
    ├── 02_historia/                  ← fase 01
    │   ├── ficha_trabajo.md          (borrador vivo de la entrevista; se conserva)
    │   ├── historia_final.md
    │   ├── historia.json
    │   └── ficha_especificaciones.json
    ├── 03_estilo/                    ← fase 02
    │   ├── estilo_seleccionado.json
    │   └── estilo_aplicado.md
    ├── 04_referencias/               ← fase 03
    │   ├── inventario.json
    │   ├── plan_grids.json
    │   ├── prompts_imagenes.md
    │   ├── registry.json
    │   └── imagenes/                 (las imágenes reales las pone el usuario)
    ├── 05_videos/                    ← fase 04
    │   ├── configuracion.json
    │   ├── plan_clips.json
    │   ├── prompts/
    │   │   ├── clip_001.md
    │   │   └── …
    │   └── continuidad.json
    ├── FinalClips/                   ← clips generados por el usuario (fc_001.mp4…); SOLO LECTURA
    ├── 06_edicion/                   ← fase 05 (estructura completa en ../../edicion-video/SKILL.md)
    │   ├── configuracion.json
    │   ├── inventario_clips.json
    │   ├── analisis_visual/clip_###.json
    │   ├── analisis_audio/           (audio_original.json, estructura_musical.json, transcripcion.md)
    │   ├── musica/
    │   ├── plan_edicion.json
    │   ├── timeline.json
    │   ├── proyecto_concat/
    │   ├── trabajo/                  (intermedios)
    │   ├── renders/preview/ · renders/final/
    │   ├── exportaciones.json
    │   ├── logs/
    │   └── informe_edicion.md
    ├── 07_validacion/                ← fase 06
    │   ├── informe.md
    │   └── resultado.json
    └── _historial/                   ← solo si se versiona algo (§6)
```

- Cada carpeta se crea **al empezar la fase** que la usa.
- No se crean entregables vacíos. Un archivo se crea cuando tiene contenido real.
- Nombres en minúsculas, sin espacios ni acentos. Los números de clip llevan 3 dígitos.

## 2. JSON frente a Markdown: fuente canónica

| Dato | Canónico en | Comentario |
| --- | --- | --- |
| Estado, fases, excepciones, problemas abiertos e índice de documentos | `project.json` | El README es solo un reflejo |
| Idea original | `01_idea/idea_original.md` | Literal, nunca se edita |
| Datos iniciales del brief | `01_idea/brief.json` | — |
| Análisis de referencias, ADN y recetas | `00_referencia/analisis.json` | El informe legible es `analisis_VREF_###.md`; si se guardó como estilo, la ficha canónica pasa a ser `estilos/estilo_XX/ESTILO.md` |
| Narrativa completa y descripción creativa | `02_historia/historia_final.md` | Documento íntegro de `desarrollo-historias` |
| Eventos, duraciones, formato y estado de la historia | `02_historia/historia.json` | Remite a `historia_final.md` |
| Entidades de la historia con ID y atributos clave | `02_historia/ficha_especificaciones.json` | Primera asignación de IDs |
| Estilo elegido, versión, rasgos fijos y variables | `03_estilo/estilo_seleccionado.json` | Remite a la ficha original del estilo |
| Explicación del estilo aplicado a la historia | `03_estilo/estilo_aplicado.md` | — |
| Inventario de producción (importancia, especificación canónica en el idioma del prompt, cobertura) | `04_referencias/inventario.json` | Remite a `ficha_especificaciones.json` por ID |
| Plan de grids y celdas | `04_referencias/plan_grids.json` | — |
| Texto de los prompts de imagen | `04_referencias/prompts_imagenes.md` | Un bloque por `GRID_###` |
| Estado y ruta de cada imagen | `04_referencias/registry.json` | — |
| Configuración de video y límites del modelo | `05_videos/configuracion.json` | — |
| Segmentación y mapeo de referencias por clip | `05_videos/plan_clips.json` | — |
| Texto del prompt de cada clip | `05_videos/prompts/clip_###.md` | Uno por clip |
| Estados inicial y final de los clips | `05_videos/continuidad.json` | — |
| Clips generados (originales) | `FinalClips/fc_###.*` | Nunca se modifican; su huella SHA-256 está en `inventario_clips.json` |
| Configuración de edición, herramientas y autorizaciones | `06_edicion/configuracion.json` | — |
| Inventario técnico de clips | `06_edicion/inventario_clips.json` | — |
| Análisis visual por clip y hallazgos | `06_edicion/analisis_visual/clip_###.json` | — |
| Análisis musical | `06_edicion/analisis_audio/estructura_musical.json` | Letra estimada en `transcripcion.md` |
| Plan de edición | `06_edicion/plan_edicion.json` | `informe_edicion.md` es su versión legible |
| Línea de tiempo neutral | `06_edicion/timeline.json` | — |
| Renders y control de calidad | `06_edicion/exportaciones.json` | — |
| Resultado de la validación | `07_validacion/resultado.json` | El informe `.md` es su versión legible |

Reglas:

- Cuando un dato aparece en los dos formatos, el Markdown **cita** el JSON (por ejemplo,
  «duración: ver `historia.json`») o se regenera a partir de él. Nunca se editan dos copias a
  mano.
- Un JSON jamás reemplaza a un documento narrativo completo.
- Los Markdown de prompts llevan al inicio el ID que les corresponde (`GRID_###`, `CLIP_###`)
  para poder enlazarlos de forma automática.

## 3. Reglas de JSON

- JSON válido, en UTF-8, con indentación de 2 espacios.
- Cada documento JSON tiene `schema_version` (semver, actualmente `"1.0.0"`), `document_type`
  y `project_id`.
- Fechas en ISO 8601 con zona horaria (`2026-12-09T18:47:00-05:00`), tomadas del sistema con
  `Get-Date -Format o` en PowerShell o `date -Iseconds` en bash. **Nunca las inventes.**
- Las rutas son siempre **relativas a la raíz del proyecto** y usan `/`.
- Un valor desconocido es `null`, nunca un texto inventado. Los pendientes se registran en
  `unresolved_issues`.
- Los estados usan exactamente los valores permitidos por los esquemas.
- Después de escribir un JSON, vuelve a leerlo y valídalo (§7).

### 3.1 Tabla de `document_type` y esquemas

| Archivo | `document_type` | Esquema |
| --- | --- | --- |
| `project.json` | `project` | [project.schema.json](../esquemas/project.schema.json) |
| `01_idea/brief.json` | `brief` | `project.schema.json#/$defs/brief` |
| `00_referencia/analisis.json` | `visual_analysis` | [../../analisis-visual/esquemas/visual-analysis.schema.json](../../analisis-visual/esquemas/visual-analysis.schema.json) |
| `02_historia/historia.json` | `story` | [story.schema.json](../esquemas/story.schema.json) |
| `02_historia/ficha_especificaciones.json` | `spec_sheet` | `story.schema.json` |
| `03_estilo/estilo_seleccionado.json` | `style` | [style.schema.json](../esquemas/style.schema.json) |
| `04_referencias/inventario.json` | `asset_inventory` | [assets.schema.json](../esquemas/assets.schema.json) |
| `04_referencias/plan_grids.json` | `grid_plan` | [production.schema.json](../esquemas/production.schema.json) |
| `04_referencias/registry.json` | `reference_registry` | `production.schema.json` |
| `05_videos/configuracion.json` | `video_config` | `production.schema.json` |
| `05_videos/plan_clips.json` | `clip_plan` | `production.schema.json` |
| `05_videos/continuidad.json` | `continuity` | `production.schema.json` |
| `06_edicion/configuracion.json` | `edit_config` | [../../edicion-video/esquemas/export.schema.json](../../edicion-video/esquemas/export.schema.json) |
| `06_edicion/inventario_clips.json` | `clip_inventory` | [../../edicion-video/esquemas/clips.schema.json](../../edicion-video/esquemas/clips.schema.json) |
| `06_edicion/analisis_visual/clip_###.json` | `clip_visual_analysis` | `clips.schema.json` (edicion-video) |
| `06_edicion/analisis_audio/estructura_musical.json` | `audio_analysis` | [../../edicion-video/esquemas/audio-analysis.schema.json](../../edicion-video/esquemas/audio-analysis.schema.json) |
| `06_edicion/analisis_audio/audio_original.json` | `source_audio_analysis` | `audio-analysis.schema.json` (edicion-video) |
| `06_edicion/plan_edicion.json` | `edit_plan` | [../../edicion-video/esquemas/edit-plan.schema.json](../../edicion-video/esquemas/edit-plan.schema.json) |
| `06_edicion/timeline.json` | `timeline` | `edit-plan.schema.json` (edicion-video) |
| `06_edicion/exportaciones.json` | `export_record` | `export.schema.json` (edicion-video) |
| `07_validacion/resultado.json` | `validation_result` | `production.schema.json` |

Los esquemas `story` y `production` eligen la variante correcta según el valor de
`document_type`.

## 4. Identificadores estables

| Tipo | Patrón | Se asigna en |
| --- | --- | --- |
| Personaje | `CHARACTER_###` | Fase 01 |
| Locación | `LOCATION_###` | Fase 01 |
| Vehículo (uno por unidad) | `VEHICLE_###` | Fase 01 |
| Objeto | `PROP_###` | Fase 01 |
| Elemento especial | `SPECIAL_###` | Fase 01 o 03 |
| Evento narrativo | `EVENT_###` | Fase 01 |
| Hoja de referencia | `GRID_###` | Fase 03 |
| Imagen de referencia | `REFERENCE_###` | Fase 03 (una o más por grid; una regeneración crea un ID nuevo) |
| Clip | `CLIP_###` | Fase 04 |
| Excepción | `EXCEPTION_###` | Cualquier fase |
| Problema abierto | `ISSUE_###` | Cualquier fase |

- Numeración secuencial por tipo dentro de cada proyecto, empezando en `001`.
- Un ID **no cambia** aunque cambie la descripción, y **no se reutiliza**. Si un activo se
  elimina, su ID queda con `"retired": true`.
- El mismo activo conserva su ID en la historia, el inventario, los grids, los clips y la
  continuidad.

## 5. `project.json` (manifiesto)

- Se crea desde [plantillas/project.json](../plantillas/project.json).
- Campos clave:
  - `status` y `current_phase`.
  - `phases` (estado de cada fase), más `completed_phases` y `pending_phases`, que deben
    coincidir con `phases`.
  - Resúmenes de estado: `story_status`, `style_status`, `reference_status`, `video_status`,
    `edit_status` y `validation_status`, que son iguales al estado de las fases 01 a 06.
  - `final_video_path`: ruta del render final aprobado (o `null`).
  - `selected_style`, duraciones y modelos.
  - Rutas a los registros principales.
  - `important_dependencies`, `exceptions`, `unresolved_issues` y `document_index`.
- **Se actualiza** en cada cambio de estado, documento nuevo, versión nueva, excepción o
  problema, siempre con `updated_at`.
- `document_index` asigna una clave lógica (por ejemplo, `story_final`) a la ruta vigente y su
  versión. Las rutas del índice siempre deben existir.

## 6. Versiones e historial

- Cada documento lleva su `version` (entero que empieza en 1) en `document_index`. Los JSON la
  llevan además dentro de sí cuando su esquema lo prevé.
- Al reemplazar un entregable ya completado, haz lo siguiente:
  1. Copia la versión anterior a `_historial/<ruta_original_con_guiones>__v<N>.<ext>`, por
     ejemplo `_historial/05_videos_prompts_clip_003__v1.md`.
  2. Escribe la versión nueva en la ruta original.
  3. Aumenta la `version` en `document_index`.
- Un cambio de estilo crea una nueva versión en `estilo_seleccionado.json`, en su arreglo
  `history`.
- La compatibilidad hacia atrás se cuida así: un cambio de esquema que solo **añade** campos
  opcionales sube la versión menor; uno que rompe la estructura sube la versión mayor y requiere
  migrar los proyectos existentes, con aviso al usuario.

## 7. Validación de archivos

Después de escribir:

1. Vuelve a leer el archivo para confirmar que existe.
2. En el caso de un JSON, comprueba que se puede analizar, por ejemplo con
   `node -e "JSON.parse(require('fs').readFileSync(process.argv[1],'utf8'))" <archivo>` o
   `python -c "import json,sys;json.load(open(sys.argv[1],encoding='utf-8'))" <archivo>`.
3. Si hay un validador de JSON Schema disponible (por ejemplo, el paquete `jsonschema` de
   Python), valida el archivo contra su esquema. Si no lo hay, revisa a mano los campos
   obligatorios y los valores permitidos.
4. Solo entonces informa que el archivo quedó guardado.

## 8. Seguridad de la información

- Los proyectos pueden contener datos internos. No los compartas fuera del repositorio.
- Sugiere anonimizar nombres reales, direcciones, teléfonos o datos de clientes que aparezcan en
  las historias.
- No guardes credenciales ni claves de servicios de generación en ningún archivo del proyecto.
