# Límites de modelos de video (verificado)

> **Fecha de verificación:** 2026-12-09 (todas las fuentes se consultaron ese día salvo que se indique otra fecha).
> **Regla:** datos volátiles; revalidar si tienen más de 60 días; lo no verificado es DESCONOCIDO.
> Solo se usaron fuentes oficiales (documentación de API, centros de ayuda, páginas de producto y blogs de cada fabricante). Cuando un dato proviene de la documentación oficial de **otra** plataforma que revende el modelo (p. ej. la API de Runway), se marca como "vía Runway API".

## Cómo usar este documento

- Consúltalo **antes** de configurar el módulo 02 de `generacion-prompts` (configuración de video): duración, formato 9:16, referencias, primer/último fotograma, audio y negativos.
- **Nunca** asumas un valor que no esté aquí. Si una celda dice DESCONOCIDO, no la rellenes de memoria: pregunta al usuario o re-verifica en la fuente oficial.
- Si el usuario nombra un modelo que no aparece, o una versión más nueva que la listada, pregunta al usuario o re-verifica antes de configurar nada.
- Distingue app y API: muchos límites solo están documentados para la API.
- Si el documento tiene más de 60 días (ver fecha arriba), trata todos los valores como pendientes de revalidar.

## Tabla resumen

| Modelo (versión vigente) | Duración máx/clip | 9:16 | Refs de imagen | Primer/último fotograma | Negativo (campo) | Audio nativo | Multi-shot / timestamps |
|---|---|---|---|---|---|---|---|
| Google Gemini Omni Flash (`gemini-omni-1.2-flash`) [G1][G2] | 15 s (3–15 s) | Sí | Hasta 6 (máx. 3 por personaje, 2 personajes) | Sí (interpolación 3–10 s) | No (escribirlo en el prompt) | Sí | Sí: multi-shot por defecto; timecodes tipo `[0-5s]` |
| Google Veo 3.1 GA (`veo-3.1-generate-001`, Vertex AI) [G3][G4] | 8 s (4/6/8) | Sí [G4: Gemini API] | Hasta 3 (tipo `asset`; fuerza 8 s) | Sí (`lastFrame`) | Sí (`negativePrompt`, Vertex) | Sí | No documentado ("multi-video prompting" no soportado en Gemini API) |
| Kling 4.0 (`kling-4.0`) [K1][K2][K3] | 30 s (3–30 s) | Sí | Hasta 10 imágenes + hasta 7 elements (≤15 activos en total) | Sí (+ hasta 10 keyframes) | No documentado | Sí (estéreo, lip sync) | Sí: multi-shot por defecto; segmentos con tiempo ("0–5s") |
| OpenAI Sora 2 / 2 Pro [O1] | **No vigente**: API cerrada el 2026-09-24 | — | — | — | — | — | — |
| Runway Gen-4.5 (`gen4.5`) [R1] | 10 s (2–10 s) | Sí (720:1280) | No (API: solo imagen de primer fotograma) | Solo primer fotograma | No existe campo en API | API: sin parámetro de audio; app: DESCONOCIDO | DESCONOCIDO |
| ByteDance Seedance 2.5 (`dreamina-seedance-2-5-260628`) [S1][S2] | 30 s (4–30 s o `-1`) | Sí | Hasta 30 imágenes (+10 videos, +10 audios) | Sí (`first_frame`/`last_frame`) | No (restricciones negativas solo para subtítulos/audio en prompt) | Sí | Sí: timestamps en segundos enteros |
| MiniMax H3 (`MiniMax-H3`, familia Hailuo) [M1][M2] | 15 s (4–15 s) | Sí | Hasta 9 (+3 videos, +3 audios) | Sí | DESCONOCIDO | Sí (`generate_audio`, por defecto true) | DESCONOCIDO |
| Alibaba Wan 3.0 (`wan3.0-video`, preview) [W1][W2] | 30 s (2–30 s o `-1`) | Sí | Hasta 10 | Sí | No documentado | Sí (diálogo, SFX, música) | Sí: timestamps "(0:00 - 0:03)", 4–6 s por plano |
| Luma Ray3.2 (`ray-3.2`) [L1][L2] | 10 s (5 o 10 s) | Sí | No (no hay referencia de personaje documentada) | Sí (`start_frame`/`end_frame`; keyframes) | No mencionado | **No** (text2video/image2video) | DESCONOCIDO |
| Pika 2.5 / Pika H3 Flex [P1][P2] | DESCONOCIDO (H3 Flex: clips 5–15 s) | DESCONOCIDO | DESCONOCIDO | Pikaframes: 2–5 imágenes | DESCONOCIDO | H3 Flex: sí; 2.5: DESCONOCIDO | Video Studio: multi-shot hasta 30 s "con modelos compatibles" |
| Lightricks LTX-2.5 (`ltx-2-5-fast` / `ltx-2-5-pro`) [LX1][LX2] | Fast: hasta 20 s (típ. 5–20 s); Pro: ~10 s | DESCONOCIDO (por `resolution`, p. ej. `1920x1080`) | Imagen inicial (`image_uri`); multi-ref: DESCONOCIDO | Imagen inicial (`image-to-video`); último fotograma: DESCONOCIDO en API v2 | DESCONOCIDO | Sí (sincronizado nativo) | Fast: multi-shot reportado; sintaxis exacta: DESCONOCIDO |

