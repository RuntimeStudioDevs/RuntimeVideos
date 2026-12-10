# Estilo_04 — Análisis de la referencia

> Informe completo del que sale [ESTILO.md](ESTILO.md). Motor de análisis: **Claude**
> (`mode: CLAUDE_ONLY`). Criterio común versión 1.0. Todo dato lleva su etiqueta de origen:
> `[OBS]` observado · `[MED]` medido con herramienta · `[DOC]` de un documento · `[INF]` inferido
> con su indicio · `[EST]` estimado.

## 0. Origen de la referencia

| Dato | Valor |
| --- | --- |
| ID | VREF_001 |
| Tipo | Video, 21,0 s |
| Resolución | 1444x1078 (4:3, 1,3395), 24 fps, VP9 + AAC estéreo |
| SHA-256 | `7f775a081359b13d830c1f81ee83ef94ca97ad64d45d0210c10cb0d38b7c838b` |
| Origen | Post público de Instagram aportado por el usuario |
| Autoría | @muniraalkharaz |
| Declaración de la autora | «Made with @trymelius»: video generado con IA [DOC] |
| Inspección visual | Sí: 42 fotogramas de línea de tiempo (uno cada 0,5 s), 4 hojas de contactos y 9 fotogramas a resolución completa |

**Aviso de uso:** la referencia se analiza para extraer su **forma**, no para copiarla. El
logotipo «MUN» de la autora y el emblema de la bolsa de comida que aparece en el material **no se
reproducen** en ningún trabajo derivado.

---

# PARTE A — Ficha de la referencia

# Análisis de referencia — VREF_001

> Tipo: **VIDEO** · Motor: **CLAUDE** (`claude-opus-5`) · Criterio: v1.0 · Ficha: 2026-12-10T11:04:22-05:00
> Generado desde la ficha con `scripts/informe_desde_ficha.py`. Etiquetas: `[OBS]` observado · `[MED]` medido · `[INF]` inferido · `[EST]` estimado. `DESCONOCIDO` = no se puede saber con lo disponible; `NO_APLICA` = no corresponde.

## Ficha técnica `[MED]`

| Dato | Valor |
| --- | --- |
| Ancho | 1444 |
| Alto | 1078 |
| Aspecto | 722:539 |
| Orientación | HORIZONTAL |
| FPS | 24.0 |
| Duración (s) | 21.0 |
| Audio | True |

## Mediciones `[MED]`

| Medida | Valor |
| --- | --- |
| luma_p50 | 0.2895 |
| contrast_range_p5_p95 | 0.3635 |
| saturation_mean | 0.21 |
| temp_r_minus_b_mids | 0.0605 |
| split_toning | False |
| sharpness_edge_energy | 0.0579 |
| vignette_drop | -0.5105 |
| shot_count | 11 |
| avg_shot_s | 1.909 |
| cuts_per_min | 28.57 |
| lufs_integrated | -14.1 |

## Contenido y contexto

| Campo | Valor | Origen | Nota |
| --- | --- | --- | --- |
| Momento del día | INDOOR_UNDEFINED | `[OBS]` | 6 de 11 planos en interior (centro comercial, local de comida, ring, cafetería, club). Exteriores: calle de zoco al anochecer, calle tipo NY con luz de día nublada, y plano final en hora dorada (17.3-21.0 s). [OBS] |
| Clima | INDOOR | `[OBS]` | Dominante interior. Exteriores sin lluvia ni nubes marcadas; cielo naranja en el plano final. [OBS] |
| Época | Y1990S | `[INF]` | Indicio: grano grueso, baja definición, 4:3, aspecto de cinta y de telediario antiguo; vestuario y vehículos sin referencias actuales. No hay fecha en el material. [INF] |
| Tipo de entorno | URBAN | `[OBS]` | Centro comercial y zoco del Golfo (rótulos en árabe, hombres en thobe blanco), más una calle con taxi amarillo tipo Nueva York. [OBS] |
| Sujetos (descripción genérica, sin identificar personas) | Hipopótamo adulto antropomorfo: bípedo, usa las manos, protagonista único de los 11 planos, Guardia de seguridad de centro comercial (camisa blanca, pantalón negro, gorra), Empleado de local de comida con delantal negro, Luchador con maillot rojo y botas negras, y público del ring, Multitud de un club entre humo, Viandantes con thobe blanco del Golfo, Dos policías de uniforme en el plano final | `[OBS]` |  |
| Objetos y vehículos clave (sin marcas) | Puertas de cristal de centro comercial, Subfusil negro tipo Uzi (1.5-3.4 s), Bolsa de papel con emblema circular rojo y texto en árabe, Hamburguesa, Cuerdas rojas del ring, Taxi amarillo al fondo de la acera, Vasos de papel apilados y taza de cerámica rota, Gafas de sol negras y cadena gruesa dorada, Billetes cayendo, Motocicleta pequeña, Carro metálico de comida remolcado que vuelca, Bolsa de papel con brócoli | `[OBS]` |  |
| Locación descrita | DESCONOCIDO | — | No hay rótulo que identifique ciudad. Indicios: árabe del Golfo y thobes blancos; una calle imita Nueva York. [INF] |

