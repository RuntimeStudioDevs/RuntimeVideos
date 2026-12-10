# Estilo_04 — Cinta descolorida con animal antropomorfo (viñetas urbanas en mano)

> Fuente: análisis de un video de referencia de 21 s, 1444x1078, 24 fps (VREF_001). Ver
> [analisis_referencia.md](analisis_referencia.md) para el detalle completo, las mediciones y las
> recetas.

## 1. Identidad en una frase

Un **animal antropomorfo imposible** hace vida humana corriente en espacios urbanos reales,
filmado **cámara en mano a su propia altura** y con el aspecto de una **cinta de video vieja y
descolorida**, mientras **nadie a su alrededor reacciona**.

- **Género:** comedia absurda documental; found footage.
- **Realismo:** alto en el mundo, alto en el animal. Nada de dibujo, render ni caricatura.
- **Atmósfera:** extrañeza tranquila y nostalgia de cinta.
- **Intención:** que lo imposible resulte gracioso justamente porque se trata como si no lo fuera.

> **No confundir con Estilo_03** (found footage de criatura colosal): allí la criatura es gigante,
> es de día nublado, se graba en vertical con gran angular desde el nivel de la calle y la ciudad
> sirve de escala. Aquí el animal tiene talla humana o menor, la luz es baja y cálida, la imagen
> está descolorida y con grano grueso, y la cámara va a la altura del animal.

## 2. ADN del estilo (obligatorio, no se cambia)

| Pilar | Regla |
| --- | --- |
| Sujeto | Un solo animal antropomorfo, bípedo, que usa las extremidades delanteras como manos. Centrado y de cara a cámara. |
| Reacción del entorno | **Nadie reacciona.** Sin móviles grabando, sin gritos, sin corrillos. Como mucho, una excepción puntual. |
| Cámara | En mano, sin estabilizar, con balanceo continuo y un reencuadre suelto por plano. Altura fija **a la del animal**, por debajo de la línea de ojos humana. |
| Luz | Solo practicals del propio sitio, visibles en cuadro. Clave baja (luma p50 ≈ 0,29) y contraste bajo (rango p5–p95 ≈ 0,36). |
| Color | Dominante cálida uniforme en sombras, medios y altas. Negros levantados hacia el marrón. Saturación baja (≈ 0,21). Sin split toning. |
| Textura | Grano grueso visible en toda la imagen, también en zonas planas. Nitidez blanda, sin realce. Halación suave en las luces. Sin viñeta. |
| Montaje | Planos de 1,4 a 2,3 s (media ≈ 1,9 s), corte seco, **sin raccord** entre ellos. Un solo beat de acción por plano. |
| Fondos | Densos: gente de paso y mobiliario, con profundidad de pasillo o de calle. |
| Nivel de pulido | Ninguno. Material encontrado, no producido. |

## 3. Contenido (intercambiable)

En la referencia: un hipopótamo adulto antropomorfo recorre un centro comercial y un zoco del
Golfo, un ring de lucha, una acera con taxi amarillo y un club, con un subfusil, una bolsa de
comida, gafas de sol, una cadena dorada, billetes, una moto y un brócoli.

Se puede cambiar por **cualquier otro animal** siempre que:

- Sea **una sola especie**, reconocible, de talla humana o menor, y siempre la misma.
- Tenga **una limitación física propia** (sin dedos, sin cuello, demasiado gordo) que condicione
  cómo sujeta y cómo se mueve: de ahí salen los gags.
- Tenga **un color que contraste con el mundo apagado**, de modo que se le encuentre enseguida.
- Mantenga **una expresión invariable** haga lo que haga.

También son intercambiables la ciudad, los espacios concretos y el atrezo de cada viñeta.

## 4. Paleta

