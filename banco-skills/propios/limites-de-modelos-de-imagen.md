# Límites de modelos y APIs de imagen (verificado)

> **Fecha de verificación:** 2026-12-10.
> **Regla:** datos volátiles; revalidar si tienen más de 60 días; lo no verificado es `DESCONOCIDO`.
> Solo se usaron fuentes oficiales (documentación de API, precios y páginas de producto). Este
> documento lo consultan `generacion-prompts` (módulo 01) y `generacion-medios`
> (`scripts/generar_imagen.py`).

## Cómo usar este documento

- Consúltalo **antes** de diseñar los grids en Fase 03 (`generacion-prompts`, módulo 01) o ejecutar
  `generacion-medios/scripts/generar_imagen.py`.
- **Nunca** asumas un parámetro o una cuota que no figure aquí. Si una celda dice `DESCONOCIDO`,
  confírmalo en la fuente oficial antes de automatizar un lote.
- Distingue **nivel gratuito** y **nivel de pago (BYOK)**: cada usuario aporta sus propias claves en
  `herramientas/panel/panel.pyw` (`credenciales.py`).
- **Modo adaptativo de hojas (Fase 03):**
  - Modelos ligeros o con límite de prompt corto (`flux-1-schnell` en Cloudflare, Pollinations):
    generar **vistas individuales por activo** y, si hace falta, montar una hoja de contactos con
    FFmpeg (`generar_imagen.py montar-hoja`).
  - Modelos de alta capacidad y prompts largos (Gemini Image nativo, FLUX Pro / Dev en Fal.ai o
    Replicate): aptos para **grid completo** o vistas individuales.

## Tabla resumen

| Proveedor | Modelo(s) representativos | Nivel gratuito por API | Límite de prompt | Formato de salida | Modo Fase 03 recomendado |
| --- | --- | --- | --- | --- | --- |
| **Cloudflare Workers AI** [C1][C2] | `@cf/black-forest-labs/flux-1-schnell` | Sí: **10.000 Neurons/día** sin tarjeta (reinicio 00:00 UTC) | **2.048 caracteres** | JSON `result.image` (Base64 JPEG) | Vistas individuales (+ hoja FFmpeg opcional) |
| **Google AI Studio (Gemini API)** [G1][G2] | `gemini-3.1-flash-image`, `gemini-2.5-flash-image` | **No** (límite gratis = `0`, devuelve `429 RESOURCE_EXHAUSTED`; requiere facturación) | `DESCONOCIDO` (límite del modelo multimodal) | JSON `candidates[].content.parts[].inlineData` (Base64) | Grid completo o vistas individuales |
| **Fal.ai** [F1][F2] | `fal-ai/flux/schnell`, `fal-ai/flux/dev`, `fal-ai/flux-pro` | Créditos promocionales limitados (algunos restringidos al Playground web) | Depende del modelo | Cola asíncrona → URL de imagen | Grid completo (Dev/Pro) o vistas individuales (Schnell) |
| **Replicate** [R1][R2] | `black-forest-labs/flux-schnell`, `flux-1.1-pro`, etc. | Pruebas iniciales limitadas; luego exige facturación | Depende del modelo | `Prefer: wait` (≤60 s) o polling → URL(s) | Grid completo (Pro/Dev) o vistas individuales |
| **Pollinations.ai** [P1][P2] | Modelos activos vía `GET /v1/models` (p. ej. `flux`) | Uso base gratuito con fair-use + créditos **Pollen** | Restringido por longitud de URL (`GET`) | Flujo binario directo (JPEG/PNG) | Vistas individuales (prompts cortos) |
| **Hugging Face Spaces (ZeroGPU)** [H1] | Spaces públicos de FLUX | Solo web (~3,5–5 min GPU/día por tiempo reservado) | Depende del Space | Descarga manual desde navegador | Solo modo **Manual** (no automatizado) |

---

## Detalle por proveedor

### 1. Cloudflare Workers AI

