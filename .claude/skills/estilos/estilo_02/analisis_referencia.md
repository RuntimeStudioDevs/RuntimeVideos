> Documento fuente del Estilo_02. La ficha operativa está en [ESTILO.md](ESTILO.md). Copia del informe del proyecto `rtvp_querido_xantaaa` (`00_referencia/analisis_VREF_001-003.md`). Las imágenes de referencia **no** se copian a la biblioteca: son fotogramas de terceros y solo se usaron como inspiración de estilo.

# Análisis visual — VREF_001 · VREF_002 · VREF_003 · «Navidad cinematográfica de los 90»

> Proyecto `rtvp_querido_xantaaa` · Modo **SOLO CLAUDE** · Fecha: 2026-12-09
> Etiquetas: `[OBS]` observado · `[MED]` medido · `[INF]` inferido · `[EST]` estimado
> Mediciones: `mediciones/VREF_001.json`, `VREF_002.json`, `VREF_003.json`
> Las tres imágenes se abrieron y se miraron una por una (`visually_inspected: true`).

## 0. Alcance, derechos y privacidad

- **Origen declarado:** el usuario aportó 3 imágenes como referencia de estilo y las describió como
  fotogramas «sacados de otros videos». **Origen exacto: DESCONOCIDO.**
- **Derechos:** el usuario aprobó usarlas **solo como inspiración visual**. De ellas se toman
  luz, color, textura, grano y óptica. **No** se copian personas, personajes con derechos, escenas,
  textos ni edificios, y **no** se usan como material base para generar el video.
- **Privacidad:** las imágenes contienen personas reales y un menor. Por eso **no se envían a
  ninguna IA externa** (modo SOLO CLAUDE) y **no se identifica a nadie**: solo se describe su
  apariencia.
- **Contenido descartado del estilo:** el gesto grosero con la mano de la imagen 2, el personaje
  verde disfrazado, el vehículo que choca y el rótulo de la fachada. Son contenido, no estilo.
- **Archivos:** copias en `originales/` con el mismo SHA-256 que los adjuntos `[MED]`:
  `2.webp` = VREF_001 · `3.png` = VREF_002 · `4.webp` = VREF_003. Los originales no se tocaron.

## Fórmula visual (resumen)

1. **Luces navideñas de árbol como ancla.** Puntos cálidos (ámbar/dorado) desenfocados en círculos
   suaves (bokeh) detrás del sujeto; en la imagen 1 son destellos pequeños sobre el árbol `[OBS]`.
2. **Clave baja con sombras cálidas.** Mediana de luminancia 0.27 / 0.13 / 0.20 y balance R−B
   positivo en las sombras de las tres (+0.06 / +0.09 / +0.10) `[MED]`.
3. **Rojo saturado como acento** (suéter, terciopelo, regalo) sobre fondos marrones y verde
   oscuro `[OBS]`.
4. **Profundidad de campo corta en interiores** (sujeto nítido, fondo en bokeh) `[OBS]`.
5. **Textura de película/video de los años 90:** grano orgánico, bordes suaves y compresión visible
   `[OBS]`.
6. **Luz mezclada:** luz ambiente neutra o fría más fuentes prácticas cálidas pequeñas `[OBS]`.
7. **Aire de captura espontánea**, no de estudio `[INF]`.

## Referencia por referencia (bloques clave del protocolo de 18)

### VREF_001 — Plaza nevada con árbol grande (840×638, 1.32:1 `[MED]`)

