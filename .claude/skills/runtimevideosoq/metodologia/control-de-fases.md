# Control de fases y dependencias

Máquina de estados del proyecto: transiciones válidas, dependencias, criterios de cierre y
excepciones.

---

## 1. Fases

| ID | Nombre | Responsable | Campo de resumen en `project.json` |
| --- | --- | --- | --- |
| `PHASE_00` | Inicialización | RuntimeVideosOq | — (solo en `phases`) |
| `PHASE_00R` | Análisis de referencia (**opcional**) | `analisis-visual` | — (solo en `phases`, si se usa) |
| `PHASE_01` | Historia | `desarrollo-historias` | `story_status` |
| `PHASE_02` | Estilo | `estilos` | `style_status` |
| `PHASE_03` | Referencias visuales | `generacion-prompts` módulo 01 | `reference_status` |
| `PHASE_04` | Prompts de video | `generacion-prompts` módulo 02 | `video_status` |
| `PHASE_05` | Edición y montaje | `edicion-video` | `edit_status` |
| `PHASE_06` | Validación y cierre | RuntimeVideosOq | `validation_status` |

## 2. Estados de fase

| Estado | Significado |
| --- | --- |
| `NOT_STARTED` | No se ha empezado |
| `IN_PROGRESS` | Se está trabajando |
| `BLOCKED` | No puede avanzar por una dependencia o un conflicto sin resolver |
| `AWAITING_USER` | Espera una respuesta o decisión del usuario |
| `AWAITING_EXTERNAL_ASSET` | Espera recursos externos (imágenes o clips generados fuera del sistema) |
| `COMPLETED` | Entregable creado, revisado y guardado |
| `NEEDS_REVISION` | Estaba completa, pero un cambio o la validación exige rehacer parte |

### 2.1 Transiciones válidas

```
NOT_STARTED → IN_PROGRESS | BLOCKED
IN_PROGRESS → AWAITING_USER | AWAITING_EXTERNAL_ASSET | BLOCKED | COMPLETED
AWAITING_USER → IN_PROGRESS | BLOCKED
AWAITING_EXTERNAL_ASSET → IN_PROGRESS | COMPLETED (con recursos o con excepción)
BLOCKED → IN_PROGRESS (al resolver la causa)
COMPLETED → NEEDS_REVISION
NEEDS_REVISION → IN_PROGRESS
```

Cada transición:

1. Actualiza `phases.<PHASE_ID>.status`, el campo de resumen y `updated_at`.
2. Pone `started_at` al pasar a `IN_PROGRESS` por primera vez y `completed_at` al llegar a
   `COMPLETED`.
3. Añade una entrada a `phase_history` con fecha, fase, estado anterior, estado nuevo y motivo.
4. Recalcula `completed_phases`, `pending_phases` y `current_phase`. La fase actual es la
   primera fase no completada en orden, salvo que el usuario esté trabajando en otra de forma
   deliberada, con una excepción registrada.

## 3. Estados del proyecto

| Estado | Cuándo |
| --- | --- |
| `ACTIVE` | Por defecto, mientras se trabaja |
| `PAUSED` | El usuario lo pausa o lo deja para otro momento |
| `COMPLETED` | `PHASE_06` en `COMPLETED` |
| `ARCHIVED` | El usuario lo archiva (no se borra nada) |

Si un proyecto `COMPLETED` recibe un cambio, vuelve a `ACTIVE` y la fase afectada pasa a
`NEEDS_REVISION`.

## 4. Dependencias