| Punto | Valor |
| --- | --- |
| Endpoint REST | `POST https://api.cloudflare.com/client/v4/accounts/{CLOUDFLARE_ACCOUNT_ID}/ai/run/{model}` [C1] |
| Autenticación | `Authorization: Bearer $CLOUDFLARE_API_TOKEN` [C1] |
| Variables / claves en panel | `CLOUDFLARE_API_TOKEN` y `CLOUDFLARE_ACCOUNT_ID` |
| Modelo principal | `@cf/black-forest-labs/flux-1-schnell` [C1] |
| Parámetros documentados | `prompt` (obligatorio, 1–2.048 caracteres), `steps` (opcional, máx. 8, recomendado 4), `seed` (opcional, entero positivo) [C1] |
| Respuesta | JSON `{ "success": true, "result": { "image": "<base64>" } }` (JPEG) [C1] |
| Cuota y precio | **10.000 Neurons/día gratis** sin tarjeta (reinicio 00:00 UTC). Excedente (plan Workers Paid): **$0,011 / 1.000 Neurons** [C2]. Consumo `flux-1-schnell`: **4,80 Neurons por tile 512×512 + 9,60 Neurons por step** (p. ej. 1024×1024 a 6 pasos ≈ 249,6 Neurons → ~40 imágenes/día; menos pasos/resolución rinde más) [C2]. |
| Imagen de entrada (img2img / referencias) | No en `flux-1-schnell` (solo texto→imagen) [C1]. |
| Privacidad / entrenamiento | `DESCONOCIDO` (revisar términos de Cloudflare Workers AI antes de usar datos sensibles). |

Fuentes:
- [C1] https://developers.cloudflare.com/workers-ai/models/flux-1-schnell/ — consultado 2026-12-10
- [C2] https://developers.cloudflare.com/workers-ai/platform/pricing/ — consultado 2026-12-10

### 2. Google AI Studio — Gemini API (generación nativa de imagen)

| Punto | Valor |
| --- | --- |
| Endpoint REST | `POST https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent` [G1] |
| Autenticación | Cabecera `x-goog-api-key: $GEMINI_API_KEY` (o `GOOGLE_API_KEY`, con prioridad si existen ambas) [G1] |
| Variables / claves en panel | `GEMINI_API_KEY` o `GOOGLE_API_KEY` |
| Modelos nativos | `gemini-3.1-flash-image`, `gemini-2.5-flash-image` (los modelos standalone de Imagen están en retiro a favor de generación nativa Gemini) [G1][G2] |
| Parámetros clave | `contents[].parts[].text` (+ `inlineData` si se pasan imágenes de entrada) y `generationConfig: { "responseModalities": ["TEXT", "IMAGE"] }` [G1] |
| Respuesta | JSON con imagen en `candidates[0].content.parts[].inlineData` (`mimeType`, `data` en Base64) [G1] |
| Cuota y precio | **No disponible en el nivel gratuito** (`429 RESOURCE_EXHAUSTED`, cuota gratis = `0`): requiere cuenta de facturación vinculada a Google Cloud (o créditos promocionales de prueba) [G2]. Tarifas exactas por imagen: revisar la página de precios vigente [G2]. |
| Privacidad | Ver [limites-de-modelos-de-analisis.md](limites-de-modelos-de-analisis.md) §Privacidad: en tier de pago Google no usa entradas/salidas para mejorar productos; en nivel gratuito sí. |

Fuentes:
- [G1] https://ai.google.dev/gemini-api/docs/image-generation (redirige a `aistudio.google.com/docs/...`) — consultado 2026-12-10
- [G2] https://ai.google.dev/gemini-api/docs/pricing y https://ai.google.dev/gemini-api/docs/rate-limits — consultado 2026-12-10

### 3. Fal.ai (agregador)

| Punto | Valor |
| --- | --- |
| Endpoint REST (cola) | `POST https://queue.fal.run/{model_id}` → devuelve `request_id`, `status_url`, `response_url` [F1] |
| Autenticación | `Authorization: Key $FAL_KEY` [F1] |
| Variables / claves en panel | `FAL_KEY` |
| Modelos representativos | `fal-ai/flux/schnell`, `fal-ai/flux/dev`, `fal-ai/flux-pro` (y decenas de modelos adicionales del catálogo) [F1] |
| Respuesta | Polling a `status_url` hasta `COMPLETED`; descarga JSON en `response_url` → `images[].url` [F1] |
| Cuota y precio | Pago por uso (por imagen o por megapíxel según modelo; no cobra errores 5xx ni tiempo en cola). Algunos créditos promocionales/sandbox están limitados al Playground web y no siempre operan por API [F2]. |
| Privacidad | `DESCONOCIDO` (revisar términos de Fal.ai antes de enviar datos sensibles). |

Fuentes:
- [F1] https://docs.fal.ai/model-apis/model-endpoints/queue — consultado 2026-12-10
- [F2] https://fal.ai/pricing — consultado 2026-12-10

