# Previz 3D (`herramientas/previz/`)

Herramienta local de **previsualización 3D**: una escena de bloques (cajas, cilindros, esferas, conos,
planos y grupos, con su color real) que se ajusta a mano con cámara libre y focal en milímetros,
foto de referencia superpuesta y capturas PNG. Sirve para fijar el encuadre antes de pedirlo a un
generador de imagen o video. Todo corre en local: servidor Python (solo biblioteca estándar) y una
página con three.js 0.187.0 copiado en `web/vendor/three/` (sin npm, sin compilación, sin red).

## Cuándo usarla

- Cuando un plano necesita una perspectiva, una altura de cámara o una focal exactas y pedirlas por
  texto no basta.
- Cuando hay una foto de referencia y se quiere reconstruir su composición con bloques para
  reutilizarla como guía de encuadre.

## Arranque

```powershell
.\.venv\Scripts\python.exe herramientas/previz/servidor.py `
  --proyecto rtvp_imbengal_ai `
  --toma 05_escenas/ESC_013_bus/01_acera
```

Abre el navegador en `http://127.0.0.1:8765/`. Opciones: `--puerto` (8765), `--raiz` (por defecto
`runtimeVideosProjects/`, útil para pruebas), `--no-abrir` (no abre el navegador). Si la carpeta de la
toma no existe, solo se crea cuando cumple `05_escenas/ESC_###_slug/NN_toma`; si no, el servidor se
detiene con un error claro. Ctrl+C cierra el servidor.

## Estructura de `previz/` en la toma

```
<toma>/previz/
├── escena.json          escena actual (válida contra escena.schema.json)
├── referencia.png       opcional (.png, .jpg, .jpeg o .webp): foto superpuesta
├── capturas/cap_###.png capturas a la resolución de la cámara
├── modelos/             modelos importados (.glb, .gltf, .obj)
├── videos/              rec_###.mp4 y rec_###.json (exportaciones)
└── _iteraciones/        versiones anteriores de escena.json (escena_AAAAMMDD_HHMMSS.json)
```

`ejemplos/bus_acera.json` es una recreación aproximada de la referencia aprobada (autobús rojo,
acera, peatones). Para probarla, cópiala como `previz/escena.json` de una toma.

## Convenciones del JSON

- Eje **Y arriba**, unidades en **metros**; el suelo es `y = 0`.
- `posicion` de un objeto es el **centro de su base (pie)**: apoyarlo en el suelo es `y = 0`. Los hijos
  de un grupo usan posiciones relativas al grupo.
- `rotacion_grados`: Euler XYZ en grados.
- `dimensiones` (m): caja = ancho, alto, fondo; cilindro y cono = diámetro, alto, diámetro; esfera =
  diámetro x3 (o elipsoide); plano = ancho, (ignorado), fondo; no aplica a grupos.
- `camara.sensor_mm` es el **lado largo** del sensor (36 por defecto); `focal_mm` entre 8 y 600.
- `camara.aspecto`: 16:9, 9:16, 1:1, 4:3 o 3:4. El visor muestra exactamente ese encuadre: lo que se ve
  es lo que se captura, a `camara.resolucion`.
- Valida a mano: `.\.venv\Scripts\python.exe herramientas/previz/esquema.py <escena.json>`.

## Maniquíes (`maniqui_humano`, `maniqui_cuadrupedo`)

Maniquíes por piezas (primitivas con color plano; las articulaciones son esferas un tono más oscuro),
definidos en `web/maniquies_def.json`. Se añaden con los botones "Maniquí humano/cuadrúpedo".

- **Altura (`altura_m`)**: del suelo a la coronilla (humano, 1.75 m por defecto) o a lo más alto de la
  cabeza de pie (cuadrúpedo, 0.60 m por defecto). Todo se escala con ella; R en el visor la modifica.
  `posicion` es el centro de la base en el suelo; el frente del maniquí mira a +z y su izquierda es +x.
- **Articulaciones**: humano (pelvis, columna, cuello, cabeza; hombro, codo, muñeca, pulgar, índice y
  dedos por lado; cadera, rodilla y tobillo por lado) y cuadrúpedo (torso, cuello, cabeza, patas
  delanteras y traseras en dos tramos, cola en tres segmentos). `pose` guarda `{articulacion: [x,y,z]}` en
  grados (Euler XYZ); solo las distintas de 0,0,0. Las articulaciones desconocidas se conservan al
  guardar y el panel las avisa.
