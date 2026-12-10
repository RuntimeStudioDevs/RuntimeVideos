# Módulo 01 — Referencias visuales

> Módulo de trabajo de la skill `generacion-prompts`. No se activa por sí solo: el orquestador
> ([../../SKILL.md](../../SKILL.md)) lo lee y sigue este procedimiento.

## Responsabilidad

Decidir **qué imágenes de referencia deben existir** para que un modelo de video reproduzca de
forma consistente los personajes, locaciones, vehículos, objetos y elementos especiales de la
historia, y escribir un prompt de imagen autocontenido para cada hoja de referencia.

**No** escribe prompts de video, **no** genera imágenes y **no** compone escenas de la historia.
Una hoja de referencia define cómo se ve cada activo; no es un fotograma de la película.

## Entradas

| Entrada | Origen | Obligatoria |
| --- | --- | --- |
| Historia final (sobre todo sus fichas de personajes, locaciones, vehículos y objetos) | `desarrollo-historias` o un documento del usuario | Sí |
| Estilo seleccionado | `estilos/<estilo>/ESTILO.md` | Sí |
| Modelo de imagen | Usuario | Cuando cambie el formato del prompt |
| Imágenes que ya existan | Usuario | No |
| Inventario y estado previos | Carpeta de producción | Si existen |

Si falta una entrada obligatoria, vuelve a la Etapa 0 ([analisis-de-entradas.md](../../metodologia/analisis-de-entradas.md)).

## Procedimiento

### Paso 1 — Leer toda la historia
Lee el documento completo antes de escribir cualquier prompt. Anota cada elemento que se ve en
pantalla, incluidos los de fondo que se repiten.

### Paso 2 — Inventario de activos
Llena [inventario-de-activos.md](../../plantillas/inventario-de-activos.md) por categorías:

- **A. Personajes:** identidad, físico, rostro, proporciones, ropa, calzado, accesorios, cabello,
  rasgos distintivos, expresiones que la historia necesita y variaciones físicas (por ejemplo,
  con o sin gorro).
- **B. Locaciones:** cada exterior, interior y habitación por separado, con su arquitectura,
  distribución, materiales, colores, mobiliario, luz y clima. Dos cuartos distintos nunca se
  tratan como uno solo.
- **C. Vehículos:** una ficha por unidad, con marca, modelo, año, colores exactos, carrocería,
  accesorios, diferencias con otras unidades y los ángulos que se verán.
- **D. Objetos:** regalos, empaques, bolsas, muebles con papel narrativo, decoraciones,
  herramientas y objetos personales.
- **E. Especiales:** animales, disfraces, detalles arquitectónicos, fenómenos ambientales
  (nieve, niebla), decoraciones distintivas y fondos recurrentes.

Cada activo recibe un ID estable y una **especificación canónica**: el texto exacto que se
copiará en todos los prompts de imagen y de video. Copia los datos de la historia sin
reinterpretarlos. Si falta un dato visual esencial, pregúntalo o márcalo como PENDIENTE; no lo
inventes.

### Paso 3 — Decidir las hojas
Aplica [especificacion-de-referencias.md](../../metodologia/especificacion-de-referencias.md)
para decidir cuántas hojas hacen falta y qué vistas necesita cada activo. Tienen que ser las
que exija la historia, no una hoja fija por categoría.

### Paso 4 — Diseñar cada grid
Aplica [sistema-grid-24.md](../../metodologia/sistema-grid-24.md): elige la distribución, la
proporción de la imagen y la asignación de cada celda. Registra el plan en
[plan-de-referencias.md](../../plantillas/plan-de-referencias.md).

### Paso 5 — Escribir los prompts de imagen
Usa [prompts-de-imagenes.md](../../plantillas/prompts-de-imagenes.md). Cada prompt debe
contener:

1. Propósito.
2. Identidad de la hoja.
3. Configuración del grid.
4. Asignación de celdas.
5. Descripción de cada activo.
6. Vistas.
7. Rasgos físicos.
8. Colores exactos.
9. Materiales.
10. Texturas.
11. Luz.
12. Fondo.
13. Estilo.
14. Restricciones de consistencia.
15. Instrucciones contra duplicados.
16. Instrucciones contra variaciones no pedidas.
17. Instrucciones contra mezclar activos entre celdas.
18. Instrucciones para respetar las proporciones.

Adapta el formato al modelo de imagen indicado, por ejemplo en largo máximo, en si acepta
prompt negativo o en el parámetro de proporción. Si el modelo no admite prompts muy largos,
divide la hoja en vez de recortar datos esenciales.

### Paso 6 — Registro de referencias
Crea una entrada por hoja con estos campos:

- ID.
- Nombre de archivo esperado.
- Prompt usado.
- Activos.
- Mapa de celdas.
- Uso previsto.
- Estado de generación.
- Disponibilidad real.

El estado inicial es `PROMPT_LISTO`, nunca `GENERADA`.

### Paso 7 — Control de calidad
Aplica la sección «Etapa 1» de [control-de-calidad.md](../../metodologia/control-de-calidad.md).

## Entrega (Etapa 1)

- **A.** Inventario de activos.
- **B.** Matriz de cobertura, que indica qué activo aparece en qué hoja.
- **C.** Planes de grid, con filas, columnas, celdas ocupadas y asignación de cada celda.
- **D.** Un prompt de imagen por hoja, cada uno en su propio bloque de código y listo para
  copiar.
- **E.** Registro de referencias, listo para recibir las imágenes reales.

Al final, indica qué tiene que hacer el usuario: generar las imágenes, guardarlas con el nombre
indicado y avisar o adjuntarlas para registrarlas.

## Registro de imágenes recibidas

Cuando el usuario entregue imágenes, haz lo siguiente:

1. Ábrelas si tienes acceso y compáralas con el plan de su hoja: celdas, identidad, colores y
   proporciones.
2. Asocia cada imagen a su ID solo si coincide sin ambigüedad. Si hay dudas, pregunta.
3. Cambia el estado a `GENERADA`, o a `VALIDADA` si el usuario la aprueba. Anota en
   `observaciones` las desviaciones, por ejemplo un color distinto o una celda vacía.
4. Si una desviación contradice la historia, propón regenerar la hoja o aceptarla como
   variante aprobada. Esa decisión es del usuario.

## Interacción con el orquestador

Devuelve al orquestador el inventario, el registro de referencias y el estado de la etapa. La
Etapa 2 usa exactamente los mismos IDs de activo y de referencia.