| Bloque | Hallazgo |
| --- | --- |
| 1 Contexto | Exterior urbano, **día nublado de invierno** (luz difusa, sin sombras duras) `[OBS]`. Género: cinematográfico, aspecto de película de los años 90 `[INF]`. Con el ícono de silencio de una app social encima `[OBS]` |
| 2 Inventario | Árbol de Navidad enorme con luces cálidas (centro, ~25 % del cuadro), camioneta negra grande (izquierda-centro, ~22 %), edificio de piedra clara con ventanas pequeñas (fondo), nieve (primer plano, ~25 %), gente al fondo, un abrigo beige que invade el borde derecho |
| 4 Vehículo | Camioneta tipo SUV de cuatro puertas, negra, de una época anterior a los 2000 `[INF]`; levanta nieve al avanzar |
| 6 Composición | Plano general; diagonal del vehículo hacia el árbol; el árbol corta la simetría del edificio; el borde derecho está tapado por una persona en primer plano |
| 7 Cámara | A la altura de los ojos, lente estándar `[EST]` ~35–50 mm; fondo con escala natural, sin gran compresión |
| 8 Luz | **Clave:** cielo nublado, cenital, muy suave (≈ 6500 K `[EST]`). **Prácticos:** luces del árbol, cálidas (~2700 K `[EST]`), pequeñas; vitrina anaranjada en el borde izquierdo `[OBS]` |
| 10 Color | Clave baja (mediana 0.265 `[MED]`); sombras cálidas (R−B +0.06), altas luces frías (R−B −0.10) → **split-toning natural** `[MED]`; saturación media 0.24 `[MED]`. Paleta: gris-marrón del edificio `#5E514D`, nieve gris azulada `#A6AFBE`, marrón oscuro `#2B1E1A` `[MED]`; ámbar de las luces del árbol ≈ `#E8A54B` y rojo del regalo caído ≈ `#C0272D` `[EST]` |
| 12 Foco y grano | Todo el plano nítido (profundidad amplia); grano fino y bloques de compresión `[OBS]` |
| 13 Postproducción | Look de película química, contraste moderado, sin viñeta marcada `[INF]` |

### VREF_002 — Interior con árbol en bokeh y regalo (762×635, 1.20:1 `[MED]`)

| Bloque | Hallazgo |
| --- | --- |
| 1 Contexto | Interior, **noche o habitación cerrada**; ambiente festivo de oficina o sala con sillón de cuero `[INF]`. Película de los años 90 `[INF]` |
| 2 Inventario | Niño de unos 8–10 años con suéter rojo oscuro, cabello rubio corto y gesto burlón (centro); regalo envuelto con cinta y moño dorado (centro-abajo); fajos de billetes (esquinas inferiores); sillón de cuero marrón (izquierda); árbol con luces cálidas desenfocadas (fondo completo) |
| 6 Composición | Sujeto centrado, ligeramente a la izquierda; el árbol llena el fondo; el regalo y los fajos forman un marco inferior |
| 7 Cámara | Altura del sujeto, plano medio, lente corta-media `[EST]` ~50–85 mm, apertura abierta `[EST]` ~f/2–2.8 por el tamaño del bokeh |
| 8 Luz | **Clave:** suave, frontal-lateral izquierda, cálida (~3000 K `[EST]`), probablemente una lámpara o ventana tapada `[INF]`. **Prácticos:** guirnaldas del árbol (acento, ~2700 K `[EST]`). Contraste clave/relleno ≈ 3:1 `[EST]` |
| 9 Fenómenos ópticos | Bokeh circular de bordes suaves de 10–40 px, halos tenues alrededor de las luces `[OBS]` |
| 10 Color | **Clave baja** (mediana 0.127 `[MED]`); todo cálido (R−B +0.09 en sombras, +0.07 en medios, +0.11 en altas) `[MED]`; saturación en sombras 0.56 `[MED]`. Paleta: `#24170F`, `#4A3528`, `#BEB1AD` `[MED]`; ámbar bokeh ≈ `#F2C26B` y rojo suéter ≈ `#6B1E22` `[EST]` |
| 12 Foco y grano | Sujeto nítido, fondo en desenfoque total; grano fino de película y suavizado de compresión `[OBS]` |
| 13 Postproducción | Gradación cálida, negros densos sin levantar (p1 = 0.012), sin quemado (p99 = 0.67) `[MED]` |

### VREF_003 — Interior oscuro con árbol y luz directa (772×652, 1.18:1 `[MED]`)

