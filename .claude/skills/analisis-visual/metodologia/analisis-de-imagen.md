# Protocolo de análisis de imagen (18 bloques)

Se aplica a cada imagen y a cada fotograma clave de un video. Actúa a la vez como **director de
fotografía, colorista, director de arte, retocador y analista forense de imagen**.

> **Dónde se anota:** los 18 bloques son la **forma de mirar**. Lo que se concluye se registra en
> la ficha común ([criterio-comun.md](criterio-comun.md)) con sus escalas, para que todas las
> referencias queden comparables. Correspondencia: bloques 1–5 → `content`; 6 → `composition`;
> 7 → `camera`; 8–9 → `light`; 10 → `color`; 11–12 → `texture`; 13 → `texture` y `editing`;
> 14 → `atmosphere`; 15 → `origin`; 18 → `confidence`. Los bloques 16 (fórmula visual) y 17 (ADN
> frente a contenido) son la síntesis de la parte B del informe.

## Reglas de redacción

- Antes de escribir, **mira la imagen** completa y después por zonas: los cuatro cuadrantes, el
  centro, los bordes y el fondo. Lo pequeño importa: reflejos, objetos secundarios, texturas y
  bordes.
- Cada afirmación lleva su etiqueta:
  - `[OBS]` observado;
  - `[MED]` medido;
  - `[INF]` inferido, con el indicio que lo justifica;
  - `[EST]` estimación numérica.
- Describe con **precisión física**: dirección (en reloj o en grados), dureza (borde de la
  sombra), proporción (porcentaje del encuadre), color (nombre más HEX aproximado) y posición
  (tercio izquierdo superior…).
- Prohibidas las valoraciones vacías. Explica el **efecto** de cada decisión: qué provoca en
  quien mira.
- Si algo no se distingue, dilo y explica por qué: resolución, desenfoque, recorte, oclusión o
  compresión.

---

## 1. Resumen y contexto general

- Qué muestra la escena a primera vista, en 2–3 frases.
- Qué historia o situación sugiere `[INF]`.
- Género visual: editorial, publicitario, documental, cinematográfico, candid de celular, UGC,
  fine art, render 3D, ilustración o generado por IA.
- Ubicación probable: tipo de lugar, región o cultura `[INF]`, interior o exterior.
- **Momento del día** (amanecer, mañana, mediodía, hora dorada, hora azul, noche) y la
  **evidencia** que lo indica: ángulo y longitud de las sombras, color del cielo, luces
  encendidas.
- Estación y clima: nieve, lluvia, niebla, humedad, polvo, viento (con su evidencia).
- Época o año aproximado `[INF]` por la moda, la tecnología, los vehículos o la arquitectura.

## 2. Inventario visual completo

Tabla de **todos** los elementos visibles, del más al menos importante:

| # | Elemento | Posición en el encuadre | Tamaño aproximado (% del encuadre) | Plano (frente, medio o fondo) | Estado de foco | Notas |
| --- | --- | --- | --- | --- | --- | --- |

Incluye los elementos parcialmente visibles, los reflejos, los textos o carteles (sin
reproducir marcas, solo «cartel luminoso rojo con texto ilegible»), las fuentes de luz visibles,
las partículas (polvo, nieve, humo) y los elementos fuera de foco.

## 3. Sujetos (personas, animales, personajes)

Para cada uno:

- Edad aparente, complexión, piel, cabello y vello facial.
- Ropa y accesorios, con su material, color, ajuste, desgaste y época.
- Postura, gesto, mirada (hacia dónde) y expresión.
- Acción en curso y momento de la acción (inicio, pico o final).
- Cómo los toca la luz: dónde caen las altas luces y las sombras de la cara y del cuerpo.
- **No identifiques a personas reales.**

## 4. Objetos, vehículos y elementos físicos

- Forma, proporciones, materiales, color, estado (nuevo, gastado, sucio, mojado) y orientación.
- Vehículos de forma genérica: tipo, carrocería, color, época y daños (sin marca ni modelo).
- Relación física con el entorno: apoyo, suspensión, sombras que proyectan y contacto con el
  suelo.

## 5. Entorno, locación y escenografía

- Arquitectura (estilo, materiales, alturas, época), vegetación, terreno, cielo, horizonte y
  elementos urbanos o naturales.