- **Desplazamiento de la raíz** (`desplazamiento_raiz`, `[x,y,z]` en fracción de `altura_m`): baja o
  mueve el cuerpo entero respecto a su posición de reposo; lo usan los presets sentado y tumbado.
- **Cómo posar**: con el maniquí seleccionado, clic sobre una de sus piezas (o elegirla en el selector
  "Articulación") selecciona la articulación y muestra el gizmo de rotación local; también hay
  deslizadores X/Y/Z. Esc vuelve al objeto completo. W y R no aplican a una articulación.
- **Presets**: cuerpo (humano: de_pie, brazos_en_t, caminando, corriendo, sentado, senalar_der;
  cuadrúpedo: de_pie, sentado, caminando, tumbado, cola_alta) y mano izquierda/derecha del humano
  (abierta, puño, señalar). Un preset de cuerpo sustituye la pose pero **conserva las manos y las
  claves desconocidas**; si el preset no trae `desplazamiento_raiz`, este queda en 0 (no se escribe).
  "Restablecer pose" pone a cero todo lo conocido (cuerpo, manos y `desplazamiento_raiz`) y conserva
  las claves desconocidas. Las etiquetas en español de articulaciones y presets están en
  `web/maniquies_def.json` (las claves siguen en ASCII).
- `desplazamiento_raiz` no tiene gizmo: se edita solo con los deslizadores del panel.
- Escalar con R un maniquí es uniforme (cambia `altura_m`); Supr no borra con una articulación seleccionada.
- Las poses de los presets son aproximadas y se afinan a mano.
- Ejemplo: `ejemplos/maniquies.json` (humano señalando y gato sentado).

## Importar modelos 3D (`tipo: "modelo"`)

Botón **Importar modelo** (panel izquierdo) o arrastrar el archivo sobre el visor. El archivo se copia a
`previz/modelos/` (nombre saneado a `[a-z0-9_-]` en minúsculas; si existe, se añade `_2`, `_3`...) y se crea
un objeto `{tipo: "modelo", archivo: "modelos/<nombre>", color: "#9a9a9a"}` en el objetivo de la cámara,
sobre el suelo. Mientras carga se ve un marcador gris; si falla, un marcador rojo y el error en el panel.

- **Formatos**: `.glb`, `.gltf` y `.obj`. El servidor comprueba la firma `glTF` del GLB y que el `.gltf` sea un JSON con `asset`; el OBJ no tiene firma, así que solo se comprueba que sea texto UTF-8 con líneas `v` y `f`.
- **Tamaño**: máximo 48 MiB por archivo (cabe en el límite de 64 MiB del cuerpo una vez en base64); la interfaz lo comprueba antes de subir.
- **Nombres**: se sanean a `[a-z0-9_-]` en minúsculas, base de 64 caracteres como máximo, sin guiones al final; los nombres reservados de Windows (CON, PRN, AUX, NUL, COM1-9, LPT1-9) llevan el prefijo `modelo_` y una base vacía se llama `modelo`.
- **`.gltf`**: solo se copia un archivo, así que se rechaza (400) si referencia buffers o imágenes externos;
  use un `.glb` o un `.gltf` con datos incrustados (`data:`).
- **`.obj`**: se carga sin su `.mtl` (texturas y materiales se ignoran) y siempre con material plano del
  color del objeto.
- **`.glb` / `.gltf`**: conservan sus materiales. La casilla **Color plano** (`color_plano: true`) los
  sustituye por un material plano con el color del objeto. No se admiten animaciones ni esqueletos.
- **Origen y escala**: el origen se recentra al centro de la base de su caja envolvente. Sin `altura_m`
  se usan las unidades nativas (se asume metros) y el panel muestra la altura medida; con `altura_m` el
  modelo se escala de forma uniforme para que su altura sea `altura_m`. Escalar con R modifica `altura_m`.
