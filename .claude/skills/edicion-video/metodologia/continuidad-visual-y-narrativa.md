# Continuidad visual y narrativa

Objetivo: comprobar que cada clip cuenta la parte de la historia que le toca y que los clips
encadenan bien entre sí. Los hallazgos se registran **antes** de planificar la edición.

---

## 1. Contraste de cada clip con sus fuentes

Para cada `fc_NNN`, con su clip esperado `CLIP_NNN`:

| Fuente | Qué se compara |
| --- | --- |
| `05_videos/prompts/clip_NNN.md` | Las secciones D (estado inicial), E (progresión), I (restricciones) y J (estado final) frente a lo que realmente se ve |
| `05_videos/plan_clips.json` | El evento narrativo, la duración y los activos esperados |
| `04_referencias/inventario.json` + imágenes registradas | La identidad de personajes, vehículos, objetos y locaciones |
| `03_estilo/estilo_seleccionado.json` | Los rasgos fijos: formato, luz, paleta, textura |
| `02_historia/historia_final.md` | El sentido del evento dentro del relato |

Resultado (`matches_prompt`):

- `MATCH`: el contenido corresponde al prompt, con variaciones menores.
- `PARTIAL`: el evento correcto con desviaciones relevantes (falta una acción, un objeto, etc.).
- `MISMATCH`: el clip no representa el evento esperado. Puede que sea de otro evento, que esté
  mal numerado o que sea un error de generación.
- `UNVERIFIED`: no se pudo inspeccionar visualmente.

**El nombre del archivo no prueba el contenido.** Si `fc_004` muestra en realidad el evento de
`CLIP_006`, regístralo y pregunta al usuario antes de reordenar.

## 2. Continuidad entre clips consecutivos

Compara el **último fotograma** de N con el **primer fotograma** de N+1, junto con
`05_videos/continuidad.json`:

- Posición y orientación de cada personaje y vehículo.
- Ropa, accesorios y lo que cada personaje lleva en las manos.
- Objetos (cantidad y ubicación).
- Luz, clima y hora.
- Dirección del movimiento (regla de los 180°: si alguien sale por la derecha, debe entrar por
  la izquierda en el clip siguiente, salvo que haya un cambio justificado).
- Tipo de transición previsto (`CONTINUOUS`, `TIME_ELAPSED`, etc.): un salto es válido solo si
  la transición lo contempla.

### 2.1 Rigor de auditoría en las uniones
Adaptado de `continuity-check` (`zerofield-continuity-check.md`, `mojomast/open-higgsfield-skills`,
MIT; revisado el 2026-12-14):

- **Niveles de certeza:** marca cada posible ruptura como `CONFIRMADO` (evidencia clara en ambos
  fotogramas), `PROBABLE` (indicio fuerte) o `REVISAR` (duda por desenfoque o ángulo). Ante duda,
  nunca declares una ruptura como confirmada.
- **Cobertura cerrada:** al cerrar la revisión de uniones debe cumplirse
  `uniones_revisadas + uniones_no_revisadas_con_motivo = total_uniones`.
- **Prioridad de inspección:** revisa con especial rigor las uniones que incluyan primeros planos
  frontales y cambios de expresión o mirada, donde los saltos de continuidad se notan primero.
- **Invalidación en cascada (`stale`):** si un clip se reemplaza, reordena o recorta en un extremo,
  las uniones adyacentes (`N-1 → N` y `N → N+1`) pasan automáticamente a estado `stale` y deben
  re-verificarse antes de exportar.

## 3. Qué hacer con cada problema

| Problema | Opciones de edición (de menos a más invasiva) | Fuera del alcance de la edición |
| --- | --- | --- |
| Artefacto en un tramo | Recortar ese tramo si el resto del clip cuenta el evento | Regenerar el clip |
| Inicio o final que no encaja | Recortar los extremos; ocultar el salto con un corte o una transición **justificados** | Regenerar |
| Diferencia de color | Corrección técnica ([correccion-de-color.md](correccion-de-color.md)) | — |
| Personaje con otra apariencia | Usar solo los tramos correctos | Regenerar: no se «arregla» en edición |
| Clip del evento equivocado | Reordenar, si el usuario lo confirma | Regenerar el que falta |
| Evento ausente o clip inservible | Informar del hueco en la narrativa | Regenerar; **no** inventar un puente ni cambiar la historia |

Reglas:

- No alteres la historia para disimular un error de generación.
- No uses transiciones para tapar errores si no tienen una justificación narrativa, visual o
  musical.
- Toda decisión (recortar, reordenar, descartar o pedir regenerar) se registra con su motivo.
- Si el problema compromete la historia, el plan no se ejecuta hasta que el usuario decida:
  regenerar el clip, aceptar la desviación u omitir el evento con su aprobación.

## 4. Informe previo al plan

Antes de planificar, presenta al usuario una tabla:

| Clip | Correspondencia | Problemas | Tramo utilizable | Recomendación |
| --- | --- | --- | --- | --- |
| fc_003 / CLIP_003 | PARTIAL | El gorro cambia de color en 00:06 | 00:00–00:06 | Recortar en 00:06 o regenerar |

Guárdala en `informe_edicion.md`, sección «Hallazgos previos».
