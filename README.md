# RuntimeVideos

Sistema de producción audiovisual asistida por IA para Claude Code. Lleva una idea hasta un
paquete de generación validado: historia, estilo, referencias visuales y prompts de video.

```
IDEA → HISTORIA → ESTILO → REFERENCIAS VISUALES → PROMPTS DE VIDEO → VALIDACIÓN
```

## Componentes

| Componente | Ruta | Función |
| --- | --- | --- |
| **RuntimeVideosOq** (skill) | `.claude/skills/runtimevideosoq/` | Orquestador central: crea y retoma proyectos, controla fases y dependencias, persiste el estado y valida |
| **RuntimeVideosOq** (agente) | `.claude/agents/runtimevideosoq.md` | Agente del proyecto que ejecuta la skill orquestadora |
| `desarrollo-historias` | `.claude/skills/desarrollo-historias/` | Convierte una idea en una historia completamente especificada mediante una entrevista creativa |
| `estilos` | `.claude/skills/estilos/` | Biblioteca de estilos visuales (por ahora `estilo_01`) |
| `generacion-prompts` | `.claude/skills/generacion-prompts/` | Hojas de referencia en grids de 24 celdas, prompts de imagen y prompts de video por clip con continuidad |

## Uso

Abre este repositorio en Claude Code y escribe, por ejemplo:

- «Nuevo proyecto: quiero un video de Papá Noel en Medellín»
- «Lista mis proyectos»
- «Continuemos el proyecto»

Para usar el orquestador como agente principal de la sesión:

```
claude --agent runtimevideosoq
```

## Proyectos

Cada proyecto se guarda en `runtimeVideosProjects/rtvp_<slug>/`. Su estado está en
`project.json` y su panel legible en `README.md`. Los formatos se definen con JSON Schema
(Draft 2020-12) en `.claude/skills/runtimevideosoq/esquemas/`.

> RuntimeVideos prepara los prompts y la documentación. Las imágenes y los videos se generan
> fuera del sistema, con los modelos que elija el usuario.