## Composición

| Campo | Valor | Origen | Nota |
| --- | --- | --- | --- |
| Regla de encuadre | CENTERED | `[OBS]` | El animal va casi siempre centrado y a cámara; el entorno se reparte a los lados. [OBS] |
| Densidad visual | DENSE | `[OBS]` | Fondos llenos de gente y mobiliario en casi todos los planos. [OBS] |
| Capas de profundidad | DEEP | `[OBS]` | Sujeto en primer término, acción humana en medio, profundidad de pasillo o calle al fondo. [OBS] |
| Jerarquía | SINGLE_SUBJECT | `[OBS]` | El hipopótamo manda en todos los planos; los humanos son reacción. [OBS] |
| Recorrido de la mirada | Entra por el animal, centrado, y sale hacia el fondo por la fuga del pasillo o la calle. [OBS] | `[OBS]` |  |

## Cámara y óptica

| Campo | Valor | Origen | Nota |
| --- | --- | --- | --- |
| Tamaño de plano | MIXED | `[OBS]` | Planos generales de calle (15.0-17.3 s), medios a la altura del animal, y primeros planos de mostrador (3.4-5.4 s) y de cara (17.3-21.0 s). [OBS] |
| Ángulo | LOW | `[OBS]` | Altura de cámara a la del animal, por debajo de la línea de ojos humana; los humanos aparecen cortados o desde abajo. [OBS] |
| Movimiento de cámara | HANDHELD_SHAKY | `[OBS]` | Cámara en mano con balanceo, reencuadres bruscos y una barrida desenfocada a 5.33 s. [OBS] |
| Dispositivo aparente | VIRTUAL_CAMERA | `[OBS]` | El pie del post dice "Made with @trymelius": video generado con IA que imita cámara en mano documental. Fuente: metadatos del post (meta.json). [DOC] |
| Focal equivalente estimada (rango en mm) | DESCONOCIDO | — | Sin EXIF. Indicio de focal corta por la deformación de los fondos cercanos. [INF] |

## Luz

| Campo | Valor | Origen | Nota |
| --- | --- | --- | --- |
| Clave tonal | LOW | `[MED]` | luma_p50 = 0.2895 (criterio 1.0) |
| Contraste | LOW | `[MED]` | contrast_range_p5_p95 = 0.3635 (criterio 1.0) |
| Dureza | MIXED | `[OBS]` | Interiores con fluorescentes difusos; club con haces duros de contraluz; calle final con sol rasante. [OBS] |
| Dirección principal | MIXED | `[OBS]` | Frontal difusa en el centro comercial, contraluz en el ring y en el club, lateral cálida al atardecer. [OBS] |
| Fuentes de luz | Fluorescentes y focos de techo del centro comercial, Vitrinas y rótulos encendidos (practicals), Focos cenitales del ring, Luces de club filtradas por humo, Luz natural de calle y sol bajo en el plano final | `[OBS]` |  |
| Luces prácticas en cuadro | YES | `[OBS]` | Rótulos, vitrinas y lámparas visibles en cuadro en casi todos los planos. [OBS] |

## Color

| Campo | Valor | Origen | Nota |
| --- | --- | --- | --- |
| Temperatura (medios tonos) | WARM | `[MED]` | temp_r_minus_b_mids = 0.0605 (criterio 1.0) |
| Saturación | MODERATE | `[MED]` | saturation_mean = 0.21 (criterio 1.0) |
| Virado partido | NO | `[MED]` | split_toning = False (criterio 1.0) |
| Look de color | VINTAGE_FADED | `[OBS]` | Negros levantados hacia el marrón, saturación baja, dominante cálida uniforme: aspecto de cinta descolorida. [OBS] Coherente con luma_p50 0.2895 y temp_r_minus_b 0.0605. [MED] |
| Paleta (HEX y rol) | ver detalle (6) | `[MED]` | Cuantización sobre la hoja de contactos (todos los planos); roles por proporción. Revisar acentos pequeños. |

