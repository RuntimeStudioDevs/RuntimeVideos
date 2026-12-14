# Huecos del banco: estado de cobertura

Procesos del flujo de RuntimeVideos que el banco de terceros no cubría bien (revisión del
2026-12-09) y cómo quedan. Prioridad: 🔴 alta · 🟠 media · 🟢 baja. Estado: ✅ cubierto con guía
propia · 🟡 cubierto en parte (qué falta) · ⬜ abierto.

| # | Hueco | Prioridad | Estado | Guía o lo que falta |
| --- | --- | --- | --- | --- |
| 1 | Consistencia de personaje entre clips con hojas de referencia | 🔴 | 🟡 | [consistencia-entre-clips.md](propios/consistencia-entre-clips.md). Falta: el mecanismo exacto por modelo, que depende de [limites-de-modelos-de-video.md](propios/limites-de-modelos-de-video.md) |
| 2 | Límites oficiales de cada modelo de video | 🔴 | 🟡 | [limites-de-modelos-de-video.md](propios/limites-de-modelos-de-video.md). Los datos sin fuente oficial quedan en `DESCONOCIDO`; caducan a los 60 días |
| 3 | Encadenar clips por fotograma; audio nativo entre clips | 🔴 | ✅ | [consistencia-entre-clips.md](propios/consistencia-entre-clips.md) §5–7 |
| 4 | Hojas de locación y vehículo en varias vistas | 🟠 | ✅ | [hojas-de-locacion-vehiculo-y-personaje.md](propios/hojas-de-locacion-vehiculo-y-personaje.md) |
| 5 | Negativos de video y su paso a positivo | 🟠 | ✅ | [negativos-de-video.md](propios/negativos-de-video.md) (qué modelo tiene campo negativo: en límites) |
| 6 | Vocabulario de cámara en español | 🟢 | ✅ | [glosario-de-camara.md](propios/glosario-de-camara.md) |
| 7 | Subtítulos y letras temporizadas | 🔴 | ✅ | [subtitulos-y-letras.md](propios/subtitulos-y-letras.md). faster-whisper con el modelo `small` instalado en `.venv/` |
| 8 | Videoclip guiado por la letra y la estructura | 🔴 | ✅ | [videoclip-guiado-por-cancion.md](propios/videoclip-guiado-por-cancion.md) |
| 9 | Voz en off y TTS local | 🟠 | ✅ | [voz-en-off.md](propios/voz-en-off.md). Piper con la voz `es_MX-claude-high` instalado en `.venv/` |
| 10 | Diseño sonoro con recetas | 🟠 | 🟡 | [diseno-sonoro.md](propios/diseno-sonoro.md). Falta: una biblioteca de efectos con licencia libre aportada por ti |
| 11 | LUTs libres e igualación de color | 🟠 | ✅ | [color-luts-e-igualacion.md](propios/color-luts-e-igualacion.md). Biblioteca base de 7 LUTs `.cube` Apache-2.0 (`Trenchplanet/mogfield` vía `open-higgsfield-skills`) en `.claude/skills/edicion-video/assets/luts/` |
| 12 | Mejora local (interpolación, escalado, estabilización) | 🟠 | ✅ | [mejora-local-de-clips.md](propios/mejora-local-de-clips.md) con FFmpeg. Herramientas de IA (RIFE, Real-ESRGAN): solo con autorización |
| 13 | Exportar a editores profesionales | 🟢 | ✅ | [exportar-a-editores.md](propios/exportar-a-editores.md) (EDL). OTIO requiere instalar `opentimelineio` |
| 14 | Storyboard y desglose en clips | 🔴 | ✅ | [storyboard-y-desglose-en-clips.md](propios/storyboard-y-desglose-en-clips.md) |
| 15 | Estructuras de comercial | 🟠 | ✅ | [estructuras-de-comercial.md](propios/estructuras-de-comercial.md) |
| 16 | Historias en español y referencias latinoamericanas | 🟠 | 🟡 | [formatos-y-generos.md](propios/formatos-y-generos.md) §4 (reglas para preguntar y evitar estereotipos). Falta: material de referencia cultural que tú consideres fiable |
| 17 | Música y sonido narrativo | 🟠 | ✅ | [videoclip-guiado-por-cancion.md](propios/videoclip-guiado-por-cancion.md) §3–4 y [diseno-sonoro.md](propios/diseno-sonoro.md) |
| 18 | Hojas de personaje y vestuario con continuidad | 🟠 | ✅ | [hojas-de-locacion-vehiculo-y-personaje.md](propios/hojas-de-locacion-vehiculo-y-personaje.md) y [consistencia-entre-clips.md](propios/consistencia-entre-clips.md) §1–2 |
| 19 | Comedia visual sin diálogo | 🟢 | ✅ | [formatos-y-generos.md](propios/formatos-y-generos.md) §2 |
| 20 | Formato vertical frente a horizontal | 🟢 | ✅ | [formatos-y-generos.md](propios/formatos-y-generos.md) §1 |
| 21 | Animación infantil y estilos 3D/cartoon | 🟢 | ✅ | [formatos-y-generos.md](propios/formatos-y-generos.md) §3 |

> Las guías propias de los huecos 15, 16, 19, 20 y 21 se basan en convenciones generales del
> oficio, no en fuentes externas citadas. Son reglas para preguntar mejor y evitar errores, no
> datos verificables.

## Repositorios solicitados que no existen

- `brianacevedo2001-lab/Skill-Editor-IA`: 404 en GitHub. Si tienes el enlace correcto, pásamelo.
  Su tema (recortar silencios y tomas falsas) está cubierto en parte por el paso 3 de
  `edicion-video` y por `silencedetect` en [subtitulos-y-letras.md](propios/subtitulos-y-letras.md).
