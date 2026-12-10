# Sincronización entre música y video

Cómo cruzar el análisis musical ([analisis-musical.md](analisis-musical.md)) con el contenido
real de los clips ([analisis-audiovisual.md](analisis-audiovisual.md)) para decidir dónde
cortar y qué acompaña a cada cosa.

---

## 1. Principio

La música organiza el ritmo, pero **la historia manda**. Se sincroniza lo que tiene sentido
narrativo. **No se corta en cada beat.** Un plano debe durar lo suficiente para que se entienda
su acción.

## 2. Mapa de correspondencias

Primero, construye dos líneas de tiempo paralelas:

- **Musical:** secciones, energía, eventos (`MRK_###`), beats y downbeats.
- **Narrativa:** eventos (`EVENT_###`), clímax, cambios de locación, acciones clave dentro de
  los tramos utilizables de cada clip (impactos, miradas, revelaciones, entradas).

Después, busca correspondencias:

| Momento musical | Momento visual adecuado |
| --- | --- |
| Golpe o acento fuerte | Impacto, revelación o cambio de plano |
| Cambio de sección | Cambio de escenario o nueva etapa narrativa |
| Subida de energía o crescendo | Movimiento más rápido, secuencia de acción, montaje más ágil |
| Pausa o silencio | Mirada, expresión, momento dramático (plano sostenido) |
| Clímax musical | Clímax de la historia |
| Salida o final | Último plano y acción final, con salida de audio coordinada |
| Entrada de voz | Evita que compita con diálogo o sonido clave del clip |

## 3. Reglas de corte

1. **Duración mínima de un plano:** la acción debe leerse. Como guía orientativa, 1–1,5 s para
   planos de acción rápida y 2 s o más para planos que se deben entender. Ajústalo al estilo
   y a la historia.
2. **Cortes en downbeat o acento.** Se prefieren a los beats débiles. El corte cae sobre el
   fotograma más cercano al marcador, redondeado a los FPS del proyecto.
3. **Corte en movimiento.** Si la acción sigue de un clip al siguiente, corta durante el
   movimiento, no en su final, para mantener la fluidez.
4. **No partas una acción** a la mitad solo para clavar un beat. Mueve el corte al beat
   siguiente o al anterior, o deja el plano sin sincronizar.
5. **Variación de ritmo:** alterna planos sostenidos y cortes rápidos según la energía. Un
   ritmo constante aburre.
6. **Tolerancia:** se considera sincronizado si el desfase es menor o igual a 1 fotograma (o
   ±40 ms). Por encima de eso, es una coincidencia aproximada y no se presenta como
   sincronización.

## 4. Ajustar duraciones a la música

Cuando la música y los clips no duran lo mismo:

| Situación | Opciones (de mejor a peor) |
| --- | --- |
| Música más larga | Recortar la música en un final de sección con fundido; empezar la música más tarde (desde una sección posterior); repetir una sección instrumental con un corte musical limpio (requiere aprobación) |
| Música más corta | Repetir una sección con edición musical limpia; extender planos sostenidos dentro de sus tramos utilizables; usar ambiente o sonido original al final |
| Tramo de clip más corto que la sección | Usar todo el tramo útil; si es imprescindible, cambiar la velocidad de forma moderada (§5) |

Nunca inventes planos para rellenar tiempo.

## 5. Cambios de velocidad

- Solo con justificación (por ejemplo, encajar un impacto o una cámara lenta dramática coherente
  con el estilo).
- Rango prudente: entre 0,8× y 1,25× sin que se note demasiado. Fuera de ese rango, explica el
  efecto y pide aprobación.
- Para cámara lenta extrema, la interpolación de movimiento (`minterpolate`) puede crear
  artefactos: márcalo como riesgo y revísalo en la previsualización.

## 6. Registro

Cada sincronización se guarda en `plan_edicion.json` → `segments[].sync[]` con:

- El marcador musical (`MRK_###`, beat o sección).
- El tiempo de la música.
- El tiempo en el segmento.
- El tipo.
- La justificación.

Si un segmento no se sincroniza, su `sync` queda vacío y la justificación del segmento lo
explica.