## Textura y nitidez

| Campo | Valor | Origen | Nota |
| --- | --- | --- | --- |
| Grano | HEAVY | `[OBS]` | Grano grueso y visible en toda la imagen a resolución completa, también en las zonas planas. [OBS] |
| Nitidez | SOFT | `[OBS]` | Bordes blandos, sin realce; detalle fino perdido en el pelaje y en los rótulos. [OBS] sharpness_edge_energy = 0.0579. [MED] |
| Profundidad de campo | MEDIUM | `[OBS]` | Sujeto nítido y fondo algo separado, sin desenfoque fuerte. [OBS] |
| Artefactos de compresión | LIGHT | `[INF]` | Indicio: no se ven bloques ni bandas, pero el archivo es una recodificación VP9 de Instagram a 3.9 Mb/s. [INF] |
| Viñeta | NO | `[MED]` | vignette_drop = -0.5105 (criterio 1.0) |
| Bloom / halación | SUBTLE | `[OBS]` | Halo suave alrededor de las luces del centro comercial, de las vitrinas y del rótulo naranja final. [OBS] |
| Materiales y superficies dominantes | Piel de hipopótamo húmeda y arrugada, Suelo pulido reflectante, Acero inoxidable de mostradores y carro, Cristal, Persianas metálicas, Tela de los thobes, Asfalto | `[OBS]` |  |

## Montaje y ritmo

| Campo | Valor | Origen | Nota |
| --- | --- | --- | --- |
| Ritmo | FAST | `[MED]` | avg_shot_s = 1.909 con 11 planos medidos (criterio 1.0: FAST hasta 2.0 s). Corrige el valor automático previo, que contó 2 planos con umbral de escena 0.30. [MED] |
| Transiciones | HARD_CUT, WHIP | `[OBS]` | Corte seco en los 10 cambios; el de 5.417 s llega tras una barrida desenfocada que lo disimula. [OBS] |
| Efectos de velocidad | NONE | `[OBS]` | Sin cámara lenta ni acelerados apreciables. [OBS] |
| Cortes sincronizados con la música | PARTIAL | `[INF]` | Indicio: los cortes caen cerca de pulsos del compás (103,4 BPM = 0,58 s/pulso) con desfases de 0,03 a 0,20 s; no están clavados al fotograma. [INF] |
| Patrón de montaje | MONTAGE | `[OBS]` | Viñetas independientes sin raccord entre ellas: cada plano cambia de lugar y de situación. [OBS] |
| Efectos y overlays | Rótulo-logotipo animado "MUN" sobreimpreso de 17.3 s al final; sin más efectos | `[OBS]` |  |

## Audio y música

| Campo | Valor | Origen | Nota |
| --- | --- | --- | --- |
| Música | YES | `[MED]` | Pista musical continua de 0 a 21 s; planitud espectral media 0,0001 y energía armónica por encima de la percusiva (93,7 frente a 43,7). [MED] |
| Energía musical | MEDIUM | `[MED]` | RMS por segundo entre -19,6 y -22,5 dB, casi plano, sin subidas ni caídas hasta el desvanecido final. [MED] |
| Tempo percibido | MID | `[MED]` | 103,4 BPM detectados con rejilla de pulsos estable. [MED] |
| BPM | 103.4 | `[MED]` | librosa beat_track sobre el audio extraído. [MED] |
| Género o carácter musical (descriptivo, sin identificar la obra) | DESCONOCIDO | — | No identifico la pista: no se puede escuchar, solo medir. Centroide espectral 2037 Hz y predominio armónico. [MED] Haría falta reconocimiento de audio o que el autor la indique. |
| Voz | SINGING | `[MED]` | Whisper transcribe una línea cantada entre 0 y 2 s. [MED] |
| Efectos de sonido | DESCONOCIDO | — | No se puede separar efectos de música sin escuchar. [MED] faltante] |
| Ambiente sonoro | DESCONOCIDO | — | Igual que los efectos: no separable con las mediciones hechas. |
| Sonoridad | NORMAL | `[MED]` | lufs_integrated = -14.1 (criterio 1.0) |

## Voz y letras (Whisper local) `[MED]`

Estado: **TRANSCRIBED** · idioma `es` · faster-whisper small

> Idioma detectado con probabilidad 1.00. Transcripción automática: revisar letras antes de citarlas.

