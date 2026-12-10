# Validación global y cierre (Fase 06)

Control de calidad de todo el proyecto. Comprueba que los entregables de las fases encajan entre
sí. No sustituye los controles internos de cada skill: los complementa revisando el proyecto de
punta a punta.

Cada punto se califica:

- `PASS`: cumple.
- `WARNING`: desviación menor que se declara.
- `FAIL`: error crítico que impide cerrar.

---

## 1. Integridad de archivos y manifiesto

- [ ] `project.json` se puede leer como JSON, cumple su esquema y su `project_id` coincide con
      la carpeta.
- [ ] Cada ruta de `document_index` existe, y no hay entregables de fases completadas fuera del
      índice.
- [ ] Todos los JSON se pueden leer, cumplen su esquema y tienen el `project_id` correcto.
- [ ] `completed_phases`, `pending_phases`, los campos de resumen y `phases` coinciden entre sí.
- [ ] `README.md` refleja el estado actual.
- [ ] No hay datos de otro proyecto: revisa el `project_id` de cada JSON y que las rutas sean
      internas.

## 2. Historia

- [ ] `historia_final.md` está completo (sus 13 secciones).
- [ ] Ningún dato esencial está en `PROPOSED` o `PENDING`.
- [ ] Los eventos de `historia.json` están ordenados, sin solapes, y su suma coincide con la
      duración total.

## 3. Estilo

- [ ] `estilo_seleccionado.json` apunta a una ficha existente en `.claude/skills/estilos/`.
- [ ] Si hubo Fase 00R y se creó un estilo, `00_referencia/analisis.json` → `style_output` apunta
      a la misma ficha, y el estilo está en el catálogo de `estilos`.
- [ ] La versión de estilo usada en los prompts de imagen y de video es la vigente.
- [ ] Los rasgos fijos del estilo aparecen en `prompts_imagenes.md` y en cada `clip_###.md`.

## 4. Referencias

- [ ] Cada entidad de `ficha_especificaciones.json` (no retirada) está en `inventario.json` con
      el mismo ID.
- [ ] Cada activo del inventario tiene cobertura en algún `GRID_###`.
- [ ] Cada `GRID_###` tiene su prompt en `prompts_imagenes.md` y al menos una `REFERENCE_###`.
- [ ] Cada referencia en `GENERATED`, `REGISTERED` o `VALIDATED` tiene un `file_path` que existe
      de verdad.
- [ ] Ninguna referencia figura como disponible sin archivo.
- [ ] Las referencias pendientes están cubiertas por una excepción.

## 5. Clips

- [ ] Cada `CLIP_###` de `plan_clips.json` tiene su `05_videos/prompts/clip_###.md`.
- [ ] La cobertura temporal empieza en 0, no tiene huecos ni solapes y termina en la duración
      total.
- [ ] Cada `EVENT_###` está cubierto por al menos un clip.
- [ ] La duración de cada clip la admite el modelo según `configuracion.json`, o hay una
      excepción.
- [ ] Las referencias asignadas a cada clip existen en `registry.json`. Las pendientes están
      marcadas como tales.
- [ ] Ningún clip menciona activos que no estén en el inventario.

## 6. Continuidad

Usa `continuidad.json`:

- [ ] Estado inicial de `CLIP_n+1` = estado final de `CLIP_n`, más la transición declarada.
- [ ] **Personajes:** ropa y rasgos sin cambios no justificados; entradas y salidas explicadas.
- [ ] **Locaciones:** luz, clima y hora coherentes con el tiempo global.
- [ ] **Vehículos:** modelo, color, posición y orientación coherentes.
- [ ] **Objetos:** cantidades conservadas y movimientos con causa.

## 7. Edición y exportación

Usa `06_edicion/` (el control de calidad detallado ya lo hizo `edicion-video`; aquí se
comprueba que encaja con el resto del proyecto):

- [ ] `configuracion.json`, `inventario_clips.json`, `plan_edicion.json`, `timeline.json` y
      `exportaciones.json` se pueden leer y cumplen los esquemas de `edicion-video`.
- [ ] Hay un render `FINAL` en estado `QC_PASSED` o `APPROVED`, su archivo existe y coincide con
      `final_video_path` de `project.json`.
- [ ] `originals_integrity.all_match_inventory` es `true`: `FinalClips/` no se modificó.
- [ ] Cada clip descartado o recortado tiene un motivo registrado en el plan.
- [ ] `event_coverage` cubre todos los `EVENT_###` de `historia.json`, o las ausencias están
      aprobadas por el usuario.
- [ ] El plan y el render final apuntan a la misma versión de plan y de línea de tiempo.
- [ ] Toda descarga de música, instalación o descarga de modelos tiene autorización registrada
      en `configuracion.json`.
- [ ] `informe_edicion.md` existe.

## 8. Resultado

Escribe:

- `07_validacion/resultado.json` (`document_type: validation_result`), con cada comprobación y
  su resultado, el resumen y la decisión.
- `07_validacion/informe.md`, la versión legible: resumen, tabla de comprobaciones, `WARNING`
  y su impacto, `FAIL` con la fase y la skill responsable, excepciones vigentes y siguientes
  pasos.

Decisión:

| Resultado | Acción |
| --- | --- |
| Algún `FAIL` | `PHASE_06` queda en `NEEDS_REVISION`. Las fases de origen pasan a `NEEDS_REVISION`. Cada problema se registra en `unresolved_issues` con su responsable |
| Solo `PASS` y `WARNING` | `PHASE_06` y el proyecto pasan a `COMPLETED` |

## 9. Mensaje de cierre

Debe decir de forma explícita:

- Que el **paquete de generación** (historia, estilo, referencias y prompts) está listo y
  validado.
- La ruta del **video final montado** dentro del sistema (`final_video_path`) y su estado de
  control de calidad.
- Que las **imágenes de referencia y los clips** se generaron fuera del sistema, con los modelos
  del usuario; RuntimeVideos solo los montó, sin modificar los originales.
- Qué clips conviene regenerar o qué `WARNING` quedaron aceptadas, si hay alguno.