## Detalle por modelo

### 1. Google — Gemini Omni Flash y Veo 3.1

| Punto | Gemini Omni Flash (Gemini API) | Veo 3.1 (Vertex AI / Gemini API) |
|---|---|---|
| 1. Versión y acceso | `gemini-omni-1.2-flash` (estable, actualizado nov-2026). `gemini-omni-1.1-flash` se redirige a 1.2 desde el 2026-12-03; `gemini-omni-flash-preview` cerrado [G1][G2]. Acceso: Gemini API (endpoint Interactions) y Vertex AI [G3]. | Gemini API: Veo 3.1 Preview (`veo-3.1-generate-preview`, `-fast-`, `-lite-`) **cerrado el 2026-10-22**; la doc indica migrar a Omni Flash o a los modelos GA [G4]. Vertex AI: `veo-3.1-generate-001`, `veo-3.1-fast-generate-001` [G3]. App (Gemini app / Flow): DESCONOCIDO (no oficial). |
| 2. Duración y extensión | 3–15 s, enteros; por defecto 10 s. Extensión: 3–10 s por turno, máx. 30 s en total; solo al final del clip; usa los últimos 10 s como contexto [G1][G2]. | 4, 6, 8 s; 8 s obligatorio para 1080p/4k, referencias y extensión [G4]. Con imágenes de sujeto `veo-3.1-generate-001` solo devuelve 8 s [G3]. Extensión (doc Gemini API, modelos preview ya cerrados): +7 s por paso, hasta 20 veces, total ≤148 s [G4]; para GA en Vertex: DESCONOCIDO. |
| 3. Resolución y formato | 360p, 720p (defecto), 1080p y 4K (reescalados); 24 fps; 16:9 y 9:16 [G1][G2]. | 720p, 1080p, 4k; 16:9 y 9:16; 24 fps [G4]. |
| 4. Modos de entrada | Texto; imagen→video (1 imagen); primer+último fotograma; referencias de sujeto (hasta 6 imágenes); hasta 3 videos de referencia (≤3 s c/u; 1 si la salida dura 11–15 s); edición de video subido ≤15 s [G1]. | Texto; imagen inicial; `lastFrame` (con `image`); `referenceImages` hasta 3 tipo `asset` [G3][G4]. Estilo como tipo de referencia: DESCONOCIDO. |
| 5. Consistencia de personaje | Hasta 6 imágenes de referencia, máx. 3 por personaje, máx. 2 personajes. En extensiones, los personajes fuera de los últimos 10 s deben volver a nombrarse o pasarse como referencia [G1]. | Hasta 3 imágenes de **un solo** sujeto (persona, personaje o producto) [G3][G4]. |
| 6. Negativo | Sin campo; escribir "Do not…" en el prompt [G1]. | `negativePrompt` en Vertex AI [G3]. Gemini API: no mencionado [G4]. |
| 7. Audio nativo | Sí, audio sincronizado; no se admiten entradas de audio ni edición de voz [G1]. | Sí, siempre activo; diálogo entre comillas, SFX y ambiente [G4]. |
| 8. Límite de prompt | Tokens de entrada del modelo: 131 072 [G2]. Límite específico de prompt: DESCONOCIDO. | 1 024 tokens (Veo 3.1, Gemini API) [G4]. |
| 9. Multi-shot / timestamps | Sí. Por defecto crea varios planos; pedir "single continuous shot" para uno solo. Admite timecodes `[0-5s]`, `[5-10s]` [G1]. | No documentado; la doc Gemini API dice que el "multi-video prompting" no está soportado [G4]. |
| 10. Política | No se admite subir/editar imágenes de "ciertas personas reconocibles"; menores no admitidos en EEE/CH/UK; SynthID [G1]. | `personGeneration`: imagen→video y referencias solo `allow_adult`; en UE/UK/CH/MENA solo `allow_adult`; SynthID [G4]. |

