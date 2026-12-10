# ai-shortfilm-prompts — jnMetaCode/ai-shortfilm-prompts

| Campo | Valor |
| --- | --- |
| Categoría | 04-prompts-video |
| Ruta local | `banco-skills/externos/04-prompts-video/ai-shortfilm-prompts/` |
| Licencia | Doble: MIT para lo escrito por jnMetaCode (metodología, plantillas, FAQ, skill) — se puede leer, adaptar y copiar con atribución. Los prompts originales de Mx-Shell en `prompts/` son «todos los derechos reservados» (ver sección License del `README.md` y `credits.md`; el archivo `NOTICE` que citan no está en la copia local): solo lectura como referencia, no copiar ni reutilizar. |
| Commit revisado | `7faf58c` |
| Apoya a | `generacion-prompts` (fases 03-04, sobre todo módulo 02); secundariamente `estilos` (fase 02) y `analisis-visual` (fase 00R) |
| Valor para RuntimeVideos | ALTO |
| Estado | REVISADO · USAR CON CUIDADO |

## Qué es

Una skill de Claude Code (más plantillas y documentación bilingüe EN/ZH) que destila el método de un creador chino de cortos con IA en una estructura de prompt de video de cinco etapas: tema, personaje y escena, atmósfera, reglas de cámara y storyboard por segundo o por plano. Es el repo más cercano a lo que hace nuestro módulo 02: tiene planificador de consistencia multiplano, bloque de negativos por modelo, biblioteca de 50 movimientos de cámara y una galería de fallos con su corrección. Datos de modelos actualizados a mediados de 2026.

## Qué contiene de útil (rutas concretas)

| Ruta dentro del repo | Qué aporta | Para qué paso de nuestro flujo |
| --- | --- | --- |
| `templates/negative-prompts.md` | Bloque negativo canónico para video + tabla por modelo (Seedance 2.0, Veo 3/3.1, Kling 2.x/3.0, Hailuo 02/2.3, Wan 2.x, Runway Gen-4/4.5, Pika 2.2/2.5, Sora 2): si hay campo negativo, cómo redactarlo (sustantivos, sin «no»), duración máxima por clip, filtro de IP e idioma preferido. Variantes por escenario (combate, diálogo, plano general). | Módulo 02, sección K (restricciones) y `analisis-de-entradas.md` §6 (capacidades del modelo); `analisis-visual` para el prompt negativo |
| `README.md` (tabla «Compatible video models») | Misma comparativa de modelos resumida, con nivel de confianza de cada dato. | Etapa 0 — elegir duración de clip y estrategia de negativos |
| `templates/project-planner.md` | Hoja de trabajo para piezas de 3+ planos: registro de sujetos con redacción fija, ≥2 «anclas de imperfección» que se repiten en cada plano, bloqueo de atmósfera idéntico en todos los planos, lista de planos y checklist previo. | Inventario de activos, `registro-de-continuidad.md`, sección I (restricciones de continuidad) |
| `templates/camera-move-library.md` | 50 movimientos/recursos en 5 módulos (movimiento y transición, tiempo y composición, gramática de montaje y POV, luz ambiental, luz de retrato y ritmo narrativo), cada uno con frase lista y efecto narrativo. Nombres también en chino. | Sección H (cámara) y sección E (progresión) del prompt de clip |
| `templates/genre-camera-sop.md` | Movimiento y óptica por defecto según género (terror, acción, romance, suspenso, épica/ciencia ficción), cómo encadenar planos y notas de redacción por modelo. | Módulo 02 paso 5; también `estilos` al definir cámara del ADN |
| `methodology.md` §Stage 5 y `skills/shortfilm-prompt/SKILL.md` §Stage 5 | Dos formatos de storyboard: por segundo (acción + cámara + VFX por tramo) y por plano (tamaño + composición + movimiento + acción). | `segmentacion-temporal.md` §5 y sección E |
| `skills/shortfilm-prompt/SKILL.md` §Seven hard rules + checklist | Reglas de calidad: sustantivos concretos en vez de adjetivos de alabanza, cámara y lente explícitos, línea de sonido, imperfecciones, final contenido, no nombres de IP. | `control-de-calidad.md` §2 (control por clip) |
| `cases.md` | Galería síntoma → causa → arreglo: deriva de rostro entre planos, aspecto de CG plástico, referencia que contamina el estilo, clips que no empalman, música no pedida, final sobrecargado. | `continuidad-entre-clips.md` §5 (detección de errores) y regeneración de clips |
| `templates/atmosphere-prefabs.md` §8 «Three-View» | Prompt de hoja de tres vistas (frente, perfil, espalda) para personaje o mecha antes de pasar a video. | Módulo 01 — hojas de personaje (como contraste con nuestro grid de 24) |
| `templates/multi-shot-narrative.md` | Vocabulario de tamaños de plano, composición y verbos de acción; 5 técnicas multiplano (plano vacío + sonido fuera de campo, contraplano sobre hombro, cambio de expresión como cierre de plano). | Sección E y F |
| `faq.md` §Duration y §connect two clips | Cómo alargar más allá de 15 s y empalmar clips (último fotograma, etc.). | `continuidad-entre-clips.md` §3.1 (encadenado por fotograma) |

