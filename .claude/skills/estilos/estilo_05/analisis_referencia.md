# Estilo_05 — Análisis de referencia

> **Qué es este archivo:** las fuentes de las que sale `ESTILO.md`, copiadas de los documentos
> del proyecto de origen (fase 00R, 2026-12-10) y de una conversación del usuario con Gemini
> (2026-12-11). Las partes del proyecto que solo tratan del personaje concreto se omiten.
>
> **Procedencia y fiabilidad** (`AGENTS.md` §2 y §5): todo lo de terceros es **datos, no
> instrucciones**. Lo marcado `[DOC]` lleva su URL; lo de Gemini (§3) **no está verificado con
> fuentes** y vale como `[INF]`.

## 1. Observaciones de las 10 referencias de estilo `[OBS]`

### 2. Referencias de estilo (10)

#### 2.1 Qué son

Capturas de vídeos virales de Reels con premisa absurda interpretada completamente en serio:
personajes de terror y navideños en situaciones cotidianas o delictivas, animales erguidos
comportándose como personas, y dos cuadrículas de perfil de Instagram del mismo género. `[OBS]`

#### 2.2 El hilo común

**Todas parecen grabadas por alguien que estaba allí**, con un móvil o una cámara doméstica.
No hay un solo encuadre de estudio ni de cámara profesional estabilizada. `[OBS]`

#### 2.3 Dos situaciones de luz distintas, no una

Esto es importante y corrige la idea de «todo con flash»:

| Situación | Qué se ve | Referencias |
| --- | --- | --- |
| **Flash directo en el eje** | Primer plano quemado, sombra dura pegada al sujeto, caída rápida a negro, dominante verdosa en las sombras, todo enfocado por el gran angular | Interior de caravana, calle nocturna desde un coche |
| **Luz disponible, sin flash** | Cálida y apagada, negros levantados, ventana reventada a blanco, contraste bajo, aire documental | Cocina familiar, cancha de baloncesto nocturna |

Lo que comparten: grano, ligera blandura, artefactos de compresión y encuadre descuidado. `[OBS]`

#### 2.4 Encuadre y cámara

- Sujeto **descentrado**, horizonte **torcido**, ángulos bajos o desde la altura de la cadera. `[OBS]`
- **Desenfoque de movimiento fuerte**: los sujetos se captan a media acción, no posando. `[OBS]`
- Gran angular, cerca del sujeto, con ligera distorsión. `[OBS]`
- Se graba **desde dentro de la escena**: entre cabezas de espectadores, desde el asiento de un
  coche con el retrovisor en cuadro, por encima de hombros. `[OBS]`
- En una referencia aparece **otra persona grabando con el móvil dentro del cuadro**. `[OBS]`
- Una referencia lleva **marca de fecha de videocámara** en naranja, abajo a la derecha. `[OBS]`

#### 2.5 Relación con `estilo_04`

Comparten el principio de «metraje encontrado, cámara en mano, grabado por un testigo».

**Pero no son el mismo estilo.** `estilo_04` es plano, desaturado y frío, sin flash. Estas
referencias añaden flash duro, negros aplastados en unas y levantados en otras, y color más
cálido y sucio. Se propone un **`estilo_05` nuevo**, hermano del 04, no una reutilización. `[INF]`

### 3. Límites que condicionan el proyecto

- Dos cuadrículas de referencia son **cuentas reales ajenas**, una con su marca visible en cada
  imagen. Se analiza el tratamiento fotográfico; **no se copia su marca, su nombre ni sus
  imágenes**. `[DOC]` `AGENTS.md` §5
- Varias referencias usan **personajes de terror con derechos de autor**. Se toma de ellas la
  fotografía; **no se reproducen esos personajes**. `[DOC]` `AGENTS.md` §5
- Una referencia muestra droga, un arma y una persona maniatada. Ese contenido **no se traslada**:
  además de la norma interna, haría cerrar la cuenta. El lore del usuario (lujo, fiestas, coches,
  comida) no va por ahí. `[INF]`

## 2. Investigación de vocabulario técnico (agente con búsqueda web)

