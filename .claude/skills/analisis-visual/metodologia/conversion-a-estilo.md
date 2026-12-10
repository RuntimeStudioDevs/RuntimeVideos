# Conversión del análisis en un estilo de la biblioteca

El objetivo final de la fase 0 es que la referencia se convierta en un **estilo reutilizable**.
La biblioteca la gestiona la skill `estilos`. Aquí se sigue **su propio procedimiento** («Cómo
agregar un estilo nuevo», en `../../estilos/SKILL.md`), sin cambiar su metodología.

## 1. Antes de crear

1. Confirma con el usuario:
   - que quiere guardarlo como estilo;
   - un **nombre corto** descriptivo (por ejemplo, «Neón húmedo urbano nocturno»);
   - si el estilo sale de una o de varias referencias.
2. Revisa el catálogo de `estilos/SKILL.md`. Si ya hay un estilo muy parecido, propón crear una
   **variante** o una versión nueva en lugar de duplicarlo.
3. Asigna el siguiente número libre: `estilo_02`, `estilo_03`, etc. Comprueba que la carpeta no
   existe. **Nunca sobrescribas un estilo existente.**

## 2. Archivos que se crean

| Archivo | Contenido |
| --- | --- |
| `.claude/skills/estilos/estilo_XX/analisis_referencia.md` | El informe completo: parte A generada desde la ficha (o las fichas), parte B de síntesis, las recetas y, si existe, el contraste entre motores. Con varias referencias, incluye `sintesis_comun.md` |
| `.claude/skills/estilos/estilo_XX/ESTILO.md` | La ficha, **copiando la estructura de `estilo_01/ESTILO.md`** |

Correspondencia entre el análisis y las secciones de `ESTILO.md`:

| Sección de `ESTILO.md` | Sale de |
| --- | --- |
| 1. Identidad en una frase | Fórmula visual (parte B), condensada |
| 2. ADN del estilo | Campos `COMUN` de la síntesis común (una referencia: columna «ADN» de la parte B) |
| 3. Contenido (intercambiable) | `content` de las fichas y columna «Contenido» |
| 4. Paleta | `color.palette` (HEX y roles) |
| 5. Arquitectura de luz | `light` y esquema de luz de la receta |
| 6. Cámara y óptica | `camera` y esquema de cámara |
| 7. Jerarquía visual esperada | `composition` |
| 8. Materiales y texturas | `texture` |
| 9. Postproducción | Receta de color (Lightroom y FFmpeg) y `color.look` |
| 10. Plantilla de prompt maestro | Prompt maestro con marcadores (y, si hay, prompt de video) |
| 11. Prompt negativo | Prompt negativo |
| 12. Flexible | Campos `VARIABLE` y `PARCIAL` de la síntesis común (una referencia: columna «Flexible») |
| 13. Checklist de verificación | Checklist de la receta |

Secciones opcionales al final de `ESTILO.md` (las 1–13 no cambian de número, así que la
estructura sigue siendo compatible con los estilos existentes):

- **«14. Gramática de video (cámara y montaje)»**, si hay referencias de video: movimientos
  permitidos y prohibidos, duración típica de plano, transiciones, relación con la música
  (`camera`, `editing`, `audio`).
- **«15. Fórmula narrativa»**, si las referencias cuentan algo (video, o una imagen con historia
  implícita): gancho (tipo y duración), estructura y patrón de beats, arco, ritmo narrativo,
  tono, tipo de universo, cierre, y el papel del texto en pantalla y del audio. Sale de la
  sección `narrative` de las fichas (con varias referencias, de lo `COMUN`). Es **abstracta**:
  sin trama, personajes, nombres ni diálogos de las referencias. La usa `desarrollo-historias`
  como punto de partida cuando el usuario elige basarse en ella.

## 3. Registro en el catálogo

Añade **una fila** a la tabla «Catálogo de estilos» de `estilos/SKILL.md` (ID, nombre corto,
resumen de una línea y enlace a la ficha). Es la única edición permitida en ese archivo, porque
así lo define su propio procedimiento. No cambies el resto del archivo. Si los disparadores de
la `description` deben cambiar, **pregunta antes**.

## 4. Al terminar

- Verifica que los enlaces de la fila nueva funcionan y que `ESTILO.md` tiene todas sus
  secciones.
- En un proyecto, registra el estilo en `analisis.json` → `style_output` (y la fórmula en
  `synthesis.narrative_formula`) y avisa a RuntimeVideosOq: la fase 01 (historia) puede partir
  de la fórmula narrativa y la fase 02 (estilo) podrá seleccionarlo directamente.
- Sugiere probar el prompt maestro con el contenido de la referencia y con otro contenido, y
  comparar con el checklist.
