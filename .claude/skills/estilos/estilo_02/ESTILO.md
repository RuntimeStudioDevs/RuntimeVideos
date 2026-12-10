# Estilo_02 — Navidad cinematográfica de los 90: luces bokeh cálidas y grano de película

> Fuente: análisis de 3 fotogramas de video aportados por el usuario (VREF_001 a VREF_003; ver
> [analisis_referencia.md](analisis_referencia.md) para el detalle completo). Las imágenes no se
> guardan en la biblioteca. Origen exacto de los fotogramas: DESCONOCIDO. Se tomó solo el estilo
> visual (luz, color, textura, óptica); no se copian personas, personajes, escenas ni textos.

## 1. Identidad en una frase

Escena navideña **de noche o en interior**, iluminada con **luz baja y cálida**, con
**guirnaldas de árbol desenfocadas en círculos grandes (bokeh)** al fondo, un **acento de rojo
saturado** y la **textura de grano y compresión de una película o video de los años 90**.

- **Género:** cine navideño cómico o festivo, con aire de captura espontánea.
- **Realismo:** alto; fotográfico, sin ilustración ni render 3D.
- **Atmósfera:** cálida, festiva, íntima y algo caótica.
- **Intención:** que lo absurdo o exagerado se vea creíble y cálido, como un fotograma de
  película de Navidad.

## 2. ADN del estilo (obligatorio, no se cambia)

| Pilar | Regla |
| --- | --- |
| Clave tonal | Baja: mediana de luminancia entre 0.13 y 0.27 `[MED]`; negros densos, ni levantados ni recortados. |
| Temperatura | Sombras y medios cálidos (ámbar-marrón); balance R−B de +0.06 a +0.10 en sombras `[MED]`. |
| Luz práctica | Guirnaldas navideñas cálidas (~2700 K `[EST]`) visibles; al fondo, desenfocadas en bokeh circular grande. |
| Acento | Al menos un rojo saturado (ropa, moño, regalo). |
| Luz clave | Suave y cálida (~3000 K `[EST]`) en tres cuartos, o directa tipo flash; relleno mínimo (contraste de 3:1 a 5:1 `[EST]`). |
| Cámara | A la altura de los ojos, lente de 35 a 85 mm equivalente `[EST]`. |
| Profundidad de campo | Corta en interiores: sujeto nítido y fondo disuelto. |
| Textura | Grano fino orgánico de película de los años 90, bordes suaves, compresión leve visible. |
| Aire | Espontáneo, de captura; nada de estudio ni nitidez digital limpia. |

## 3. Contenido (intercambiable)

En las referencias: una plaza con un árbol enorme y una camioneta, un niño con un regalo y
billetes, un personaje verde junto a un Santa dormido.

Se puede cambiar por cualquier sujeto, personaje, lugar o gag navideño, siempre que:

- haya un **fondo con luces cálidas** que pueda disolverse en bokeh;
- exista **un acento de rojo saturado**;
- no aparezcan nieve ni luz fría ambiental, salvo que la historia lo pida (ver §12);
- los personajes sean ficticios (nunca copiados de las referencias).

## 4. Paleta

| Color | HEX aprox. | Uso | Evidencia |
| --- | --- | --- | --- |
| Marrón oscuro cálido | `#24170F` | Sombras profundas | `[MED]` |
| Marrón cuero | `#4A3528` | Sombras medias, mobiliario | `[MED]` |
| Gris-marrón | `#5E514D` | Fondos de piedra o ladrillo | `[MED]` |
| Gris claro cálido | `#BEB1AD` | Papel, billetes, altas luces | `[MED]` |
| Ámbar navideño | `#E8A54B` | Luces de guirnaldas y bokeh | `[EST]` |
| Rojo saturado | `#A01C24` | Acento: terciopelo, suéter, regalos | `[EST]` |

Acentos extra: dorado de cintas y esferas, verde oscuro del árbol.

## 5. Arquitectura de luz

| Rol | Posición | Calidad | Función |
| --- | --- | --- | --- |
| Clave | Tres cuartos frontal-lateral, ligeramente sobre los ojos | Suave, cálida (~3000 K `[EST]`); alternativa dura tipo flash | Modela al sujeto |
| Relleno | Rebote en pared o tela | Mínimo, cálido (~30 % de la clave) | Mantiene detalle en sombras sin aplanar |
| Prácticos | Fondo y alrededor del sujeto | Guirnaldas cálidas (~2700 K `[EST]`), puntos | Ancla visual y bokeh |
| Ambiente | Entorno | Neutro o muy tenue | Evita que los negros se recorten |