| Bloque | Hallazgo |
| --- | --- |
| 1 Contexto | Interior de noche, ambiente de sala navideña `[INF]`. Parece una foto de rodaje o captura con flash `[INF]` |
| 2 Inventario | Personaje verde peludo con chaqueta gris acolchada (izquierda, ~45 %); hombre mayor con barba blanca larga y traje rojo de terciopelo, dormido, con la cara dibujada con marcador (derecha, ~35 %); árbol con luces y esferas doradas y rojas (arriba-derecha) |
| 6 Composición | Dos masas diagonales que se enfrentan; el árbol en bokeh cierra el cuadro arriba a la derecha |
| 7 Cámara | Plano medio cercano, lente corta `[EST]` ~35 mm; foco corto: el fondo oscuro se disuelve |
| 8 Luz | **Clave:** luz directa y frontal, dura, tipo flash `[INF]`; sombras duras bajo el mentón y en el pelo. **Prácticos:** luces del árbol (~2700 K `[EST]`). Contraste muy alto entre sujeto y fondo (≈ 5:1 `[EST]`) |
| 10 Color | **Clave baja** (mediana 0.195 `[MED]`); medios **cálidos con dominante verde** (R−B +0.21, G−M +0.08) por el disfraz `[MED]`; saturación en sombras 0.60 `[MED]`. Paleta: `#33190F`, `#5C5433`, `#746C3E` `[MED]`; rojo del terciopelo ≈ `#A01C24` y ámbar del árbol ≈ `#E9B65A` `[EST]` |
| 11 Materiales | Terciopelo rojo con brillos suaves; pelo sintético verde con fibra visible; tela acolchada gris con reflejo satinado `[OBS]` |
| 12 Foco y grano | Foco corto, grano visible en sombras (p1 = 0.0, negros recortados) `[MED]` |

## 15. Origen y análisis forense

- Las tres parecen **capturas de película o video real**, no generadas por IA: ruido de luminancia
  orgánico, compresión por bloques, física de luz coherente y manos naturales `[INF]`. Confianza:
  **media**. No es un veredicto.
- El primer plano de la imagen 1 y los textos de la fachada están degradados por la compresión, y
  no se leen con claridad `[OBS]`.

## 16. Rasgos comunes y propios

| Rasgo | VREF_001 | VREF_002 | VREF_003 | ¿Común? |
| --- | --- | --- | --- | --- |
| Clave baja `[MED]` | Sí (0.27) | Sí (0.13) | Sí (0.20) | **Sí** |
| Sombras cálidas `[MED]` | Sí | Sí | Sí | **Sí** |
| Luces de árbol cálidas | Sí, pequeñas | Sí, en bokeh | Sí, en bokeh | **Sí** |
| Bokeh circular grande | No | Sí | Sí | Interiores |
| Rojo saturado de acento | Sí (regalo) | Sí (suéter) | Sí (traje) | **Sí** |
| Grano y compresión de película | Sí | Sí | Sí | **Sí** |
| Nieve y luz fría ambiental | **Sí** | No | No | **Solo imagen 1: contenido, no ADN** |
| Luz dura frontal tipo flash | No | No | Sí | Solo imagen 3: variable |
| Profundidad de campo corta | No | Sí | Sí | Interiores |

## 17. ADN del estilo frente a contenido

| ADN (fijo) | Contenido (intercambiable) | Flexible (rango) |
| --- | --- | --- |
| Clave baja, negros densos sin levantar ni recortar; sombras cálidas (ámbar-marrón) | Sujetos, personajes, vestuario, objetos y gestos concretos | Cantidad y tamaño de las luces desenfocadas |
| Luces navideñas cálidas como ancla visual, desenfocadas en bokeh circular detrás del sujeto | Lugar: sala, plaza, azotea, calle | Luz clave suave (cálida) o dura (tipo flash) |
| Rojo saturado de acento (ropa, moños, regalos) | Fondo y arquitectura | Plano medio a general; con lente de 35 a 85 mm |
| Grano fino de película de los años 90, bordes suaves y compresión visible | Árbol o decoración concretos | Profundidad de campo: corta en interiores, más amplia en exteriores |
| Luz mezclada: ambiente neutro o frío con prácticos cálidos pequeños | | Hora: noche o interior cerrado |
| Aire espontáneo, de captura, no de estudio | | Formato: las tres son casi cuadradas (1.18–1.32:1); en el proyecto será vertical 9:16 |