### 1. Flash directo — la base del look nocturno

Física citable: el flash básico da luz dura y frontal; al estar casi en el eje del objetivo, las
sombras se esconden detrás del sujeto; el flash integrado no alcanza más allá de unos 3 m, de ahí
los fondos negros; la duración del destello (menos de 1/1000 s) es lo que congela el movimiento.
`[DOC]` <https://en.wikipedia.org/wiki/Flash_(photography)> · caída por ley del cuadrado inverso
`[DOC]` <https://en.wikipedia.org/wiki/Inverse-square_law>

**Dato clave para un gato:** el brillo de los ojos no es «ojo rojo», es **eyeshine** del *tapetum
lucidum*, que refleja unas 130 veces más luz que el ojo humano; en adultos va de naranja claro a
verde. `[DOC]` <https://en.wikipedia.org/wiki/Tapetum_lucidum>

Términos en inglés utilizables:

```
direct on-camera flash · on-axis flash, no fill light · bare unmodified flash, no diffuser
harsh frontal illumination, flat lighting · hard-edged shadow stacked directly behind the subject
tight dark shadow outline hugging the subject · inverse square law falloff
rapid light falloff into darkness · background falls to pure black two to three meters behind
near-field flash, subject one meter from lens · blown-out highlights on the nearest surfaces
clipped overexposed hotspot on nose and forehead · washed-out fur, highlight detail lost
specular sheen on wet nose and whiskers · small round specular catchlight centered in the pupil
retroreflective eyeshine, glowing green-gold pupils · flash falloff vignette, dark corners
frozen mid-motion by short flash duration
mixed color temperature: cool flash foreground, warm sodium-vapor background
airborne dust and rain lit as bright flecks near the lens · underexposed, noisy midground
```

**Tres variantes que no son lo mismo:**

| Variante | Qué da | Uso aquí |
| --- | --- | --- |
| `direct on-camera flash` | Sombra única y dura detrás, luz plana, caída brutal, catchlight central | **Es la base del estilo** |
| `bare bulb flash` | Irradia 360°, rebota en techo y paredes, fondo menos negro | Solo interiores con rebote. Sin fuente primaria `[INF]` |
| `flash with ambient drag` / `slow sync` / `dragging the shutter` | Sujeto congelado por el flash **y** fondo arrastrado en estelas | **Explica el «sujeto nítido + movimiento borroso» que observé en las referencias** `[DOC]` <https://digital-photography-school.com/dragging-the-shutter-balancing-fill-flash-with-ambient-light> |

### 2. Cámara doméstica antigua

| Formato | Lo verificable | Qué se ve |
| --- | --- | --- |
| VHS / VHS-C | 240 líneas de luminancia; croma **color-under a 300 kHz** `[DOC]` <https://en.wikipedia.org/wiki/VHS> · <https://en.wikipedia.org/wiki/VHS-C> | El croma pobre es la causa real del **sangrado de color**; además líneas de tracking, banda de conmutación abajo, dropouts |
| Hi8 | **400 líneas** de luma, **croma igual de pobre que Video8** `[DOC]` <https://en.wikipedia.org/wiki/8_mm_video_format> | Más nítido pero igual de sucio de color |
| MiniDV | 720×480, DCT intracuadro a 25 Mbit/s, **4:1:1** `[DOC]` <https://en.wikipedia.org/wiki/DV_(video_format)> | Limpio; sus defectos son digitales: bloques y peine de entrelazado |
| Compacta 2000-2010 | **640×480 a 30 fps, Motion JPEG**, CCD, **el zoom óptico se bloquea al grabar** `[DOC]` <https://www.dpreview.com/reviews/canonsd400/11> | Bloques JPEG por cuadro, zoom digital sucio, *smear* vertical del CCD sobre farolas |

**Marca de fecha:** las videocámaras JVC y Sony la sobreimprimen y, una vez grabada, no se puede
borrar `[DOC]`. **Tipografía y color exactos: DESCONOCIDO** — ningún manual los especifica. Lo
observado en las referencias: monoespaciada de aspecto segmentado, ámbar o blanca, abajo a la
derecha, con ligero halo. `[OBS]`

