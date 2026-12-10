# Formato (9:16 frente a 16:9) y convenciones de género

> Huecos 16, 19, 20 y 21 · Apoya a: `desarrollo-historias` (fase 01), `estilos` y
> `analisis-visual` · Origen: convenciones generales del oficio, redactadas para este proyecto;
> no es documentación de terceros. Son guías para **preguntar mejor**, no para decidir por el
> usuario.

## 1. Vertical 9:16 frente a horizontal 16:9

| Aspecto | Vertical 9:16 | Horizontal 16:9 |
| --- | --- | --- |
| Sujeto | Uno, centrado, ocupando ≥ 40 % del alto | Varios; relaciones en el ancho |
| Planos útiles | Medio, medio corto, primer plano; generales con figura alta | Generales, conjunto, dos personajes en el cuadro |
| Movimiento | Vertical (subir, bajar, caer) y hacia la cámara | Lateral (cruzar el cuadro, persecuciones) |
| Gancho | En el primer segundo; se entiende sin sonido | Puede tomarse 3–5 s |
| Zonas que evitar | 20 % inferior y ~10 % superior (interfaz de las apps) `[EST]` | Márgenes de seguridad del 5 % |
| Texto en pantalla | Grande y corto, en el tercio central | Tercio inferior |

**Regla:** el formato se fija en la fase 01 y no cambia después. Si el usuario pide ambos
formatos, se pregunta cuál es el principal: el otro es una adaptación con reencuadre, y se avisa
de qué se pierde.

## 2. Comedia visual sin diálogo

- **Estructura del gag:** preparación (se muestra la regla o la expectativa) → refuerzo
  (opcional, se repite una vez) → ruptura (el remate) → reacción.
- **Tiempo:** el remate necesita una pausa antes (≈ 0,5–1 s de quietud `[EST]`) y la reacción
  necesita tiempo después. **El remate no se corta** entre dos clips.
- **Legibilidad:** plano lo bastante abierto para ver la causa y el efecto en el mismo cuadro.
- **Regla:** el gag lo propone o aprueba el usuario. No se añaden gags para «animar» la historia.

## 3. Animación infantil y estilos 3D o cartoon

- Acciones claras y amplias, con anticipación antes de cada acción. Expresiones legibles en el
  primer plano.
- Ritmo más pausado que en los formatos adultos: una acción por clip, sin cortes rápidos
  seguidos.
- Paleta y formas coherentes con el estilo elegido en `estilos`. No se mezclan 3D y 2D salvo que
  el estilo lo defina.
- **Reglas duras:** nada de violencia gráfica, de miedo intenso ni de imitación de personajes
  con derechos. Si el público es infantil, se pregunta la edad objetivo.

## 4. Historias en español y referencias culturales latinoamericanas

- El país, la región y la época se **preguntan**. No se supone «Latinoamérica» como un todo.
- Los detalles culturales (comida, fiestas, arquitectura, vestuario, expresiones) se usan solo
  si el usuario los da o los confirma. Si no, se marcan como `PROPUESTO` y se piden validar.
- **Nunca** se recurre a estereotipos (vestuario típico como disfraz, pobreza como decorado,
  acentos caricaturizados).
- Los textos en pantalla y diálogos en español son literales del usuario o aprobados por él.
- Los prompts para los generadores siguen en inglés, pero los nombres propios y los textos que
  deben aparecer en pantalla se mantienen en español, entre comillas.

## Verificación (fase 01)

| Control | PASS si |
| --- | --- |
| Formato | Proporción fijada y registrada; composición coherente con la tabla de §1 |
| Género | Las convenciones del género aplicadas están aprobadas por el usuario |
| Cultura | Cada detalle cultural está confirmado por el usuario o marcado `PROPUESTO` |
| Público | Si es infantil, la edad objetivo está registrada |
