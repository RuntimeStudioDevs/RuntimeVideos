# Administración de proyectos

Operaciones sobre los proyectos en `runtimeVideosProjects/`. Cada operación lee primero el estado
en disco y nunca asume lo que recuerda de la conversación.

---

## 1. Slug y nombre de carpeta

A partir del nombre del proyecto:

1. Pasa todo a minúsculas.
2. Quita los acentos y diacríticos (á→a, é→e, ñ→n, ü→u).
3. Sustituye cualquier carácter que no sea `a-z` o `0-9` por `_`.
4. Convierte varios `_` seguidos en uno solo y quita los `_` del principio y del final.
5. Si pasa de 40 caracteres, quita palabras vacías (de, la, el, en, y, con) y recorta sin
   partir palabras.
6. Si queda vacío o empieza por un número, antepón `proyecto_`.

Carpeta: `rtvp_<slug>/`. `project_id` = `rtvp_<slug>`.

Ejemplo: «Santa en Medellín» → `santa_en_medellin` → `rtvp_santa_en_medellin`. Si el usuario
prefiere un slug más corto, como `santa_medellin`, usa el suyo después de normalizarlo.

## 2. Crear proyecto

1. Si `runtimeVideosProjects/` no existe, créala.
2. Comprueba si `rtvp_<slug>/` existe:
   - Si existe, **no la toques**. Di que ya hay un proyecto con ese nombre, muestra su
     `project_name` y su fase actual, y pregunta si abrirlo o usar otro nombre (por ejemplo,
     `rtvp_<slug>_2`).
3. Ejecuta la Fase 00 de [ciclo-de-vida.md](ciclo-de-vida.md).
4. Comprueba que los archivos quedaron escritos: léelos de nuevo y valida el JSON.
5. Informa la ruta creada.

## 3. Listar proyectos

1. Recorre `runtimeVideosProjects/rtvp_*/project.json`.
2. Muestra una tabla con: nombre · slug · estado · fase actual · última actualización
   (`updated_at`). Ordénala por `updated_at`, de la más reciente a la más antigua.
3. Los proyectos `ARCHIVED` aparecen en una sección aparte.
4. Si una carpeta no tiene `project.json` o el JSON no es válido, lístala como «dañada o
   incompleta» y no la modifiques.

## 4. Abrir proyecto

1. Identifica el proyecto por slug, nombre o parecido. Si hay más de un candidato, pregunta.
2. Lee `project.json` y `README.md`.
3. Muestra un resumen corto:
   - Fase actual y estado.
   - Estilo, duraciones y modelos.
   - Pendientes (`unresolved_issues` y referencias en espera).
   - Siguiente acción válida.

## 5. Retomar proyecto

Para peticiones como «continuemos el proyecto» o «sigamos»:

1. Si el usuario no nombra el proyecto, busca los que estén en `ACTIVE` o `PAUSED`:
   - Si hay uno solo, ese es el proyecto.
   - Si hay varios, propón el de `updated_at` más reciente y pide confirmación mostrando los
     demás.
   - Si no hay ninguno, ofrece crear un proyecto o listar los archivados.
2. Lee `project.json`, luego `README.md` y luego los documentos de la fase actual (sección
   `document_index`).
3. Revisa los pendientes y los últimos entregables completados.
4. Determina la siguiente acción válida:

   | Estado de la fase actual | Siguiente acción |
   | --- | --- |
   | `IN_PROGRESS` en la Fase 01 | Leer `02_historia/ficha_trabajo.md` y pedir a `desarrollo-historias` que continúe desde la etapa pendiente, sin repetir preguntas respondidas |
   | `AWAITING_EXTERNAL_ASSET` en la Fase 00R | Preguntar si ya trae la respuesta de la IA externa para cruzarla |
   | `AWAITING_EXTERNAL_ASSET` en la Fase 03 | Preguntar qué imágenes ya se generaron y registrarlas |
   | `AWAITING_EXTERNAL_ASSET` en la Fase 05 | Comprobar `FinalClips/` contra el plan de clips: si están todos, empezar a editar; si faltan, decir cuáles y preguntar |
   | `IN_PROGRESS` en la Fase 05 | Leer `06_edicion/` (inventario, plan y exportaciones) y retomar desde el último paso de `edicion-video` registrado en los logs |
   | `AWAITING_USER` | Repetir solo la pregunta pendiente |
   | `NEEDS_REVISION` | Mostrar los problemas y devolverlos a la skill responsable |
   | `COMPLETED` | Comprobar las dependencias de la siguiente fase y empezarla |

