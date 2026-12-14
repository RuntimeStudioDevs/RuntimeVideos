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
├── videos/              (etapa posterior)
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
| Ctrl+S | Guardar |
| Ctrl+Z / Ctrl+Y (o Ctrl+Shift+Z) | Deshacer / rehacer (100 pasos; conserva la vista de cámara actual) |

Ratón: izquierdo orbita, derecho desplaza, rueda acerca o aleja.

## Limitaciones de E1

- Los tipos `maniqui_humano`, `maniqui_cuadrupedo` y `modelo` se muestran como un marcador gris
  translúcido y se conservan intactos al guardar; los maniquíes, la grabación de trayectorias y la
  importación de modelos llegan en etapas siguientes.
- La referencia se muestra con `object-fit: contain`; si su proporción difiere más de 2 % del encuadre, el panel avisa.
- La interfaz no se ha probado todavía en un navegador real (verificación pendiente del usuario).
- Las capturas son PNG de la vista 3D; el contenido producido con ellas se declara como generado con IA.

## Seguridad

- El servidor escucha **solo en 127.0.0.1**.
- Rechaza (403) peticiones cuyo `Host` u `Origin` no sean `127.0.0.1:<puerto>` o `localhost:<puerto>`, exige `Content-Type: application/json` en PUT/POST (415) y rechaza JSON con NaN/Infinity.
- Solo escribe dentro de `<toma>/previz/` (`escena.json`, `capturas/`, `_iteraciones/`); toda ruta se
  resuelve y se comprueba que no salga de la carpeta permitida.
- No usa red externa ni credenciales. Usa material de proyecto: mantén la herramienta en la cuenta y el
  equipo corporativos y anonimiza datos de clientes o personas identificables en las referencias.
