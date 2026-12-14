# Animar la escena y corregir la cámara

Cómo convertir lo que pide el usuario («el amarillo corre al bus y se sube», «en 0:02 gira la cabeza
a la derecha hasta 0:02.7», «del 5 al 6 enfoca a la persona 3») en datos exactos de `escena.json`,
medir el resultado y cambiar **solo** lo pedido. Contrato completo y tabla de acciones:
[README de la herramienta](../../../../herramientas/previz/README.md), secciones «Animación de la
escena», «Acciones de animación» y «Edición de cámara por el agente».

## Principios

1. **Medir antes de escribir, medir después.** Nunca supongas dónde está algo: usa
   `inspeccionar.mjs`. Lo que mide es lo mismo que se ve y se exporta (mismo evaluador).
2. **Tiempos literales.** «En 0:02 hasta 0:02.7» se escribe `desde: 2.0, hasta: 2.7`. No redondees ni
   «mejores» los tiempos. Si una transición necesita tiempo (girar la cabeza no es instantáneo),
   dilo y propón cómo repartirlo dentro del tramo pedido (por ejemplo, 0,25 s de giro incluidos).
3. **Cambios quirúrgicos.** Edita por `id` de pista o de acción. No reescribas el archivo entero ni
   toques objetos, acciones, pistas o trayectorias que no se pidieron.
4. **Nada se pierde.** Antes de editar `escena.json` a mano, copia la versión actual en
   `<toma>/previz/_iteraciones/escena_AAAAMMDD_HHMMSS.json`. Las correcciones de cámara se hacen
   **siempre** con `camara_ops.mjs`, que crea una versión nueva y no toca la grabación original.
5. **Si falta un dato, pregunta o propón un valor visible.** Nunca lo inventes en silencio.
6. **Origen de cada valor** (AGENTS.md §2): lo que dijo el usuario se escribe tal cual; lo que eliges
   tú (rutas, velocidades, puntos de puerta, tiempos de transición) es `[EST]` y lo anotas en
   `metadatos.notas` de la escena y en el informe; lo que mides con la inspección es `[MED]`.
7. **Requisito:** Node, para `inspeccionar.mjs` y `camara_ops.mjs`. Sin Node, escribe y valida con
   `esquema.py`, y deja las medidas y correcciones de cámara como `PENDIENTE`.

En todos los comandos, `<escena.json>` es la ruta completa `<toma>/previz/escena.json`
(`camara_ops.mjs` rechaza cualquier otro nombre o carpeta).

## 1. Leer la escena y situar a los personajes

- Ubica la toma (`05_escenas/ESC_###_slug/NN_toma/previz/escena.json`) igual que en el flujo de la skill.
- Pide al usuario que **guarde** (Ctrl+S) antes de que edites: la previz recarga sola los cambios del
  agente si no hay cambios sin guardar; si los hay, le muestra un aviso para elegir.
- Haz el inventario medido:

  ```powershell
  node herramientas/previz/inspeccionar.mjs --escena <toma>/previz/escena.json --t 0
  node herramientas/previz/inspeccionar.mjs --escena <toma>/previz/escena.json --resumen   # si ya hay acciones
  ```

- **Identificar a quién se refiere el usuario.** Busca por `id`, `nombre` y `color` (por ejemplo,
  «el amarillo» → el maniquí con color amarillo; «la persona 3» → `persona_3`). Si hay más de un
  candidato, o ninguno, pregunta con la lista de candidatos (id, nombre, color, posición). Si se
  refiere a algo que no existe («el perro»), dilo y propón añadirlo; no lo añadas sin visto bueno.
- Direcciones: el maniquí mira hacia **+Z** local; su izquierda es +X local. «Adelante» de un
  personaje es hacia donde mira (`rotacion_grados[1]`). «Derecha» de la cabeza = `yaw` negativo.
  Si el usuario dice «adelante» sin referencia y hay varias lecturas (hacia la cámara, hacia donde
  mira, por la acera), pregunta.

## 2. Escribir la animación

- Si la escena no tiene `animacion`, créala con `duracion_s` igual a la duración que pidió el
  usuario («una escena de 10 segundos» → 10). Si no la dijo, propónla a partir de las acciones.
- **Elige la herramienta de menor nivel suficiente:**

  | El usuario pide | Escribe |
  | --- | --- |
  | caminar, correr, ir a un sitio | acción `caminar`/`correr` con `ruta` en metros (mide los puntos con la inspección) |
  | girar la cabeza un tiempo y volver | acción `girar_cabeza` (yaw negativo = derecha) |
  | mirar a alguien o algo (aunque se mueva) | acción `mirar_a` con `objetivo` = id |
  | adoptar una postura | acción `pose` con un preset de `presets_cuerpo` (humano: `de_pie`, `brazos_en_t`, `caminando`, `corriendo`, `sentado`, `senalar_der`; cuadrúpedo: `de_pie`, `sentado`, `caminando`, `tumbado`, `cola_alta`); `mantener: true` si debe quedarse así. Una postura que no está (saludar) se hace con pistas de articulación |
  | un vehículo u objeto se mueve o arranca | acción `mover` (`curva: "acelera"` para arrancar, `"frena"` para detenerse) u `orientar` |
  | subirse a un vehículo | acción `subirse_a` con `punto` en coordenadas del vehículo (la puerta), `ocultar` si entra |
  | aparecer / desaparecer | `aparecer` / `ocultar` |
  | un detalle exacto que ninguna acción cubre (un dedo, el codo a 37,5° en 4,12 s, un objeto a una posición milimétrica) | **pista de fotogramas clave** sobre esa propiedad o articulación |