**Choque con la historia:** la nieve y la luz fría ambiental de VREF_001 **no** pasan al estilo. La
historia es Medellín sin nieve. Lo que sí pasa de VREF_001 es el contraste entre la luz ambiental
suave y las luces navideñas cálidas pequeñas.

## 18. Confianza y limitaciones

- **Seguro:** clave baja, sombras cálidas, luces navideñas cálidas, rojo saturado y grano
  `[MED]/[OBS]`.
- **Estimado:** temperaturas en kelvin, focales, aperturas y proporciones de luz `[EST]`.
- **No se puede saber:** el rodaje real (película química o digital), la película exacta, el
  lente, y si hay corrección de color posterior. Faltaría el original sin compresión.
- **Resolución baja** (≈ 760–840 px de ancho) y compresión de red social: se pierde detalle fino y
  color fino. Las capturas son casi cuadradas, no verticales.
- El script de medición reporta `fps: 25` para imágenes fijas; es un artefacto y se ignora.
- La paleta es una cuantización y no entrega porcentajes; los acentos (`#E8A54B`, `#F2C26B`,
  `#C0272D`…) se completaron a ojo `[EST]`.

---

# Recetas de recreación

## R1. Prompt maestro de imagen (EN)

```
Cinematic 1990s Christmas film still, shot on 35mm film. {SUBJECT} {ACTION} in {LOCATION}, at night.
Strings of warm golden Christmas lights glow in the background as large soft circular bokeh,
and small warm practical lights sparkle on the scene. Low-key lighting with a soft warm key
light on the subject, deep warm brown shadows, dense unlifted blacks. Saturated red accents on
clothing, ribbons and gifts. Shallow depth of field, 50mm lens, wide aperture. Fine organic film
grain, slightly soft edges, mild video compression, candid and spontaneous feel, not a studio
shot. Vertical 9:16.
```

Traducción (ES): fotograma cinematográfico navideño de los años 90, rodado en película de 35 mm.
{SUJETO} {ACCIÓN} en {LUGAR}, de noche. Luces navideñas doradas al fondo en bokeh circular grande,
con luces prácticas cálidas pequeñas. Clave baja con luz suave y cálida, sombras marrones
cálidas y negros densos. Acentos de rojo saturado. Foco corto, lente de 50 mm. Grano fino de
película, bordes suaves y compresión leve, aire espontáneo.

Prueba de transferencia (contenido de este proyecto): `{SUBJECT}` = a heavyset elderly man in a
classic red Santa suit with gold chains and dark sunglasses, `{ACTION}` = throwing fictional
banknotes into the air, `{LOCATION}` = a rooftop party above a lit-up valley city with
Christmas lights strung overhead.

## R2. Prompt negativo (EN)

```
snow, cold blue ambient light, bright daylight, flat studio lighting, clean digital sharpness,
HDR look, oversaturated neon colors, lifted milky blacks, cartoon, anime, 3D render look,
plastic skin, readable brand logos, legible license plates, real banknotes, text overlays,
watermarks, UI icons, mute icon
```

## R3. Prompt de video (EN)

```
Cinematic 1990s Christmas film look. {ACTION} in {LOCATION} at night, handheld camera with slight
natural movement, 35–50mm lens. Warm golden string lights glow as large soft bokeh in the
background. Low-key warm lighting, saturated red accents, fine film grain and soft edges.
Continuous take, no studio feel.
```

## R4. Receta de color — Lightroom / Camera Raw (punto de partida `[EST]`)

