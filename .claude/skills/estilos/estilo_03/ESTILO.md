# Estilo_03 — Found footage urbano diurno de criatura colosal (celular vertical)

> Fuente: análisis cruzado (propio + Gemini) de 1 imagen de referencia aportada por el usuario
> (`VREF_001`; ver [analisis_referencia.md](analisis_referencia.md) para el detalle completo). La
> imagen no se guarda en la biblioteca. Origen exacto: DESCONOCIDO. Se tomó solo el estilo visual
> (luz, color, óptica, textura, escala); no se copian sujetos, ciudades ni interfaces de red social.

## 1. Identidad en una frase

Video vertical de celular grabado **en mano a nivel de calle de día nublado**, mirando en
contrapicado por un **cañón de edificios altos** donde una **criatura gigante realista** avanza
entre tráfico y peatones diminutos, con **cielo blanco-gris brillante**, **paleta urbana
desaturada**, **reflejos físicos en cristales** y **textura espontánea de clip viral**.

- **Género:** *found footage* urbano / surrealismo cotidiano en formato Reel o TikTok.
- **Realismo:** alto y documental-móvil; nada de cine pulido, HDR ni render 3D brillante.
- **Atmósfera:** asombro cotidiano, monumentalidad creíble y espontaneidad callejera.
- **Intención:** hacer que una criatura imposible de 15–25 pisos parezca filmada de verdad por un
  transeúnte con su teléfono.

## 2. ADN del estilo (obligatorio, no se cambia)

| Pilar | Regla |
| --- | --- |
| Formato | Vertical `9:16`, cámara en mano a altura de ojos de peatón (~1.6 m `[EST]`) con contrapicado moderado. |
| Óptica | Gran angular de smartphone (`20–28 mm` eq. `[EST]`), fuerte convergencia vertical de fachadas, profundidad de campo amplia. |
| Composición | Cañón urbano con punto de fuga central: edificios altos flanqueando al sujeto colosal + tráfico/peatones abajo marcando escala humana. |
| Clave tonal | Clave media (`p50 ≈ 0.42` `[MED]`) con cielo nublado brillante rozando el recorte (`p95 ≈ 0.99` `[MED]`) por exposición móvil hacia la calle. |
| Luz natural | Día pleno con cielo completamente nublado (~5600–6500 K `[EST]`), difusión cenital suave, ratio `2:1–3.5:1` `[EST]`, sin sombras solares duras. |
| Paleta | Baja saturación urbana (`sat mean ≈ 0.15` `[MED]`): grises piedra/concreto y tonos tierra con acentos callejeros puntuales (ej. taxis amarillos). |
| Integración física | Reflejos coherentes del cielo y del sujeto en fachadas de vidrio + bruma atmosférica ligera que baja el contraste en profundidad. |
| Textura | Acabado candid de video móvil: bordes suaves, ligero desenfoque de movimiento en tráfico/peatones, compresión sutil, cero nitidez digital limpia. |

## 3. Contenido (intercambiable)

En la referencia: un perro café colosal caminando por una avenida de rascacielos entre taxis amarillos.

Se puede cambiar por cualquier criatura, objeto gigante o ciudad real/ficticia, siempre que:

- mantenga la **escala monumental** enmarcada por arquitectura urbana y tráfico/peatones abajo;
- conserve la **luz diurna nublada difusa** y la estética de **grabación espontánea en celular**;
- excluya por completo marcas comerciales, placas legibles, personas reales identificables e íconos de red social.

## 4. Paleta

| Color | HEX aprox. | Uso | Evidencia |
| --- | --- | --- | --- |
| Gris piedra cálido | `#827A78` | Fachadas, asfalto, medios urbanos | `[MED]` |
| Gris-marrón sombra | `#5C5251` | Sombras de edificios y flancos | `[MED]` |
| Blanco cielo nublado | `#FCFBFC` | Cielo sobreexpuesto y reflejos en vidrio | `[MED]` |
| Gris pizarra oscuro | `#373035` | Zonas encajonadas y ropa de peatones | `[MED]` |
| Beige arena claro | `#A89B95` | Fachadas iluminadas y acera | `[MED]` |
| Café orgánico natural | `#8C6A4A` | Pelaje o tonos tierra del sujeto | `[EST]` |
| Amarillo urbano | `#D69B2E` | Acento callejero saturado (taxis/señalización) | `[EST]` |

## 5. Arquitectura de luz

| Rol | Posición | Calidad | Función |
| --- | --- | --- | --- |
| Clave ambiental | Cenital (12 h) | Muy difusa, cielo nublado (~5600–6500 K `[EST]`) | Ilumina homogéneamente ciudad y gigante |
| Rebote lateral | Fachadas de vidrio y concreto | Especular en vidrio, difusa en piedra | Reflejos del gigante y relleno suave |
| Relleno inferior | Pavimento y calle | Difusa neutra (~35–45 %) | Mantiene detalle en sombras de la calzada |

## 6. Cámara y óptica (equivalentes estimados)