Fuentes:
- [G1] https://aistudio.google.com/docs/omni (redirigido desde https://ai.google.dev/gemini-api/docs/omni) — consultado 2026-12-09
- [G2] https://aistudio.google.com/docs/models/gemini-omni-flash — consultado 2026-12-09
- [G3] https://docs.cloud.google.com/vertex-ai/generative-ai/docs/video/use-reference-images-to-guide-video-generation — consultado 2026-12-09
- [G4] https://aistudio.google.com/docs/veo (redirigido desde https://ai.google.dev/gemini-api/docs/veo) — consultado 2026-12-09

### 2. Kuaishou — Kling 4.0

| Punto | Valor |
|---|---|
| 1. Versión y acceso | Kling 4.0 (`kling-4.0`) y Kling 4.0 Flash (`kling-4.0-flash`); siguen en el mapa: Kling 3.0 / 3.0 Omni / 3.0 Turbo, O1, 2.6, 2.5 Turbo [K2]. App (Creative Studio) y API [K1][K2]. La guía de usuario aclara que las funciones quedan "sujetas a la interfaz real del producto" [K1]. |
| 2. Duración y extensión | 4.0: 3–30 s en pasos de 1 s (defecto 10 s); Flash: 3–20 s [K1][K3]. Extensión: "coming soon", hasta 2 min en total anunciado [K1][K3]. |
| 3. Resolución y formato | 4.0: 720p, 1080p, 4K (HDR solo 1080p/4K); Flash: solo 720p. Formatos (API Omni): 21:9, 16:9, 9:16, 1:1, 4:3, 3:4, adaptive. En Image-to-Video no se elige formato (lo fija el primer fotograma) [K1][K2][K3]. |
| 4. Modos de entrada | Texto; imagen; primer fotograma; primer+último; hasta 10 keyframes en cualquier instante (solo 4.0, no Flash); Omni Reference: hasta 10 imágenes (≤30 MB), 5 videos (3–30 s, ≤30 s en total), 3 perfiles de voz, 7 elements (máx. 3 de video); ≤15 activos en total; edición de video [K1][K3]. Keyframes y activos de referencia no se mezclan [K1]. |
| 5. Consistencia de personaje | "Elements": por imagen = 1 imagen frontal + 1–3 imágenes adicionales (otros ángulos o primeros planos), JPG/PNG ≤10 MB, ≥300 px, proporción 1:2.5–2.5:1; por video = 1 clip 3–8 s, 1080p, 16:9 o 9:16, ≤200 MB, solo figuras humanoides realistas [K4]. Nombrar cada activo y asignarle un rol en el prompt (`@Image1`…) [K1]. |
| 6. Negativo | No hay campo documentado para 4.0; la guía desaconseja instrucciones negativas salvo "sin subtítulos" / "sin música de fondo" [K1][K3]. |
| 7. Audio nativo | Sí: estéreo, lip sync, diálogo entre comillas, SFX, ambiente y música; 9 idiomas (incl. español) [K1]. Flash sin voz de referencia [K2]. |
| 8. Límite de prompt | < 8 000 tokens [K1][K3]. |
| 9. Multi-shot / timestamps | Sí: división automática de planos activada por defecto; segmentos con tiempo ("0–5s") y cortes duros. Máximo de planos: DESCONOCIDO [K1][K3]. |
| 10. Política | DESCONOCIDO (no oficial en las páginas consultadas). |

Fuentes:
- [K1] https://kling.ai/quickstart/kling-4-model-user-guide (guía fechada 2026-11-04) — consultado 2026-12-09
- [K2] https://kling.ai/document-api/guides/capability-map/video.md (actualizado 2026-10-20) — consultado 2026-12-09
- [K3] https://kling.ai/document-api/api/usage-guide/kling-4-0.md — consultado 2026-12-09
- [K4] https://kling.ai/document-api/api/video/4-0/elements.md — consultado 2026-12-09

### 3. OpenAI — Sora (no vigente)

