# Plantilla — Prompt de video por clip y paquete de video

Cada clip tiene un prompt **autocontenido** con las secciones A–K. Por defecto, el texto del
prompt va en inglés; las notas para el usuario van en su idioma y fuera del bloque copiable. Se
guarda como `producciones/<slug>/05_prompts-de-video.md`.

---

## 1. Entrega de cada clip

````markdown
### CLIP_NN — <evento narrativo> · <inicio global>–<fin global> · <duración> s

**Referencias para adjuntar en el modelo:** BOARD_CHAR_01 (CHARACTER_01), BOARD_LOC_02 (LOCATION_02) …
<Si alguna está pendiente: "PENDIENTE — BOARD_VEH_01 aún no generada; el prompt describe el vehículo completo.">
**Notas (fuera del prompt):** <transición de entrada, elementos PROPUESTOS si los hay, selección de referencias limitada y su motivo>

```text
[A. CLIP IDENTIFICATION]
Clip NN of TOTAL. Global time <mm:ss>–<mm:ss>. Duration <n> seconds. Story section: <inicio/desarrollo/clímax/cierre>. Story event: <E0X name>.

[B. NARRATIVE OBJECTIVE]
<1–2 sentences: what this clip must communicate within the full story.>

[C. REFERENCE IMAGES]
Use the attached reference images as identity anchors:
- <BOARD_ID> → <ASSET_ID> <name>: <what to take from it — face, outfit, colors / architecture / exact vehicle geometry and color>.
(only assets present in this clip; pending references flagged as "not attached, follow text description")

[D. INITIAL STATE]
Location: <LOCATION_ID canonical specification, condensed but complete for what is visible>.
Time and weather: <…>. Lighting: <sources, color, direction, intensity>.
Characters: <ASSET_ID name — canonical appearance; exact position, posture, orientation, what is in hands, expression>.
Vehicles: <ASSET_ID — model, color, position, orientation, state>.
Objects: <ASSET_ID — quantity, position, state>.
Spatial relationships: <distances and relative positions>.

[E. TEMPORAL PROGRESSION]
00:00–00:01 <…>
00:01–00:04 <continuous action described as start → middle → end>
…
00:0X–00:NN <final moment>

[F. CHARACTER BEHAVIOR]
<movements, gestures, facial expressions, body language, interactions, emotional behavior visible on screen>.

[G. ENVIRONMENT AND SPATIAL CONTINUITY]
<exact location, relevant architecture, object positions, movement paths with direction, environmental conditions that stay constant>.

[H. VISUAL IDENTITY]
<style DNA applied to this clip: format/aspect ratio, realism, palette, lighting character, texture/grain, camera framing and movement as defined or approved for the style>.

[I. CONTINUITY CONSTRAINTS]
<the specific invariants for this clip: outfit details, vehicle color/model, object count, door states, light states…>.

[J. FINAL STATE]
<exact end positions, postures, object locations, states — usable as next clip's start>.

[K. GENERATION CONSTRAINTS]
<only restrictions relevant to this clip: e.g. single Santa Claus only; both motorcycles remain parked and unchanged; exactly 3 gifts; no daylight; no cut or scene change within the clip>.
```
````

### Reglas de redacción
- **Prohibido:** «same as before», «continue the previous scene», «the established house»,
  «keep the same motorcycle». Escribe la descripción completa.
- Las especificaciones canónicas salen del [inventario](inventario-de-activos.md). Puedes
  condensarlas, pero sin perder rasgos de identidad, colores ni modelo.
- Respeta la longitud máxima del modelo. Si hay que recortar, recorta en este orden: adjetivos
  redundantes, F y G cuando repiten a E, y descripciones de activos que se ven poco. Nunca
  recortes la identidad de los personajes, el modelo y el color de los vehículos, la cantidad
  de objetos ni el estado final.
- Si el modelo no interpreta marcas de tiempo, convierte la sección E en fases («First…,
  then…, finally…») y entrega el desglose temporal como nota.

## 2. Estructura del paquete completo

```markdown
# PAQUETE DE GENERACIÓN DE VIDEO — <título>

## 1. Configuración del proyecto
<sección 1 de plan-de-clips.md>

## 2. Registro de activos
| ID | Nombre | Categoría | Referencia |
| --- | --- | --- | --- |

## 3. Segmentación temporal
| Clip | Inicio global | Fin global | Duración | Evento narrativo |
| --- | --- | --- | --- | --- |

## 4. Mapeo de referencias
<sección 4 de plan-de-clips.md>

## 5. Prompts individuales
<CLIP_01 … CLIP_NN en orden, cada uno con el formato de la sección 1 de esta plantilla>

## 6. Registro de continuidad
<registro-de-continuidad.md>

## 7. Verificación final de cobertura
- [ ] Cada evento narrativo está representado
- [ ] Duración total cubierta, sin intervalos faltantes
- [ ] Sin eventos duplicados
- [ ] Cada clip tiene inicio y final coherentes
- [ ] Cada clip tiene las referencias correctas
- [ ] Rasgos confirmados preservados
- [ ] Transiciones explicadas
Pendientes: <imágenes por generar, datos propuestos sin aprobar, ⚠️>
```
