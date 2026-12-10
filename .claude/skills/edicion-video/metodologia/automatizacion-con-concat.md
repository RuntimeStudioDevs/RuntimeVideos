# Automatización con Concat

Concat ([repositorio jub0t/Concat](https://github.com/jub0t/Concat)) es un editor de video de
línea de tiempo. Según el repositorio, ofrece automatización (API JSON-RPC y servidor MCP) para
controlar proyectos y exportaciones. **Esta skill no presupone su interfaz**: la interfaz de
automatización puede cambiar entre versiones, así que siempre se consulta la documentación de
la versión instalada antes de usar un comando o método.

Concat y FFmpeg **no son excluyentes**. FFmpeg prepara, verifica y exporta de forma
reproducible; Concat sirve para montajes de línea de tiempo con varias pistas, keyframes,
títulos o rampas de velocidad, o cuando el usuario quiere abrir y retocar el proyecto en un
editor.

---

## 1. Detección

1. Busca si Concat está instalado: un ejecutable en el PATH, la carpeta de instalación que
   indique el usuario o un servidor MCP de Concat configurado en Claude Code (aparecería como
   herramientas MCP disponibles en la sesión).
2. Registra en `configuracion.json` → `tools`:
   - Si está disponible.
   - Su versión.
   - Su ruta.
   - Qué vía de automatización existe: `MCP`, `JSON_RPC`, `CLI` o `NONE`.
3. Si no está instalado: **no lo instales sin autorización.** Al pedirla, explica qué es, desde
   dónde se instalaría (el repositorio oficial) y que es software de terceros. Por política de
   la organización, confirma que su instalación está permitida en el equipo.
4. Si no se puede usar, sigue con FFmpeg ([edicion-con-ffmpeg.md](edicion-con-ffmpeg.md)) y
   declara qué funciones de línea de tiempo no estarán disponibles.

## 2. Consulta de la documentación

Antes de automatizar:

- Lee el README y la documentación de la API o MCP **de la versión instalada**: los archivos
  locales o el repositorio en la etiqueta de esa versión.
- Si hay servidor MCP, lista sus herramientas reales y sus parámetros. Usa solo los métodos que
  existan de verdad.
- Anota en `06_edicion/proyecto_concat/NOTAS_API.md` los métodos que vas a usar, con su firma
  y la fuente. Esto permite retomar y detectar cambios de versión.
- Si la documentación no aclara un comportamiento, prueba primero en un proyecto de prueba
  dentro de `06_edicion/trabajo/` antes de tocar el proyecto real.

## 3. Traducción de `timeline.json` a Concat

`timeline.json` es la fuente neutral. El procedimiento general, que se adapta a los métodos
reales, es este:

1. Crear el proyecto en `06_edicion/proyecto_concat/`, con la resolución, los FPS y la
   frecuencia de audio de `output`.
2. Importar los **intermedios normalizados** de `06_edicion/trabajo/` (no los originales de
   `FinalClips/`) y la música de `06_edicion/musica/`.
3. Crear las pistas según `tracks[]` (video, audio, títulos).
4. Colocar cada elemento con su entrada y salida de origen y su posición en la línea de tiempo.
5. Aplicar transiciones, keyframes de volumen y efectos tal como estén en la línea de tiempo.
6. Guardar el proyecto y anotar la ruta del archivo de proyecto.
7. Exportar la previsualización o el final a `06_edicion/renders/…`.

Después de cada operación, lee el estado del proyecto (si la API lo permite) y compáralo con
`timeline.json`. Registra las diferencias en `logs/concat.log`.

## 4. Verificación cruzada

Todo render de Concat pasa por las mismas comprobaciones que uno de FFmpeg:

- FFprobe.
- Decodificación completa.
- Duración.
- Sonoridad.
- Revisión visual (ver [control-de-calidad-y-exportacion.md](control-de-calidad-y-exportacion.md)).

## 5. Riesgos

- **Cambios de interfaz:** se mitigan con la consulta por versión (§2) y las notas de la API.
- **Diferencias de render** entre Concat y FFmpeg (color, sonoridad): se mitigan con la
  verificación cruzada.
- **Software de terceros:** solo con autorización. No envíes contenido del proyecto a servicios
  externos a través de él.