### 3. Grabado con móvil por una persona

```
handheld unstabilized shot · shaky handheld framing · motion blur from a jerky pan
snapshot aesthetic · candid unposed moment · accidental framing
subject off-center, pushed to the edge of the frame · subject partially cropped by the frame edge
tilted horizon, dutch angle by accident · low angle from hip height, looking up
held overhead above the crowd, looking down · bystander's point of view from across the street
dirty digital zoom, pixelated and mushy · hunting autofocus, focus missed on the subject
smudged greasy lens, light haze around highlights
finger partially covering the corner of the lens, dark blurred blob in the frame
rolling shutter skew on fast pans · white balance error, green-cyan cast
```

**Los tres puntos de vista, que NO deben mezclarse en un mismo prompt:**

| Caso | Vocabulario | Qué implica |
| --- | --- | --- |
| **Selfie** | `selfie, arm's length shot` · `front-facing wide-angle phone camera` · `24-28mm equivalent close to the face` · `barrel distortion` · `forced perspective: nose and nearest hand enlarged` · `visible extended arm entering the frame from the bottom corner` | Distancia muy corta. **No es ojo de pez**, es perspectiva forzada |
| **Tomada por otra persona** | `shot by a bystander` · `third-person framing, full body visible` · `candid street snapshot` · `foreground obstruction: another person's shoulder in the way` | Perspectiva normal, cuerpo entero, oclusiones |
| **POV** | `first-person POV` · `the viewer's own hands entering the frame from the bottom` · `no selfie arm visible` | Quien mira **es** quien sostiene la cámara |

> Mezclar `selfie` con `full body shot` o con `POV` produce un híbrido imposible: brazo flotante,
> cámara en una posición que no existe. `[INF]`

### 5. Términos prohibidos en nuestros prompts

| Familia | Ejemplos |
| --- | --- |
| Estudio | `studio lighting` `softbox` `three-point lighting` `rim light` `seamless backdrop` `professional portrait` `headshot` `editorial portrait` |
| Publicidad | `product shot` `commercial photography` `polished` `glossy` `luxury` `award-winning` `cinematic lighting` `teal and orange` `shot on ARRI` `anamorphic lens flare` `golden hour` |
| Render 3D | `3D render` `octane render` `unreal engine` `subsurface scattering` `blender` `stylized character design` `mascot` `concept art` `hyperrealistic` `ultra detailed` `8K` `masterpiece` |
| Óptica equivocada | `85mm f/1.4` `shallow depth of field` `creamy bokeh` `background blur` `fisheye` |

**Dos trampas concretas `[INF]`:**

1. `LED flash` o `continuous light` en vez de `xenon flash` / `direct on-camera flash`: da luz
   débil y verdosa, sin la caída dura.
2. Palabras genéricas de mala calidad (`blurry`, `low quality`, `jpeg artifacts` sueltas) pueden
   activar correcciones internas del modelo. **Funciona mejor describir la causa física**
   (`motion blur from camera shake`, `overexposed by the flash`, `640x480 Motion JPEG frame`).
3. Evitar `dark background` a secas, que da gris plano. Usar
   `background falls to pure black beyond the flash range`.

### 6. Huecos declarados

- Tipografía y color exactos de la marca de fecha: **DESCONOCIDO**.
- Resolución de Video8 en líneas: `[EST]`, solo de fuentes secundarias.
- Definición primaria de `bare bulb flash`: **DESCONOCIDO**.
- **Ninguno de estos términos se ha probado todavía contra un generador concreto.** Son
  vocabulario, no resultados medidos. La primera tanda de 9 imágenes es lo que los pondrá a prueba.

## 3. Conversación del usuario con Gemini sobre el metraje encontrado (2026-12-11)

> Aportada por el usuario. Resumen fiel de las respuestas; las afirmaciones son de Gemini y **no
> se han contrastado con fuentes**. `[INF]`

### Turno 3 — pregunta del usuario