| Color | HEX aprox. | Uso |
| --- | --- | --- |
| Marrón grisáceo medio | `#4F413D` | Dominante (≈ 25 %) |
| Marrón sombra | `#382A26` | Secundario (≈ 22 %) |
| Marrón oscuro | `#241918` | Secundario (≈ 18 %) |
| Gris cálido claro | `#655A56` | Acento de luz |
| Negro levantado | `#11090B` | Bajos; nunca llega a cero |

**Regla de color:** todo el mundo vive en esos marrones. El **color del animal es el único acento
vivo** de la imagen, y no debe repetirse en el entorno.

## 5. Arquitectura de luz

| Rol | Posición | Calidad | Función |
| --- | --- | --- | --- |
| Ambiente de techo | Cenital, amplio | Difusa, plana, 4000 K | Base de los interiores; sombras suaves y poco contrastadas |
| Practicals en cuadro | Variable: vitrinas, rótulos, lámparas | Puntos cálidos, 2700–3000 K | Acentos y profundidad; deben verse en el encuadre |
| Rebote de suelo | Inferior | Suave | Relleno por reflejo en suelos pulidos |
| Contraluz duro (variante) | Cenital o trasero | Dura, sin difusor, con humo | Para rings y locales nocturnos; frontal casi apagado |
| Sol rasante (variante) | Fondo del cuadro, ~5° | Dura, naranja | Para exteriores de hora dorada |

Ninguna fuente debe parecer añadida: se rueda con lo que hay.

## 6. Cámara y óptica (equivalentes estimados)

- Cámara en mano, sin estabilizador ni gimbal.
- Altura fija a la del animal; los humanos salen cortados o vistos desde abajo.
- Focal corta, equivalente a 24–28 mm: los fondos cercanos se curvan un poco.
- Diafragma medio; profundidad de campo media, sin bokeh de retrato.
- 24 fps con obturación normal: arrastre visible en los movimientos rápidos.
- Sin zoom, sin rack focus, sin travelling mecánico.

## 7. Jerarquía visual esperada

1. El animal, centrado y de cara a cámara.
2. La persona o el objeto con el que interactúa.
3. La profundidad del fondo (pasillo, calle, multitud) que sitúa la escena.

## 8. Materiales y texturas

Piel o pelaje del animal con relieve propio; suelos pulidos muy reflectantes que devuelven las
luces como manchas alargadas; acero inoxidable de mostradores; cristal; persianas metálicas
corrugadas; telas mates; asfalto; baldosa. Sobre todo ello, grano grueso uniforme.

## 9. Postproducción (punto de partida)

**Lightroom / Camera Raw**
- Temp `+8`, Tint `+2`.
- Exposición `-0.30`, Contraste `-25`.
- Altas luces `-20`, Sombras `+15`, Negros `+22`.
- Curva: punto negro `0 → 12`, punto blanco `255 → 242`.
- Textura `-20`, Claridad `-15`, Saturación `-18`.
- Color grading: sombras tono 25° sat. 12; altas tono 35° sat. 8.
- Enfoque `0`. Viñeta `0`.
- Grano: cantidad `55`, tamaño `40`, rugosidad `60`.

**FFmpeg (equivalente, verificado en la versión instalada)**

```
-vf "eq=contrast=0.88:saturation=0.80:gamma=0.95,curves=master='0/0.045 0.25/0.22 0.5/0.47 0.75/0.72 1/0.95',colorbalance=rs=0.05:gs=0.01:bs=-0.05:rm=0.04:bm=-0.04:rh=0.03:bh=-0.03,gblur=sigma=0.6,noise=alls=14:allf=t+u"
```

| Filtro | Qué hace |
| --- | --- |
| `eq` | Baja contraste a 0,88 y saturación a 0,80; gamma 0,95 oscurece medios |
| `curves` | Levanta el negro a 0,045 y baja el blanco a 0,95: el descolorido |
| `colorbalance` | Añade rojo y quita azul en los tres tramos: dominante cálida uniforme |
| `gblur` | Desenfoque de 0,6 px: nitidez blanda, sin realce |
| `noise` | Grano temporal grueso, **siempre el último**, después del color |

