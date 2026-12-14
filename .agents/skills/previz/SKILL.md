---
name: previz
description: Convierte una foto, unos fotogramas o un video de referencia en un boceto 3D editable (previz o blocking) dentro de la herramienta local herramientas/previz/ y guía al usuario para ajustar objetos, maniquíes y cámara, sacar capturas de encuadre exacto y grabar recorridos de cámara a MP4 que sirven como referencia para los generadores de imagen y video. También anima la escena con tiempos exactos (caminar, correr, girar la cabeza, mirar a, poses, mover o arrancar vehículos, subirse a uno y fotogramas clave por articulación), mide todo con la herramienta de inspección y corrige por tramos la cámara que grabó el usuario (suavizar, enfocar a un personaje, reencuadrar) sin perder la toma original. Lee la imagen, estima la cámara (altura, inclinación, focal) y las medidas reales, y escribe el escena.json con primitivas de color plano, grupos y maniquíes humano o cuadrúpedo. Úsala cuando el usuario quiera "pasar esta foto a 3D", "armar la escena en la previz", "montar el boceto 3D de esta referencia", "recrear este encuadre en 3D", "quiero mover la cámara en esta escena", "hacer una previz", "sacar una toma desde otro ángulo con bloques" o "grabar un recorrido de cámara de esta escena", "anima la escena", "que el personaje camine/corra hacia…", "en el segundo 2 gira la cabeza", "el bus arranca", "del segundo 5 al 6 enfoca a…" o "moví mucho la cámara, mejóralo". También cuando nombre la previz o el blocking. RuntimeVideosOq la coordina como paso opcional antes de los prompts de imagen y video. No escribe prompts ni genera imágenes o videos.
---
<!-- GENERADO por adaptadores/generar_adaptadores.py. No editar: edita la fuente canónica y vuelve a generar. Fuente: .claude/skills/previz/SKILL.md -->

> **Copia generada.** La skill canónica está en `.claude/skills/previz/`. Resuelve **todas** las rutas relativas que cite este archivo desde `.claude/skills/previz/` (por ejemplo, `metodologia/x.md` es `.claude/skills/previz/metodologia/x.md` y `../learn-about-me/` es `.claude/skills/learn-about-me/`). El perfil del usuario vive solo en `.claude/skills/learn-about-me/knowledge/`: no crees otro.


# Previz: de la referencia al boceto 3D

Arma en la herramienta local `herramientas/previz/` una **escena de bloques** que imita la
referencia del usuario (posición de cada cosa, escala real y cámara), para que el usuario la
ajuste a mano y saque de ella **fotos de encuadre exacto** y **videos del recorrido de cámara**.
Esas salidas se usan después como primer fotograma, base de escena vacía o video de referencia en
los generadores.

Herramienta: [../../../herramientas/previz/README.md](../../../herramientas/previz/README.md)
(léela entera la primera vez: arranque, convenciones del JSON, maniquíes, grabación, importación).

## Perfil del usuario (`learn-about-me`)

Antes de trabajar, carga `../learn-about-me/knowledge/USER_RULES.md`, `WORKING_METHOD.md` y
`VISUAL_PREFERENCES.md` (si no existen, sigue sin ellos). Aplica las entradas `ACTIVE` cuyo
`Applies to` incluya `previz`, `runtimevideosoq`, `generacion-prompts` o `ALL`. En particular, la
regla de organización de escenas: todo va en `05_escenas/<ESC_###_slug>/<NN_slug_toma>/`. Si
detectas una preferencia duradera, no escribas en el perfil: añade al final una línea
`CANDIDATA LAM:` según
[cross-skill-integration.md](../learn-about-me/methodology/cross-skill-integration.md) §3.

## Documentación (carga solo lo que necesites)