- Smartphone vertical `9:16` sostenido a mano alzada por un peatón (~1.6 m).
- Lente gran angular `20–28 mm` equivalente, profundidad de campo amplia.
- Contrapicado moderado con leve balanceo/inclinación accidental de grabación espontánea.
- `24–30 fps`, obturación `~1/50–1/60 s` (desenfoque de movimiento natural en tráfico y peatones).

## 7. Jerarquía visual esperada

1. Rostro/volumen superior del sujeto colosal en el eje central contra el cielo brillante.
2. Tráfico/peatones en primer plano inferior como ancla inmediata de escala humana.
3. Edificios convergentes y reflejos físicos en fachadas acristaladas.

## 8. Materiales y texturas

Pelaje/superficies orgánicas mates con volumen creíble (sin aspecto plástico); concreto, ladrillo y
asfalto mates desgastados; vidrio de edificios reflejando cielo blanco y silueta del gigante;
carrocerías satinadas; suavidad óptica y compresión leve de video móvil.

## 9. Postproducción (punto de partida `[EST]`)

**Lightroom / Camera Raw**
- Temperatura `0` a `+4`; exposición `+0.10` a `+0.25`; contraste `-10` a `-5`.
- Altas luces `+15` a `+25`; sombras `+15` a `+25`.
- Claridad `-10`; textura `-10`; saturación `-15` a `-10`.
- Grano fino `12–18`.

**FFmpeg** (filtros comprobados en la versión instalada)

```
eq=contrast=0.95:brightness=0.02:saturation=0.88,colorbalance=rm=0.02:bm=-0.02,gblur=sigma=0.35,noise=alls=4:allf=t+u
```

## 10. Plantilla de prompt maestro

Sustituye lo que está entre `{llaves}`; el resto es ADN del estilo.

```
Candid vertical smartphone video still captured handheld from street level at eye height, moderate
upward tilt, 24mm wide-angle phone lens. {SUBJECT} {ACTION} in {LOCATION}, framed centrally down a
narrow canyon of tall urban buildings whose vertical lines converge upward. Overcast daylight with
soft diffused overhead sky light, bright slightly blown-out whitish-gray overcast sky above, soft
ambient contact shadows and no harsh sunlight. Realistic physical integration: subtle atmospheric
haze softening distant buildings, natural bright sky and subject reflections on nearby glass facades,
and tiny everyday street traffic and pedestrians in the foreground establishing massive scale.
Desaturated realistic urban palette of warm gray concrete, brick, and asphalt with small natural
street color accents. Slight handheld motion blur on moving cars and pedestrians, deep phone-camera
depth of field, soft natural edges, subtle digital compression and organic candid found-footage feel,
not polished cinema or glossy 3D CGI. Vertical 9:16.
```

**Prompt de video (plantilla):**

```
Candid vertical 9:16 handheld smartphone video filmed by a bystander at street level, slight natural
camera shake and moderate upward tilt, 24mm wide-angle phone lens. {SUBJECT} {ACTION} moving slowly
and heavily through {LOCATION} under bright overcast daylight. Slightly blown-out pale gray sky,
soft diffused shadows, natural atmospheric haze, realistic sky and subject reflections on building
glass, and everyday street traffic and pedestrians reacting at human scale below. Subtle motion blur,
natural phone autofocus softness, realistic ambient city rumble and heavy dull footsteps, continuous
raw found-footage take with no cuts and no studio polish.
```

## 11. Prompt negativo

```
clean studio lighting, glossy 3D render, Pixar style, cartoon, anime, plastic fur, hyper-sharp HDR,
dramatic sunset, nighttime, neon lights, teal and orange cinematic grading, drone aerial shot,
tripod static perfection, readable brand logos, legible license plates, UI overlays, play button,
emojis, watermarks, social media frames, text overlays
```

## 12. Flexible (puede variar sin romper el estilo)

- Altura exacta del sujeto colosal (10 a 25 pisos).
- Densidad de tráfico y peatones en la calle.
- Grado de bruma atmosférica (leve a media).
- Acento cromático local de vehículos o mobiliario urbano (taxis amarillos, buses, señalización).

## 13. Checklist de verificación

- [ ] Formato vertical `9:16` filmado a mano alzada desde nivel de calle (altura de peatón).
- [ ] Gran angular (`20–28 mm`) con edificios altos convergiendo a ambos lados.
- [ ] Luz diurna natural de cielo nublado, sin sombras solares duras ni iluminación nocturna.
- [ ] Cielo blanco-gris muy luminoso y calle en exposición natural de celular.
- [ ] Paleta urbana realista desaturada con acentos callejeros creíbles.
- [ ] Escala humana clara abajo (vehículos y peatones pequeños) e integración física (reflejos/bruma).
- [ ] Textura espontánea de clip móvil (desenfoque leve y suavidad), sin HDR ni CGI brillante.
- [ ] Sin marcas, placas legibles, rostros reales identificables ni íconos/marcos de red social.
