# Continuidad entre clips

Sistema para que los clips, generados por separado, formen una sola historia coherente.

---

## 1. Estado global

Se lleva un **estado global** que se actualiza al final de cada clip en
[registro-de-continuidad.md](../plantillas/registro-de-continuidad.md). Contiene:

| Dimensión | Campos |
| --- | --- |
| Personajes | Identidad (ID), rostro, cabello, proporciones, ropa, accesorios, condición física (mojado, cansado), posición, orientación, estado emocional, qué lleva en las manos |
| Locación | Locación exacta (ID), rasgos arquitectónicos visibles, luz, clima, hora, mobiliario, elementos de fondo, puertas y ventanas (abiertas o cerradas), luces (encendidas o apagadas) |
| Vehículos | ID, modelo, color, accesorios, posición, orientación, movimiento (detenido o en marcha y en qué dirección), estado (encendido o apagado, luces) |
| Objetos | ID, cantidad, color, posición, quién lo tiene, estado (envuelto, abierto), cambios causados por acciones |
| Tiempo | Tiempo global, fin del clip anterior, inicio del siguiente, duración de las acciones, saltos |

Los rasgos **invariables** (rostro, ropa y modelo y color de un vehículo) se copian siempre
desde la especificación canónica del inventario, nunca desde la memoria del clip anterior. Así
se evita la deriva acumulada.

## 2. Tipos de transición

Cada clip declara su transición de entrada:

| Tipo | Código | Regla |
| --- | --- | --- |
| Acción continua | `CONTINUA` | Estado inicial = estado final anterior, exacto: posiciones, poses, objetos, luz |
| Misma locación, ha pasado tiempo | `TIEMPO_TRANSCURRIDO` | Misma locación; los cambios (nuevas posiciones, objetos ya colocados) deben explicarse por acciones que se den por ocurridas y que sean coherentes con la historia |
| Cambio de locación | `CAMBIO_LOCACION` | El trayecto se muestra o se justifica; los personajes conservan ropa y objetos |
| Salto temporal intencional | `SALTO_TEMPORAL` | Declarado en la historia; se indica cuánto tiempo pasó y qué cambió |
| Transición narrativa | `TRANSICION_NARRATIVA` | Cambio de punto de vista o paralelo narrativo que la historia define |

Nunca asumas `CONTINUA` si la historia establece otra situación, y nunca uses
`TIEMPO_TRANSCURRIDO` o `SALTO_TEMPORAL` para tapar un salto que la historia no tiene.

## 3. Traspaso entre clips

Para cada par N → N+1:

1. Copia el **estado final** de N.
2. Aplica la regla de la transición de N+1.
3. El resultado es el **estado inicial** de N+1, que se escribe completo en su sección D.
4. Compara campo por campo. Cualquier diferencia debe tener una causa: acción, transición o
   evento de la historia.

Ejemplo de error: CLIP_01 termina con Papá Noel junto a la puerta de la sala y CLIP_02 empieza
con él en la cocina sin transición. Es un error: o se añade el desplazamiento, o se declara la
transición si la historia la contempla, o se corrige el estado.

### 3.1 Encadenado por fotograma
Si el modelo de video admite una imagen de primer fotograma, es posible usar el último
fotograma del clip N como inicio de N+1. Es una opción que conviene mencionar al usuario, no un
paso que ejecutes tú. El prompt de N+1 sigue siendo autocontenido aunque se use.

- **Iluminación coherente antes de animar:** si el fotograma clave de inicio o fin necesita un
  ajuste de luz respecto al plano vecino, corrige la iluminación en el still **antes** de lanzar el
  modelo de video; igualar ambos extremos al mismo esquema de luz evita saltos de exposición en el
  corte.
- **Transiciones en clips largos (> 5 s):** cuando se usen primer y último fotograma para una
  transición A → B, concentra el cambio en una ventana central de ~3 s con breve reposo en ambos
  extremos (`seam-presets.py.txt`, `mojomast/open-higgsfield-skills`, MIT).

## 4. Reglas de cambio de estado

- Un objeto movido necesita una acción descrita (quién, desde dónde, hasta dónde).
- Un personaje que cambia de lugar necesita un movimiento o una transición justificada.
- La luz y el clima no cambian dentro de una misma noche continua sin causa narrativa.
- Las cantidades se conservan: los regalos en el saco más los colocados más los restantes
  siempre suman el total inicial.
- La orientación de un vehículo no cambia si no se ha movido.

## 5. Detección de errores

Al terminar cada clip y al final de la Etapa 2, revisa:

- [ ] Estado inicial de N+1 = estado final de N, más la transición declarada.
- [ ] No aparecen ni desaparecen personajes sin entrada o salida.
- [ ] Ropa y accesorios iguales a la especificación canónica.
- [ ] Vehículos con modelo, color y posición coherentes.
- [ ] Objetos con cantidad y posición coherentes.
- [ ] Luz, clima y hora coherentes con el tiempo global.
- [ ] Ninguna acción se repite entre clips, salvo una continuación marcada.

Si encuentras un error, corrige el clip afectado y revisa en cascada los siguientes.
