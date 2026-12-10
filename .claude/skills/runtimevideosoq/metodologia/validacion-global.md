# Validación global y cierre (Fase 05)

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

## 7. Resultado

Escribe:

- `06_validacion/resultado.json` (`document_type: validation_result`), con cada comprobación y
  su resultado, el resumen y la decisión.
- `06_validacion/informe.md`, la versión legible: resumen, tabla de comprobaciones, `WARNING`
  y su impacto, `FAIL` con la fase y la skill responsable, excepciones vigentes y siguientes
  pasos.

Decisión:

| Resultado | Acción |
| --- | --- |
| Algún `FAIL` | `PHASE_05` queda en `NEEDS_REVISION`. Las fases de origen pasan a `NEEDS_REVISION`. Cada problema se registra en `unresolved_issues` con su responsable |
| Solo `PASS` y `WARNING` | `PHASE_05` y el proyecto pasan a `COMPLETED` |

## 8. Mensaje de cierre

Debe decir de forma explícita:

- Que el **paquete de generación** (historia, estilo, referencias y prompts) está listo y
  validado.
- Qué referencias o clips siguen pendientes de generar fuera del sistema, si hay alguno.
- Que **ningún video se ha producido** dentro de RuntimeVideos. La generación, el renderizado y el
  montaje son externos.
