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
| `.claude/skills/estilos/estilo_XX/analisis_referencia.md` | El informe completo (bloques 1–18 más las recetas y, si existe, el contraste con el análisis externo) |
| `.claude/skills/estilos/estilo_XX/ESTILO.md` | La ficha, **copiando la estructura de `estilo_01/ESTILO.md`** |

Correspondencia entre el análisis y las secciones de `ESTILO.md`:

| Sección de `ESTILO.md` | Sale de |
| --- | --- |
| 1. Identidad en una frase | Fórmula visual (bloque 16), condensada |
| 2. ADN del estilo | Columna «ADN» del bloque 17 |
| 3. Contenido (intercambiable) | Columna «Contenido» del bloque 17 |
| 4. Paleta | Bloque 10 (HEX y roles) |
| 5. Arquitectura de luz | Bloque 8 y esquema de luz de la receta |
| 6. Cámara y óptica | Bloque 7 y esquema de cámara |
| 7. Jerarquía visual esperada | Bloque 6 (recorrido de la mirada) |
| 8. Materiales y texturas | Bloques 11 y 12 |
| 9. Postproducción | Receta de color (Lightroom y FFmpeg) |
| 10. Plantilla de prompt maestro | Prompt maestro con marcadores (y, si hay, prompt de video) |
| 11. Prompt negativo | Prompt negativo |
| 12. Flexible | Columna «Flexible» del bloque 17 |
| 13. Checklist de verificación | Checklist de la receta |

Si la referencia es un video, añade al final de `ESTILO.md` una sección **«14. Gramática de video
(cámara y montaje)»**. Las demás secciones no cambian de número, así que la estructura sigue
siendo compatible.

## 3. Registro en el catálogo

Añade **una fila** a la tabla «Catálogo de estilos» de `estilos/SKILL.md` (ID, nombre corto,
resumen de una línea y enlace a la ficha). Es la única edición permitida en ese archivo, porque
así lo define su propio procedimiento. No cambies el resto del archivo. Si los disparadores de
la `description` deben cambiar, **pregunta antes**.

## 4. Al terminar

- Verifica que los enlaces de la fila nueva funcionan y que `ESTILO.md` tiene todas sus
  secciones.
- En un proyecto, registra el estilo en `analisis.json` → `style_output` y avisa a
  RuntimeVideosOq: la fase 02 (estilo) podrá seleccionarlo directamente.
- Sugiere probar el prompt maestro con el contenido de la referencia y con otro contenido, y
  comparar con el checklist.
