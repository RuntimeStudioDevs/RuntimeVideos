# De la foto a la escena (`escena.json`)

Método para escribir la escena inicial de la previz a partir de una imagen de referencia. El
objetivo es un **boceto fiel en composición, escala y cámara**, no un modelo detallado: bloques de
color plano que el usuario ajusta después con la referencia superpuesta.

Convenciones (de `herramientas/previz/README.md`): Y arriba, metros, suelo en `y = 0`,
`posicion` = centro de la base, `rotacion_grados` Euler XYZ, `camara.sensor_mm` = lado largo del
sensor (36), `dimensiones` según el tipo.

## 1. Mirar e inventariar

Abre la imagen (no la describas sin verla). Anota, de delante hacia atrás:

- **Suelo y planos grandes:** calzada, acera, suelo interior, agua, césped; desniveles (bordillo).
- **Elementos grandes:** edificios, vehículos, muebles, árboles, muros.
- **Sujetos:** personas y animales, con su pose aproximada y hacia dónde miran.
- **Objetos medianos:** bolardos, farolas, señales, mesas, cuerdas.
- **Fondo lejano** que define la silueta (torres, montañas): bloques simples y lejanos.

No inventes lo que no se ve. Lo que queda fuera de cuadro solo se añade si el usuario va a mover
la cámara hacia allí (pregunta). Entre 5 y 40 objetos suele bastar.

## 2. Estimar la cámara

Trabaja en píxeles de la imagen: ancho `W`, alto `H`, centro `c = (W/2, H/2)`, lado largo
`L = max(W, H)`, `y` medida desde arriba.

**Focal en píxeles y en mm** (equivalente de formato completo, `sensor_mm = 36` en el lado largo):

```
f_px = focal_mm / 36 * L          focal_mm = f_px * 36 / L
```

**Focal por dos puntos de fuga** horizontales y perpendiculares entre sí (por ejemplo, las aristas
largas y cortas de un edificio o un vehículo), `v1` y `v2`, ambos sobre el horizonte:

```
f_px = sqrt( -((v1 - c) · (v2 - c)) )
```

Solo vale si el producto es negativo y los puntos están razonablemente dentro de unas pocas
veces el ancho de la imagen. Si no hay dos puntos de fuga fiables, usa el tipo de cámara
probable: móvil principal 24–28 mm, gran angular de móvil 13–16 mm, retrato 50–85 mm, foto de
calle con distorsión fuerte de bordes ≤ 20 mm. Márcalo `[EST]` con el indicio.

**Horizonte:** la línea donde convergen los puntos de fuga horizontales (o la altura de los ojos
de las personas de pie si la cámara está a altura humana). Con `y_h` su altura en la imagen:

```
inclinación hacia abajo (grados) = atan((c_y - y_h) / f_px)    (positiva si el horizonte está por encima del centro)
```

**Altura de la cámara** con una persona (u objeto vertical apoyado en el suelo) de altura real
`A`, pies en `y_p` y coronilla en `y_c` (cámara casi nivelada):

```
altura_camara = A * (y_p - y_h) / (y_p - y_c)
```

Regla rápida [EST]: el horizonte corta a todas las personas de pie a la altura de la cámara. Si
pasa por sus rodillas, la cámara está a unos 0,5 m; por los ojos, a unos 1,6 m.

**Distancia** a un objeto de altura real `A` que mide `a` píxeles: `d = f_px * A / a`. Con la
cámara casi nivelada, un punto del suelo en `y_s` está a `d = altura_camara * f_px / (y_s - y_h)`.

**Desplazamiento lateral** de un objeto cuyo centro está en `u` (píxeles): `x = d * (u - c_x) / f_px`.

## 3. Colocar en coordenadas

- Cámara en `(0, altura_camara, 0)` mirando hacia `-Z`. `objetivo` a unos 10 m por delante:
  `(0, altura_camara - 10 * tan(inclinación), -10)`.
- Cada objeto en `(x, y_base, -d)`. `y_base = 0` si apoya en el suelo; súmale el desnivel si está
  sobre una acera (`0.15` típico).
- Giro en Y: si las aristas largas de un objeto convergen en un punto de fuga en `u_v`, su eje
  largo forma con el eje de la cámara un ángulo `atan((u_v - c_x) / f_px)`. Ponlo en
  `rotacion_grados[1]` y verifica el signo con la superposición (si gira al revés, cambia el
  signo).
- `camara.aspecto` = el más cercano a `W:H`; `camara.resolucion` = el preajuste de ese aspecto
  (1920×1080, 1080×1920, 1080×1080, 1440×1080, 1080×1440).

## 4. Medidas reales de referencia [EST: valores típicos generales; el proyecto manda]

