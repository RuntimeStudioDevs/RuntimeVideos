# RuntimeVideos

Sistema de producción audiovisual asistida por IA para Claude Code. Lleva una idea hasta un
paquete de generación validado (historia, estilo, referencias visuales y prompts de video) y
monta el video final a partir de los clips generados.

```
(REFERENCIA) → IDEA → HISTORIA → ESTILO → REFERENCIAS VISUALES → PROMPTS DE VIDEO → (clips en FinalClips/) → EDICIÓN → VALIDACIÓN
```

## Componentes

| Componente | Ruta | Función |
| --- | --- | --- |
| **RuntimeVideosOq** (skill) | `.claude/skills/runtimevideosoq/` | Orquestador central: crea y retoma proyectos, controla fases y dependencias, persiste el estado y valida |
| **RuntimeVideosOq** (agente) | `.claude/agents/runtimevideosoq.md` | Agente del proyecto que ejecuta la skill orquestadora |
| `analisis-visual` | `.claude/skills/analisis-visual/` | Fase 0 opcional: analiza al máximo detalle una imagen o video de referencia (contenido, cámara, luz, color, edición), entrega recetas para recrearlo y un prompt para Gemini u otra IA, y puede guardarlo como estilo nuevo |
| `desarrollo-historias` | `.claude/skills/desarrollo-historias/` | Convierte una idea en una historia completamente especificada mediante una entrevista creativa |
| `estilos` | `.claude/skills/estilos/` | Biblioteca de estilos visuales (por ahora `estilo_01`) |
| `generacion-prompts` | `.claude/skills/generacion-prompts/` | Hojas de referencia en grids de 24 celdas, prompts de imagen y prompts de video por clip con continuidad |
| `edicion-video` | `.claude/skills/edicion-video/` | Inventaría y analiza los clips de `FinalClips/`, analiza la música, planifica la edición y la ejecuta con FFmpeg o Concat; color, mezcla, previsualización y exportación final con control de calidad |

## Banco de skills de apoyo

[`banco-skills/`](banco-skills/README.md) reúne repositorios de terceros (edición y motion,
narrativa, contenido y retención, prompts de video e imagen) como **referencia de solo lectura**.
No son skills del proyecto y no se activan solas: el orquestador consulta
[`banco-skills/MAPA.md`](banco-skills/MAPA.md) antes de cada fase y pasa a cada skill las ideas
útiles. Los clones no se suben al repositorio (licencias de terceros); se descargan con:

```powershell
powershell -ExecutionPolicy Bypass -File banco-skills\sincronizar.ps1
```

## Uso

Abre este repositorio en Claude Code y escribe, por ejemplo:

- «Nuevo proyecto: quiero un video de Papá Noel en Medellín»
- «Lista mis proyectos»
- «Analiza esta imagen y sácale el estilo» / «Dame el prompt para que Gemini analice este video»
- «Continuemos el proyecto»
- «Ya dejé los clips en FinalClips, edita el video con esta canción»

Para usar el orquestador como agente principal de la sesión:

```
claude --agent runtimevideosoq
```

## Proyectos

Cada proyecto se guarda en `runtimeVideosProjects/rtvp_<slug>/`. Su estado está en
`project.json` y su panel legible en `README.md`. Los formatos se definen con JSON Schema
(Draft 2020-12) en `.claude/skills/runtimevideosoq/esquemas/`.

> RuntimeVideos prepara los prompts y la documentación y monta el video final. Las imágenes y
> los clips se generan fuera del sistema, con los modelos que elija el usuario, y se depositan en
> `runtimeVideosProjects/rtvp_<slug>/FinalClips/` como `fc_001.mp4`, `fc_002.mp4`… Los clips
> originales nunca se modifican.
>
> Herramientas para la edición (se detectan; no se instalan sin autorización): FFmpeg/FFprobe
> (imprescindible), y opcionalmente Concat, OpenCV, PySceneDetect, Librosa, Essentia,
> Whisper/faster-whisper, Demucs y yt-dlp.