### 4. Replicate (agregador)

| Punto | Valor |
| --- | --- |
| Endpoint REST | Modelos oficiales: `POST https://api.replicate.com/v1/models/{owner}/{name}/predictions`. Modelos comunitarios por versión: `POST https://api.replicate.com/v1/predictions` con `"version"` [R1] |
| Autenticación | `Authorization: Bearer $REPLICATE_API_TOKEN` [R1] |
| Variables / claves en panel | `REPLICATE_API_TOKEN` |
| Modo síncrono / polling | Cabecera `Prefer: wait` (espera hasta 60 s; admite `Prefer: wait=30`). Si no termina, devuelve estado `starting`/`processing` y se consulta `GET https://api.replicate.com/v1/predictions/{id}` [R1] |
| Respuesta | Campo `output` (URL o lista de URLs de imagen) cuando `status == "succeeded"` [R1] |
| Cuota y precio | Pago por segundo de GPU o tarifa fija por imagen según modelo; no cobra ejecuciones fallidas. Pruebas iniciales limitadas, luego exige método de pago [R2]. |
| Privacidad | `DESCONOCIDO` (revisar política de retención de Replicate). |

Fuentes:
- [R1] https://replicate.com/docs/reference/http — consultado 2026-12-10
- [R2] https://replicate.com/pricing — consultado 2026-12-10

### 5. Pollinations.ai

| Punto | Valor |
| --- | --- |
| Endpoint REST | `GET https://gen.pollinations.ai/image/{prompt_url_encoded}` (descubrimiento: `GET https://gen.pollinations.ai/v1/models`) [P1] |
| Autenticación | `Authorization: Bearer $POLLINATIONS_API_KEY` (claves `sk_` para uso local/servidor obtenidas en `enter.pollinations.ai`; también existe uso básico sin clave bajo fair-use) [P1] |
| Variables / claves en panel | `POLLINATIONS_API_KEY` |
| Parámetros de query | `model`, `width`, `height`, `seed`, `nologo` (verificar soporte exacto por modelo vía `/v1/models`) [P1] |
| Respuesta | Bytes de imagen directamente (JPEG/PNG) [P1] |
| Cuota y precio | Uso base gratuito con fair-use + sistema de créditos **Pollen** para modelos avanzados o mayor volumen [P1][P2]. |
| Limitación técnica | Al enviarse el prompt en la ruta URL (`GET`), mantener prompts breves (≤1.000 caracteres recomendados en scripts) para evitar `HTTP 414 URI Too Long`. |

Fuentes:
- [P1] https://pollinations.ai y https://enter.pollinations.ai (referencia oficial `pollinations/pollinations`) — consultado 2026-12-10
- [P2] Documentación de créditos Pollen en el ecosistema Pollinations — consultado 2026-12-10

### 6. Hugging Face Spaces (ZeroGPU — solo modo Manual)

| Punto | Valor |
| --- | --- |
| Acceso | Web en `https://huggingface.co/spaces` (espacios oficiales de FLUX y otros modelos) [H1] |
| Cuota gratuita | ~3,5 a 5 minutos de GPU/día (se descuenta el tiempo **reservado**, no solo el consumido; reinicio a las 24 h del primer uso) [H1] |
| Por qué solo Manual | Aunque existe `gradio_client` (con token `hf_...`), Hugging Face lo clasifica como *best-effort* y las llamadas automatizadas en lote agotan la cuota rápidamente [H1]. En RuntimeVideos se usa manualmente guardando las imágenes resultantes en `04_referencias/imagenes/`. |

Fuentes:
- [H1] https://huggingface.co/docs/hub/spaces-zerogpu — consultado 2026-12-10

## Pendientes de verificar

- **Cloudflare Workers AI:** política de retención/entrenamiento; disponibilidad de otros modelos FLUX (`flux-2-*`) y parámetros exactos `width`/`height` aceptados por `flux-1-schnell`.
- **Google AI Studio:** precios exactos por imagen de `gemini-3.1-flash-image` y límite exacto de caracteres/tokens de prompt.
- **Fal.ai / Replicate:** listado actualizado de precios unitarios por modelo (cambian con frecuencia; consultar la página del modelo o Pricing API antes de lotes grandes).
- **Pollinations.ai:** límite exacto de longitud de URL aceptada por `gen.pollinations.ai` y políticas de privacidad.