| Archivo | Cuándo leerlo |
| --- | --- |
| [metodologia/foto-a-escena.md](metodologia/foto-a-escena.md) | **Siempre** antes de escribir una escena: cámara, focal, medidas, construcción y colores |
| [metodologia/animar-escena.md](metodologia/animar-escena.md) | **Siempre** antes de animar la escena o corregir una grabación de cámara |
| [../../../herramientas/previz/README.md](../../../herramientas/previz/README.md) | Convenciones del JSON, uso de la app, atajos, animación, acciones, edición de cámara y límites |
| [../../../herramientas/previz/escena.schema.json](../../../herramientas/previz/escena.schema.json) | Contrato exacto de `escena.json` |
| [../../../herramientas/previz/web/maniquies_def.json](../../../herramientas/previz/web/maniquies_def.json) | Nombres de articulaciones y presets de los maniquíes |
| [../../../herramientas/previz/ejemplos/bus_acera.json](../../../herramientas/previz/ejemplos/bus_acera.json) | Ejemplo completo aprobado por el usuario (bus, acera, personas) |
| [../../../herramientas/previz/ejemplos/animacion_bus.json](../../../herramientas/previz/ejemplos/animacion_bus.json) | Ejemplo animado: la amarilla corre y se sube al bus, el bus arranca, los demás caminan |

## Flujo

### 1. Ubicar la toma

- Pregunta el proyecto (`runtimeVideosProjects/rtvp_<slug>/`) y la toma si no están claros. La toma
  sigue el patrón `05_escenas/ESC_###_slug/NN_slug_toma` (minúsculas, números con ceros). Si la
  escena o la toma no existen, propón el nombre y espera el visto bueno.
- Carpeta de trabajo: `<toma>/previz/` (`escena.json`, `referencia.*`, `capturas/`, `videos/`,
  `modelos/`, `_iteraciones/`).
- Si ya existe `previz/escena.json`, **no lo sobrescribas**: muévelo antes a
  `previz/_iteraciones/escena_AAAAMMDD_HHMMSS.json` (o pregunta si se edita la existente).

### 2. Preparar la referencia

- **Foto:** cópiala (nunca la muevas ni la modifiques) a `previz/referencia.<ext>`. Mide su tamaño
  con `ffprobe -v error -show_entries stream=width,height -of csv=p=0 <foto>`.
- **Video:** extrae candidatos con FFmpeg a `previz/_iteraciones/fotogramas/` (por ejemplo uno por
  segundo: crea antes la carpeta, porque FFmpeg no la crea, y luego
  `ffmpeg -i <video> -vf fps=1 <toma>/previz/_iteraciones/fotogramas/f_%03d.png`, tras
  comprobar el filtro con `ffmpeg -h filter=fps`; o los cortes que ya detectó `analisis-visual`),
  enséñaselos al usuario (ábrelos) y que elija uno; copia el elegido como `previz/referencia.png`.
- **Proporción:** la app superpone la referencia sin deformarla y avisa si su proporción no
  coincide con el aspecto de la cámara (16:9, 9:16, 1:1, 4:3, 3:4). Si no coincide, pregunta el
  aspecto deseado y propón recortar **una copia** con `ffmpeg -vf crop=...` antes de usarla. Una
  captura de pantalla con varias imágenes o interfaz (por ejemplo, una publicación de red social)
  se recorta a la imagen útil.
- Seguridad: la herramienta es local (solo escucha en `127.0.0.1`) y la escena se guarda en el
  equipo, pero **leer la imagen la envía al asistente de IA** que ejecuta esta skill. Si la
  referencia contiene datos de clientes, personas identificables o información interna, recuerda
  en una línea usar la cuenta corporativa aprobada y anonimizar o recortar esa parte antes de
  leerla (AGENTS.md §5).

### 3. Escribir la escena

Sigue [metodologia/foto-a-escena.md](metodologia/foto-a-escena.md): abre la imagen y mírala de
verdad, haz el inventario, estima la cámara y las medidas, construye con primitivas, grupos y
maniquíes, y toma los colores de la imagen. Escribe `previz/escena.json` y valídalo:

