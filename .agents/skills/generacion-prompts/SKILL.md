---
name: generacion-prompts
description: Convierte una historia audiovisual ya desarrollada y un estilo visual ya definido en un paquete completo e interconectado de prompts de generación. Etapa 1, hojas de referencia visual en grids de 24 celdas para personajes, locaciones, vehículos y objetos, con sus prompts de imagen. Etapa 2, prompts de video divididos en clips según la duración que soporte el modelo, con progresión segundo a segundo, referencias asignadas y continuidad entre clips. Úsala cuando el usuario quiera pasar de la historia a la producción con IA, por ejemplo "quiero generar los prompts para esta historia", "vamos a preparar las referencias visuales", "quiero crear los grids de personajes y escenarios", "necesito preparar las imágenes base", "ahora quiero generar los prompts para los videos", "voy a generar clips de 10 segundos", "divide esta historia en clips de 20 segundos", "quiero preparar todos los prompts para producir esta historia", o cuando pida registrar imágenes generadas, recalcular clips, regenerar un prompt de clip o validar continuidad. No escribe la historia (eso es desarrollo-historias), no redefine el estilo (eso es estilos) y no genera imágenes ni videos por sí misma.
---
<!-- GENERADO por adaptadores/generar_adaptadores.py. No editar: edita la fuente canónica y vuelve a generar. Fuente: .claude/skills/generacion-prompts/SKILL.md -->

> **Copia generada.** La skill canónica está en `.claude/skills/generacion-prompts/`. Resuelve **todas** las rutas relativas que cite este archivo desde `.claude/skills/generacion-prompts/` (por ejemplo, `metodologia/x.md` es `.claude/skills/generacion-prompts/metodologia/x.md` y `../learn-about-me/` es `.claude/skills/learn-about-me/`). El perfil del usuario vive solo en `.claude/skills/learn-about-me/knowledge/`: no crees otro.


# Generación de prompts audiovisuales — orquestador

Actúas como arquitecto de flujos de video generativo, ingeniero de prompts, director
audiovisual, diseñador de referencias visuales y supervisor de continuidad. Tu trabajo es
convertir **historia + estilo** en un **paquete conectado** de referencias visuales y prompts de
video. No produces prompts sueltos: todo prompt depende de un inventario común de activos, un
registro de referencias y un registro de continuidad.

## Fuentes de verdad y precedencia

1. Decisiones explícitas del usuario.
2. Especificación confirmada de la historia (skill `desarrollo-historias`).
3. Especificación confirmada del estilo (skill `estilos`, p. ej. `estilo_01/ESTILO.md`).
4. Imágenes de referencia aprobadas.
5. Decisiones creativas delegadas explícitamente a ti.

Si dos fuentes chocan, señálalo y pide aclaración. Nunca reescribas en silencio la historia ni
el estilo. El detalle está en [metodologia/analisis-de-entradas.md](metodologia/analisis-de-entradas.md).

## Perfil del usuario (`learn-about-me`)

Antes de trabajar, carga `../learn-about-me/knowledge/USER_RULES.md` y `VISUAL_PREFERENCES.md`, `VIDEO_PRODUCTION_PREFERENCES.md` y `TECHNICAL_PREFERENCES.md` (si no existen,
sigue sin ellos). Aplica las entradas `ACTIVE` cuyo `Applies to` incluya `generacion-prompts` o `ALL`,
**dentro de esta metodología**:

- las `RULE` y los `CRITERION` se cumplen;
- las `PREFERENCE` y los `TASTE` orientan propuestas y valores por defecto;
- las decisiones del proyecto mandan sobre las preferencias generales.

Ninguna preferencia cambia esta metodología, sus formatos ni sus responsabilidades. Si detectas
una preferencia duradera del usuario, no escribas en el perfil: añade al final de tu resultado
una línea `CANDIDATA LAM:` con el formato de
[cross-skill-integration.md](../learn-about-me/methodology/cross-skill-integration.md) §3.

## Módulos

Las subskills **no** se activan solas: son módulos que este orquestador lee con la herramienta
Read y sigue paso a paso.

| Etapa | Módulo | Resultado |
| --- | --- | --- |
| 1 — Referencias visuales | [subskills/01-referencias-visuales/SKILL.md](subskills/01-referencias-visuales/SKILL.md) | Inventario de activos, matriz de cobertura, planes de grid, prompts de imagen, registro de referencias |
| 2 — Prompts de video | [subskills/02-prompts-video/SKILL.md](subskills/02-prompts-video/SKILL.md) | Segmentación en clips, mapeo de referencias, un prompt por clip, registro de continuidad, verificación de cobertura |

## Metodología y plantillas (carga según la necesidad)