| Punto | Valor |
|---|---|
| 1. Versión y acceso | `sora-2` y `sora-2-pro`. **La API de video y los modelos Sora 2 se cerraron el 2026-09-24**; "no hay API de reemplazo uno a uno"; la guía queda solo como referencia histórica [O1]. App Sora: cierre anunciado en marzo de 2026 según prensa; confirmación en fuente oficial: DESCONOCIDO (no oficial). |
| 2–10 | No aplica: **no usar Sora para producción**. Valores históricos en [O1] (p. ej. extensiones de hasta 20 s, máx. 120 s; imágenes con caras humanas rechazadas; personas reales y personajes con copyright no permitidos). |

Fuentes:
- [O1] https://developers.openai.com/api/docs/guides/video-generation — consultado 2026-12-09

### 4. Runway — Gen-4.5

| Punto | Valor |
|---|---|
| 1. Versión y acceso | `gen4.5` (último modelo propio de generación en la API); también `gen4_turbo`; edición: `aleph2` (video a video) [R1]. App: DESCONOCIDO (el centro de ayuda devolvió 403). No aparece ningún "Gen-5" en la API [R1]. |
| 2. Duración y extensión | 2–10 s (entero, obligatorio) [R1]. Extensión: DESCONOCIDO. |
| 3. Resolución y formato | Imagen→video: 1280:720, 720:1280, 1104:832, 960:960, 832:1104, 1584:672. Texto→video: 1280:720 o 720:1280 [R1]. |
| 4. Modos de entrada | Texto→video; imagen→video con `promptImage` solo en posición `first` [R1]. Último fotograma, imágenes de referencia y video de referencia: no en `gen4.5` [R1]. `aleph2` edita videos ≤30 s con 1–5 keyframes [R1]. |
| 5. Consistencia de personaje | Sin mecanismo documentado para video en `gen4.5`. Las `referenceImages` (1–3, con `tag`) existen solo en los modelos de **imagen** `gen4_image` / `gen4_image_turbo` [R1]. |
| 6. Negativo | No hay campo en `gen4.5` [R1]. |
| 7. Audio nativo | API: sin parámetro de audio para `gen4.5` [R1]. App: DESCONOCIDO (no oficial). |
| 8. Límite de prompt | `promptText` máx. 1 000 caracteres [R1]. |
| 9. Multi-shot / timestamps | DESCONOCIDO. |
| 10. Política | DESCONOCIDO (no oficial). |

Fuentes:
- [R1] https://docs.dev.runwayml.com/api/ — consultado 2026-12-09 (runway.com y help.runwayml.com no fueron accesibles: DNS / 403)

### 5. ByteDance — Seedance 2.5

| Punto | Valor |
|---|---|
| 1. Versión y acceso | `dreamina-seedance-2-5-260628` y `dreamina-seedance-2-5-flash-261115` en BytePlus ModelArk (API) [S1]. App (Dreamina/CapCut): DESCONOCIDO (no oficial). |
| 2. Duración y extensión | 4–30 s o `-1` (el modelo elige) [S1]. Extensión: sí, con `reference_video` + `omni_reference_task_type: extend`; máximo total: DESCONOCIDO [S1]. |
| 3. Resolución y formato | 2.5: 480p, 720p, 1080p (10 bits), 4K (10 bits); Flash: 480p y 720p. Formatos: 21:9, 16:9, 4:3, 1:1, 3:4, 9:16, adaptive. Primer fotograma, edición y extensión exigen `adaptive` [S1]. |
| 4. Modos de entrada | Texto; primer fotograma; primer+último fotograma; referencia (≥1 imagen, video o audio); edición de video (4–30 s); extensión. 2.5: hasta 30 imágenes, 10 videos, 10 audios (50 en total); Flash: 10/5/5. Audio+video de referencia ≤30 s en total [S1]. Combinar fotogramas con referencias: DESCONOCIDO [S1]. |
| 5. Consistencia de personaje | Imágenes de sujeto como `reference_image`, vinculadas en el prompt por orden ("Image 1 is the protagonist"); 1–5 sujetos: vista única o multivista; más de 5: vista única o vistas en imágenes separadas; 1–8 sujetos recomendados (9–12 posible, menos estable); fondos como imágenes de escena separadas [S2]. |
| 6. Negativo | Sin campo; la guía recomienda descripciones positivas; restricciones negativas solo para subtítulos y audio ("No BGM"), sin garantía [S2]. |
| 7. Audio nativo | Sí (`generate_audio`); diálogo en 11 idiomas; voces, música y SFX [S1][S2]. |
| 8. Límite de prompt | DESCONOCIDO (no oficial en BytePlus). Vía Runway API (`seedance2_5`): máx. 15 000 caracteres [R1]. |
| 9. Multi-shot / timestamps | Sí: timestamps en segundos enteros (por punto, relativos o por intervalo); intervalos mínimos de 1 s, sin huecos [S2]. |
| 10. Política | DESCONOCIDO (no oficial). |

