# Segmentación temporal

Cómo dividir la historia en clips y cómo escribir la progresión segundo a segundo de cada uno.

---

## 1. Cálculo de clips

```
n_completos = floor(duración_total / duración_clip)
resto       = duración_total − n_completos × duración_clip
```

| Total | Clip | Resultado |
| --- | --- | --- |
| 60 s | 10 s | 6 clips |
| 60 s | 20 s | 3 clips |
| 45 s | 10 s | 4 clips de 10 s + resto de 5 s |

Si hay **resto**:

1. Comprueba si el modelo admite un clip más corto con esa duración (documentación o usuario).
2. Si lo admite, el último clip dura el resto.
3. Si no lo admite, plantea al usuario estas opciones y deja que decida:
   - a) Ajustar la duración total al múltiplo más cercano, mostrando qué eventos se comprimen o
     se amplían.
   - b) Generar el último clip con la duración mínima admitida y recortarlo en edición. Es una
     decisión del usuario; tú no das instrucciones de edición.
   - c) Redistribuir usando otra duración de clip.
4. Nunca omitas una parte de la historia en silencio ni alargues un clip con relleno inventado.

Si la duración de la historia no es realista para sus eventos, por ejemplo cinco acciones
complejas en 5 s, avísalo antes de segmentar.

## 2. Análisis narrativo previo

Lee la historia completa y lista sus **unidades de acción**:

- Eventos del desglose cronológico (E01, E02…) con su duración aproximada.
- Secuencias de acción continuas.
- Entradas y salidas de personajes.
- Cambios de locación.
- Interacciones importantes.
- Cambios de posición física.
- Eventos visuales clave.
- Clímax.
- Final.

Asigna a cada unidad un intervalo global, por ejemplo `E03: 00:12–00:19`. Si la historia trae
duraciones, úsalas. Si no, estímalas según lo que tarda la acción en la realidad y márcalas como
estimadas.

## 3. Puntos de corte

Coloca los límites de clip en tiempos fijos (múltiplos de la duración del clip). Después,
revisa qué ocurre en cada límite:

| Lo que pasa en el límite | Valoración | Acción |
| --- | --- | --- |
| Fin natural de un evento | Ideal | Corte limpio |
| Pausa o estado estable dentro de una acción (personaje quieto, objeto ya colocado) | Bueno | Corte con continuidad directa |
| Mitad de un movimiento continuo (caminar, girar) | Aceptable | Corte con traspaso de estado preciso: posición, dirección y velocidad |
| Mitad de una acción breve e indivisible (atrapar, abrir, impacto) | Malo | Ajusta la distribución interna para que la acción termine antes del límite o empiece justo después |
| Cambio de locación | Ideal si coincide | Si no coincide, decide en qué clip queda la transición y declárala |

Lo que se ajusta es la **distribución interna de tiempo** de los eventos, nunca la duración fija
del clip. Si ese ajuste altera de forma notable el ritmo confirmado de la historia, consúltalo.

Reglas:

- No partas una acción importante de forma arbitraria si hay un corte más lógico.
- No metas acciones sin relación en el mismo clip solo para llenarlo.
- Un clip puede incluir parte de un evento y el comienzo de otro, siempre que la secuencia
  tenga sentido.

## 4. Requisitos de cada clip

- Inicio claro (estado inicial).
- Progresión de acción coherente.
- Estado final claro.
- Relación definida con el clip anterior y con el siguiente (tipo de transición, ver
  [continuidad-entre-clips.md](continuidad-entre-clips.md)).

## 5. Progresión segundo a segundo

Cada prompt contiene un desglose temporal con tiempos **locales** (`00:00` hasta la duración
del clip), y cada clip indica su intervalo **global**.

### 5.1 Granularidad
- Usa intervalos de 1 s cuando cambia algo visible cada segundo.
- Agrupa los segundos (`00:02–00:05`) cuando una acción continua ocupa varios, y describe cómo
  progresa dentro del tramo: inicio, punto medio y fin.
- No fuerces una acción nueva por segundo.

### 5.2 Contenido de cada tramo
- Qué pasa y quién lo hace.
- Dónde ocurre: posición respecto al entorno.
- Cómo: velocidad, postura, gesto y manos.
- Con qué objeto interactúa.
- Qué cambia y qué se mantiene.
- Estado al terminar el tramo.

### 5.3 Del texto vago al preciso

Texto vago:
«Papá Noel camina hacia la casa.»

Texto preciso:

```
00:00–00:01  Papá Noel está de pie en la acera, a unos 6 m de la reja negra del antejardín,
             de frente a la casa, con el saco rojo sobre el hombro derecho sujeto con la mano
             derecha. Está quieto y mira hacia la ventana del segundo piso.
00:01–00:04  Avanza hacia la reja a paso lento y sigiloso, con el torso algo inclinado hacia
             delante y las rodillas flexionadas. La mano izquierda va extendida para mantener
             el equilibrio y el saco se balancea un poco con cada paso.
00:04–00:05  Se detiene a medio metro de la reja con el pie derecho adelantado y apoya la
             mano izquierda en el barrote central. Estado final: quieto, frente a la reja
             cerrada y con el saco todavía al hombro.
```

### 5.4 Modelos sin control literal del tiempo
Si el modelo no interpreta marcas de tiempo, conserva el desglose como una **progresión por
fases** en orden («Primero…, luego…, finalmente…») con la misma información. Aun así, el
desglose con tiempos se entrega aparte como referencia de intención.

## 6. Tabla de segmentación

| Clip | Inicio global | Fin global | Duración | Eventos cubiertos | Evento narrativo principal | Transición de entrada |
| --- | --- | --- | --- | --- | --- | --- |
| CLIP_01 | 00:00 | 00:10 | 10 s | E01, E02 (inicio) | Llegada | Apertura |

Comprobaciones:

- El primer clip empieza en `00:00`.
- Cada inicio coincide con el fin del clip anterior.
- El último clip termina en la duración total.
- Cada evento de la historia aparece al menos una vez.
- Ningún evento se repite, salvo que continúe de un clip a otro y se marque como
  «continuación».
