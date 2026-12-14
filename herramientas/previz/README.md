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