- Las pistas mandan sobre las acciones: para retocar una acción en un instante concreto añade una
  pista corta en esa articulación, no reescribas la acción.
- Velocidades por defecto: caminar 1,4 m/s, correr 3,5 m/s; «despacio» ≈ 0,9 m/s, «rápido» ≈ 1,8 m/s
  (declara el valor que uses). Las rutas van sobre el suelo real: mide alturas y obstáculos con la
  inspección y evita atravesar objetos (bus, bolardos, otros personajes) salvo que se pida.
- Nombres de `id` descriptivos y estables (`amarilla_corre`, `bus_arranca`, `p3_mira_der`): el usuario
  y tú los usaréis para pedir y localizar cambios.
- Valida siempre después de escribir:

  ```powershell
  .\.venv\Scripts\python.exe herramientas/previz/esquema.py <toma>/previz/escena.json
  ```

  El validador rechaza solapes incompatibles, tiempos fuera de la duración, objetos o articulaciones
  inexistentes y límites de cuello. Si falla, corrige; no dejes una escena inválida.

## 3. Comprobar con medidas

- Revisa la animación entera y los momentos clave:

  ```powershell
  node herramientas/previz/inspeccionar.mjs --escena <escena.json> --resumen
  node herramientas/previz/inspeccionar.mjs --escena <escena.json> --t 2.5 --objeto persona_3 --articulaciones
  node herramientas/previz/inspeccionar.mjs --escena <escena.json> --desde 0 --hasta 10 --paso 0.5 --objeto figura_amarilla
  ```

- Comprueba que: cada acción empieza y termina en los tiempos pedidos; no hay avisos de salto en
  `--resumen`; las posiciones finales son las esperadas; nadie atraviesa lo que no debe; con una
  trayectoria (`--trayectoria rec_001`), los personajes importantes salen en cuadro cuando el
  usuario los necesita (`visibilidad`, `fraccion_altura`).
- Informa al usuario con números (`[MED]` lo medido, `[EST]` lo que elegiste tú): «la amarilla llega a la puerta en 3,3 s y queda oculta;
  el bus avanza 8 m entre 5 y 10 s; persona_3 gira la cabeza −60° entre 2,0 y 2,7 s».
- Después el usuario lo ve en la línea de tiempo (Reproducir, arrastrar) y graba la cámara con **G**:
  la animación arranca en 0:00 y la exportación a MP4 sale sincronizada.

## 4. Cambios posteriores sin perder nada

- «Que corra más lento», «que gire a 0:03 en vez de 0:02»: cambia **solo** ese campo de esa acción o
  pista (por `id`), valida, mide el efecto y dilo. Si el cambio desplaza lo que viene después (una
  locomoción más lenta llega más tarde), avisa y pregunta si ajustar lo siguiente.
- Antes de cada edición, copia en `_iteraciones/`. Si el usuario quiere volver atrás, restaura esa
  copia (copiándola, sin borrar la actual hasta que confirme).

## 5. Revisar y corregir la cámara grabada

El usuario graba a mano (órbita o modo inmersivo); el agente revisa y corrige **por tramos**, sin
tocar la grabación original:

```powershell
# Revisar: tirones, velocidades y si cada personaje sale en cuadro, segundo a segundo
node herramientas/previz/camara_ops.mjs --escena <escena.json> --trayectoria rec_001 revisar --objetos persona_3,figura_amarilla
# «Del segundo 5 al 6 enfoca a la persona 3»
node herramientas/previz/camara_ops.mjs --escena <escena.json> --trayectoria rec_001 enfocar --objeto persona_3 --desde 5 --hasta 6
# «Moví mucho la cámara entre 2 y 8»
node herramientas/previz/camara_ops.mjs --escena <escena.json> --trayectoria rec_001 suavizar --intensidad 0.6 --desde 2 --hasta 8
# «Más cerrado en el 3», «un poco más a la izquierda»
node herramientas/previz/camara_ops.mjs --escena <escena.json> --trayectoria rec_001 reencuadrar --focal_mult 1.5 --girar 5,0 --desde 3 --hasta 4
```

- Usa `--simular` primero si el cambio es grande, y enseña lo que hará. `revisar --top N` limita
  la lista de tramos más bruscos. `--altura_frac` es opcional y sin valor por defecto: si no se da,
  `enfocar` no cambia la focal.
- Cada corrección crea `rec_001_v2`, `rec_001_v3`… (la siguiente parte de la versión que el usuario
  elija). Fuera del tramo la cámara queda idéntica y los bordes se mezclan sin saltos.
- Lee la lista `avisos` de la salida (objeto oculto, encuadre no alcanzado, `recortar` que deja de
  sincronizar con la animación) y transmítela.
- Comprueba el resultado con `inspeccionar.mjs --trayectoria rec_001_v2` en los instantes del tramo.
  Si `camara_ops` aborta porque `escena.json` cambió (la previz guardó a la vez), vuelve a ejecutarlo.
- La previz abierta muestra la versión nueva bajo su origen; el usuario la reproduce y la exporta.

## Límites

- No hay animación facial, físicas, colisiones automáticas ni subida de escalones con las piernas
  (`subirse_a` une al personaje al vehículo). La cámara no tiene inclinación lateral (roll).
- El suelo de caminar/correr se calcula con la escena base (no con vehículos en movimiento).
- Los modelos importados se animan como objeto entero (mover, orientar, visible), no por partes.
