# Recetas de recreación

El análisis termina en **instrucciones accionables** para volver a obtener el mismo estilo con
otro contenido. Todas las cifras son `[EST]`: un punto de partida que se ajusta mirando el
resultado.

## 1. Prompt maestro de imagen

- En **inglés** (es como mejor responden los generadores), con la traducción al español debajo.
- Estructura, en este orden:
  1. Tipo de imagen y medio (por ejemplo, *vertical smartphone photo*, *cinematic film still*).
  2. Sujeto y acción, como **marcador intercambiable**: `[SUBJECT]`, `[ACTION]`, `[LOCATION]`.
  3. Entorno y momento del día.
  4. Composición y encuadre.
  5. Cámara y óptica.
  6. Luz: cada fuente con su dirección, calidad y color.
  7. Color y gradación.
  8. Texturas, grano y nitidez.
  9. Atmósfera y emoción.
  10. Parámetros técnicos: relación de aspecto y, si aplica, parámetros del modelo.
- Además, entrega **una versión rellena** con el contenido de la propia referencia, para probar
  que el prompt reproduce el original, y **una versión con un contenido distinto**, para probar
  que el estilo se transfiere.
- Sin marcas, logotipos, personas reales ni obras con derechos.

## 2. Prompt negativo

Lo que rompería el estilo: errores típicos, defectos de IA y looks opuestos. Por ejemplo, si el
estilo es candid nocturno: *studio lighting, HDR, oversaturated, plastic skin, daylight…*

## 3. Prompt de video

Para modelos de video (Kling, Veo, Runway, Sora, Hailuo…), además del prompt de imagen:

- Movimiento de cámara (tipo, velocidad, dirección) y estabilidad.
- Ritmo de la acción y duración.
- Comportamiento de la luz en el tiempo: parpadeos, luces que pasan, cambios.
- Partículas y elementos dinámicos: nieve, humo, reflejos en movimiento.
- Qué **no** debe moverse o cambiar (continuidad).

Se escribe con los mismos marcadores y debe poder pasar sin cambios a `generacion-prompts`.

## 4. Receta de color y edición

### 4.1 Lightroom / Camera Raw (aproximada)

| Panel | Ajuste | Valor estimado | Motivo |
| --- | --- | --- | --- |
| Básico | Temperatura y matiz | … | … |
| Básico | Exposición, contraste, altas luces, sombras, blancos, negros | … | … |
| Presencia | Textura, claridad, *dehaze*, intensidad, saturación | … | … |
| Curva | Puntos (por ejemplo, negros levantados: 0 → 12) | … | … |
| HSL | Tono, saturación y luminancia por color | … | … |
| Gradación de color | Sombras, medios y altas (tono y saturación), fusión, equilibrio | … | … |
| Detalle | Enfoque y reducción de ruido | … | … |
| Efectos | Viñeta y grano (cantidad, tamaño, rugosidad) | … | … |

### 4.2 Equivalente en FFmpeg

Cadena de filtros aproximada que se pueda aplicar a fotogramas o clips (útil también para
`edicion-video`). Por ejemplo:

```
-vf "eq=contrast=1.08:saturation=0.9:gamma=0.97,curves=master='0/0.05 0.5/0.48 1/0.96',colorbalance=rs=-0.05:bs=0.06:rh=0.05:bh=-0.04,vignette=PI/5,noise=alls=6:allf=t"
```

Explica qué hace cada filtro. Indica que es un punto de partida y que debe compararse con la
referencia; [mediciones-tecnicas.md](mediciones-tecnicas.md) permite medir el resultado y
compararlo con la referencia.

### 4.3 Photoshop / otros (opcional)

Capas en orden (curvas, mapa de degradado, *selective color*, *glow*/*halation*, grano, viñeta)
con su modo de fusión y opacidad.

## 5. Esquema de luz para recrearlo en rodaje o en 3D

- **Diagrama en texto** (planta vista desde arriba):

  ```
              [Contra 5600K dura, 2 m alto]
                        \
  [Relleno 4300K suave] → (SUJETO) ← [Clave 3200K, 45° izq, 1 m sobre ojos, difusor]
                        |
                    [CÁMARA 35mm]
  ```

- Tabla de luces: tipo de aparato sugerido, modificador (*softbox*, difusor, *bare*), distancia,
  altura, gel o temperatura y potencia relativa.
- Si es luz natural: hora del día, orientación respecto al sol, rebotes, banderas.
- Para escenas imposibles (surrealistas o de IA): la luz equivalente que la haría verosímil.

## 6. Esquema de cámara

- Cuerpo o dispositivo sugerido (celular, cámara de sensor completo o APS-C) y lente equivalente.
- Apertura, velocidad de obturación, ISO aproximado y balance de blancos de cámara.
- Altura y ángulo, distancia al sujeto y formato.
- Para video: FPS, obturación (regla de los 180°), estabilización y movimiento.

## 7. Checklist de verificación

Lista de 8–15 comprobaciones binarias para saber si una imagen nueva «es» este estilo. Por
ejemplo: «negros levantados (no hay negro puro)», «único acento cálido en el sujeto», «cámara
a la altura de un peatón», «grano visible en las sombras».