```powershell
.\.venv\Scripts\python.exe herramientas/previz/esquema.py <toma>/previz/escena.json
```

Si la validación falla, corrige y repite; no sigas con una escena inválida. Todo lo estimado se
declara en `metadatos.notas` con `[EST]` y el método usado (por ejemplo: «focal 20 mm [EST] por
puntos de fuga; altura de cámara 0,6 m [EST] por la línea del horizonte»).

### 4. Abrir la herramienta para que el usuario ajuste

Arranca el servidor en segundo plano (abre el navegador solo):

```powershell
.\.venv\Scripts\python.exe herramientas/previz/servidor.py --proyecto rtvp_<slug> --toma <toma>
```

Dile al usuario: sube la opacidad de la referencia en el panel derecho, mueve objetos (W/E/R) y
cámara hasta que calcen, ajusta poses, captura con **P**, guarda con **Ctrl+S**, y para video:
**G** para grabar el recorrido, después Exportar en el panel «Grabación». Si pide cambios
concretos («el bus más cerca», «la cámara más baja»), edítalos en el JSON: pídele antes que guarde
(Ctrl+S); la app abierta recarga sola tu cambio si no tiene cambios sin guardar y, si los tiene, le
avisa para elegir, así que no se pisa lo que cambió a mano. Detén solo el servidor que
lanzaste cuando termine.

### 5. Animar la escena y corregir la cámara (si se pide)

Requiere **Node** (`node --version`) para `inspeccionar.mjs` y `camara_ops.mjs`. Si no está
instalado, dilo: la animación se puede escribir y validar con `esquema.py`, pero las medidas y las
correcciones de cámara quedan `PENDIENTE` (instalar Node necesita autorización, AGENTS.md §4).

Sigue [metodologia/animar-escena.md](metodologia/animar-escena.md): identifica a los personajes por id,
nombre o color (pregunta si hay duda), escribe acciones o pistas con los tiempos literales del
usuario, valida con `esquema.py`, mide con `inspeccionar.mjs` antes y después y cambia solo lo
pedido (copia previa en `_iteraciones/`). La previz abierta recarga sola los cambios si el usuario
no tiene cambios sin guardar. Las correcciones de una grabación de cámara se hacen con
`camara_ops.mjs`, que crea siempre una versión nueva (`rec_001_v2`…) sin tocar la original.

### 6. Cerrar

- Comprueba que existen los archivos que vas a citar (capturas `cap_###.png`, videos
  `rec_###.mp4` con su `rec_###.json` medido por ffprobe) y no digas «listo» sin verlo.
- Informa: rutas, qué se estimó, qué ajustó el usuario y qué salida usar en cada caso: la captura
  como primer fotograma o base de escena vacía en `generacion-prompts`, el MP4 como video de
  referencia en modelos que lo acepten (consulta
  `banco-skills/propios/limites-de-modelos-de-video.md`; que un modelo acepte video de referencia
  no garantiza que copie el movimiento de cámara: se dice así).
- Todo lo que salga de la previz y se use para generar es material para contenido **generado con
  IA** (AGENTS.md §5): al entregar, recuerda al usuario que marque la publicación como contenido
  generado con IA en la plataforma donde la publique.

## Límites

- La escena desde una foto es **aproximada**: no hay modelo de profundidad; las distancias y la
  focal se estiman con las reglas de la metodología y se corrigen con la superposición.
- Animación: sin animación facial, físicas ni colisiones automáticas; `subirse_a` une al personaje al
  vehículo (no sube escalones con las piernas); la cámara no tiene inclinación lateral (roll).
- No escribe prompts (es tarea de `generacion-prompts`) ni genera imágenes o videos
  (`generacion-medios`), y no modifica el estilo ni la historia del proyecto.
