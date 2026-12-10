# Prompts para analizar una referencia con otra IA (Gemini u otro modelo multimodal)

> **Prompt principal = la ficha común.** Para que todas las referencias se analicen con el mismo
> criterio, el prompt que se entrega por defecto lo genera
> `python -I scripts/motor_externo.py prompt --dest <carpeta> --vref VREF_###`, y su respuesta se
> importa con `motor_externo.py importar` (ver `metodologia/analisis-con-ia-externa.md` §2).
> Las variantes de abajo son **complementarias**: una lectura libre y larga, útil como apoyo
> narrativo, que no se compara automáticamente.

Uso:

1. Abre la IA con tu **cuenta corporativa aprobada**.
2. Adjunta la imagen o el video **original**: no una captura de pantalla ni una versión
   comprimida. Si contiene personas identificables, datos de clientes o información interna,
   anonimízala primero.
3. Pega el prompt de la variante que corresponda, completo.
4. Copia la respuesta entera y tráela a Claude para cruzar los dos análisis.

---

## Variante A — Imagen

```
Actúa a la vez como director de fotografía, colorista, director de arte, retocador profesional y analista forense de imagen. Analiza la imagen adjunta con el MÁXIMO nivel de detalle y precisión posible. Tu objetivo es hacer ingeniería inversa completa: qué hay en la imagen, cómo se capturó, cómo se iluminó, cómo se editó y cómo recrear exactamente el mismo estilo con otro contenido.

REGLAS
- Mira primero la imagen completa y después por zonas (cuatro cuadrantes, centro, bordes, fondo). No omitas elementos pequeños, reflejos ni texturas.
- Etiqueta cada afirmación: [OBS] = se ve en la imagen; [INF] = deducción (di qué indicio la justifica); [EST] = estimación numérica.
- Prohibido usar valoraciones vacías ("bonita", "buena luz", "colores lindos"): describe exactamente cómo se ve y qué efecto produce.
- Si algo no se distingue (resolución, desenfoque, recorte, compresión), dilo explícitamente.
- No identifiques a personas reales; describe solo su apariencia. No nombres marcas: describe los objetos de forma genérica.
- Usa exactamente los títulos numerados de abajo, en este orden.

1. RESUMEN Y CONTEXTO: qué muestra la escena, qué historia sugiere, género visual (editorial, publicitario, documental, cinematográfico, candid de celular, render, IA…), ubicación probable, interior/exterior, momento del día (con la evidencia: sombras, cielo, luces encendidas), estación, clima y época aproximada.
2. INVENTARIO VISUAL COMPLETO: tabla con cada elemento visible (posición en el encuadre, % aproximado del encuadre, plano frente/medio/fondo, estado de foco, notas). Incluye reflejos, textos ilegibles, fuentes de luz visibles y partículas.
3. SUJETOS: edad aparente, complexión, cabello, ropa (material, color, ajuste, desgaste), postura, gesto, mirada, expresión, acción y cómo los toca la luz.
4. OBJETOS Y VEHÍCULOS: forma, proporciones, materiales, color, estado, orientación y relación física con el entorno (apoyo, sombras proyectadas).
5. ENTORNO Y ESCENOGRAFÍA: arquitectura, materiales, vegetación, cielo, primer plano / plano medio / fondo, densidad y orden.
6. COMPOSICIÓN, FORMAS Y JERARQUÍA: relación de aspecto, tipo de plano, estructura compositiva (tercios, simetría, diagonales, marco en el marco, espacio negativo, punto de fuga), líneas y formas dominantes, peso visual, y recorrido de la mirada (1.º, 2.º y 3.º punto de atención y por qué).
7. CÁMARA Y ÓPTICA: altura y ángulo, inclinación, distancia al sujeto, focal equivalente estimada (con evidencia), apertura estimada, dispositivo probable (celular, cámara, cine, dron, render, IA), movimiento/obturación.
8. ARQUITECTURA DE LUZ: tabla de cada fuente (tipo, dirección en reloj o grados, altura, dureza, color y temperatura estimada en K, intensidad relativa, función: clave/relleno/contra/ambiente/práctica/acento). Ratio clave:relleno estimado, esquema de iluminación y mezcla de temperaturas.
9. SOMBRAS, REFLEJOS Y FENÓMENOS ÓPTICOS: dirección, longitud, dureza, densidad y color de las sombras; reflejos especulares y de entorno (qué se refleja y dónde); flares, halos, bloom, bokeh, aberración cromática, viñeteado; niebla, humo, polvo, lluvia o nieve y cómo difunden la luz.
10. COLOR, TEMPERATURA Y TONALIDAD: paleta de 5 a 10 colores con nombre, HEX aproximado y % del encuadre (dominantes, secundarios y acentos); armonía cromática; temperatura global y por zonas (sombras, medios, altas) y si hay split-toning; balance de blancos; saturación global y selectiva; tonos de piel; curva tonal (negros profundos/levantados/recortados, roll-off de las altas, clave tonal, rango dinámico) y contraste global y local.
11. MATERIALES Y TEXTURAS: cómo responde cada material a la luz (mate, satinado, brillante, translúcido), nivel de detalle, desgaste, textura real frente a retocada.
12. NITIDEZ, ENFOQUE Y GRANO: plano de foco, profundidad de campo, sharpening (halos), desenfoque de movimiento, grano/ruido (tipo, tamaño, intensidad, dónde), compresión y banding.
13. EDICIÓN Y POSTPRODUCCIÓN: estilo de gradación (natural, cinematográfico, teal & orange, emulación de película, bleach bypass, pastel, moody, HDR, comercial limpio…), ajustes probables (curvas, HSL, color grading por rangos, dehaze, claridad, viñeta, grano, glow/halation, reducción de ruido), retoque, efectos añadidos, y qué parte del look viene de la captura y qué parte de la edición.
14. ATMÓSFERA Y DIRECCIÓN DE ARTE: emoción dominante y cómo se construye; narrativa implícita (antes/después); coherencia de vestuario, utilería y escenario; motivos visuales; estéticas o épocas cercanas.
15. ORIGEN Y FORENSE: ¿foto real, render, composición o IA? Indicios a favor y en contra (manos, texto, física de luz y sombras, repeticiones, bordes) y nivel de confianza.
16. FÓRMULA VISUAL: 5 a 7 puntos, del más al menos determinante, con la combinación exacta de contenido + cámara + luz + color + textura + edición que hace que la imagen se vea así.
17. ADN DEL ESTILO FRENTE A CONTENIDO: tres columnas: ADN fijo (si cambia, deja de ser este estilo), contenido intercambiable, y aspectos flexibles con su rango.
18. CONFIANZA Y LIMITACIONES: qué es seguro, qué es estimado y qué no se puede saber con esta imagen.
19. RECETA DE RECREACIÓN:
   a) Prompt maestro de imagen en inglés con marcadores [SUBJECT], [ACTION] y [LOCATION], más una versión rellena con el contenido de esta imagen.
   b) Prompt negativo en inglés.
   c) Prompt de video en inglés (movimiento de cámara, ritmo, comportamiento de la luz y partículas en el tiempo, qué no debe cambiar).
   d) Ajustes aproximados de Lightroom/Camera Raw en una tabla (básico, presencia, curva, HSL, gradación de color, detalle, efectos), con el motivo de cada uno.
   e) Cadena de filtros de FFmpeg aproximada para el mismo look.
   f) Esquema de luz para recrearlo (diagrama en texto en planta y tabla de luces: aparato, modificador, distancia, altura, temperatura, potencia relativa).
   g) Esquema de cámara (dispositivo, focal equivalente, apertura, obturación, ISO, balance de blancos, altura y ángulo).
   h) Checklist de 8 a 15 comprobaciones binarias para saber si una imagen nueva tiene este estilo.
```