Fuentes:
- [S1] https://docs.byteplus.com/docs/en/modelark/seedance-2-5.md — consultado 2026-12-09
- [S2] https://docs.byteplus.com/docs/en/modelark/seedance-2-5-prompt-guide.md — consultado 2026-12-09
- [R1] (ver Runway)

### 6. MiniMax — H3 (familia Hailuo)

| Punto | Valor |
|---|---|
| 1. Versión y acceso | `MiniMax-H3`, `-Highspeed`, `-Lite`, `-Max`, `-Max-Turbo`, `-MG`, `-NC` en la API de MiniMax [M1]. Lanzado 2026-07-31 [M2]. App Hailuo: DESCONOCIDO (no oficial). |
| 2. Duración y extensión | H3/Highspeed/Lite/MG/NC: 4–15 s; Max/Max-Turbo: 5–15 s [M1]. Extensión: DESCONOCIDO. |
| 3. Resolución y formato | H3: 480P, 768P, 2K; Highspeed/Lite/Max/Max-Turbo/NC: 480P, 768P; MG: 768P, 2K. Formatos: adaptive, 21:9, 16:9, 4:3, 1:1, 3:4, 9:16 (texto→video exige uno concreto; imagen→video siempre adaptive) [M1]. |
| 4. Modos de entrada | Texto; `first_frame` (1); `last_frame` (1); `reference_image` hasta 9; `reference_video` hasta 3 (2–15 s, ≤15 s en total); `reference_audio` hasta 3 (≤15 s en total). Imagen→video y referencia no se combinan [M1]. |
| 5. Consistencia de personaje | Imágenes de referencia (hasta 9): JPG/PNG/WEBP/HEIC, ≤30 MB, 256–5760 px por lado, proporción 0.4–2.5 [M1]. Recomendaciones de vistas/fondo: DESCONOCIDO. |
| 6. Negativo | DESCONOCIDO (no mencionado). |
| 7. Audio nativo | Sí, `generate_audio` (por defecto true) [M1]; voz, SFX y música en estéreo [M2]. |
| 8. Límite de prompt | 7 000 caracteres por elemento de texto [M1]. |
| 9. Multi-shot / timestamps | DESCONOCIDO (el blog menciona "native multi-shot modeling" como tarea de entrenamiento, sin control documentado) [M2]. |
| 10. Política | DESCONOCIDO (no oficial). |

Fuentes:
- [M1] https://platform.minimax.io/docs/api-reference/video-generation-v2-create — consultado 2026-12-09
- [M2] https://www.minimax.io/blog/minimax-h3 — consultado 2026-12-09
- (complementaria) https://www.minimax.io/h3-family — consultado 2026-12-09

### 7. Alibaba — Wan 3.0

| Punto | Valor |
|---|---|
| 1. Versión y acceso | `wan3.0-video` y `wan3.0-video-prime`, en **preview**, Alibaba Cloud Model Studio (API) [W1][W2]. App: DESCONOCIDO. |
| 2. Duración y extensión | 2–30 s o `-1` (defecto 5 s). Con video de entrada, entrada + salida ≤30 s. Extensión hacia atrás, hacia delante o en ambos sentidos con `reference_video` + palabras clave ("extend") [W1][W2]. |
| 3. Resolución y formato | 480P, 720P, 1080P (defecto); adaptive, 21:9, 16:9, 4:3, 1:1, 3:4, 9:16; 30 fps [W1][W2]. |
| 4. Modos de entrada | Texto; `first_frame`; `first_frame` + `last_frame`; `reference_image` hasta 10 (≤20 MB); `reference_video` hasta 5 (≤15 s en total); `reference_audio` hasta 5 (≤15 s en total); documento o enlace web; edición de video. Las referencias no se mezclan con primer/último fotograma; ≤20 referencias multimodales por llamada [W1][W2]. |
| 5. Consistencia de personaje | Imágenes de personaje/objeto como `reference_image`, citadas en el prompt como "Image 1"… Imágenes: 240–8000 px, ≤20 MB, PNG sin transparencia [W1][W2]. Vistas y fondo: DESCONOCIDO. |
| 6. Negativo | No documentado en Wan 3.0 [W1][W2]. |
| 7. Audio nativo | Sí (por defecto; `audio=false` lo desactiva): diálogo, SFX ambientales y música [W1]. |
| 8. Límite de prompt | 20 000 caracteres (el exceso se trunca) [W2]. |
| 9. Multi-shot / timestamps | Sí: narrativa multiplano en texto→video; 4–6 s por plano; anotaciones "(0:00 - 0:03)" [W1]. |
| 10. Política | DESCONOCIDO (no oficial). |

