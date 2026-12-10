# Plantilla del informe de análisis

El informe de cada referencia tiene **dos partes**. La parte A es igual para todas las
referencias porque sale de la ficha; la parte B es la síntesis redactada.

## Parte A — Generada desde la ficha (no se redacta a mano)

```
python -I scripts/informe_desde_ficha.py fichas/VREF_###.final.json --out analisis_VREF_###.md
```

(o la ficha del único motor usado). Contiene, siempre en el mismo orden: ficha técnica,
mediciones, las secciones de la ficha (contenido, composición, cámara, luz, color, textura,
montaje, audio, voz y letras, texto en pantalla, narrativa, atmósfera, origen) con valor, origen
`[OBS]/[MED]/[INF]/[EST]` y nota, los detalles (paleta, beats, textos con tiempos) y la
confianza con la lista de campos `DESCONOCIDO`. Si hay que corregir algo, se corrige **la ficha**
y se regenera el informe.

## Parte B — Síntesis (se añade al final del mismo archivo)

### Fórmula visual (5–7 puntos)

1. …

### Fórmula narrativa (abstracta)

| Elemento | Valor |
| --- | --- |
| Gancho | tipo y duración |
| Estructura y patrón de beats | … |
| Arco y ritmo narrativo | … |
| Tono y tipo de universo | … |
| Cierre | … |
| Papel del texto en pantalla y del audio | … |

Sin trama, personajes ni diálogos de la referencia.

### ADN del estilo frente a contenido

| ADN (fijo) | Contenido (intercambiable) | Flexible (rango) |
| --- | --- | --- |

Con varias referencias, el ADN sale de los campos `COMUN` de `sintesis_comun.md`; las variables
permitidas, de `VARIABLE` y `PARCIAL`.

### Video — gramática de cámara y montaje (solo video)

Movimientos permitidos y prohibidos, duración típica de plano, transiciones y relación con la
música, a partir de las secciones `camera` y `editing` y de la tabla de planos de
`preparacion/VREF_###.json`.

---

# Recetas de recreación

## R1. Prompt maestro de imagen (EN)

```
__PROMPT_MAESTRO__
```

Traducción (ES): …

Versión rellena con el contenido de la referencia: …

Versión con un contenido distinto (prueba de transferencia): …

## R2. Prompt negativo (EN)

```
__PROMPT_NEGATIVO__
```

## R3. Prompt de video (EN)

```
__PROMPT_VIDEO__
```

## R4. Receta de color — Lightroom / Camera Raw

| Panel | Ajuste | Valor `[EST]` | Motivo |
| --- | --- | --- | --- |

## R5. Receta de color — FFmpeg

```
__CADENA_FFMPEG__
```

## R6. Esquema de luz

```
__DIAGRAMA_EN_PLANTA__
```

| Luz | Aparato | Modificador | Distancia y altura | Temperatura | Potencia relativa |
| --- | --- | --- | --- | --- | --- |

## R7. Esquema de cámara

| Parámetro | Valor `[EST]` |
| --- | --- |

## R8. Checklist de verificación

- [ ] …

---

## Contraste con el análisis externo (si existe)

| Bloque | Claude | IA externa | ¿Coinciden? | Evidencia decisiva | Conclusión |
| --- | --- | --- | --- | --- | --- |
