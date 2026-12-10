# Especificación de referencias visuales

Cómo decidir cuántas hojas hacen falta, qué vistas necesita cada activo y cómo redactar los
prompts de imagen.

---

## 1. Importancia del activo

Clasifica cada activo del inventario:

| Nivel | Criterio | Cobertura mínima |
| --- | --- | --- |
| Crítico | Protagonista, aparece en muchos clips o es el centro de la historia | Turnaround completo + rostro o detalles + variaciones necesarias |
| Principal | Aparece en varios clips o hace acciones importantes | Vistas principales + detalles clave |
| Secundario | Aparece poco o al fondo, pero debe reconocerse | 1–3 vistas |
| Ambiental | Solo da contexto | Incluido en la hoja de su locación |

## 2. Vistas mínimas por categoría

**Personajes**
- Críticos, de 12 a 20 celdas:
  - Cuerpo entero de frente, de perfil y de espalda.
  - Tres cuartos.
  - Primer plano del rostro.
  - Expresiones que pida la historia.
  - Detalles de ropa, accesorios y calzado.
  - Rasgos distintivos.
  - Variaciones narrativas, por ejemplo con y sin abrigo.
- Principales, de 6 a 10 celdas: frente, perfil, espalda, tres cuartos, rostro y 1–3 detalles.
- Secundarios, de 2 a 4 celdas.

**Locaciones**
- Exterior: fachada frontal, fachada en ángulo, contexto de calle o entorno y accesos.
- Cada interior: vista general desde la entrada, vista inversa, zona del evento principal,
  mobiliario clave, materiales y la luz de la escena (hora y fuentes).
- Distribución: una celda con una vista cenital simple de la planta, cuando las relaciones
  espaciales importan.
- Locaciones distintas van en celdas distintas. Habitaciones complejas o muy usadas pueden
  tener hoja propia.

**Vehículos**, por unidad:
- Frente, trasera, lateral izquierdo, lateral derecho, tres cuartos frontal y tres cuartos
  trasero.
- Detalles distintivos: color, accesorios, modificaciones.
- Vista desde el ángulo en que se verá en la historia.
- Dos unidades del mismo modelo con diferencias van en filas separadas y con las diferencias
  explícitas. Si son idénticas por decisión confirmada, decláralo.

**Objetos**
- Forma general, otros ángulos, material y textura, escala respecto a una mano o a un
  personaje (si la escala importa), color y detalles.
- Los objetos agrupados, como un conjunto de regalos, llevan una celda por unidad diferente y
  una celda de conjunto con la cantidad exacta.

**Especiales**
- Animales: tratarlos como personajes, según su importancia.
- Fenómenos: nieve o niebla en la hoja de su locación, mostrando su intensidad.
- Decoraciones recurrentes: hoja de objetos o de locación.

## 3. Cuántas hojas

Empieza con una hoja por categoría y ajusta con estos criterios:

| Criterio | Divide la hoja si… | Agrupa si… |
| --- | --- | --- |
| Cantidad | La suma de celdas supera 24 o la legibilidad del modelo | Caben con buena legibilidad |
| Complejidad | Un activo crítico necesita más de 12 celdas | Son activos simples |
| Similitud visual | Dos activos parecidos podrían confundirse, como dos motos del mismo modelo o dos personajes de traje similar | No hay riesgo de confusión, o la comparación directa ayuda (diferencias lado a lado) |
| Uso independiente | El modelo de video necesitará ese activo como referencia suelta en clips donde los otros no aparecen | Siempre aparecen juntos |
| Consistencia | — | Verlos en la misma imagen ayuda a fijar escala y estilo |

Reglas:

- No mezcles activos sin relación solo para ahorrar imágenes.
- No separes activos sin necesidad si juntos dan más coherencia.
- Ten en cuenta el modelo de video: si solo admite pocas imágenes por clip, conviene que un
  personaje crítico tenga una hoja propia y sin mezclas.

IDs de hoja: `BOARD_CHAR_01`, `BOARD_LOC_01`, `BOARD_VEH_01`, `BOARD_PROP_01`, `BOARD_SPEC_01`,
y `BOARD_MIX_01` para las hojas mixtas.

## 4. Matriz de cobertura

Cada activo del inventario aparece en al menos una hoja con la cobertura mínima de su nivel. La
matriz (ver [plan-de-referencias.md](../plantillas/plan-de-referencias.md)) cruza los activos con
las hojas y las celdas. Si un activo no tiene cobertura, la Etapa 1 no está completa.

## 5. Redacción de los prompts de imagen

### 5.1 Principios
- **Autocontenido:** cada prompt describe todos sus activos con su especificación canónica. No
  depende de otras conversaciones ni de documentos.
- **Hoja técnica, no escena:** pide un «character/asset reference sheet» con fondo neutro,
  iluminación pareja y legible, sin acción narrativa.
- **Estilo aplicado a la representación, no a la escena:** se conservan el realismo, la
  textura, la paleta y el tratamiento de materiales del estilo. Su clima o su hora (por ejemplo,
  noche con nieve) se aplican en las hojas de locación, no en las de personaje, salvo que se
  necesite ver al personaje con esa luz. En ese caso, añade celdas con la luz de la escena.
- **Precisión:** colores con nombre y HEX aproximado cuando estén definidos, materiales y
  proporciones con referencias de escala.
- **Orden:** describe las celdas en el mismo orden de lectura del plan.

### 5.2 Bloques del prompt
Sigue [prompts-de-imagenes.md](../plantillas/prompts-de-imagenes.md):

1. Propósito.
2. Identidad de la hoja.
3. Configuración del grid.
4. Celda por celda.
5. Especificación de cada activo.
6. Luz.
7. Fondo.
8. Estilo.
9. Restricciones.

### 5.3 Restricciones típicas (adáptalas a cada hoja)
- Exactamente N celdas ocupadas en una distribución de X × Y. Las celdas vacías van en fondo
  neutro liso.
- Exactamente un `<activo>` por celda. Nada de personajes, vehículos u objetos extra.
- Identidad, ropa y colores idénticos en todas las celdas.
- Proporciones correctas y misma escala en las vistas de cuerpo entero.
- No mezclar rasgos entre activos.
- Sin texto, logos, marcas de agua ni matrículas legibles, salvo que se pidan.

### 5.4 Adaptación al modelo
- Modelos con un límite de longitud bajo: prioriza la identidad, los colores y la asignación de
  celdas, y divide la hoja antes de recortar.
- Modelos con prompt negativo: pasa las prohibiciones a ese campo.
- Modelos que aceptan imagen de entrada: puedes indicar que se use una hoja aprobada como guía
  de identidad para la siguiente.