## 6. Cámara y óptica (equivalentes estimados)

- Película de 35 mm o digital con emulación de película.
- Lente de 35 a 85 mm equivalente; apertura abierta (f/1.8–2.8) en interiores.
- Cámara a la altura de los ojos; mano alzada suave o fija.
- Obturación de 180° a 24–25 fps.
- Grano alto aparente, fino y orgánico.

## 7. Jerarquía visual esperada

1. Sujeto principal, nítido y bien iluminado.
2. Acento de rojo saturado.
3. Bokeh cálido de las guirnaldas al fondo.

## 8. Materiales y texturas

Terciopelo rojo con brillos suaves; cuero con brillo satinado; pelo y telas con fibra visible;
papel de regalo con cinta dorada; piedra y ladrillo mates; grano de película en toda la imagen;
bordes suaves; compresión leve por bloques en las zonas oscuras.

## 9. Postproducción (punto de partida `[EST]`)

**Lightroom / Camera Raw**
- Temperatura `+8` a `+15`; exposición `-0.30` a `-0.10`; contraste `+10` a `+20`.
- Negros `-10` a `-20`; altas luces `-20` a `-35`.
- HSL: rojos `+15`, naranjas `+10`; luminancia de amarillos `+10`.
- Color grading: sombras con tono 30° y saturación `15`–`25`.
- Grano: cantidad `25`–`35`, tamaño `30`, aspereza `50`.
- Nitidez `10`–`20`; reducción de ruido de luminancia `0`–`10`.

**FFmpeg** (filtros comprobados en la versión instalada)

```
eq=contrast=1.12:brightness=-0.03:saturation=1.10,colorbalance=rs=0.04:gs=0.01:bs=-0.05:rm=0.03:bm=-0.03,noise=alls=10:allf=t+u,gblur=sigma=0.4
```

## 10. Plantilla de prompt maestro

Sustituye lo que está entre `{llaves}`; el resto es ADN del estilo.

```
Cinematic 1990s Christmas film still, shot on 35mm film. {SUBJECT} {ACTION} in {LOCATION}, at night.
Strings of warm golden Christmas lights glow in the background as large soft circular bokeh,
and small warm practical lights sparkle on the scene. Low-key lighting with a soft warm key
light on the subject, deep warm brown shadows, dense unlifted blacks. Saturated red accents on
clothing, ribbons and gifts. Shallow depth of field, 50mm lens, wide aperture. Fine organic film
grain, slightly soft edges, mild video compression, candid and spontaneous feel, not a studio
shot. Vertical 9:16.
```

**Prompt de video (plantilla):**

```
Cinematic 1990s Christmas film look. {ACTION} in {LOCATION} at night, handheld camera with slight
natural movement, 35–50mm lens. Warm golden string lights glow as large soft bokeh in the
background. Low-key warm lighting, saturated red accents, fine film grain and soft edges.
Continuous take, no studio feel.
```

## 11. Prompt negativo

```
snow, cold blue ambient light, bright daylight, flat studio lighting, clean digital sharpness,
HDR look, oversaturated neon colors, lifted milky blacks, cartoon, anime, 3D render look,
plastic skin, readable brand logos, legible license plates, real banknotes, text overlays,
watermarks, UI icons, mute icon
```

## 12. Flexible (puede variar sin romper el estilo)

- Cantidad y tamaño de las luces desenfocadas.
- Luz clave suave y cálida, o directa tipo flash.
- Plano medio a general; lente de 35 a 85 mm.
- Profundidad de campo: corta en interiores, más amplia en exteriores.
- Noche, o interior cerrado.
- **Exterior frío con nieve:** solo si una historia lo pide; en ese caso, mantener la luz
  práctica cálida y el acento rojo como contraste (así lo mostró VREF_001).

## 13. Checklist de verificación

- [ ] Clave baja: negros densos, sin levantar ni recortar.
- [ ] Sombras y medios cálidos (ámbar-marrón).
- [ ] Luces navideñas cálidas al fondo, en bokeh circular grande.
- [ ] Al menos un acento de rojo saturado.
- [ ] Foco corto en interiores: sujeto nítido, fondo disuelto.
- [ ] Grano fino de película y bordes suaves; sin aspecto de estudio ni nitidez digital.
- [ ] Sin nieve ni luz fría ambiental (salvo que la historia lo pida).
- [ ] Sin logos, placas legibles, billetes reales, textos ni marcas de agua.
- [ ] Personas y personajes ficticios; ninguno copiado de las referencias.