| Panel | Ajuste | Valor `[EST]` | Motivo |
| --- | --- | --- | --- |
| Básico | Temperatura | +8 a +15 | Sombras y medios cálidos (R−B +0.06 a +0.10 `[MED]`) |
| Básico | Exposición | −0.30 a −0.10 | Clave baja (mediana 0.13–0.27 `[MED]`) |
| Básico | Contraste | +10 a +20 | Rango p5–p95 ≈ 0.50–0.64 `[MED]` |
| Básico | Negros | −10 a −20 | Negros densos, sin levantar |
| Básico | Altas luces | −20 a −35 | Sin quemado (p99 ≤ 0.69 `[MED]`) |
| HSL | Rojos / Naranjas: saturación | +15 / +10 | Rojo saturado de acento |
| HSL | Amarillos: luminancia | +10 | Brillo de las luces ámbar |
| Color grading | Sombras: tono 30°, saturación 15–25 | — | Sombras marrón cálido |
| Efectos | Grano: cantidad 25–35, tamaño 30, aspereza 50 | — | Grano de película de los 90 |
| Detalle | Nitidez 10–20; reducción de ruido luminancia 0–10 | — | Bordes suaves |

## R5. Receta de color — FFmpeg (punto de partida `[EST]`)

Solo se usan filtros comprobados en la instalación (ver verificación al final del informe).

```
eq=contrast=1.12:brightness=-0.03:saturation=1.10,colorbalance=rs=0.04:gs=0.01:bs=-0.05:rm=0.03:bm=-0.03,noise=alls=10:allf=t+u,gblur=sigma=0.4
```

## R6. Esquema de luz

```
          [Prácticos: guirnaldas de árbol, fondo, ámbar ~2700 K]
                       ● ● ● ● ●   (bokeh)
                          |
   [Key suave cálida] ──→ [SUJETO] ←── [Relleno mínimo / rebote cálido]
       3/4 frontal-lateral
                          ▲
                      [Cámara 35–85 mm, a la altura del sujeto]
```

| Luz | Aparato | Modificador | Distancia y altura | Temperatura | Potencia relativa |
| --- | --- | --- | --- | --- | --- |
| Key | Fresnel o LED de tungsteno | Difusión grande (softbox) | 2–3 m, a 45° y ligeramente sobre los ojos | ~3000 K `[EST]` | 100 % |
| Relleno | Rebote en pared o tela | Reflector crema | 3 m | ~3000 K | ~30 % (3:1) |
| Prácticos | Guirnaldas visibles | — | Fondo | ~2700 K | 40–60 % |
| Ambiente exterior (si aplica) | Luz de calle o cielo | — | — | Neutra o fría | Muy baja |

## R7. Esquema de cámara

| Parámetro | Valor `[EST]` |
| --- | --- |
| Formato | Película de 35 mm o digital con emulación de película; en el proyecto, vertical 9:16 |
| Lente | 35–85 mm equivalente |
| Apertura | f/1.8–2.8 en interiores (bokeh grande) |
| Altura de cámara | A la altura de los ojos del sujeto |
| Movimiento | Mano alzada suave, o fija |
| ISO / grano | Alto aparente, grano fino orgánico |
| Obturación | 1/48 s a 25 fps; 180° |

## R8. Checklist de verificación

- [ ] Clave baja: negros densos, sin levantar ni recortar.
- [ ] Sombras y medios cálidos (ámbar-marrón).
- [ ] Luces navideñas cálidas al fondo, en bokeh circular grande.
- [ ] Al menos un acento de rojo saturado.
- [ ] Foco corto en interiores: sujeto nítido, fondo disuelto.
- [ ] Grano fino de película y bordes suaves; sin aspecto de estudio ni nitidez digital.
- [ ] **Sin nieve ni luz fría ambiental** (el proyecto es Medellín).
- [ ] Sin logos, placas legibles, billetes reales ni textos.
- [ ] Personas y personajes ficticios; ninguno copiado de las referencias.

---

## Verificación técnica

- Filtros de la receta R5 (`eq`, `colorbalance`, `noise`, `gblur`) comprobados con `ffmpeg -h filter=<nombre>` en la versión instalada `[MED]`.
- La cadena R5 se ejecutó sobre `originales/3.png` sin errores (salida en una carpeta temporal fuera del proyecto). **No se revisó visualmente el resultado**, así que los valores siguen siendo `[EST]`.