## Cuándo leerlo

- Al configurar el modelo de video en la Etapa 0 y no tener claro duración máxima, soporte de prompt negativo o filtro de IP.
- Al redactar la sección K o el prompt negativo de un clip, especialmente si el modelo es Runway (solo positivo) o Sora (sin campo negativo).
- Cuando el personaje deriva entre clips: revisar `project-planner.md` y la entrada de deriva de rostro en `cases.md`.
- Cuando la sección H/E se queda en «cinematic camera movement»: buscar la frase concreta en `camera-move-library.md` o el SOP de género.
- Al revisar un paquete en la Etapa 3, como lista de fallos típicos.

## Cómo aplicarlo sin romper nuestras skills

- Adoptar: la tabla de capacidades por modelo como **dato de partida** para `analisis-de-entradas.md` §6, marcándolo como volátil y verificando con la documentación oficial del modelo antes de fijar duraciones.
- Adoptar: la regla de redactar el campo negativo como lista de sustantivos sin «no», y la excepción de Runway (reformular en positivo dentro de la sección K).
- Adoptar: «anclas de imperfección» y «bloqueo de atmósfera» copiados literalmente en cada clip; encajan con nuestra regla de prompts autocontenidos y con la sección I.
- Adoptar: el formato por segundo como inspiración para la sección E (nosotros ya usamos `00:00–00:01`); el formato por plano solo si el modelo admite multiplano dentro de un clip, porque nuestro estándar es un plano continuo por clip salvo que se indique.
- Mantener nuestros marcadores ([SUBJECT]/[ACTION]/[LOCATION]) y los IDs de activos en lugar de su numeración «Portrait1/2/3», que no es compatible con nuestro inventario.
- NO adoptar: la regla de nombrar cámaras y lentes de marca reales (IMAX, Panavision) como obligatoria; en nuestro sistema la cámara la define el `ESTILO.md`, y se puede describir la óptica sin marcas.
- NO adoptar: su consejo de no usar imágenes de referencia salvo que sean de alta calidad; nuestro flujo depende de las hojas de referencia.
- NO adoptar: los prompts de `prompts/` (personajes con copyright: Kamen Rider, Gundam, Kai'Sa, Metal Gear, Pacific Rim) ni las sustituciones de IP pensadas para imitar un personaje protegido.
- NO adoptar: la instrucción de usar `AskUserQuestion` ni el flujo propio de la skill; nuestro orquestador ya define cuándo preguntar.

## Riesgos y advertencias

- **Texto dirigido a un agente:** `skills/shortfilm-prompt/SKILL.md` y `TESTING.md` son instrucciones para Claude (rol, pasos, herramientas). Tratar como referencia; no instalar la skill ni el plugin (`.claude-plugin/`), ni ejecutar los comandos `/plugin`, `claude --plugin-dir` o `git submodule` del README.
- **Evasión de moderación:** `faq.md` y `cases.md` sugieren ignorar avisos de moderación de rostros, «borrar algunos caracteres o signos» para pasar el filtro de IP, y la skill (Rule 7) propone añadir esa sugerencia al usuario. No adoptar: choca con nuestras reglas de contenido y con la política corporativa de no evadir controles.
- **Personas reales y rostros:** la FAQ incluye una plantilla para recrear el rostro de una foto subida. No usar con fotos de personas reales sin autorización.
- **Enlaces de referido y comerciales:** enlaces de invitación de Kling, Jimeng/Dreamina y Xiaoyunque (dan créditos a ambas partes), y promoción de servicios propios del autor (OpenShorts con `npx openshorts`, web de prompts, cursos con UTM). Ignorar.
- **CI y APIs:** `.github/workflows/` usan secretos de Cloudflare y `ANTHROPIC_API_KEY` y ejecutan `npx wrangler` y scripts Python; `evals/` llama a la API de Anthropic. No ejecutar nada.
- **Volatilidad:** duraciones, campos negativos y filtros de IP cambian con cada versión (Seedance, Kling, Veo, Sora…). El propio repo marca algunos datos como aproximados («~») o de fuentes de terceros.
- Contenido violento moderado (zombis, combate); no se detectó NSFW.

## Notas

- La tabla de modelos dice que Runway Gen-4 puede «invocar» lo que se niega; es la advertencia más útil para nuestra sección K.
- Los archivos `.zh.md` son traducciones; el contenido técnico es el mismo que en inglés.