- Profundidad: qué hay en el primer plano, en el plano medio y en el fondo.
- Densidad y orden: limpio frente a saturado, escenificado frente a espontáneo `[INF]`.

## 6. Composición, formas y jerarquía visual

- Formato y relación de aspecto `[MED]`, orientación.
- Tipo de plano: gran plano general, general, americano, medio, primer plano, primerísimo primer
  plano o detalle.
- Estructura compositiva: tercios, centrado o simetría, diagonal, triángulo, marco dentro del
  marco, espacio negativo, punto de fuga.
- **Formas y líneas dominantes:** líneas guía, horizontales y verticales, curvas, repeticiones,
  patrones, contraste de formas (orgánico frente a geométrico) y masas visuales.
- Equilibrio y peso visual: dónde está la masa y cómo se compensa.
- **Recorrido de la mirada:** primer, segundo y tercer punto de atención, con el porqué de cada
  uno (contraste, color, nitidez, cara o tamaño).

## 7. Cámara, encuadre, óptica y perspectiva

- Altura de cámara: cenital, picado, a la altura de los ojos, contrapicado, nadir.
- Inclinación (horizonte torcido o *dutch*) y su efecto.
- Distancia al sujeto y **focal equivalente estimada** `[EST]`, con la evidencia:
  - compresión o expansión del fondo;
  - distorsión de los bordes;
  - tamaño relativo entre planos.
- Apertura aproximada `[EST]` según la profundidad de campo.
- Dispositivo probable `[INF]`: celular, cámara mirrorless o réflex, cine, dron, cámara de
  acción, render, IA. Indicios: HDR de celular, ruido o *smoothing*, distorsión de gran angular,
  bokeh.
- Movimiento implícito: congelado, barrido o desenfoque de movimiento, y obturación estimada
  `[EST]`.

## 8. Arquitectura de luz

Tabla de **cada fuente** (las visibles y las deducidas):

| Fuente | Tipo (natural o artificial: sol, cielo, ventana, farola, neón, pantalla, flash, LED, vela) | Dirección (reloj o grados, alto o bajo) | Dureza (borde de la sombra) | Color y temperatura `[EST]` K | Intensidad relativa | Función (clave, relleno, contra, ambiente, práctica, acento) |
| --- | --- | --- | --- | --- | --- | --- |

Además:

- Relación de contraste entre la luz clave y el relleno `[EST]` (por ejemplo, 4:1).
- Esquema de iluminación: Rembrandt, mariposa, *split*, lateral, contraluz, plana, motivada o
  ambiente puro.
- Luz mezclada: fuentes de temperaturas distintas, dónde se encuentran y qué colores producen.
- Calidad general: luz dura o suave, difusa o direccional, y su efecto emocional.

## 9. Sombras, reflejos y fenómenos ópticos

- **Sombras:** dirección, longitud, dureza del borde, densidad (¿se ve detalle dentro?), color
  de la sombra (neutra, azulada, cálida…) y sombras múltiples (varias fuentes).
- **Reflejos:**
  - especulares en metal, vidrio, agua, piel o pintura;
  - reflejos de entorno (qué se refleja y dónde);
  - mojado frente a seco.
- **Fenómenos ópticos:** flares, halos alrededor de las luces, *bloom* o *glow*, bokeh (forma y
  tamaño), *god rays*, aberración cromática, distorsión, *ghosting*, viñeteado natural.
- **Atmósfera:** bruma, niebla, humo, polvo, lluvia o nieve en suspensión, y cómo difunden la
  luz.

## 10. Color, temperatura y tonalidad

- **Paleta:** 5–10 colores con su nombre, HEX aproximado `[MED]`/`[EST]` y porcentaje del
  encuadre. Separa:
  - los dominantes;
  - los secundarios;
  - los **acentos** (pequeños pero decisivos).
- **Armonía:** complementaria (por ejemplo, teal y orange), análoga, monocromática, triádica o
  split-complementaria.
- **Temperatura:** global y **por zonas** (sombras, medios, altas). Indica si hay *split-toning*.
- **Balance de blancos:** neutro, corrido a cálido o frío, o dominante verde o magenta, y si es
  intencional `[INF]`.