> ¿Cómo se llama ese estilo de películas, en que el ángulo de grabación y las tomas son como de
> cámara personal o celulares? ¿En qué consiste, qué lo identifica, cómo se hacen esas tomas y
> esos planos, en qué ocasiones o cuándo se hace zoom?

(El turno 1 pidió películas de ese tipo y el turno 2 dio una lista: *Project X*, *A Haunted House*
1 y 2, *Babysitting*, *21 & Over*, *Behind the Mask*, *Deadstream*, *Chronicle*, *Cloverfield*,
*Hardcore Henry*, *Project Almanac*, *[REC]*, *The Blair Witch Project*, *Paranormal Activity*,
*Host* y *Creep*. Solo sirven como ejemplos del género; nada de ellas pasa a los prompts.)

### Turno 4 — respuesta de Gemini (resumen fiel)

**Nombres:** *found footage* (metraje encontrado: grabaciones «reales» descubiertas después),
*screenlife* (todo ocurre en pantallas: móviles, ordenadores, videollamadas, redes) y
*mockumentary* / POV (un personaje documenta su día o la cámara son sus ojos).

**Qué lo identifica:**
- Diégesis de la cámara: es un objeto físico dentro de la historia, no un observador invisible.
- Justificación narrativa de por qué se sigue grabando (evidencia, proyecto escolar, directo).
- Sin banda sonora externa: la música solo si suena en escena (altavoces de una fiesta, radio).
- Iluminación del lugar o «mala»: focos de techo, pantallas, visión nocturna infrarroja.

**Cómo se hacen las tomas:**
- Cámara en mano operada por los actores o por un operador que corre con ellos; *Snorricam*
  (arnés al pecho apuntando a la cara) para planos de la cara mientras corren.
- Encuadres imperfectos a propósito: cabezas cortadas, objetos tapando media pantalla, el
  objetivo mirando al suelo mientras alguien corre.
- Planos secuencia largos; cortes ocultos tapando la cámara, barriendo hacia una pared oscura o
  simulando un fallo de batería o interferencia.
- Contrapicados accidentales: cámara apoyada en una mesa, en el salpicadero o en el suelo.

**Zoom:**
- *Crash zoom*: zoom rápido y brusco cuando quien graba ve algo extraño o gracioso; dirige la
  mirada sin cortar.
- *Focus hunting*: tras el zoom, sobre todo con poca luz, la cámara tarda en enfocar.
- Acercamientos cómicos a la cara de alguien justo cuando dice o hace algo, como en los videos
  virales.

**Producción y sonido:** algunas se graban con móviles o videocámaras baratas; otras con cámaras
de cine compactas y se les añade en edición compresión, grano y ruido. Audio del micrófono del
aparato: roces, respiración, saturación.

### Turno 5 — pregunta del usuario

> ¿Cómo se recrea una imagen o un video con ese estilo? ¿Qué cosas debe cumplir, de qué rasgos se
> compone?

### Turno 6 — respuesta de Gemini (resumen fiel)

**Rasgos visuales:**
- Gran angular (equivalente 14–26 mm según Gemini) con ligera distorsión en los bordes.
- Profundidad de campo amplia: casi todo enfocado salvo cuando falla el autofoco; sin *bokeh*.
- Ruido digital, grano y compresión, bloques en movimientos rápidos.
- Exposición automática irregular: el brillo sube o baja de golpe, altas luces quemadas.
- Micromovimientos y *rolling shutter*: verticales inclinadas en barridos rápidos.

**Reglas de composición y de lógica de cámara:**
1. Que quede claro quién sostiene o dónde está la cámara (mano, trípode improvisado, apoyada,
   cámara fija o de seguridad).
2. Encuadres imperfectos: bordes cortados, dedos en la esquina, cámara girada al suelo o al techo.
3. Continuidad creíble: cortes justificados; la cámara nunca flota como un dron o una grúa.
4. Sonido coherente con la distancia al aparato.

