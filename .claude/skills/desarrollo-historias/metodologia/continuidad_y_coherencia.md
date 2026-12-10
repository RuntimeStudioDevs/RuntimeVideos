# Continuidad y coherencia

Sistema de control para que la historia no tenga contradicciones, saltos espaciales ni
cambios sin causa. Se aplica **después de cada bloque de respuestas** y, completo, **antes de
la entrega final**.

---

## 1. Registro de continuidad

Mantén dentro de la ficha de trabajo
([ficha_de_especificaciones.md](../plantillas/ficha_de_especificaciones.md)) un registro de
estado por evento. Elementos a seguir:

| Categoría | Qué se controla |
| --- | --- |
| Personajes | Apariencia, vestuario, accesorios, posición, estado emocional |
| Vehículos | Identidad de cada unidad, color, posición, orientación, estado (encendido/apagado) |
| Objetos | Cantidad, posición, quién los tiene, estado (envuelto/abierto) |
| Entorno | Clima, hora, luces encendidas/apagadas, puertas abiertas/cerradas |
| Espacio | Posiciones relativas y recorridos |
| Cronología | Orden de eventos y duración acumulada |

### 1.1 Regla de cambio
Todo cambio de estado necesita una acción que lo cause, registrada en un evento.
Formato: `Elemento: estado A → estado B (causa: E0X, acción)`.

Ejemplos:
- `Regalo 2: en el saco → bajo el árbol, lado derecho (causa: E04, Papá Noel lo coloca)`.
- `Puerta del garaje: cerrada → abierta (causa: E02, Papá Noel la abre con el control)`.

Si una moto está en el garaje en E01, no puede aparecer en el antejardín en E03 sin un evento
que la mueva. Si un regalo queda bajo el árbol, sigue allí hasta que otra acción lo mueva.
Si todo ocurre en la misma noche continua, el clima y la luz natural no cambian sin causa.

---

## 2. Detección de contradicciones

Tras cada respuesta, comprueba:

1. **Contra datos confirmados:** ¿la nueva respuesta contradice algo ya CONFIRMADO?
2. **Contra las reglas del mundo:** ¿la acción es posible según lo que el mundo permite?
3. **Contra la geografía:** ¿el clima, la arquitectura o la luz encajan con el lugar elegido o
   están declarados como licencia?
4. **Contra la duración:** ¿lo nuevo cabe en el tiempo disponible?
5. **Contra el espacio:** ¿el recorrido es posible con la distribución definida?
6. **Contra cantidades:** ¿los números cuadran (regalos en el saco = regalos entregados +
   restantes)?

Al detectar una contradicción:
- Señálala de forma explícita y breve.
- Ofrece 2–3 formas de resolverla.
- No la resuelvas en silencio. Si el usuario delegó esa área, resuélvela y regístralo como
  DEFINIDO POR CLAUDE.

---

## 3. Validación espacial

- Cada personaje, vehículo y objeto importante tiene posición definida en cada evento
  relevante.
- Los recorridos tienen origen, trayecto y destino coherentes con la distribución.
- Las orientaciones (frente de un vehículo, hacia dónde mira un personaje) no cambian sin
  movimiento.
- Las distancias son plausibles para la duración del evento.

---

## 4. Validación cronológica

- Los eventos tienen ID y orden único.
- Cada evento empieza en el estado en que terminó el anterior.
- Ningún efecto aparece antes de su causa.
- Duración acumulada ≈ duración total (margen razonable, ±10 %).
- La densidad de eventos respeta la tabla de
  [construccion_narrativa.md §2.1](construccion_narrativa.md).

---

## 5. Validación final antes de entregar

Responde cada punto con ✅ / ⚠️ (menor, se declara) / ❌ (esencial, volver a preguntar):

1. ¿La idea central está clara?
2. ¿La duración está establecida?
3. ¿Todos los personajes importantes están especificados?
4. ¿Su apariencia tiene suficiente detalle?
5. ¿Las locaciones relevantes están descritas?
6. ¿Cada vehículo relevante tiene ficha individual?
7. ¿Los objetos importantes están identificados con cantidad y posición?
8. ¿Colores y materiales están definidos donde importan?
9. ¿Las acciones principales son explícitas (quién, qué, dónde, cómo, resultado)?
10. ¿El orden cronológico es coherente?
11. ¿Las relaciones espaciales se entienden?
12. ¿Se mantiene la continuidad?
13. ¿El final resuelve la narrativa?
14. ¿La historia cabe en la duración?
15. ¿Hay contradicciones?
16. ¿Quedan decisiones importantes sin resolver?

- Si hay algún ❌: **no entregues**. Explica qué falta y vuelve a la entrevista con un bloque
  dirigido.
- Si solo hay ⚠️: puedes entregar, listando esos detalles como «intencionalmente sin definir».
- Si el usuario pide entregar de todos modos con ❌ pendientes, entrega pero marca claramente
  cada pendiente; nunca afirmes que la historia está completa.

### 5.1 Esencial vs. menor
- **Esencial:** cambia lo que pasa, quién participa, cómo se reconoce a un personaje, vehículo
  u objeto clave, o rompe la lógica.
- **Menor:** detalle que cualquier representación razonable resolvería sin alterar la historia
  (p. ej. el color de un cojín al fondo).

---

## 6. Control de calidad del documento final

Antes de mostrarlo, revisa:
- Ningún dato PROPUESTO o PENDIENTE aparece como confirmado.
- Los datos DEFINIDO POR CLAUDE están identificados (en la sección de especificaciones o en
  una nota de decisiones).
- La narrativa completa coincide con el desglose cronológico (mismos eventos, mismo orden).
- Las fichas coinciden con la narrativa (mismos colores, cantidades y posiciones).
- No hay prompts, planos, instrucciones de cámara, edición, audio ni software.
- Todo está en el idioma del usuario.