- **Rendimiento**: el panel (y la barra de estado) avisan si un modelo supera 200 000 triángulos ("puede
  ir lento en gráfica integrada"). Los modelos se cargan una sola vez por archivo (caché) aunque la escena
  se reconstruya.
- API: `POST /api/modelo` (`{nombre, base64}`; escritura atómica con `.tmp`), `GET /api/modelos` (lista con `nombre`, `valido` y `motivo` si no es válido) y `GET /api/modelos/<nombre>` (422 si un `.gltf` colocado a mano referencia archivos externos). Los `.tmp` huérfanos se borran al arrancar.
- Capturar y exportar esperan a que terminen de cargar los modelos (nunca se captura el marcador de carga). Soltar un archivo fuera del visor no lo abre en el navegador: solo se importa si se suelta sobre el visor.

## Grabación y exportación a MP4

Flujo: **grabar → reproducir → exportar**.

1. Elige los fps de salida (24, 25 o 30; por defecto 30) y pulsa **Grabar** (G). Mueve la cámara con el
   ratón o cambia la focal: se muestrea en cada fotograma de la pantalla (posición, objetivo y focal) y
   aparece "REC mm:ss.d" sobre el visor (no sale en las capturas). Se detiene con G o a los 120 s.
2. Al detener se añade `trayectorias[]` a la escena (`id` `rec_###`, `fps`, `muestras` con `t` en segundos
   y 4 decimales; se descartan las muestras idénticas consecutivas conservando la primera, la última y
   los extremos de las pausas). Es un cambio deshacible y queda "sin guardar" hasta pulsar Guardar.
3. **Reproducir** interpola en tiempo real posición, objetivo y focal entre muestras. **Borrar** elimina la
   trayectoria. La reproducción y la exportación no modifican la cámara guardada: al terminar se
   restaura la cámara previa.
4. **Exportar** renderiza fuera de tiempo real `floor(duración × fps) + 1` fotogramas a
   `camara.resolucion` (ancho y alto pares), sin cuadrícula ni gizmo, y los envía al servidor uno a uno
   (barra "Exportando 37/151" y botón Cancelar o Esc). El servidor los guarda en
   `previz/_iteraciones/export_<sesión>/` y al cerrar ejecuta FFmpeg (libx264, yuv420p, crf 18,
   faststart; conversión explícita a BT.709 de rango limitado) y mide el resultado con ffprobe. La UI
   muestra los valores **medidos** (fotogramas, fps, tamaño, duración) y avisa si difieren de lo pedido.

Resultado en la toma: `previz/videos/rec_###.mp4` y `previz/videos/rec_###.json` (trayectoria, fps,
resolución, fotogramas, duración y la salida de ffprobe). El número del video es independiente del `id`
de la trayectoria. La carpeta temporal se borra solo si todo salió bien.

Durante la reproducción y la exportación la interfaz queda bloqueada (el resto de controles, guardar,
recargar, capturar y los atajos); solo se puede detener, cancelar o esperar. Al codificar con FFmpeg ya no
se puede cancelar. La resolución se mantiene coherente con el aspecto (tolerancia 1 %, ancho y alto
pares): si se edita a mano una que no cuadra, se ajusta el alto; captura y exportación usan siempre la
resolución coherente.

La grabación se remuestrea a 30 muestras por segundo como máximo antes de compactarse (120 s ≈ 300 KB en
el JSON). Una sesión de exportación sin fotogramas durante 60 s caduca y se borra su carpeta temporal; al
arrancar el servidor se borran las carpetas `_iteraciones/export_*` huérfanas. Si FFmpeg, ffprobe o la
escritura del JSON fallan, no queda mp4 ni json parcial, se borra la carpeta temporal, se libera la
sesión y el servidor responde 500 con el detalle.

Desviación documentada: la captura y la exportación redimensionan temporalmente el canvas del visor
(`setPixelRatio(1)` + `setSize`) en lugar de usar un `WebGLRenderTarget`; funciona de forma estable y
produce exactamente `camara.resolucion`, así que no se ha cambiado.

Límites: 120 s de grabación, 3601 fotogramas por exportación, una exportación a la vez (409 si hay otra),
fps 24, 25 o 30. Requiere `ffmpeg` y `ffprobe` en el PATH (si faltan, el servidor responde 500 con un
mensaje claro). La interpolación es lineal entre muestras.

## Atajos de teclado

| Tecla | Acción |
| --- | --- |
| W / E / R | Mover / rotar / escalar (escalar cambia `dimensiones`; no aplica a grupos) |
| Clic | Seleccionar (objeto de primer nivel; los hijos se eligen en el árbol) |
| Esc | Deseleccionar |
| Supr | Borrar |
| Ctrl+D | Duplicar (id nuevo) |
| F | Enfocar el seleccionado |
| P | Capturar PNG |
| G | Grabar / detener la grabación de cámara |
| I | Entrar o salir del modo inmersivo |
| Ctrl+S | Guardar |
| Ctrl+Z / Ctrl+Y (o Ctrl+Shift+Z) | Deshacer / rehacer (100 pasos; conserva la vista de cámara actual) |

Ratón: izquierdo orbita, derecho desplaza, rueda acerca o aleja.

## Modo inmersivo (primera persona)

Botón «Modo inmersivo» del panel derecho, o tecla `I`. La cámara se convierte en los ojos del
usuario: se mueve como en un videojuego y se graba el recorrido como una trayectoria más
(`trayectorias[]`), que se exporta igual que las de la órbita.

- Clic en el visor para capturar el ratón (Pointer Lock nativo) y mirar; `Esc` o `I` salen. Si el
  navegador no concede el bloqueo, se mira arrastrando con el botón izquierdo.
- `W/A/S/D` o flechas mueven; `Shift` ×2,5; `C` ×0,35; `V` alterna **Caminar** y **Volar**
  (en Volar, `Q` baja y `E` sube). La rueda cambia la focal (8-600 mm).
- Caminar: la altura de ojos (por defecto 1,60 m) sigue el suelo con un rayo hacia abajo contra las
  superficies de la escena; sube escalones de hasta 0,5 m (acera) e ignora lo que quede más alto
  (techo de un bus). Sin suelo, se queda a la altura 0.
- Dentro del modo solo valen `G` (grabar), `P` (captura, también mientras se graba: el render fuera de
  pantalla no altera la cámara ni lo grabado), `V`, `I`/`Esc` y el movimiento; no hay atajos de edición.
  Deshacer, Rehacer, Recargar e importar quedan desactivados mientras dure el modo. No se puede entrar durante una reproducción o exportación.
- Ajustes (se guardan en el navegador): altura de ojos, velocidades de caminar (1,4 m/s) y volar
  (4 m/s), sensibilidad, invertir eje Y, suavizado (0 = crudo, 0,5 por defecto), «Balanceo al
  caminar» y «Cámara en mano».
- **Balanceo al caminar** (activado por defecto, intensidad 0-1; 0,5 = realista, 1 = el doble): solo en
  modo Caminar y solo con movimiento (quieto se apaga suave). Un ciclo vertical por paso (la cabeza baja
  en cada apoyo, unos 2,5 cm de pico a pico a 1,4 m/s y hasta unos 4 cm corriendo), un balanceo lateral
  por zancada de 2 pasos (en el eje derecho de la cámara), un leve cabeceo y un leve vaivén de yaw. La
  cadencia sube con la velocidad (1,9 pasos/s a 1,4 m/s). Se aplica después del suavizado, así que se
  graba en la trayectoria y sale en el MP4. No hay inclinación lateral (roll): el formato de
  trayectoria no la guarda.
- «Cámara en mano» solo añade un temblor leve de reposo (intensidad propia).
- Los indicadores (modo, velocidad, altura, REC, mira central) están sobre el visor, fuera del
  canvas, así que no salen en capturas ni exportaciones.
- Entrar y salir sin moverse no cambia la cámara guardada; al salir tras moverse, la órbita queda
  mirando a la misma distancia que tenía al entrar (la de la cámara al objetivo, entre 0,5 y 50 m; 5 m si no
  es válida) por delante de la posición final. Ese mismo objetivo es el que se graba en las muestras.
- Cambiar la focal con la rueda marca la escena como modificada y, al salir, añade una entrada al historial.
- El suelo inicial se mide al entrar (y al pasar de Volar a Caminar) con un rayo hacia abajo desde la cámara.
- La lógica numérica pura está en `web/inmersivo_logica.js`, con pruebas en `web/test_inmersivo.mjs`
  (`node web/test_inmersivo.mjs`; las ejecuta también `test_previz.py` si hay Node).

## Animación de la escena (etapa A1)

Campo opcional `animacion` de `escena.json` (una escena sin él funciona igual). Se pueden animar
objetos y articulaciones con **pistas de fotogramas clave**; la cámara sigue animándose con
las trayectorias grabadas, y ambas comparten el mismo tiempo.

```json
"animacion": {
  "duracion_s": 6,
  "pistas": [
    {"id": "cabeza_p3", "objeto": "persona_3", "propiedad": "pose.cabeza",
     "claves": [{"t": 2.0, "valor": [0, 0, 0]},
                {"t": 2.25, "valor": [0, -60, 0], "interp": "suave"},
                {"t": 2.7, "valor": [0, -60, 0]},
                {"t": 2.95, "valor": [0, 0, 0]}]}
  ],
  "acciones": []
}
```

- `propiedad`: `posicion` (m), `rotacion_grados`, `escala`, `visible` (valor `[1]` o `[0]`) o
  `pose.<articulación>` (grados; `pose.desplazamiento_raiz` en fracción de la altura).
- `interp` de una clave gobierna el tramo que **llega** a ella: `suave` (por defecto, smoothstep),
  `lineal` o `escalon` (mantiene el valor anterior y salta en `t`). `visible` siempre es escalón.
- Antes de la primera clave y después de la última se mantiene el valor de la clave extrema.
- La pista de una articulación reemplaza solo esa articulación; el resto de la pose base se conserva.
- `id` de pista con el patrón `^[a-z0-9_]+$`, único. Un objeto no puede tener dos pistas de la misma
  propiedad. Las claves van ordenadas por `t` (sin repetir) y dentro de `[0, duracion_s]`.
  `esquema.py` (y por tanto el servidor al guardar) comprueba también que el objeto exista, que la
  articulación exista para ese tipo de maniquí y que `valor` tenga 3 números (1 en `visible`).
- `acciones` queda reservado para las acciones de alto nivel de la etapa A2 (caminar, girar la cabeza,
  subirse...). Orden de evaluación: escena base, acciones, pistas (las pistas mandan).
- Ejemplo: `ejemplos/animacion_basica.json` (la cabeza de `persona_3` gira -60° entre 2,25 y 2,7 s).

**Línea de tiempo** (bajo el visor, solo si la escena tiene `animacion`): Reproducir/Pausar, barra para
arrastrar, tiempo / duración y la lista de pistas; un clic en una pista salta a su inicio. «Base»
muestra la escena sin animación. **Convivencia con la edición:** editar siempre modifica la escena
**base**; al agarrar el gizmo, o al cambiar cualquier cosa en un panel, la vista vuelve antes a «Base»
y la edición parte de la posición real, no de la animada. **G** arranca la animación en 0:00 y la
reproduce mientras graba (en órbita o en modo inmersivo); reproducir una trayectoria mueve también la
escena con el mismo tiempo, y la exportación a MP4 aplica la animación en el instante `i / fps` de cada
fotograma (si la animación dura más que la trayectoria, manda la trayectoria). Al terminar, la vista
vuelve al instante en que estaba.

**Tiempo común:** la animación usa el mismo `t` que las muestras de la trayectoria. Al grabar, `t` es el
tiempo desde que se pulsa G; al reproducir y exportar, el fotograma `i` usa `t = muestras[0].t + i / fps`
(las grabaciones empiezan en 0). La línea de tiempo nunca muestra más que `duracion_s`: pasado ese
instante se mantiene el último valor de cada pista.

**Edición y animación:** durante una grabación no se puede editar la escena (gizmo desactivado, paneles
de objetos inertes, Supr, Ctrl+D, Ctrl+Z, añadir e importar rechazados con aviso); solo se mueve la cámara.
Toda edición desde un panel o el árbol vuelve antes a «Base», y los datos de la escena nunca reciben
valores animados. Al borrar un objeto con pistas (o con descendientes con pistas) se pide confirmación
indicando cuántas; se borran con él y Deshacer las recupera en la misma entrada. Al cambiar el id de un
objeto, sus pistas lo siguen. Los ids de objeto repetidos se rechazan al guardar; si llegan en un archivo,
manda siempre el primero (igual en la vista y en la animación) y se avisa al cargar.

**Recarga segura:** la previz consulta cada 1,5 s `GET /api/escena/version` (marca a partir de la hora
de modificación y el tamaño de `escena.json`; el `PUT` propio devuelve la nueva para no recargarse a
sí misma). Si el archivo cambió desde fuera y no hay cambios sin guardar, se recarga sola y avisa.
Con cambios sin guardar aparece un aviso con «Recargar» o «Conservar lo mío» (al guardar queda copia de
la versión de disco en `_iteraciones/`). No se recarga durante una grabación, reproducción,
exportación ni en el modo inmersivo: se aplaza. Mover la cámara con el ratón cuenta como cambio sin
guardar y no se recarga durante una órbita en curso. Con un guardado en vuelo el sondeo no compara; si
se edita durante un guardado o una carga, esas ediciones no se dan por guardadas ni se pisan. Si la lectura de
`escena.json` falla, **no** se toma por escena vacía: se avisa, se bloquea el guardado y se reintenta.
El servidor guarda copiando la versión anterior a `_iteraciones/` y escribiendo `escena.json.tmp` +
`os.replace` (atómico): nunca hay un instante sin `escena.json` ni con el archivo a medias.

**Inspección sin navegador** (`inspeccionar.mjs`, Node; mide lo mismo que se ve y se exporta):

```
node herramientas/previz/inspeccionar.mjs --escena <escena.json> [--t 5.2 | --desde 0 --hasta 10 --paso 0.5]
    [--objeto persona_3] [--articulaciones] [--trayectoria rec_001]
```

Antes de medir valida la escena con `esquema.py` (las mismas reglas que el servidor; usa el Python de
`.venv` si existe). La caja envolvente solo cuenta mallas visibles. Con `--trayectoria`, `t` es el tiempo de la
escena (el mismo de la animación) y por objeto da `visibilidad` (`completo`, `parcial`, `fuera` o
`detras_camara`), `fraccion_visible` (parte de su caja proyectada que cae dentro del cuadro) y
`fraccion_altura` calculada recortando la caja contra el plano cercano.

Imprime JSON por instante: por objeto, posición (local y de mundo), rotación, escala, caja envolvente en el
mundo y visibilidad; con `--articulaciones`, rotación y posición de mundo de cada articulación del maniquí;
con `--trayectoria`, la cámara en ese instante y, por objeto, si está en encuadre, su centro en píxeles y NDC y la
fracción de la altura de la imagen que ocupa. Medidas en metros y grados redondeadas a 0,001. No escribe
nada; los modelos importados se miden con su marcador.
Pruebas: `node web/test_animacion.mjs` (las ejecuta también `test_previz.py` si hay Node).


## Acciones de animación (etapa A2)

`animacion.acciones[]` describe movimiento de alto nivel; el evaluador lo expande según el tiempo (sin estado) en este orden: escena base, acciones y pistas de claves (las pistas mandan). Cada acción lleva `id` (único también frente a las pistas), `tipo`, `objeto` y tiempos.

| Tipo | Parámetros |
| --- | --- |
| `caminar` / `correr` | `ruta` [[x,z],...] (2 puntos o más), `desde`, y `hasta` o `velocidad` (defecto 1,4 / 3,5 m/s); si se dan ambos manda `hasta` y la inspección avisa; `y` fija la altura (si no, se mide el suelo de la escena base —sin vehículos en movimiento, sin objetos ocultos ni inclinados— con escalón máximo de 0,5 m; si el suelo baja, el personaje cae en 0,15 s). Solo maniquíes de primer nivel; si el personaje no está en `ruta[0]` en `desde` (base o donde acabó la acción anterior) se antepone un tramo caminando desde su posición (nunca teletransporta) y las locomociones sucesivas se encadenan; arranque y frenado de 0,3 s; ciclo de paso procedural (cuadrúpedo en diagonales) |
| `girar_cabeza` | `yaw` (negativo = derecha, ±80°), `pitch` (±45°), `desde`, `hasta`, `transicion` (0,25 s) |
| `mirar_a` | `objetivo` (id o [x,y,z]), `desde`, `hasta`; límites yaw ±80°, pitch ±45° |
| `pose` | `preset` de `presets_cuerpo`, `desde`, `hasta`, `transicion`; con `mantener: true` se conserva tras `hasta`, si no vuelve a la base; las articulaciones que el preset no nombra quedan en su valor base |
| `mover` | `a` o `delta`, `desde`, `hasta`, `curva` (`suave`, `lineal`, `acelera`, `frena`) |
| `orientar` | `rotacion_grados`, `desde`, `hasta`, `curva` |
| `subirse_a` | `vehiculo` (objeto o grupo, no maniquí), `punto` (coordenadas del vehículo), `desde`, `ocultar`: llega caminando a 1,4 m/s hasta la puerta (transición de 0,4 s si ya está a menos de 0,5 m) y entonces queda unido y, si se pide, se oculta |
| `aparecer` / `ocultar` | `en` |

Dos acciones de locomoción, mover, orientar o pose del mismo objeto no pueden solaparse; tampoco `girar_cabeza` con `mirar_a`. La validación está en `esquema.py`. Ejemplo: `ejemplos/animacion_bus.json`.

Inspección: `node herramientas/previz/inspeccionar.mjs --escena <escena.json> --resumen` (intervalo, distancia, velocidad media, posiciones inicial y final y avisos por acción) y `--acciones` junto con `--t` (acciones activas por objeto).

## Ideas futuras

Ninguna por ahora.

## Limitaciones

- La referencia se muestra con `object-fit: contain`; si su proporción difiere más de 2 % del encuadre, el panel avisa.
- Las capturas son PNG de la vista 3D; el contenido producido con ellas se declara como generado con IA.
- Modo inmersivo: sin inclinación lateral (roll) y sin colisiones laterales; solo se ajusta la altura al suelo.

## Seguridad

- El servidor escucha **solo en 127.0.0.1**.
- Rechaza (403) peticiones cuyo `Host` u `Origin` no sean `127.0.0.1:<puerto>` o `localhost:<puerto>`, exige `Content-Type: application/json` en PUT/POST (415) y rechaza JSON con NaN/Infinity.
- Solo escribe dentro de `<toma>/previz/` (`escena.json`, `capturas/`, `modelos/`, `videos/`, `_iteraciones/`); toda ruta se
  resuelve y se comprueba que no salga de la carpeta permitida.
- No usa red externa ni credenciales. Usa material de proyecto: mantén la herramienta en la cuenta y el
  equipo corporativos y anonimiza datos de clientes o personas identificables en las referencias.

## Edición de cámara por el agente (etapa A3)

`camara_ops.mjs` corrige una trayectoria grabada sin tocar la original: **siempre escribe una trayectoria nueva** (`rec_001_v2`, `rec_001_v3`…; partiendo de `rec_001_v2` sale `rec_001_v3`) con `origen` (id de partida) y `operacion` (parámetros). La original y el resto de la escena (objetos, animación, demás trayectorias) no cambian y el archivo se escribe con el mismo formato que el servidor (`esquema.serializar`). Antes de escribir se valida con `esquema.py` (si no valida, o si no hay Python, no se escribe nada; con `--simular` sin Python se imprime el resultado avisando de que no se validó), se copia `escena.json` en `<toma>/previz/_iteraciones/` (mismo nombre que usa el servidor) y se escribe de forma atómica con un temporal de nombre único (`escena.json.<pid>.tmp`) y `fsync`. Si `escena.json` cambió (fecha o tamaño) mientras se calculaba —por ejemplo porque la previz guardó—, aborta con código 2 sin escribir nada: basta volver a ejecutar el comando. `--escena` debe ser `<toma>/previz/escena.json`; todos los errores controlados salen con código 2. La previz abierta recarga sola y muestra la versión bajo su origen, por ejemplo «rec_001_v2 · enfocar persona_3 5–6 s»; reproducir, exportar y borrar funcionan igual y borrar el original no borra sus versiones.

```
node herramientas/previz/camara_ops.mjs --escena <escena.json> --trayectoria rec_001 <operación> [opciones] [--simular]
```

Todas las operaciones se limitan a `--desde`/`--hasta` (por defecto, toda la toma) y mezclan con el original durante `--transicion` s (0,3 por defecto; mínimo 2/30 s, y el tramo debe durar al menos 4/30 s) en cada borde: fuera del tramo las muestras son idénticas y en el borde no hay saltos. Si el tramo llega al inicio o al final de la toma (`--desde` = primera muestra, `--hasta` = última), en ese extremo no hay nada con qué mezclar y no se aplica transición: el efecto llega completo hasta el extremo (por ejemplo, `suavizar` de toda la toma suaviza también el primer y el último segundo). Trabajan a 30 muestras/s dentro del tramo y compactan después. `--simular` imprime la trayectoria resultante sin escribir.

| Operación | Opciones |
| --- | --- |
| `suavizar` | `--intensidad 0..1` (mayor que 0; filtro gaussiano simétrico, sin desfase; sigma = intensidad × 0,6 s) sobre posición, objetivo y focal |
| `enfocar` | `--objeto <id>` [`--articulacion cabeza`] [`--encuadre centro\|tercio_izq\|tercio_der`] [`--altura_frac f`] (opcional y sin valor por defecto: si no se da, no cambia la focal): el objetivo sigue la posición de mundo animada del objeto (centro de su caja) o de la articulación; con `--altura_frac` ajusta la focal (8–600 mm) para que el objeto ocupe esa fracción de la altura de la imagen; la posición de la cámara no cambia. Avisa (lista `avisos` de la salida, con rangos de tiempo) si el objeto está oculto o inexistente —entonces mantiene el último objetivo válido; si lo está todo el tramo, error— o si `altura_frac` no se alcanza (focal en su límite o sin converger, con el valor alcanzado) |
| `reencuadrar` | `--focal mm` (8–600; fuera de rango es error, no se recorta) o `--focal_mult x`; `--desplazar dx,dy,dz` (mueve posición y objetivo); `--girar dyaw,dpitch` (grados; yaw positivo = a la izquierda, pitch positivo = arriba) |
| `recortar` | deja solo el tramo y **reinicia t a 0** (sin mezcla). La versión deja de sincronizar con la animación (el instante 0 de la cámara pasa a ser el inicio del tramo, no el de la escena); la salida lo avisa |
| `desplazar_tiempo` | `--delta s`: mueve en el **tiempo** las muestras del tramo, sin cambiar dónde está la cámara (para mover la cámara en el espacio usa `reencuadrar --desplazar`). El tramo movido debe caber en la trayectoria (si no, error); las muestras que pisa se descartan y el hueco que deja queda con la cámara quieta en el valor del borde |
| `revisar` | solo lectura, nunca escribe: métricas por segundo, tramos más bruscos (`--top N`, entero ≥ 1, limita cuántos) y, con `--objetos a,b`, si cada objeto está en cuadro en cada segundo |

Umbrales de `revisar` (se marca un instante brusco por encima de): aceleración de la posición 6 m/s², velocidad angular de la vista 60 °/s, aceleración angular 400 °/s², cambio de focal 40 % por segundo. Salida JSON con `por_segundo`, `tramos_mas_bruscos` (ordenados por cuánto superan su umbral) y `encuadre_por_segundo`.

Ejemplos:

```
node herramientas/previz/camara_ops.mjs --escena <toma>/previz/escena.json --trayectoria rec_001 enfocar --objeto persona_3 --desde 5 --hasta 6
node herramientas/previz/camara_ops.mjs --escena <toma>/previz/escena.json --trayectoria rec_001 enfocar --objeto persona_3 --articulacion cabeza --encuadre tercio_izq --altura_frac 0.35 --desde 5 --hasta 9
node herramientas/previz/camara_ops.mjs --escena <toma>/previz/escena.json --trayectoria rec_001 suavizar --intensidad 0.7 --desde 2 --hasta 8
node herramientas/previz/camara_ops.mjs --escena <toma>/previz/escena.json --trayectoria rec_001 reencuadrar --focal_mult 1.5 --girar 5,0 --desde 3 --hasta 4
node herramientas/previz/camara_ops.mjs --escena <toma>/previz/escena.json --trayectoria rec_001 revisar --objetos persona_3,bus
```

Ids de versión: nunca se reutiliza un número que ya tuvo historia (con rec_001 y rec_001_v3 sale rec_001_v4). Cada opción solo vale en las operaciones que la usan; si no, el error lista las válidas. La interfaz agrupa las versiones bajo su origen («versión de rec_001», o «(borrada)» si ya no existe).

Pruebas: `node herramientas/previz/web/test_camara_ops.mjs` (también las ejecuta `test_previz.py`).