| Fase | Requiere |
| --- | --- |
| `PHASE_00R` | `PHASE_00` en `COMPLETED` y al menos una referencia aportada por el usuario |
| `PHASE_01` | `PHASE_00` en `COMPLETED`. Si existe `PHASE_00R`, debe estar en `COMPLETED` o haber una excepción (por ejemplo, el usuario quiere avanzar la historia mientras espera la respuesta de la IA externa) |
| `PHASE_02` | Historia suficientemente definida (`PHASE_01` en `COMPLETED`). Puede **empezar antes** si el usuario lo pide; en ese caso se registra una excepción y la fase no se cierra hasta revisar los conflictos con la historia final |
| `PHASE_03` | `PHASE_01` en `COMPLETED` y `PHASE_02` en `COMPLETED` |
| `PHASE_04` | Historia confirmada, estilo seleccionado, duración de clip definida, modelo de video definido (o salida independiente del modelo aceptada de forma explícita) y `PHASE_03` en `COMPLETED` (o autorización explícita para seguir sin referencias generadas) |
| `PHASE_05` | `PHASE_04` en `COMPLETED` (o excepción), clips depositados en `FinalClips/` y **confirmación del usuario** de que terminó de depositarlos (o autorización explícita para trabajar con un subconjunto, registrada como excepción) |
| `PHASE_06` | `PHASE_01` a `PHASE_05` en `COMPLETED`, o una excepción que explique cada faltante |

Antes de empezar una fase, comprueba sus dependencias. Si falta alguna:

1. Marca la fase como `BLOCKED` o no la empieces.
2. Explica qué falta y qué fase lo produce.
3. Ofrece completar la dependencia o registrar una excepción.

## 5. Criterios de cierre

| Fase | Cierre |
| --- | --- |
| `PHASE_00` | Existen `project.json`, `README.md`, `idea_original.md` y `brief.json`, todos válidos |
| `PHASE_00R` | `00_referencia/analisis.json` válido; al menos un informe con `visually_inspected: true`, o el modo `PROMPT_ONLY` con la respuesta externa cruzada; decisión sobre guardar el estilo registrada en `style_output` |
| `PHASE_01` | Existe `historia_final.md` completo; `historia.json` y `ficha_especificaciones.json` son válidos; narrativa, personajes, locaciones, vehículos, objetos, acciones y cronología están definidos; duración definida o pendiente explícita; continuidad revisada por la skill; ningún dato esencial en `PROPOSED` o `PENDING` |
| `PHASE_02` | `estilo_seleccionado.json` válido y `estilo_aplicado.md` escrito; sin conflictos bloqueantes con la historia |
| `PHASE_03` | Todos los activos con cobertura; prompts escritos para todos los grids; registro con todas las referencias requeridas en `REGISTERED` o `VALIDATED`, o excepción |
| `PHASE_04` | `configuracion.json`, `plan_clips.json` y `continuidad.json` válidos; un `clip_###.md` por cada clip; cobertura temporal sin huecos ni solapes; control de calidad del módulo 02 superado |
| `PHASE_05` | Render `FINAL` en `06_edicion/exportaciones.json` con estado `QC_PASSED` o `APPROVED`; archivo existente y reproducible; `informe_edicion.md` escrito; SHA-256 de `FinalClips/` igual al del inventario |
| `PHASE_06` | `informe.md` y `resultado.json` escritos; sin errores críticos |

**Invocar una skill no completa una fase.** Lo que la completa es el entregable revisado y
guardado.

## 6. Excepciones

Una excepción es una decisión **explícita del usuario** de saltar o relajar una dependencia o un
criterio de cierre. Nunca se crea por iniciativa propia.

Se registra en `project.json` → `exceptions`:

```json
{
  "exception_id": "EXCEPTION_001",
  "phase": "PHASE_04",
  "rule_bypassed": "PHASE_03 debe estar COMPLETED (referencias generadas)",
  "reason": "El usuario quiere probar el modelo de video antes de generar las referencias",
  "consequence": "Riesgo de inconsistencia visual entre clips; referencias marcadas como pendientes en cada clip",
  "authorized_by": "user",
  "created_at": "<fecha ISO del sistema>",
  "resolved": false
}
```

- Se cita en `README.md` (sección de pendientes) y en el informe de validación.
- Al cumplirse más tarde la dependencia, se marca `"resolved": true`.

## 7. Problemas abiertos

Los conflictos, datos faltantes o contradicciones se registran en `unresolved_issues`:
`issue_id`, `phase`, `source` (archivo o skill), `description`, `severity` (`CRITICAL`, `MAJOR`
o `MINOR`), `owner` (`user` o el nombre de la skill responsable), `created_at` y `resolved`.

Un problema `CRITICAL` abierto bloquea el cierre de su fase.