| Entrada | Salida | Texto |
| --- | --- | --- |
| 00:00.00 | 00:02.00 | Can't get all over when I go out |

## Texto en pantalla

| Campo | Valor | Origen | Nota |
| --- | --- | --- | --- |
| Presencia | UI_OVERLAY | `[OBS]` | Solo el logotipo del autor, sobreimpreso de 17.3 a 21.0 s. Sin subtítulos ni rótulos de texto. [OBS] |
| Función | BRANDING | `[OBS]` | Marca de agua del autor. [OBS] |
| Tipografía | SANS_BOLD | `[OBS]` | Sans muy pesada, en cursiva, blanca con contorno naranja luminoso. [OBS] |
| Posición | CENTER | `[OBS]` | Sobre el pecho del animal, centro del cuadro. [OBS] |
| Animación | KINETIC | `[OBS]` | Entra como una estela triangular que barre de izquierda a derecha y se queda. [OBS] |
| Textos leídos (con tiempos) | ver detalle (1) | `[OBS]` | Logotipo-marca del autor (@muniraalkharaz). No debe reproducirse en un trabajo derivado. |

## Narrativa

| Campo | Valor | Origen | Nota |
| --- | --- | --- | --- |
| Tipo de gancho | VISUAL_SHOCK | `[OBS]` | Primer plano: un hipopótamo cruza a dos patas las puertas de un centro comercial y el guardia cae al suelo. [OBS] |
| Duración del gancho (s) | 1.458 | `[MED]` | Duración del primer plano. [MED] |
| Estructura | LIST_MONTAGE | `[OBS]` | Serie de viñetas sin relación causal entre sí, unidas por el personaje. [OBS] |
| Arco | RISING | `[INF]` | Indicio: el disparate sube de atraco a pelea, a club con dinero, a persecución en moto. [INF] |
| Giro | NO | `[OBS]` |  |
| Cierre | PUNCHLINE | `[INF]` | Indicio: tras toda la escalada, el plano final lo muestra caminando tranquilo con una bolsa de la compra y brócoli, delante de dos policías que no le hacen nada. [INF] |
| Tono | COMEDIC | `[OBS]` |  |
| Tipo de universo | GROUNDED_SURREAL | `[OBS]` | Mundo real filmado con naturalidad; lo único imposible es el animal, que nadie cuestiona. [OBS] |
| Contexto de plataforma | REEL_TIKTOK_SHORT | `[INF]` | Publicado como post de Instagram (/p/), no como Reel vertical: el archivo es 1444x1078, 4:3 horizontal. [MED] Se clasifica como pieza corta de red social por duración (21 s) y montaje. [INF] Fuente: meta.json. |
| Premisa abstracta (sin trama, personajes ni diálogos copiados) | DESCONOCIDO | — |  |
| Beats con tiempos | ver detalle (10) | `[OBS]` |  |

## Atmósfera y dirección de arte

| Campo | Valor | Origen | Nota |
| --- | --- | --- | --- |
| Emociones | Comicidad por contraste: el absurdo tratado con naturalidad documental, Nostalgia por el grano y el color descolorido, Extrañeza tranquila: nadie en cuadro reacciona a lo imposible | `[INF]` |  |
| Dirección de arte | DESCONOCIDO | — |  |

## Origen

| Campo | Valor | Origen | Nota |
| --- | --- | --- | --- |
| Origen probable | AI_GENERATED | `[OBS]` | El pie del post dice "Made with @trymelius". [DOC] meta.json. Coherente con la ausencia de raccord y con artefactos en manos y objetos. [OBS] |

### Detalle: Paleta (HEX y rol)

| HEX | Rol | % |
| --- | --- | --- |
| `#524949` | DOMINANT | 27.5 |
| `#423937` | SECONDARY | 19.5 |
| `#2E2321` | SECONDARY | 16.2 |
| `#655A56` | ACCENT | 13.3 |
| `#1C1312` | ACCENT | 10.4 |
| `#716768` | ACCENT | 7.9 |

### Detalle: Textos leídos (con tiempos)

| Entrada | Salida | Texto |
| --- | --- | --- |
| 00:17.29 | 00:21.00 | MUN |

### Detalle: Beats con tiempos