| Elemento | Medida típica (m) |
| --- | --- |
| Persona adulta | 1,60–1,80 de alto (el maniquí usa 1,75 por defecto; ajústalo si la referencia sugiere otra estatura) |
| Puerta | 2,0–2,1 alto × 0,8–0,9 ancho |
| Coche turismo | 4,5 largo × 1,8 ancho × 1,45 alto |
| Bus de dos pisos | 11 largo × 2,55 ancho × 4,4 alto |
| Bordillo de acera | 0,15 |
| Bolardo | 0,9–1,1 alto, 0,15–0,2 diámetro |
| Farola urbana | 5–8 alto |
| Planta de edificio | 3 por piso |
| Mesa / silla | 0,75 / 0,45 de asiento |
| Gato doméstico | 0,25–0,30 a la cruz, que en el maniquí equivale a `altura_m` ≈ 0,35–0,42 (suelo a lo más alto de la cabeza, de pie; ≈ 1,4 × la cruz [EST]); usa la escala del personaje si el proyecto la fija |

Si el proyecto define la escala de un personaje (por ejemplo en `02_personaje/` o en sus hojas de
referencia), usa esa medida en `altura_m` y dila en las notas. Recuerda que en el maniquí
cuadrúpedo `altura_m` es del suelo a lo más alto de la cabeza, de pie.

## 5. Construir

- **Primitivas** (`caja`, `cilindro`, `esfera`, `cono`, `plano`) con `dimensiones` reales y un
  `color` plano. Suelo y calzada como `plano` o `caja` baja.
- **Objetos compuestos** como `grupo` con `hijos` (posiciones relativas al grupo): un coche =
  caja de carrocería + caja de cabina + 4 cilindros de rueda girados 90° en Z; un bus = cajas por
  piso + bandas oscuras de ventanas; una cuerda = cilindro fino y largo.
- **Personas:** `maniqui_humano` con `altura_m`, preset más cercano (`de_pie`, `caminando`,
  `corriendo`, `sentado`, `senalar_der`, `brazos_en_t`) y ajustes en `pose` solo si hacen falta.
  **Animales:** `maniqui_cuadrupedo` (presets `de_pie`, `sentado`, `caminando`, `tumbado`,
  `cola_alta`). Los nombres de articulaciones y presets están en
  `herramientas/previz/web/maniquies_def.json`. Gira el maniquí en Y para que mire hacia donde mira
  el sujeto: el **frente del maniquí es +Z** y la cámara de la escena mira hacia −Z, así que un
  sujeto de frente a la cámara lleva `rotacion_grados[1] = 0` y uno de espaldas, `180`. En general,
  si el sujeto mira en la dirección `(dx, dz)` del mundo, `rotacion_grados[1] = atan2(dx, dz)` en
  grados (por ejemplo, hacia −Z y algo a la izquierda, `(-0,45, -0,89)` → −153°).
- **Modelos 3D** (`modelo`) solo si el usuario los aporta o ya están en `previz/modelos/`.
- `id` en minúsculas con guiones bajos (`bus_inferior`, `persona_3`); `nombre` legible en español.

## 6. Colores desde la imagen

Toma el color medio de cada zona con OpenCV (ya está en `.venv`), indicando el rectángulo en
píxeles `x, y, ancho, alto`:

```powershell
.\.venv\Scripts\python.exe -I -c "import cv2,sys;i=cv2.imread(sys.argv[1]);x,y,w,h=map(int,sys.argv[2:6]);b,g,r=[int(v) for v in cv2.mean(i[y:y+h,x:x+w])[:3]];print('#%02x%02x%02x'%(r,g,b))" <referencia> 100 200 40 40
```

Prefiere zonas iluminadas del color propio del objeto (no sombras ni reflejos). Los colores
planos ayudan al generador a saber qué es cada cosa: rojo el bus, amarillo el abrigo.

Si la foto está **a contraluz o muy oscura** (atardecer, interior en penumbra), el color medido
sale casi negro (un bus rojo a contraluz mide `#690907`). Conserva el **tono** medido y sube el
valor (HSV, V entre 0,6 y 0,85) para que el bloque se lea como su color propio; deja oscuros solo
los objetos que de verdad lo son (trajes, bolardos, asfalto). Anótalo en `metadatos.notas`.

## 7. Comprobar antes de entregar

- [ ] `esquema.py` valida la escena.
- [ ] Cámara: altura, inclinación y focal con su método en `metadatos.notas` (`[EST]`).
- [ ] Cada objeto visible en la referencia está en la escena; nada inventado fuera de cuadro sin
      pedido.
- [ ] Escalas reales coherentes entre sí (una persona junto a un coche, un gato junto a una persona).
- [ ] `metadatos.fuente_referencia` con la ruta de la referencia y `metadatos.generado_por`
      con la herramienta de IA usada.
- [ ] Al abrir la app, el usuario sabe qué hacer: superponer, ajustar, capturar, grabar.
