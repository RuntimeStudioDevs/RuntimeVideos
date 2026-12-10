# remotion-skills — remotion-dev/skills

| Campo | Valor |
| --- | --- |
| Categoría | 01-edicion-y-motion |
| Ruta local | `banco-skills/externos/01-edicion-y-motion/remotion-skills/` |
| Licencia | Sin archivo de licencia: todos los derechos reservados. Solo lectura como referencia; no copiar ni adaptar texto. Además, Remotion como software exige licencia de empresa en ciertos casos. |
| Commit revisado | `95b307d` |
| Apoya a | `edicion-video` (fase 05) |
| Valor para RuntimeVideos | BAJO |
| Estado | REVISADO · APTO COMO REFERENCIA (solo lectura) |

## Qué es

Las skills oficiales de Remotion: un enrutador (`remotion-best-practices`) que carga
referencias sobre cómo escribir composiciones React, subtítulos, audio, transiciones, mapas,
render y licencias. Casi todo asume que el video se construye en React y se renderiza con
Remotion, así que el valor para nosotros está en unas pocas notas técnicas independientes del
framework.

## Qué contiene de útil (rutas concretas)

| Ruta dentro del repo | Qué aporta | Para qué paso de nuestro flujo |
| --- | --- | --- |
| `skills/remotion-best-practices/remotion-markup/silence-detection.md` | Detección de silencios adaptativa: medir loudness con `loudnorm` (EBU R128) y usar su umbral de puerta como ruido en `silencedetect`. | Paso 4 (análisis del audio de los clips) y recortes de silencios. |
| `skills/remotion-best-practices/remotion-render/opentimeline.md` | Exportar una edición a OpenTimelineIO para terminarla en DaVinci o Premiere; qué elementos son clips nativos y cuáles deben renderizarse como respaldo. | Hueco: entregar una línea de tiempo editable además del MP4 (paso 8). |
| `skills/remotion-best-practices/remotion-captions/` (`transcribe-captions.md`, `import-srt-captions.md`, `display-captions.md`) | Flujo transcribir → SRT → mostrar subtítulos por página/palabra. | Hueco: subtítulos (solo el concepto). |
| `skills/remotion-best-practices/remotion-markup/color-correction.md`, `light-leaks.md`, `transitions.md` | Ideas de corrección de color, fugas de luz y transiciones. | Paso 5-6, como catálogo de ideas. |
| `skills/remotion-best-practices/remotion-markup/audio-visualization.md`, `sfx.md`, `audio.md` | Visualización de audio, efectos de sonido y manejo de pistas. | Paso 4-6, conceptos. |
| `skills/remotion-best-practices/SKILL.md` | Regla útil: si el usuario cambió algo fuera de la conversación, no sobrescribirlo y preguntar. | Buen principio para `runtimevideosoq` al retomar proyectos. |

## Cuándo leerlo

- Cuando el usuario pida una línea de tiempo editable para DaVinci Resolve o Premiere en lugar
  de (o además de) un MP4 cerrado.
- Al detectar y recortar silencios en clips con audio original.
- Si algún día se decide renderizar títulos o gráficos con Remotion (decisión de proyecto,
  no implícita).

## Cómo aplicarlo sin romper nuestras skills

- Tomar solo **conceptos** (OTIO como formato de intercambio; umbral de silencio derivado de
  la medición de loudness) y escribirlos desde cero en nuestra metodología.
- **No** adoptar React/Remotion como motor: nuestras skills montan con FFmpeg/Concat.
- **No** usar `npx remotion …` ni las rutas `public/` del proyecto Remotion.
- **No** copiar texto: el repo no tiene licencia.

## Riesgos y advertencias

- **Sin licencia** en el repo: todos los derechos reservados.
- **Compra de licencias por agente**: `remotion-license/REFERENCE.md` describe cómo el agente
  puede iniciar un checkout de pago y aceptar términos vía el MCP de Remotion tras el
  consentimiento del usuario. Cualquier compra debe hacerla el usuario.
- **Instalación**: el README propone `npx remotion skills add`, `npx skills add …` y
  `gh skill install …`. No ejecutar.
- **Red**: varias referencias remiten a documentación en remotion.dev.
- El enrutador se activa con cualquier pedido de «crear un video», lo que chocaría con nuestras
  skills si se instalara.
- No se encontró texto de inyección hostil; solo instrucciones operativas normales.

## Notas

- La comparativa de awesome-claude-video-skills indica que estas skills renderizan de forma
  fiable pero con un look por defecto; su fuerte es la corrección técnica de Remotion, no la
  dirección artística.
