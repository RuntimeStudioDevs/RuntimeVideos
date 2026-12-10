# Consistencia de personajes y continuidad entre clips

> Huecos 1, 3 y 18 · Apoya a: `generacion-prompts` módulo 02 (fase 04) y `edicion-video` (fase 05)
> · Complementa, no sustituye, `generacion-prompts/metodologia/continuidad-entre-clips.md`.

## Alcance

- **Cubre:**
  - mantener la identidad de personajes, vehículos y objetos en todos los clips;
  - usar las hojas de referencia (grids) en el modelo;
  - encadenar clips por fotograma;
  - tratar el audio nativo entre clips.
- **No cubre:** escribir la historia, decidir el estilo ni elegir el modelo (eso lo decide el
  usuario).

## Entradas obligatorias (si falta alguna → PARAR y pedirla)

1. `02_historia/ficha_especificaciones.json`: especificación canónica de cada entidad.
2. `04_referencias/registry.json`: referencias con su archivo existente.
3. `05_videos/configuracion.json`: modelo, duración de clip y modos disponibles.
4. Los límites del modelo, en [limites-de-modelos-de-video.md](limites-de-modelos-de-video.md).
   Si el modelo no figura o su dato está en `DESCONOCIDO`, no se supone el mecanismo de
   referencias: se pregunta al usuario.

## Procedimiento

1. **Bloque de identidad por entidad.** Para cada personaje, vehículo u objeto recurrente,
   redacta una vez una descripción canónica en inglés de 25–60 palabras: rasgos invariables,
   vestuario prenda por prenda, colores con su nombre y marcas físicas.
   - Se pega **literalmente igual** en la sección D de cada clip donde aparezca, sin sinónimos ni
     reordenaciones.
   - Se guarda en `05_videos/plan_clips.json` como texto de referencia de la entidad.
2. **Anclas de imperfección.** Para cada personaje, define 2 detalles pequeños y visibles (por
   ejemplo, una mancha en la manga izquierda o un botón suelto) y repítelos en todos sus clips.
   Ayudan al modelo y a la revisión a detectar la deriva de identidad.
   - Solo se usan detalles que existan en la ficha o que el usuario apruebe. **No se inventan
     rasgos nuevos.**
3. **Referencias por clip.**
   - Adjunta solo las referencias de las entidades **visibles** en ese clip, sin superar el máximo
     de imágenes del modelo.
   - Si hay que elegir, la prioridad es: personaje principal, entidad con más riesgo de deriva y
     locación.
   - Anota en las notas del clip las referencias que se omitieron y por qué.
4. **Grid frente a recorte.**
   - Si el modelo acepta varias imágenes de referencia, entrega recortes de las celdas relevantes
     (vista frontal y tres cuartos del personaje) en lugar del grid completo de 24 celdas. Los
     recortes se hacen del archivo registrado, nunca se generan de nuevo.
   - Si solo acepta una imagen, usa la celda más representativa.
   - Indica en la sección C qué celda y qué vista se usa.
5. **Encadenado por fotograma** (solo si el modelo admite primer fotograma y el usuario lo
   aprueba): extrae el último fotograma del clip N ya generado.

   ```
   ffmpeg -v error -sseof -0.05 -i "FinalClips/fc_00N.mp4" -frames:v 1 "05_videos/encadenado/clip_00N_last.png"
   ```

   - Ese fotograma es el inicio de N+1.
   - El prompt de N+1 sigue siendo completo (sección D íntegra): el fotograma no sustituye el
     texto.
   - **Riesgo:** los errores del clip N se propagan. Revisa el fotograma antes de usarlo.
6. **Estado de continuidad.** Tras generar cada clip, el usuario confirma si su final coincide
   con la sección J.
   - Si no coincide, el estado real se registra en `05_videos/continuidad.json` como desviación,
     y el clip N+1 se ajusta **o** el clip N se regenera. Lo decide el usuario.
7. **Audio nativo entre clips.**
   - Si el modelo genera audio, cada clip trae su propio ambiente y nivel.
   - Por defecto se pide **solo ambiente**, sin música, para que `edicion-video` pueda poner una
     banda sonora continua.
   - Los diálogos solo existen si la historia los tiene.

## Reglas duras

- NUNCA cambies el bloque de identidad entre clips. Si hay que corregirlo, se corrige en todos
  los clips y se versiona.
- NUNCA describas una entidad de forma distinta a su ficha para «mejorar» el resultado.
- NUNCA adjuntes referencias de entidades que no aparecen en el clip: contaminan el resultado.
- NUNCA afirmes que un modelo admite un modo (primer o último fotograma, referencias múltiples)
  sin el dato verificado.
- SIEMPRE: una acción principal por clip y las mismas condiciones de luz y clima dentro de una
  escena continua.

## Verificación (cada clip)

| Control | PASS si |
| --- | --- |
| Identidad | El bloque de identidad es idéntico, carácter por carácter, al canónico |
| Referencias | Solo entidades visibles; número ≤ máximo del modelo; omisiones anotadas |
| Traspaso | Sección D del clip N+1 = sección J del clip N más la transición (campo por campo) |
| Modo de encadenado | Usado solo con el modo verificado y la aprobación del usuario |
| Audio | La instrucción de audio coincide con lo decidido (ambiente, sin música) |

## Salida

Sin archivos nuevos propios: el resultado vive en los archivos de `generacion-prompts`
(`plan_clips.json`, `prompts/clip_###.md` y `continuidad.json`). Los fotogramas de encadenado
van a `05_videos/encadenado/`.