**Objetivo medible:** luma p50 ≈ 0,29 y rango p5–p95 ≈ 0,36. Si no da, se ajusta y se vuelve a medir.

## 10. Plantilla de prompt maestro

Sustituye lo que está entre `{llaves}`; el resto es ADN del estilo.

```
Cinematic found-footage video still, candid documentary feel, shot on an old handheld camcorder.
{ANIMAL ANTROPOMORFO, de pie sobre dos patas, usando las extremidades delanteras como manos}
{ACCIÓN} in {LOCACIÓN URBANA COTIDIANA}. Environment: busy everyday public space, people going
about their business and not reacting. Composition: subject centred and facing camera, dense
background with deep recession down a corridor or street. Camera: handheld, visible sway and
loose reframing, camera height at the subject's own eye level (well below adult human eye level),
short focal length so near background edges bow slightly, medium depth of field. Light: ambient
practical lighting only - ceiling fluorescents, lit shop windows and signage in frame; soft
frontal fill indoors, hard rim light from behind in dark venues, low raking sun outdoors. Colour:
low key, low contrast, blacks lifted towards brown, uniform warm cast, muted desaturated palette
of browns #4F413D #382A26 #241918. Texture: heavy coarse film grain over the whole frame
including flat areas, soft edges with no sharpening, gentle halation around light sources. Mood:
absurd event filmed with complete documentary matter-of-factness; faded nostalgic tape look.
Aspect ratio: {FORMATO}.
```

**Prompt de referencia original (Estilo_04 puro):**

```
Cinematic found-footage video still, candid documentary feel, shot on an old handheld camcorder.
A fat adult hippopotamus standing and walking upright on two legs, using its front limbs like
hands, walks in through the glass doors while a uniformed security guard backs away and falls to
the floor, in the entrance hall of a 1990s shopping mall with polished reflective floor.
Environment: busy everyday public space, people going about their business and not reacting.
Composition: subject centred and facing camera, dense background with deep recession down a
corridor or street. Camera: handheld, visible sway and loose reframing, camera height at the
subject's own eye level, short focal length, medium depth of field. Light: ambient practical
lighting only. Colour: low key, low contrast, blacks lifted towards brown, uniform warm cast,
muted desaturated browns. Texture: heavy coarse film grain, soft edges, gentle halation. Aspect
ratio 4:3.
```

**Prompt de video (añádelo al de imagen cuando generes clips):**

```
Handheld documentary shot, 24 fps, duration 1.4 to 2.3 seconds. Camera: operator walking,
continuous low-amplitude sway, one loose reframe during the shot, no stabilisation, held at the
subject's own height; no zoom, no rack focus. Action pace: a single clear beat per shot, performed
at natural speed, no slow motion and no speed ramp. Light over time: practical sources pass
through frame as the camera moves; reflections slide across the polished floor; in dark venues
haze catches hard back-light beams. Do not change: the subject's design, colour and proportions;
the warm faded grade; the coarse grain; the aspect ratio. Background people must stay indifferent
and never look at the subject or at the camera.
```

## 11. Prompt negativo

```
studio lighting, three-point lighting, HDR, oversaturated, vivid colours, teal and orange grading,
high contrast, crushed blacks, clean digital look, 4K ultra sharp, oversharpened edges, noise free,
shallow depth of field bokeh portrait, tripod locked-off shot, gimbal glide, drone shot, cartoon,
3D render, Pixar style, cute mascot illustration, plush toy, costume with visible zipper or seams,
people staring at the animal, people filming with phones, crowd reacting in shock, watermark, logo,
text overlay, subtitles, letterboxing, modern smartphone UI, extra limbs, deformed hands, melted
beak, duplicated subject
```

## 12. Flexible (puede variar sin romper el estilo)

- **La relación de aspecto.** La referencia es 4:3, pero el estilo funciona igual en 9:16 vertical;
  al cambiar hay que **recomponer** cada plano, no recortarlo.