| Entrada | Salida | Función | Descripción |
| --- | --- | --- | --- |
| 00:00.00 | 00:01.46 | HOOK | El hipopótamo entra a dos patas por las puertas de cristal de un centro comercial; el guardia retrocede y cae al suelo. |
| 00:01.46 | 00:03.38 | ESCALATION | Camina por una calle de zoco, de perfil, con un subfusil entre las manos. |
| 00:03.38 | 00:05.42 | ESCALATION | En el mostrador de un local de comida recibe una bolsa de papel; el empleado con delantal se aparta. |
| 00:05.42 | 00:07.46 | SETUP | Se aleja por el pasillo y la zona de mesas del centro comercial con la comida, entre gente en thobe que no reacciona. |
| 00:07.46 | 00:08.88 | ESCALATION | En un ring, un luchador de maillot rojo lo levanta; acto seguido el animal celebra con los brazos en alto y el luchador queda tendido. |
| 00:08.88 | 00:10.88 | ESCALATION | En una acera con taxi amarillo al fondo, gira y baila de cara a la cámara. |
| 00:10.88 | 00:12.67 | ESCALATION | En una cafetería le sirven un vaso; tira la pila de vasos y una taza se rompe en el suelo. |
| 00:12.67 | 00:14.96 | CLIMAX | En un club lleno de humo, con gafas de sol y cadena dorada, rodeado de billetes que caen. |
| 00:14.96 | 00:17.29 | CLIMAX | Conduce una moto pequeña por el zoco remolcando un carro de comida que vuelca y esparce la mercancía. |
| 00:17.29 | 00:21.00 | PAYOFF | Callejón al atardecer: camina hacia la cámara con una bolsa de la compra con brócoli mientras dos policías pasan de largo. Aparece el logotipo del autor. |

## Confianza y limitaciones

Confianza global: **HIGH**

- Ficha pre-rellenada por el script: faltan los campos observados por el motor.

Campos en `DESCONOCIDO` (7): Locación descrita, Focal equivalente estimada (rango en mm), Género o carácter musical (descriptivo, sin identificar la obra), Efectos de sonido, Ambiente sonoro, Premisa abstracta (sin trama, personajes ni diálogos copiados), Dirección de arte.


---

# PARTE B — Síntesis: ADN frente a contenido

## B.1 Fórmula visual

1. Cámara en mano a la altura del animal, por debajo de la línea de ojos humana
2. Clave baja y contraste bajo: nada brilla, nada se va a negro
3. Dominante cálida uniforme con negros levantados hacia el marrón
4. Grano grueso visible en toda la imagen, incluso en zonas planas
5. Nitidez blanda, sin realce, con halación suave en las luces
6. Fondos densos de gente indiferente y profundidad de pasillo o calle
7. Planos de 1,4 a 2,3 s, corte seco, sin raccord entre ellos
8. Solo luz practical: fluorescentes, vitrinas y rótulos en cuadro
9. Un único sujeto imposible, centrado y de cara a cámara
10. Música continua a 103 BPM, nivel plano, desvanecido en los 3 s finales

## B.2 ADN (lo que no se puede cambiar)

- luma_p50 = 0,2895 (clave baja) [MED]
- contraste p5-p95 = 0,3635 (bajo) [MED]
- R-B en medios = +0,0605 (cálido) [MED]
- saturación media = 0,205 [MED]
- energía de borde = 0,0579 (nitidez blanda) [MED]
- grano grueso en toda la imagen [OBS]
- sin viñeta (caída esquinas/centro = -0,51) [MED]
- sin split toning [MED]
- 24 fps, corte seco, 1,91 s por plano [MED]
- 103,4 BPM, -14,1 LUFS [MED]

## B.3 Contenido (lo que sí se cambia)

- Hipopótamo antropomorfo como protagonista
- Zoco y centro comercial del Golfo, rótulos en árabe
- Subfusil, bolsa de comida, ring de lucha, taxi amarillo, club con billetes, moto y carro de comida, brócoli
- Guardia, empleado, luchador, policías y viandantes en thobe

## B.4 Flexible

- La especie del animal
- La ciudad y el tipo de calle
- El atrezo de cada viñeta
- El orden de las viñetas intermedias
- La relación de aspecto
- La pista musical, siempre que mantenga tempo medio y nivel plano

## B.5 Paleta medida

| Color | HEX | Papel | Proporción |
| --- | --- | --- | --- |
| Marrón grisáceo medio | `#4F413D` | DOMINANT | 24.8 % |
| Marrón sombra | `#382A26` | SECONDARY | 21.8 % |
| Marrón oscuro | `#241918` | SECONDARY | 18.5 % |
| Negro levantado | `#11090B` | ACCENT | 11.0 % |
| Gris cálido claro | `#655A56` | ACCENT | 13.3 % |