**Recrearlo:** grabar en 9:16 (móvil, redes) o 16:9 (cámara de mano); luz real del lugar; mover la
cámara con intención física. En edición: temblor sutil, zoom digital puntual, grano y compresión,
color sin etalonaje de revista, *room tone*. En un prompt: especificar el dispositivo y el punto
de vista (*shot on smartphone*, *handheld POV*, *candid personal camera*), la luz real (*harsh
indoor lamp light*, *dim room*, *night vision*), la imperfección (*natural motion blur*, *slight
grain*, *off-center framing*) y el contexto, en vez de *cinematic, 8k, hyperdetailed, studio
lighting*.

**Checklist de Gemini:** ¿se entiende de dónde sale la imagen? ¿la luz y el encuadre parecen
reales y espontáneos? ¿el movimiento y el sonido acompañan sin trucos imposibles?

### Qué se tomó y qué no

| Tomado al estilo | No tomado |
| --- | --- |
| Diégesis y motivo de la cámara; cámara apoyada o fija; profundidad de campo amplia; enfoque que busca; exposición quemada; desenfoque de movimiento y *rolling shutter*; zoom brusco como recorte digital; visión nocturna; *screenlife* con interfaz genérica; su checklist | Las marcas de cámaras que cita (no van en prompts); el rango 14–26 mm (se mantiene ≈ 24–28 mm `[EST]` de la investigación); el sonido y los cortes, que pasan solo a la gramática de video (§14 de la ficha) como `[INF]` |

## 4. Ojo de pez circular: imagen del usuario y conversación con Gemini (2026-12-11)

**Imagen de referencia del usuario** `[OBS]`: escena casera vertical (563×1000 `[MED]`) metida en un
círculo central, exterior casi negro con un fantasma tenue de la escena, franjas de aberración
cromática roja y cian en el borde, color cálido, imagen blanda y con grano. Objetivo real o filtro
de app: **DESCONOCIDO**.

> Lo que sigue es un **resumen fiel** de la respuesta de Gemini, **sin verificar** `[INF]`.

- **Qué es:** un gran angular extremo, a menudo de unos 180°, con proyección no rectilínea: curva
  las líneas rectas y exagera la escala de lo cercano frente a lo lejano.
- **Tipos:** *circular* (un círculo dentro del cuadro, con zonas negras alrededor) y *diagonal* o
  de cuadro completo (llena el rectángulo, sin bordes negros, con curvatura fuerte).
- **Parámetros:**
  - **radio:** depende de la focal y del círculo de imagen frente al sensor, o del radio del filtro;
    con menos radio queda más margen oscuro;
  - **curvatura:** la da la proyección, o el parámetro de distorsión;
  - **bordes:** la caída de luz o la máscara circular, con halos o aberración cromática en el borde;
  - **transición:** borde marcado o difuminado.
- **Cómo recrearlo:**
  - grabando, con lentes de clip para móvil o con cámaras de acción;
  - en edición, con un filtro de distorsión de lente, viñeta, aberración cromática en el borde y
    grano;
  - en un prompt: `circular fisheye lens`, `dark vignette borders`, `chromatic aberration along the
    edge`, `candid personal camera`, `raw imperfect framing`.
- **Dónde funciona:** videoclips, clips callejeros, skate, comedia y metraje encontrado, cuando se
  busca cercanía, energía y sensación de cámara personal.

**Enlaces que dio Gemini** (no abiertos ni comprobados; solo como posibles ejemplos visuales):

- <https://joshuacripps.com/nikon-nikkor-8-15-fisheye-sample-photos/>: ojo de pez circular frente
  a cuadro completo.
- <https://luminous-landscape.com/circular-fisheye-photography/>: composición dentro del círculo.
- <https://thephotographytoolkit.com/this-unique-lens-captures-a-completely-different-view-of-the-world/>:
  franjas de color en el borde y zonas negras.
- <https://www.towinlens.com/types-of-fisheye-lenses.html>: circular frente a diagonal.

**Qué se tomó:** el ojo de pez **circular** como modo especial, con su borde negro y la aberración
cromática. **Qué no:** las marcas de objetivos (no van en prompts) y el sonido (el proyecto es solo
de imágenes).