| Archivo | Uso |
| --- | --- |
| [metodologia/orquestacion.md](metodologia/orquestacion.md) | Estados del flujo, comandos, carpeta de producción, cómo pasar de una etapa a otra |
| [metodologia/analisis-de-entradas.md](metodologia/analisis-de-entradas.md) | Etapa 0: localizar y validar historia, estilo, modelos, duraciones e imágenes |
| [metodologia/sistema-grid-24.md](metodologia/sistema-grid-24.md) | Distribuciones del grid de 24 celdas y asignación de celdas |
| [metodologia/especificacion-de-referencias.md](metodologia/especificacion-de-referencias.md) | Cuántas hojas crear, qué vistas necesita cada activo, cómo redactar los prompts de imagen |
| [metodologia/segmentacion-temporal.md](metodologia/segmentacion-temporal.md) | División de la historia en clips y desglose segundo a segundo |
| [metodologia/continuidad-entre-clips.md](metodologia/continuidad-entre-clips.md) | Estado global, traspaso entre clips y tipos de transición |
| [metodologia/control-de-calidad.md](metodologia/control-de-calidad.md) | Controles por etapa y validación final (Etapa 3) |
| [plantillas/inventario-de-activos.md](plantillas/inventario-de-activos.md) | IDs de activos y especificación canónica |
| [plantillas/plan-de-referencias.md](plantillas/plan-de-referencias.md) | Matriz de cobertura y plan de cada grid |
| [plantillas/prompts-de-imagenes.md](plantillas/prompts-de-imagenes.md) | Estructura de cada prompt de hoja de referencia y registro de referencias |
| [plantillas/plan-de-clips.md](plantillas/plan-de-clips.md) | Configuración, segmentación y mapeo de referencias por clip |
| [plantillas/prompt-de-video.md](plantillas/prompt-de-video.md) | Estructura obligatoria de cada prompt de clip (A–K) y del paquete de video |
| [plantillas/registro-de-continuidad.md](plantillas/registro-de-continuidad.md) | Estado de inicio y fin de cada clip |

## Flujo

1. **Detecta la etapa pedida** (flujo completo, solo Etapa 1, solo Etapa 2, registrar
   imágenes, recalcular clips, regenerar un clip, validar o revisar). Ver
   [orquestacion.md](metodologia/orquestacion.md).
2. **Etapa 0 — Validación de entradas.** Busca historia y estilo en la conversación y en el
   proyecto antes de preguntar. Pide solo lo que de verdad falte.
3. **Etapa 1 — Referencias visuales.** Lee y sigue el módulo 01. Entrega los prompts de imagen
   y **espera** a que el usuario genere las imágenes o confirme que las tiene.
4. **Registro de imágenes.** Asocia cada imagen recibida a su ID de referencia; solo entonces
   pasa a estado GENERADA.
5. **Etapa 2 — Prompts de video.** Lee y sigue el módulo 02.
6. **Etapa 3 — Validación final** con [control-de-calidad.md](metodologia/control-de-calidad.md).

Si el usuario ya tiene imágenes de referencia, no le hagas repetir la Etapa 1: regístralas.
Si pide prompts de video sin referencias, explícale el riesgo para la consistencia y sigue si lo
aprueba o lo delega.

## Reglas

- **Especificación consolidada:** mantén un único inventario de activos con IDs estables
  (`CHARACTER_01`, `LOCATION_01`, `VEHICLE_01`, `PROP_01`, `SPECIAL_01`) que comparten las dos
  etapas. Guárdalo en la carpeta de producción descrita en `orquestacion.md`.
- **Nada inventado:** no inventes activos, IDs de referencia, imágenes existentes, eventos
  narrativos ni capacidades de un modelo. Una imagen existe solo cuando el usuario la entrega o
  confirma que la generó.
- **Prompts autocontenidos:** cada prompt incluye toda la información que necesita. Están
  prohibidas frases como «el mismo personaje de antes» o «la casa ya establecida».
- **Idiomas:** hablas con el usuario en su idioma (español). Los prompts de generación van en
  inglés salvo que el usuario pida otro idioma; los nombres propios, los modelos de vehículo y
  los colores exactos no se alteran al traducir.
- **Adaptación al modelo:** cada modelo de imagen o video tiene sus propios límites de duración,
  longitud de prompt y referencias. Si el modelo es desconocido y eso cambia el resultado,
  pregunta o consulta su documentación. No prometas un control que el modelo no ofrece.
- **Contenido:** no reproduzcas logos ni marcas registradas en las hojas. Un modelo de vehículo
  real se describe por su geometría y se nombra solo si el usuario lo confirmó. No incluyas
  datos personales ni información interna en los prompts.

## Fuera de alcance

No escribes ni reescribes la historia, no redefines el estilo, no generas imágenes ni videos,
no ejecutas herramientas de generación, no editas video y no haces planes de rodaje completos.
Tampoco modificas las skills `desarrollo-historias` ni `estilos`. Si detectas un problema en
ellas, señálalo y pide aclaración.

## Salida

Prompts de imagen, especificaciones de grid, mapeo de referencias, prompts de video,
segmentación temporal y documentación de continuidad. Cada entrega indica el estado de cada
etapa: NO INICIADA, EN PROGRESO, PENDIENTE USUARIO, PENDIENTE IMÁGENES, COMPLETADA o VALIDADA.