## B.6 Resumen de luz

Solo luz practical del propio lugar. En interiores, fluorescentes de techo que dan un relleno frontal difuso y plano; vitrinas y rótulos encendidos aportan acentos cálidos en cuadro. En el ring y en el club, focos cenitales y contraluces duros que recortan la silueta entre humo. En exteriores, cielo cubierto al anochecer y, en el plano final, sol muy bajo que entra rasante por el fondo del callejón. Ninguna fuente parece añadida: la escena se ve tomada con lo que había. [OBS]

## B.7 Origen probable

**AI_GENERATED** — Post público de Instagram aportado por el usuario como referencia. Autoría: @muniraalkharaz. Declarado por la autora como hecho con IA (Melius). Descargado con yt-dlp.

## B.8 Limitaciones de este análisis

- No se puede escuchar el audio: música, efectos y ambiente no se separan ni se identifica la pista.
- El género musical y el título quedan DESCONOCIDO; solo hay medidas (103,4 BPM, -14,1 LUFS, centroide 2037 Hz).
- La detección automática de cortes dio 2 planos con el umbral por defecto; los 11 planos se fijaron verificando fotogramas a ojo, y los límites tienen una precisión de unos 0,04 s.
- No hay EXIF: focal, cámara y fecha de rodaje son inferencias.
- La época (Y1990S) es inferida por el aspecto de la imagen, no por un dato del archivo.

---

# PARTE C — Recetas de recreación

Todas las cifras son `[EST]`: punto de partida que se ajusta mirando el resultado.

## C.1 Esquema de luz

Esquema para interior de centro comercial, que es el caso más repetido.

```
        [Fluorescentes cenitales 4000K, rejilla, todo el techo]
                             |
  [Vitrinas y rótulos 2800K] → (SUJETO) ← [Rebote suave del suelo pulido]
                             |
                   [CÁMARA en mano, a la altura del sujeto]
```

| Luz | Aparato sugerido | Modificador | Altura | Color | Potencia relativa |
| --- | --- | --- | --- | --- | --- |
| Ambiente cenital | Paneles LED en rejilla | Difusor completo | Techo | 4000 K | 1,0 (clave) |
| Practicals en cuadro | Vitrinas y rótulos reales | Ninguno | Variable | 2700-3000 K | 0,4 |
| Relleno inferior | Rebote del suelo pulido | Suelo reflectante | Suelo | 4000 K | 0,2 |

Variantes: en el ring y en el club, cambiar a contraluz duro cenital (6000 K, sin difusor, 1,0) más humo, y dejar el frontal en 0,15. En el plano final, sol natural a unos 5° sobre el horizonte, entrando por el fondo del callejón, con rebote blanco suave sobre el sujeto. Todas las cifras son [EST].

## C.2 Esquema de cámara

Cámara en mano, sin estabilizador. Altura fija a la del sujeto (aprox. 110-120 cm si el personaje mide lo que un niño), lo que deja a los adultos cortados por el encuadre y vistos desde abajo. Focal corta equivalente a 24-28 mm [EST], diafragma medio para profundidad de campo media. Balanceo continuo de baja amplitud y un reencuadre suelto por plano. Sin zoom, sin rack focus, sin travelling mecánico. 24 fps con obturador normal, lo que deja arrastre en los movimientos rápidos. Un barrido desenfocado sirve de transición una sola vez.

## C.3 Gramática de montaje

Planos de 1,4 a 2,3 s (media medida 1,91 s), corte seco en los 10 cambios y un barrido para disimular uno. Sin raccord: cada plano cambia de lugar y de situación, y es el personaje quien da continuidad. Un solo beat de acción por plano. El primer plano es el gancho y dura 1,46 s; el último dura 3,71 s y remata el chiste. Música continua a 103,4 BPM: los cortes caen cerca de los pulsos pero no clavados (desfases de 0,03 a 0,20 s), y la pista se desvanece en los últimos 3 s.

## C.4 Receta de color — Lightroom / Camera Raw

