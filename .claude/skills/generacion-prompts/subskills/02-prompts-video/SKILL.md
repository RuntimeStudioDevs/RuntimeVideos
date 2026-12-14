# Módulo 02 — Prompts de video

> Módulo de trabajo de la skill `generacion-prompts`. No se activa por sí solo: el orquestador
> ([../../SKILL.md](../../SKILL.md)) lo lee y sigue este procedimiento.

## Responsabilidad

Convertir la historia completa en una serie de prompts de video **individualmente ejecutables**,
uno por clip. Cada uno debe ser autocontenido, tener una progresión temporal detallada, usar las
referencias correctas y dejar el clip en un estado final que conecte con el siguiente.

**No** genera videos, **no** edita, **no** inventa eventos que no estén en la historia y
**no** cambia el estilo.

## Entradas

Revisa todas antes de empezar. Busca primero en la conversación y en la carpeta de producción.

| # | Entrada | Si falta |
| --- | --- | --- |
| 1 | Narrativa completa y desglose cronológico de la historia | Bloquea: pídela |
| 2 | Estilo confirmado | Bloquea: pídelo |
| 3–6 | Fichas de personajes, locaciones, vehículos y objetos | Tómalas del inventario de activos |
| 7 | Prompts de imagen (Etapa 1) | Si no existen, ofrece hacer la Etapa 1 o seguir sin referencias |
| 8 | Imágenes de referencia reales | Márcalas como PENDIENTE; no bloquea |
| 9 | Registro de referencias | Créalo desde el plan si falta |
| 10 | Duración total | Tómala de la historia; si no está, pregúntala |
| 11 | Duración de cada clip | Pregúntala siempre que no esté explícita |
| 12 | Modelo de video | Pregúntalo si cambia la duración posible, el número de referencias o el formato |

Si el usuario pide prompts sin referencias, explícale el riesgo (deriva de identidad, colores y
modelos entre clips) y sigue solo si lo aprueba o lo delega.

## Procedimiento

### Paso 1 — Configuración
Llena la sección 1 de [plan-de-clips.md](../../plantillas/plan-de-clips.md) con estos datos:

- Título.
- Estilo.
- Duración total.
- Duración de cada clip.
- Modelo de video y sus límites, con la fuente de cada dato.
- Disponibilidad de las referencias.

### Paso 2 — Segmentación
Aplica [segmentacion-temporal.md](../../metodologia/segmentacion-temporal.md):

1. Lee la historia completa.
2. Extrae los eventos.
3. Busca los puntos naturales de corte.
4. Arma los clips.
5. Trata el tiempo sobrante.

Construye la tabla de segmentación y comprueba que cubre de `00:00` al final sin huecos ni
solapes.

### Paso 3 — Mapeo de referencias
Para cada clip, elige solo los activos que aparecen en él y la referencia de cada uno. El orden
de prioridad es:

1. Identidad del personaje.
2. Locación.
3. Vehículo.
4. Objeto.
5. Estilo.

Si el modelo admite pocas imágenes, elige las más críticas y justifica la elección en una
línea. No uses IDs que no estén en el registro.

### Paso 4 — Estado inicial
El estado inicial del clip N es el estado final del clip N−1, salvo una transición declarada
(ver [continuidad-entre-clips.md](../../metodologia/continuidad-entre-clips.md)).

### Paso 5 — Escribir cada prompt
Usa [prompt-de-video.md](../../plantillas/prompt-de-video.md) con sus secciones de la A a la K:

- **A.** Identificación.
- **B.** Objetivo narrativo.
- **C.** Referencias.
- **D.** Estado inicial.
- **E.** Progresión temporal.
- **F.** Comportamiento de los personajes.
- **G.** Entorno y continuidad espacial.
- **H.** Identidad visual.
- **I.** Restricciones de continuidad.
- **J.** Estado final.
- **K.** Restricciones de generación.

Reglas:

- Copia en cada prompt la especificación canónica de los activos que aparecen. No escribas
  «el mismo personaje».
- La progresión temporal indica qué pasa, cuándo, quién lo hace, dónde, cómo, qué cambia, qué
  se mantiene y cómo queda. Las acciones continuas pueden ocupar varios segundos; no metas una
  acción distinta por segundo.
- Describe el movimiento físico completo: posición inicial, dirección, velocidad, postura,
  interacción y posición final.