- La especie del animal, su color y su limitación física.
- La ciudad y el tipo de calle o de local.
- El atrezo de cada viñeta y el orden de las viñetas intermedias.
- El número de viñetas y la duración total.
- La pista musical, siempre que mantenga tempo medio y nivel plano.
- La época aparente (la referencia parece de los noventa, pero puede ser otra).

## 13. Checklist de verificación

- [ ] Cámara a la altura del animal, nunca a la de un adulto.
- [ ] Balanceo de cámara en mano visible; nada de plano fijo ni de gimbal.
- [ ] Los figurantes no miran al animal ni a la cámara.
- [ ] Un solo beat de acción por plano, a velocidad natural.
- [ ] Planos entre 1,4 y 2,3 s, corte seco.
- [ ] Clave baja: luma p50 cerca de 0,29.
- [ ] Contraste bajo: rango p5–p95 cerca de 0,36, sin negros a cero.
- [ ] Dominante cálida uniforme en sombras, medios y altas.
- [ ] Grano grueso añadido al final, después del color.
- [ ] Sin realce de nitidez y sin viñeta.
- [ ] Practicals visibles en cuadro en los interiores.
- [ ] El color del animal es el único acento vivo de la imagen.
- [ ] Sin marcas, logotipos legibles ni rótulos en pantalla.

## 14. Gramática de video (cámara y montaje)

**Movimientos permitidos:** caminar con la cámara siguiendo al sujeto; balanceo continuo de baja
amplitud; un reencuadre suelto por plano; una barrida desenfocada como transición, una sola vez.

**Movimientos prohibidos:** plano fijo sobre trípode, gimbal, dron, zoom, rack focus, travelling
mecánico, cámara lenta y acelerados.

**Duración de plano:** de 1,4 a 2,3 s; media ≈ 1,9 s. El primero puede ser más corto (gancho) y el
último, más largo (remate). Un plano muy breve (≈ 0,3 s) sirve de respiro cada varias viñetas.

**Transiciones:** corte seco siempre. Como mucho, una barrida que disimule un corte.

**Relación con la música:** pista continua de tempo medio (≈ 100–130 BPM) y nivel plano, con
desvanecido en los últimos segundos. Los cortes caen **cerca** de los pulsos, no clavados: un
desfase de 0,03 a 0,20 s es parte del aspecto casero. Si se clavan al fotograma, el montaje deja de
parecer encontrado.

## 15. Fórmula narrativa

- **Gancho:** choque visual en el primer plano, de 1 a 1,5 s. Lo imposible aparece ya en marcha, sin
  presentación, y provoca la única reacción humana de toda la pieza.
- **Estructura:** montaje de viñetas independientes, **sin relación causal entre ellas**. No se
  explica cómo el protagonista pasa de un sitio a otro ni por qué hace lo que hace.
- **Patrón de beats:** `GANCHO → ESCALADA → ESCALADA → RESPIRO → ESCALADA → CLÍMAX → REMATE`. Una
  acción por beat.
- **Arco:** ascendente. Lo que hace sube de lo cotidiano a lo transgresor.
- **Ritmo narrativo:** rápido y parejo; ninguna viñeta se detiene a explicarse.
- **Tono:** cómico por contraste, tratado con seriedad documental.
- **Universo:** realista con **una sola imposibilidad aceptada**. Nadie la cuestiona.
- **Cierre:** remate que desinfla la escalada. Tras lo más extremo, el protagonista aparece haciendo
  algo trivial y la amenaza esperada no se cumple.
- **Texto en pantalla:** ninguno. Sin subtítulos, sin rótulos, sin ganchos escritos.
- **Audio:** sin diálogo y sin narrador. El protagonista no emite sonido. Solo la música.

> Esta fórmula es **abstracta**: describe una forma de contar, no una trama. `desarrollo-historias`
> la usa como punto de partida cuando el usuario lo pide.