Fuentes:
- [W1] https://www.alibabacloud.com/help/en/model-studio/wan3-video-generation-guide — consultado 2026-12-09
- [W2] https://www.alibabacloud.com/help/en/model-studio/wan3-video-generation-api-reference — consultado 2026-12-09

### 8. Luma — Ray3.2

| Punto | Valor |
|---|---|
| 1. Versión y acceso | `ray-3.2` ("nuestro modelo más nuevo"); app Luma (app.lumalabs.ai) y Luma API [L1][L2]. |
| 2. Duración y extensión | 5 s (defecto) o 10 s; 10 s no admite HDR, `start_frame`, `end_frame` ni keyframes [L1]. Extensión: sí, hacia delante o hacia atrás con `generation_id`; máximo total: DESCONOCIDO [L1]. Modify Video: hasta 20 s (a 24 fps) [L2]. |
| 3. Resolución y formato | 360p (borrador), 540p, 720p (defecto), 1080p; HDR en 720p/1080p; 9:16, 3:4, 1:1, 4:3, 16:9, 21:9 [L1]. |
| 4. Modos de entrada | Texto; `start_frame`; `end_frame`; keyframes: API 1–64 imágenes con `keyframe_indexes` [L1] / página de producto: hasta 16 [L2] (discrepancia; verificar). Video a video vía `video_edit` (Modify Video) y `video_reframe` [L1][L2]. |
| 5. Consistencia de personaje | No hay referencia de personaje documentada [L1][L2]. Usar fotogramas inicial/final o keyframes. |
| 6. Negativo | No mencionado [L1]. |
| 7. Audio nativo | No: text2video e image2video sin audio; Modify/Reframe conservan el audio original [L2]. |
| 8. Límite de prompt | 1–6 000 caracteres [L1]. |
| 9. Multi-shot / timestamps | DESCONOCIDO. |
| 10. Política | DESCONOCIDO (no oficial). |

Fuentes:
- [L1] https://docs.agents.lumalabs.ai/guides/video-generation — consultado 2026-12-09
- [L2] https://lumalabs.ai/ray — consultado 2026-12-09

### 9. Pika — Pika 2.5 / Pika H3 Flex