- La identidad visual sale del estilo seleccionado. Puedes traducir sus reglas de cámara,
  encuadre, luz y textura a este clip, pero no inventes una estética nueva. Si el estilo no
  define algo que el modelo necesita, como el encuadre, propónlo y márcalo como PROPUESTO en la
  entrega, fuera del prompt.
- Las restricciones de la sección K tienen que ser relevantes para el clip. Evita listas
  negativas genéricas.
- Adapta el formato al modelo, por ejemplo con marcas de tiempo literales o con una progresión
  narrativa por fases. La intención temporal se conserva en ambos casos.
- **Imagen a video (con fotograma inicial):** la imagen ya fija el aspecto. El prompt describe
  sobre todo **lo que cambia**: el movimiento de cámara primero, después la acción y el estado
  final. No describas otra vez lo que la imagen ya muestra con palabras distintas, porque el
  modelo puede intentar «corregir» la imagen y romper la continuidad. La especificación canónica
  de los activos sigue siendo obligatoria (regla de arriba), pero como ancla de identidad, no
  como descripción de la escena. Igual en imagen a imagen: describe solo el cambio. Fuente:
  práctica documentada por Higgsfield (`higgsfield-ai/skills`,
  `higgsfield-generate/references/prompt-engineering.md`, MIT; revisado el 2026-12-10).
- **Reglas de oficio para evitar artefactos frecuentes** (adaptadas de
  `mojomast/open-higgsfield-skills`: `shot-planning/references/zerofield-shot-beats.md` y
  `shot-transitions/references/seam-presets.py.txt`, MIT; revisado el 2026-12-14):
  - **Sin marcas de cámara ni lentes:** no escribas marcas comerciales de cámaras u ópticas en el
    prompt (pueden imprimirse como logos sobre objetos); usa la distancia focal en mm y el lenguaje
    de cámara.
  - **Planos detalle (*insert shots*) sin etiqueta de personaje:** cuando solo se vea una mano, un
    objeto o una manga, vincula únicamente la locación/objeto y describe la parte visible; etiquetar
    al personaje completo induce al modelo a dibujar una segunda figura.
  - **Terminar en pausa (`hold`):** cierra la acción del clip dejando un breve reposo al final en
    vez de cortar a mitad de un gesto brusco, para evitar movimientos erráticos en los últimos
    fotogramas.
  - **Transiciones en clips > 5 s:** si el clip usa primer y último fotograma (FLF2V) para pasar de
    un plano A a uno B, concentra el cambio en una **ventana central de ~3 s** (reposo breve al
    inicio y al final) para evitar que el modelo estire un *morph* artificial durante todo el clip.
  - **De fallo de QA a restricción en el prompt:** si un clip previo falló en revisión visual,
    traduce el defecto a una restricción concreta en la sección K (p. ej. `"One person only"`,
    `"Steady exposure"`) antes de reintentar, en lugar de cambiar solo la semilla.

### Paso 6 — Registro de continuidad
Llena [registro-de-continuidad.md](../../plantillas/registro-de-continuidad.md) clip por clip y
compara cada inicio con el final anterior.

### Paso 7 — Control de calidad
Aplica las secciones «Etapa 2» y «Validación global» de
[control-de-calidad.md](../../metodologia/control-de-calidad.md).

## Entrega: PAQUETE DE GENERACIÓN DE VIDEO

1. Configuración del proyecto.
2. Registro completo de activos con sus IDs.
3. Tabla de segmentación temporal: clip, inicio global, fin global, duración y evento.
4. Mapeo de referencias por clip.
5. Prompts individuales en orden cronológico, cada uno en su propio bloque de código y
   copiable por separado. Nunca un prompt gigante y nunca un clip omitido.
6. Registro de continuidad.
7. Verificación final de cobertura.

Si hay muchos clips, entrega por tandas (por ejemplo, de 4 en 4) y guarda cada tanda en la
carpeta de producción. Indica cuántos clips faltan.

## Operaciones puntuales

- **Regenerar el clip N:** reescribe solo ese prompt y revisa la continuidad con N−1 y N+1. Si
  cambia su estado final, avisa de que N+1 también debe revisarse.
- **Recalcular la segmentación:** cuando cambie la duración de los clips o el modelo, rehaz la
  tabla, marca como obsoletos los prompts anteriores y genera los nuevos.
- **Llegada de imágenes reales después de los prompts:** actualiza la sección C de cada clip.
  El resto del texto solo cambia si la imagen aprobada difiere de la especificación.

## Interacción con el orquestador

Devuelve el paquete, el registro de continuidad y el estado de la etapa. El orquestador ejecuta
la Etapa 3.