| Panel | Ajuste | Valor | Motivo |
| --- | --- | --- | --- |
| Básico | Temperatura | `+8` | R-B medido en medios = +0,0605 [MED] |
| Básico | Matiz | `+2` | Leve dominante magenta en altas (g_minus_m = -0,038) [MED] |
| Básico | Exposición | `-0,30` | luma_p50 = 0,2895, clave baja [MED] |
| Básico | Contraste | `-25` | rango p5-p95 = 0,3635, contraste bajo [MED] |
| Básico | Altas luces | `-20` | Sin recorte en altas (p99 = 0,609) [MED] |
| Básico | Sombras | `+15` | Negros levantados, sin zonas a cero [OBS] |
| Básico | Negros | `+22` | Punto negro medido en 0,036, no en 0 [MED] |
| Presencia | Textura | `-20` | Nitidez blanda, energía de borde 0,0579 [MED] |
| Presencia | Claridad | `-15` | Micro-contraste bajo [OBS] |
| Presencia | Saturación | `-18` | Saturación media medida 0,205 [MED] |
| Curva | Punto negro | `0 → 12` | Levantar negros hacia el marrón [EST] |
| Curva | Punto blanco | `255 → 242` | Comprimir altas, aspecto descolorido [EST] |
| Gradación | Sombras | `Tono 25°, saturación 12` | Sombras cálidas medidas [MED] |
| Gradación | Altas | `Tono 35°, saturación 8` | Altas cálidas [MED] |
| Detalle | Enfoque | `0` | La referencia no tiene realce [OBS] |
| Efectos | Grano (cantidad/tamaño/rugosidad) | `55 / 40 / 60` | Grano grueso visible en zonas planas [OBS] |
| Efectos | Viñeta | `0` | No hay viñeta medida (-0,51) [MED] |

## C.5 Checklist

- [ ] Cámara a la altura del personaje, nunca a la de un adulto
- [ ] Los figurantes no miran al personaje ni a la cámara
- [ ] Un solo beat de acción por plano, a velocidad natural
- [ ] Planos entre 1,4 y 2,3 s, corte seco
- [ ] Clave baja: comprobar que luma_p50 queda cerca de 0,29
- [ ] Contraste bajo: rango p5-p95 cerca de 0,36, sin negros a cero
- [ ] Dominante cálida uniforme en sombras, medios y altas
- [ ] Grano grueso añadido al final, después del color
- [ ] Sin realce de nitidez
- [ ] Sin viñeta
- [ ] Practicals visibles en cuadro en los interiores
- [ ] Nada de marcas, logotipos reales ni el rótulo «MUN»
- [ ] Reencuadrar a 9:16 componiendo de nuevo, no recortando el 4:3
- [ ] Declarar el resultado como contenido generado con IA

---

# PARTE D — Prompts


> Generados por `analisis-visual` (recetas de recreación). Todas las cifras son [EST]:
> punto de partida que se ajusta mirando el resultado.

## 1. Prompt maestro con marcadores

```
Cinematic found-footage video still, candid documentary feel, shot on an old handheld camcorder. [SUBJECT] [ACTION] in [LOCATION]. Environment: busy everyday public space, people going about their business and not reacting. Composition: subject centred and facing camera, dense background with deep recession down a corridor or street. Camera: handheld, visible sway and loose reframing, camera height at the subject's own eye level (well below adult human eye level), short focal length so near background edges bow slightly, medium depth of field. Light: ambient practical lighting only - ceiling fluorescents, lit shop windows and signage in frame; soft frontal fill indoors, hard rim light from behind in dark venues, low raking sun outdoors. Colour: low key, low contrast, blacks lifted towards brown, uniform warm cast, muted desaturated palette of browns #4F413D #382A26 #241918. Texture: heavy coarse film grain over the whole frame including flat areas, soft edges with no sharpening, gentle halation around light sources. Mood: absurd event filmed with complete documentary matter-of-factness; faded nostalgic tape look. Aspect ratio: 4:3 as in the reference; use 9:16 vertical for this project.
```

## 2. Versión rellena con el contenido de la referencia (prueba de fidelidad)

```
Cinematic found-footage video still, candid documentary feel, shot on an old handheld camcorder. a fat adult hippopotamus standing and walking upright on two legs, using its front limbs like hands walks in through the glass doors while a uniformed security guard backs away and falls to the floor in the entrance hall of a 1990s shopping mall with polished reflective floor. Environment: busy everyday public space, people going about their business and not reacting. Composition: subject centred and facing camera, dense background with deep recession down a corridor or street. Camera: handheld, visible sway and loose reframing, camera height at the subject's own eye level (well below adult human eye level), short focal length so near background edges bow slightly, medium depth of field. Light: ambient practical lighting only - ceiling fluorescents, lit shop windows and signage in frame; soft frontal fill indoors, hard rim light from behind in dark venues, low raking sun outdoors. Colour: low key, low contrast, blacks lifted towards brown, uniform warm cast, muted desaturated palette of browns #4F413D #382A26 #241918. Texture: heavy coarse film grain over the whole frame including flat areas, soft edges with no sharpening, gentle halation around light sources. Mood: absurd event filmed with complete documentary matter-of-factness; faded nostalgic tape look. Aspect ratio: 4:3 as in the reference; use 9:16 vertical for this project.
```