| Punto | Valor |
|---|---|
| 1. Versión y acceso | Modelos propios: Pika 2.5, Pika H3 Flex (pesos abiertos) y Pika Audio; app pika.art y "Pika API Club" [P1]. H3 Flex aparece en la familia H3 de MiniMax: 768P / 4K [M3 = https://www.minimax.io/h3-family]. |
| 2. Duración y extensión | Pika 2.5: DESCONOCIDO. H3 Flex: "5–15 s clips" [P1]. Video Studio: multi-shot hasta 30 s "con modelos compatibles" [P2]. Extensión: DESCONOCIDO. |
| 3. Resolución y formato | DESCONOCIDO (la FAQ remite a la app) [P2]. |
| 4. Modos de entrada | Pika 2.5: imagen→video, texto→video, transiciones con keyframes; Pikaframes: 2–5 imágenes [P1][P2]. Referencias: personajes y elementos guardados "en apps que lo admiten"; número: DESCONOCIDO [P2]. |
| 5. Consistencia de personaje | Personajes/elementos guardados como referencia; restricciones: DESCONOCIDO [P2]. |
| 6. Negativo | DESCONOCIDO. |
| 7. Audio nativo | H3 Flex: sí [P1]. Pika 2.5: DESCONOCIDO ("según el modelo") [P2]. |
| 8. Límite de prompt | DESCONOCIDO. |
| 9. Multi-shot / timestamps | Multi-shot en Video Studio [P2]; timestamps: DESCONOCIDO. |
| 10. Política | DESCONOCIDO (la FAQ remite a los Términos de servicio) [P2]. |

Fuentes:
- [P1] https://pika.art — consultado 2026-12-09
- [P2] https://pika.art/faq — consultado 2026-12-09

### 10. Lightricks — LTX-2.5 (verificado 2026-12-10)

| Punto | Valor |
|---|---|
| 1. Versión y acceso | `ltx-2-5-fast` y `ltx-2-5-pro` vía API oficial `https://api.ltx.io` (auth `Authorization: Bearer $LTX_API_KEY`) y vía agregadores (Fal.ai, Replicate) [LX1][LX2]. |
| 2. Duración y extensión | Fast: típico 5–20 s; Pro: hasta ~10 s (verificar límites exactos en cuenta). Extensión: DESCONOCIDO [LX1][LX2]. |
| 3. Resolución y formato | Fast: hasta 4K (`720p`, `1080p`, `1440p`, `4K`); Pro: hasta `1080p` (`1920x1080`). Soporte exacto de 9:16 en API v2 (`1080x1920`): DESCONOCIDO [LX1][LX2]. |
| 4. Modos de entrada | `POST /v2/text-to-video` y `POST /v2/image-to-video` (`image_uri`, `prompt`, `model`, `duration`, `resolution`). Trabajo asíncrono (`202 Accepted` + polling `GET` hasta `status == "completed"` y `result.video_url`) [LX1]. |
| 5. Consistencia de personaje | Imagen inicial (`image_uri`) en `image-to-video`. Múltiples imágenes de referencia de sujeto: DESCONOCIDO [LX1]. |
| 6. Negativo | DESCONOCIDO. |
| 7. Audio nativo | Sí, audio sincronizado en una sola pasada [LX1][LX2]. |
| 8. Límite de prompt | DESCONOCIDO. |
| 9. Multi-shot / timestamps | Reportado en variante Fast; sintaxis oficial de timecodes: DESCONOCIDO [LX2]. |
| 10. Precio y créditos | Facturación por segundo de video generado: referencia ~$0,09–$0,30/s en Fast (720p→4K) y ~$0,12–$0,17/s en Pro (720p–1080p) [LX2]. Créditos de bienvenida exactos al registrarse: DESCONOCIDO. |

Fuentes:
- [LX1] https://ltx.io / API v2 (`https://api.ltx.io`) — consultado 2026-12-10
- [LX2] Documentación de precios y variantes LTX-2.5 (Lightricks / socios API) — consultado 2026-12-10

## Agregadores REST y opciones web (verificado 2026-12-10)

Además de las APIs directas de cada fabricante, `generacion-medios` (`scripts/generar_video.py`) soporta los siguientes agregadores BYOK:

| Plataforma | Autenticación | Endpoint / flujo REST | Modelos típicos | Notas de costo / uso |
| --- | --- | --- | --- | --- |
| **Fal.ai** [AG1] | `Authorization: Key $FAL_KEY` | Cola asíncrona `POST https://queue.fal.run/{model_id}` → polling `status_url` → `response_url` | LTX, Kling, Wan, FLUX, etc. | Pago por uso (sin cobro por errores 5xx ni espera). Algunos créditos promocionales solo aplican en Playground web. |
| **Replicate** [AG2] | `Authorization: Bearer $REPLICATE_API_TOKEN` | `POST https://api.replicate.com/v1/models/{owner}/{name}/predictions` (o `/v1/predictions`) + `Prefer: wait` o polling `GET` | LTX, Wan, FLUX y modelos comunitarios | Pago por segundo de GPU o por unidad; no cobra fallos. Pruebas iniciales limitadas, luego exige método de pago. |
| **Pollinations.ai** [AG3] | `Authorization: Bearer $POLLINATIONS_API_KEY` | `GET https://gen.pollinations.ai/video/{prompt_url_encoded}` | Según `GET /v1/models` | Créditos **Pollen** + uso base fair-use. Prompts largos limitados por longitud de URL. |
| **Hugging Face Spaces (ZeroGPU)** [AG4] | Web (solo modo **Manual**) | `https://huggingface.co/spaces` | Spaces públicos de LTX / Wan / FLUX | ~3,5–5 min GPU/día gratis (por tiempo reservado). No recomendado para automatización en lote; descargar clips y depositarlos en `FinalClips/`. |

Fuentes:
- [AG1] https://docs.fal.ai/model-apis/model-endpoints/queue y https://fal.ai/pricing — consultado 2026-12-10
- [AG2] https://replicate.com/docs/reference/http y https://replicate.com/pricing — consultado 2026-12-10
- [AG3] https://pollinations.ai y https://enter.pollinations.ai — consultado 2026-12-10
- [AG4] https://huggingface.co/docs/hub/spaces-zerogpu — consultado 2026-12-10

## Mecanismos de consistencia de personaje por modelo

| Modelo | Mecanismo oficial | Máx. refs | Recomendaciones oficiales sobre las imágenes de referencia |
|---|---|---|---|
| Gemini Omni Flash 1.2 | Reference-to-video (imágenes o videos de sujeto) | 6 imágenes (3 por personaje, 2 personajes); 1–3 videos ≤3 s | Imágenes de alta resolución; volver a pasar el personaje en extensiones si salió de los últimos 10 s [G1]. Vistas/fondo: DESCONOCIDO. |
| Veo 3.1 GA | `referenceImages` tipo `asset` | 3 (un solo sujeto) | Un solo sujeto por imagen; ejemplo de producto con "plain product background" [G3][G4]. Vistas: DESCONOCIDO. |
| Kling 4.0 | Elements (imagen o video) + imágenes de referencia Omni | 7 elements (≤3 de video) + 10 imágenes; ≤15 activos | Element de imagen: 1 frontal + 1–3 ángulos/primeros planos, ≥300 px, ≤10 MB; element de video: 3–8 s, 1080p; asignar rol a cada activo (`@Image1`) [K1][K4]. Fondo: DESCONOCIDO. |
| Runway Gen-4.5 | Ninguno para video (solo primer fotograma) | 0 | — (las `referenceImages` 1–3 son solo para `gen4_image`) [R1]. |
| Seedance 2.5 | `reference_image` vinculada por orden en el prompt | 30 imágenes (Flash: 10) | 1–8 sujetos recomendados; vista única o multivista (1–5 sujetos); fondos en imágenes de escena aparte; no fiarse de nombres escritos dentro de la imagen [S2]. |
| MiniMax H3 | `reference_image` | 9 | 256–5760 px por lado, ≤30 MB, proporción 0.4–2.5 [M1]. Vistas/fondo: DESCONOCIDO. |
| Wan 3.0 | `reference_image` ("Image 1"…) | 10 | 240–8000 px, ≤20 MB, sin transparencia [W2]. Vistas/fondo: DESCONOCIDO. |
| Luma Ray3.2 | Sin referencia de personaje; fotogramas inicial/final y keyframes | 1–64 keyframes (API) / 16 (producto) | DESCONOCIDO [L1][L2]. |
| Pika | Personajes/elementos guardados; Pikaframes | Pikaframes: 2–5 | DESCONOCIDO [P2]. |

## Pendientes de verificar

- **Google:** app de Veo/Gemini (Flow, Gemini app): duraciones y límites; extensión de Veo 3.1 GA en Vertex; tipo de referencia "style" en Veo 3.1 GA; límite de prompt específico de Omni Flash; recomendaciones de vistas/fondo para referencias.
- **Kling 4.0:** número máximo de planos en multi-shot; disponibilidad real de la extensión ("coming soon"); campo de negativo en API; política de personas reales, figuras públicas y PI; requisitos de fondo de los elements.
- **OpenAI Sora:** confirmación oficial del cierre de la app (solo prensa).
- **Runway:** especificaciones de la app (help.runwayml.com devolvió 403; runway.com no resolvió DNS); audio nativo en app; extensión; multi-shot/timestamps; política de contenido.
- **Seedance 2.5:** límite de prompt en BytePlus; combinación de fotogramas con referencias; máximo total de extensión; app Dreamina; política de personas reales.
- **MiniMax H3:** negativo; multi-shot/timestamps; extensión; app Hailuo; recomendaciones de referencias; política de contenido.
- **Wan 3.0:** campo de negativo; recomendaciones de vistas/fondo; app; política; estado GA (hoy preview).
- **Luma Ray3.2:** discrepancia de keyframes (64 en API vs 16 en producto); máximo de extensión; negativo; multi-shot; política.
- **Pika 2.5 / H3 Flex:** duración, resolución, formatos, número de referencias, negativo, límite de prompt, audio de 2.5, política (las fuentes oficiales no lo detallan).
- **Lightricks LTX-2.5:** soporte exacto de 9:16 (`1080x1920`) en API v2, referencias múltiples, campo negativo, límite de prompt, sintaxis multi-shot y créditos exactos de bienvenida.