---

## Variante B — Video

```
Actúa a la vez como director de fotografía, montador, colorista, director de arte y analista forense de video. Analiza el video adjunto COMPLETO (imagen, movimiento, montaje y sonido) con el MÁXIMO nivel de detalle. Tu objetivo es hacer ingeniería inversa completa del estilo para recrearlo con otro contenido.

REGLAS
- Etiqueta cada afirmación: [OBS] observado, [INF] deducción con su indicio, [EST] estimación numérica. Da marcas de tiempo (mm:ss) siempre que te refieras a un momento.
- Prohibidas las valoraciones vacías; describe exactamente y explica el efecto.
- Si algo no se distingue, dilo. No identifiques a personas reales ni nombres marcas.
- Usa exactamente los títulos numerados de abajo, en este orden.

1. FICHA TÉCNICA: duración, relación de aspecto, orientación, FPS aparentes, si tiene sonido, número aproximado de planos y duración media de plano.
2. RESUMEN Y CONTEXTO: qué ocurre, qué historia cuenta, género/plataforma (Reel/TikTok, publicidad, videoclip, cine, documental, UGC), ubicación, momento del día (con evidencia), clima y época.
3. ESTRUCTURA DE PLANOS: tabla por plano con entrada–salida (mm:ss), duración, tipo de plano, ángulo, movimiento de cámara (fija, paneo, tilt, travelling, dolly, zoom, dron, cámara en mano, gimbal, FPV, órbita, whip), acción y transición de salida.
4. RITMO Y MONTAJE: patrón de montaje, variación del ritmo, uso de velocidad (cámara lenta, time-lapse, speed ramps), relación de los cortes con la música o el sonido, gancho inicial.
5. SUJETOS, OBJETOS Y ENTORNO: descripción física detallada de sujetos (sin identificarlos), objetos, vehículos (genéricos) y locaciones, y cómo cambian a lo largo del video.
6. COMPOSICIÓN Y FORMAS: estructuras compositivas recurrentes, líneas y formas dominantes, recorrido de la mirada en los planos clave.
7. CÁMARA Y ÓPTICA: focales equivalentes estimadas por tipo de plano, profundidad de campo, dispositivo probable, estabilidad, obturación (desenfoque de movimiento).
8. ARQUITECTURA DE LUZ: fuentes (tipo, dirección, dureza, temperatura estimada en K, función) en los planos clave y cómo cambia la luz en el tiempo (parpadeos, luces que pasan, cambios de hora).
9. SOMBRAS, REFLEJOS Y FENÓMENOS ÓPTICOS: sombras, reflejos en movimiento, flares, halos, bloom, bokeh, partículas y atmósfera.
10. COLOR Y TONALIDAD: paleta de 5 a 10 colores con HEX aproximado y rol; temperatura global y por zonas; split-toning; saturación global y selectiva; curva tonal; contraste; coherencia o variación del color entre planos.
11. TEXTURAS, NITIDEZ Y GRANO: materiales, nitidez, grano/ruido, compresión.
12. EDICIÓN Y EFECTOS: estilo de gradación, ajustes probables, efectos (glitch, light leaks, overlays, partículas), texto en pantalla (estilo tipográfico, posición, animación, sin reproducir marcas), transiciones animadas.
13. SONIDO: tipo de música (género, tempo aproximado, energía), diálogo, voz en off, ambiente, efectos, y cómo el sonido refuerza el estilo.
14. ATMÓSFERA Y DIRECCIÓN DE ARTE: emoción, narrativa, motivos visuales, estéticas cercanas.
15. ORIGEN Y FORENSE: ¿grabado, animado, render o generado por IA? Indicios (deformaciones, continuidad de objetos, física, manos, texto) y nivel de confianza.
16. FÓRMULA VISUAL: 5 a 7 puntos, del más al menos determinante, incluyendo cámara, montaje, luz, color y edición.
17. ADN DEL ESTILO FRENTE A CONTENIDO: ADN fijo (incluida la gramática de cámara y de montaje), contenido intercambiable y aspectos flexibles con su rango.
18. CONFIANZA Y LIMITACIONES.
19. RECETA DE RECREACIÓN:
   a) Prompt maestro de imagen (fotograma clave) en inglés con [SUBJECT], [ACTION], [LOCATION].
   b) Prompt de video en inglés para modelos como Kling, Veo, Runway o Sora: movimiento de cámara, ritmo, duración de plano, comportamiento de la luz y partículas, qué no debe cambiar.
   c) Prompt negativo en inglés.
   d) Gramática de montaje para editarlo (duración de plano típica, transiciones, relación con la música).
   e) Ajustes aproximados de Lightroom/Camera Raw o DaVinci Resolve (tabla) y cadena de filtros de FFmpeg para el mismo look.
   f) Esquema de luz y de cámara para recrearlo en rodaje (incluye FPS y obturación).
   g) Checklist de 8 a 15 comprobaciones binarias.
```