- **Saturación y vibración:** global y selectiva (qué colores se protegen o se apagan). Tono de
  piel, si lo hay.
- **Curva tonal:**
  - negros: profundos, levantados (*matte*) o recortados;
  - sombras;
  - medios;
  - altas: suaves (*roll-off*) o quemadas;
  - blancos.

  Incluye la clave tonal (alta, baja o media) y el rango dinámico (HDR, natural o comprimido).
- **Contraste:** global y local (*clarity*/*texture*).

## 11. Materiales, texturas y superficies

- Por material visible (piel, tela, metal, vidrio, madera, concreto, nieve, agua, follaje):
  - cómo responde a la luz (mate, satinado, brillante, translúcido);
  - el nivel de detalle de su textura;
  - su desgaste.
- Textura real frente a textura retocada o suavizada (piel plástica, superficies «perfectas»
  propias de la IA).

## 12. Nitidez, enfoque y profundidad de campo

- Plano de foco: dónde está, si es correcto o está corrido.
- Profundidad de campo: amplia o reducida, y transición al desenfoque.
- Nitidez: real o con *sharpening* (halos en los bordes), micro-contraste.
- Desenfoque de movimiento (sujeto o cámara).
- **Grano o ruido:** tipo (de película orgánico o digital de luminancia o de croma), tamaño,
  intensidad y si es uniforme o solo en las sombras.
- **Compresión:** bloques, *banding* en degradados, artefactos de redes sociales.

## 13. Edición y postproducción

- Estilo de gradación: natural, cinematográfico, *teal and orange*, *film emulation* (qué
  película recuerda), *bleach bypass*, desaturado, pastel, *moody*, editorial, *vintage*, HDR o
  *clean commercial*.
- Ajustes probables `[INF]`:
  - curvas, HSL selectivo, *split-toning* o *color grading* por rangos;
  - *dehaze*;
  - *clarity*;
  - viñeta añadida;
  - grano añadido;
  - *glow*/*halation*;
  - *sharpening*;
  - reducción de ruido.
- Retoque: piel, limpieza de elementos, composición digital, cielo reemplazado.
- Efectos añadidos: partículas, luces, *overlays*, *light leaks*, texto.
- Qué parte del look viene de **la captura** (luz real, lente) y qué parte viene de **la
  edición**.

## 14. Atmósfera, emoción y dirección de arte

- Emoción dominante y cómo se construye: luz, color, composición, gesto y contexto.
- Narrativa implícita: qué pasó antes y qué pasará después `[INF]`.
- Dirección de arte: coherencia de vestuario, utilería y escenario; motivos visuales; contraste
  conceptual (por ejemplo, lo absurdo frente a lo cotidiano).
- Referencias culturales o estéticas cercanas `[INF]`: corrientes, épocas, tipos de campaña.
  No atribuyas una autoría concreta sin evidencia.

## 15. Origen y análisis forense

- ¿Foto real, render, composición o generado por IA? Indicios a favor y en contra:
  - manos;
  - texto;
  - simetrías imposibles;
  - física de la luz y las sombras;
  - repeticiones;
  - bordes;
  - continuidad de los objetos.
- Nivel de confianza (alto, medio o bajo). **No es un veredicto**, es una lectura de indicios.

## 16. Fórmula visual (síntesis)

En 5–7 puntos: la combinación exacta de **contenido + cámara + luz + color + textura +
edición** que hace que la imagen se vea como se ve. Ordena los puntos del más al menos
determinante.

## 17. ADN del estilo frente a contenido

| ADN (fijo: si cambia, deja de ser este estilo) | Contenido (intercambiable) | Flexible (puede variar dentro de un rango) |
| --- | --- | --- |
| Luz, paleta, cámara, textura, atmósfera, composición tipo, edición | Sujeto, objeto protagonista, lugar concreto | Hora exacta, densidad de elementos, tamaño del sujeto… |

## 18. Confianza y limitaciones

- Lo que se afirma con seguridad.
- Lo que es estimación.
- Lo que no se puede saber con esta imagen (y qué haría falta: más resolución, el original sin
  comprimir, otra toma).

---

Después del bloque 18 van las **recetas** ([recetas-de-recreacion.md](recetas-de-recreacion.md)).