## 3. Versión con el contenido de este proyecto (prueba de transferencia)

```
Cinematic found-footage video still, candid documentary feel, shot on an old handheld camcorder. a very round bright yellow bird the size of a small child, standing and walking upright on two legs, using its wings like hands walks in through the glass doors while a uniformed security guard backs away and falls to the floor in the entrance hall of a 1990s shopping mall with polished reflective floor. Environment: busy everyday public space, people going about their business and not reacting. Composition: subject centred and facing camera, dense background with deep recession down a corridor or street. Camera: handheld, visible sway and loose reframing, camera height at the subject's own eye level (well below adult human eye level), short focal length so near background edges bow slightly, medium depth of field. Light: ambient practical lighting only - ceiling fluorescents, lit shop windows and signage in frame; soft frontal fill indoors, hard rim light from behind in dark venues, low raking sun outdoors. Colour: low key, low contrast, blacks lifted towards brown, uniform warm cast, muted desaturated palette of browns #4F413D #382A26 #241918. Texture: heavy coarse film grain over the whole frame including flat areas, soft edges with no sharpening, gentle halation around light sources. Mood: absurd event filmed with complete documentary matter-of-factness; faded nostalgic tape look. Aspect ratio: 4:3 as in the reference; use 9:16 vertical for this project.
```

## 4. Prompt negativo

```
studio lighting, three-point lighting, HDR, oversaturated, vivid colours, teal and orange grading, high contrast, crushed blacks, clean digital look, 4K ultra sharp, oversharpened edges, noise free, shallow depth of field bokeh portrait, tripod locked-off shot, gimbal glide, drone shot, cartoon, 3D render, Pixar style, cute mascot illustration, plush toy, costume with visible zipper or seams, people staring at the animal, people filming with phones, crowd reacting in shock, watermark, logo, text overlay, subtitles, letterboxing, modern smartphone UI, extra limbs, deformed hands, melted beak, duplicated subject
```

## 5. Prompt de video

```
Handheld documentary shot, 24 fps, duration 1.4 to 2.3 seconds. [SUBJECT] [ACTION] in [LOCATION]. Camera: operator walking, continuous low-amplitude sway, one loose reframe during the shot, no stabilisation, held at the subject's own height; no zoom, no rack focus. Action pace: a single clear beat per shot, performed at natural speed, no slow motion and no speed ramp. Light over time: practical sources pass through frame as the camera moves; reflections slide across the polished floor; in dark venues haze catches hard back-light beams. Do not change: the subject's design, colour and proportions; the warm faded grade; the coarse grain; the aspect ratio. Background people must stay indifferent and never look at the subject or at the camera.
```

## 6. Cadena FFmpeg equivalente al color

```
-vf "eq=contrast=0.88:saturation=0.80:gamma=0.95,curves=master='0/0.045 0.25/0.22 0.5/0.47 0.75/0.72 1/0.95',colorbalance=rs=0.05:gs=0.01:bs=-0.05:rm=0.04:bm=-0.04:rh=0.03:bh=-0.03,gblur=sigma=0.6,noise=alls=14:allf=t+u"
```

| Filtro | Qué hace |
| --- | --- |
| `eq` | Baja contraste a 0,88 y saturación a 0,80; gamma 0,95 para oscurecer medios |
| `curves` | Levanta el negro a 0,045 y baja el blanco a 0,95: el aspecto descolorido |
| `colorbalance` | Añade rojo y quita azul en sombras, medios y altas: dominante cálida uniforme |
| `gblur` | Desenfoque de 0,6 px para la nitidez blanda, sin realce |
| `noise` | Grano temporal grueso (14), aplicado **al final**, después del color |

Es un punto de partida: hay que medir el resultado con `mediciones-tecnicas.md` y compararlo con la referencia (objetivo: luma_p50 cercano a 0,2895 y rango p5-p95 cercano a 0,3635).


---

# PARTE E — Contraste entre motores

No aplica: el análisis lo hizo **solo Claude** (`mode: CLAUDE_ONLY`). No se envió material a
ninguna IA externa, así que no hay discrepancias que resolver. Si en el futuro se cruza con Gemini
o Groq, el resultado se añade aquí.