5. Si el proyecto estaba `PAUSED`, pásalo a `ACTIVE`.
6. No repitas entrevistas completas ni regeneres entregables ya completos.

## 6. Actualizar proyecto

- Modifica solo el documento canónico del dato que cambia (ver
  [persistencia-datos.md](persistencia-datos.md) §2) y conserva el resto.
- Al cambiar un dato confirmado de la historia o del estilo, hace falta autorización explícita
  del usuario. Además, el cambio debe pasar por la skill responsable.
- Actualiza `updated_at`, la versión del documento y `README.md`.

## 7. Regenerar un entregable (análisis de impacto)

Antes de regenerar, calcula qué depende de lo que cambia:

| Cambia | Impacto |
| --- | --- |
| Sección de la historia (evento, acción) | `historia.json` → clips que cubren ese evento → continuidad de los clips vecinos → validación |
| Apariencia de un personaje, vehículo u objeto | `ficha_especificaciones.json` → su entrada en `inventario.json` → grid y prompt de imagen que lo contienen → referencia (`NEEDS_REVISION`) → clips donde aparece → validación |
| Locación | Igual que el anterior, para la locación y sus grids |
| Nueva referencia o reanálisis (Fase 00R) | `00_referencia/analisis.json` → si cambia el ADN, nueva versión del estilo creado → todo lo que depende del estilo (ver la fila siguiente) |
| Estilo (nueva versión) | `estilo_seleccionado.json` (nueva versión) → **todos** los prompts de imagen y referencias → todos los clips → validación |
| Duración de clip o modelo de video | `configuracion.json` → `plan_clips.json` → todos los prompts de clip → continuidad → validación |
| Una sola imagen de referencia | Su registro → clips que la usan (solo la sección C, salvo que cambie el aspecto) |
| Un solo prompt de clip | Ese clip → continuidad con el anterior y el siguiente → si ya hay edición: el clip regenerado en `FinalClips/`, su análisis, los segmentos del plan que lo usan, la línea de tiempo y un nuevo render |
| Un clip regenerado en `FinalClips/` | Inventario (nueva huella SHA-256, con aviso de cambio) → su análisis visual → segmentos del plan → línea de tiempo → render nuevo → validación |
| Música | `estructura_musical.json` → sincronizaciones del plan → línea de tiempo → render nuevo → validación |
| Plan de edición (corte, color, audio) | `plan_edicion.json` (nueva versión) → `timeline.json` → render nuevo → validación |

Procedimiento:

1. Muestra al usuario la lista de impacto y pide confirmación.
2. Guarda la versión anterior (ver [persistencia-datos.md](persistencia-datos.md) §6).
3. Regenera mediante la skill responsable **solo** lo afectado.
4. Marca como `NEEDS_REVISION` lo que dependa del cambio y aún no se haya rehecho.
5. Actualiza `project.json` y `README.md`.

No regeneres contenido que no esté afectado.

## 8. Archivar y pausar

- **Pausar:** `status` pasa a `PAUSED`, normalmente a pedido del usuario. Se retoma con §5.
- **Archivar:** `status` pasa a `ARCHIVED`, con `archived_at` y motivo. **No se borra nada.** Un
  proyecto archivado se puede reactivar a `ACTIVE` si el usuario lo pide.
- **Borrar:** solo con autorización explícita del usuario, después de mostrarle la ruta exacta y
  advertirle que no se puede deshacer. Por defecto, recomienda archivar.

## 9. Aislamiento entre proyectos

- Trabaja sobre un único proyecto activo por operación. Indica su `project_id` en cada mensaje
  de transición.
- Nunca copies datos de un proyecto a otro sin que el usuario lo pida expresamente. Si lo pide,
  crea IDs nuevos en el proyecto de destino.
- Todas las rutas dentro de los JSON son relativas a la raíz del proyecto.
