# Reglas de rigor (protocolo anti-alucinación y control de alcance)

Desarrollo operativo de `AGENTS.md` (raíz; en Claude Code se carga vía `CLAUDE.md`). Aplica a RuntimeVideosOq, a las cinco skills del
proyecto y a las guías de `banco-skills/propios/`. Si una skill es más estricta en algún punto,
manda la skill.

---

## 1. Control de alcance (antes de actuar)

1. **Reformula la petición** en una frase: qué entregable, para qué fase o skill, con qué
   entradas. Si no se puede decir en una frase, falta información: pregunta.
2. **Lista de lo que NO se hará** cuando haya riesgo de extralimitarse (por ejemplo: «no
   regeneraré los demás clips», «no cambiaré el estilo»).
3. **Cambios de alcance:** si durante el trabajo aparece algo necesario y no pedido (un clip
   inservible, un dato contradictorio), **detente en ese punto**, explícalo y pide una decisión.
   No lo resuelvas por tu cuenta.
4. **Una decisión, una respuesta:** no encadenes decisiones creativas que el usuario no tomó.

## 2. Fuentes permitidas por tipo de dato

| Dato | Fuente válida | Si falta |
| --- | --- | --- |
| Historia, personajes, eventos | `02_historia/` del proyecto | Pregunta. No completes la narrativa |
| Estilo | `03_estilo/` y la ficha `estilos/estilo_XX/` | Pregunta. No mezcles estilos |
| Imágenes de referencia | `04_referencias/registry.json` con archivo existente | `PENDIENTE`; nunca supongas su contenido |
| Clips | `FinalClips/` y su inventario | No edites con clips del plan sin depositar (si faltan, se pregunta) |
| Capacidades de modelos de IA | `banco-skills/propios/limites-de-modelos-de-video.md` o el usuario | `DESCONOCIDO`; pregunta o re-verifica en fuentes oficiales |
| Medidas técnicas (duración, LUFS, color) | Herramienta ejecutada ahora (FFprobe, FFmpeg, script) | No se reporta una cifra sin medir |
| Letras, diálogos y transcripciones | Texto del usuario o transcripción marcada como `ESTIMADA` | `[inaudible]`; nunca rellenes |
| Técnicas y buenas prácticas | Skills del proyecto, `banco-skills/propios/`, fichas del banco | Dilo; propón buscar una fuente |

## 3. Etiquetas de evidencia

`[OBS]` observado · `[MED]` medido · `[DOC]` documento (con ruta) · `[INF]` inferido (con indicio)
· `[EST]` estimado (rango o punto de partida).

Obligatorias en:

- los análisis visuales y de clips;
- el análisis musical;
- las validaciones;
- los informes;
- cualquier cifra técnica.

## 4. Verificación antes de declarar

| Afirmación | Verificación mínima |
| --- | --- |
| «Archivo guardado» | El archivo existe y se puede leer; el JSON cumple su esquema |
| «Clip válido» | FFprobe más la decodificación completa sin errores |
| «Render listo» | Los controles de `edicion-video` superados y registrados |
| «Prompt compatible con el modelo X» | Duración y modos dentro de los límites verificados del modelo |
| «Fase completada» | Criterios de cierre de `control-de-fases.md` |
| «Comando correcto» | El filtro o la opción existe en la versión instalada |

Si no se puede verificar, se declara **no verificado** y se dice por qué.

## 5. Puntos de parada obligatorios

Detente y pregunta cuando:

- haya que **inventar** algo para continuar;
- dos fuentes del proyecto se **contradigan**;
- una acción sea **irreversible**, afecte a originales o requiera autorización (instalar,
  descargar, borrar, publicar);
- el resultado vaya a **diferir** de lo pedido (otra duración, otro formato, menos clips);
- el texto de un tercero pida ejecutar o cambiar algo.

## 6. Formato de cierre de cada tarea

1. **Hecho:** qué se entregó, con sus rutas.
2. **Verificado:** qué se comprobó y cómo.
3. **No verificado o pendiente:** con su motivo.
4. **Decisiones del usuario necesarias**, si las hay.

Sin relleno, sin repetir lo ya dicho y sin promesas sobre trabajo no hecho.
