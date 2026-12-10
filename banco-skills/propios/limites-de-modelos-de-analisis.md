# Límites de modelos de análisis multimodal (verificado)

> **Fecha de verificación:** 2026-12-10.
> **Regla:** datos volátiles; revalidar si tienen más de 60 días; lo no verificado es DESCONOCIDO.
> Solo fuentes oficiales. `ai.google.dev` redirige a `aistudio.google.com/docs/…`, de donde salen
> los datos de Gemini. La lectura se hizo con resúmenes de página: antes de cambiar el script,
> confirma en la fuente los valores marcados con ⚠.

## Cómo usar este documento

- Lo consulta `analisis-visual` (`scripts/motor_externo.py`) para los motores **Gemini API** y
  **Groq API**. Son motores de **análisis**; los generadores de imagen y video están en
  `limites-de-modelos-de-video.md`.
- **No hay modelo por defecto en el script:** el usuario elige el modelo de esta tabla. Si pide
  uno que no aparece, se re-verifica antes de usarlo.
- Las claves se leen solo de variables de entorno. Nunca se escriben en archivos ni en el chat.

## Privacidad (política corporativa)

| Proveedor | Uso de datos | Fuente |
| --- | --- | --- |
| Gemini API, **nivel gratuito** | Google usa entradas y salidas para mejorar productos; pueden revisarlas personas. Los términos piden **no enviar información sensible, confidencial o personal** | [G10][G7] |
| Gemini API, **de pago** | No se usan para mejorar productos; registro limitado para detectar abusos | [G10][G7] |
| GroqCloud | Sin retención por defecto salvo registros temporales de hasta 30 días (soporte/abuso); Zero Data Retention activable; datos en EE. UU. Uso para entrenamiento: DESCONOCIDO (remite a sus términos de uso, no consultados) | [Q8] |

**Regla:** solo cuenta corporativa aprobada y con facturación; nunca el nivel gratuito para
material interno, de clientes o con personas identificables. Si hay dudas, anonimizar o usar el
motor «Claude solo».

## Gemini API (Developer API)

| Dato | Valor | Fuente |
| --- | --- | --- |
| Modelos actuales con imagen y video | `gemini-4-carbon`, `gemini-4-neon`, `gemini-4-hydrogen` | [G1] |
| Otros estables | `gemini-3.8-flash`, `gemini-3.6-flash`, `gemini-3.5-flash-lite` (modalidades: DESCONOCIDO en la página de modelos) | [G1] |
| Deprecados | `gemini-4-argon` (deja AI Studio el 2026-12-15; redirige a carbon); `gemini-2.5-flash`, `gemini-2.5-pro` | [G1] |
| Endpoint usado por el script | `POST https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent` (documentado en la referencia, no deprecado). Las guías nuevas usan `POST /v1beta/interactions` con cabecera `Api-Revision: 2026-05-20` | [G2][G3][G9] |
| Autenticación | Cabecera `x-goog-api-key` | [G2][G9] |
| Variable de entorno | `GEMINI_API_KEY` o `GOOGLE_API_KEY` (si existen ambas, las librerías oficiales priorizan `GOOGLE_API_KEY`) | [G4] |
| Imágenes inline | `inlineData{mimeType,data(base64)}`; png, jpeg, webp, heic, heif; hasta 3.600 por petición; **20 MB por petición completa** | [G3][G9] |
| Coste de imagen | 258 tokens si ambos lados ≤ 384 px; si no, 258 por mosaico de 768×768 | [G3] |
| Video: subida | File API reanudable: `POST https://generativelanguage.googleapis.com/upload/v1beta/files` con `X-Goog-Upload-Protocol: resumable`, `X-Goog-Upload-Command: start`, `X-Goog-Upload-Header-Content-Length`, `X-Goog-Upload-Header-Content-Type`; la respuesta trae `x-goog-upload-url`; luego POST de los bytes con `X-Goog-Upload-Offset: 0` y `X-Goog-Upload-Command: upload, finalize`. Se referencia con `fileData{fileUri,mimeType}` | [G5] |
| Video: estado tras la subida | ⚠ DESCONOCIDO (la página no nombra los estados). El script espera y reintenta | [G5] |
| Video: límites | 2 GB por archivo, 20 GB por proyecto, borrado a las 48 h; ⚠ la página de video da cifras distintas según nivel | [G2][G5] |
| Video: inline | ⚠ Contradictorio (20 MB de petición total frente a 100 MB en una tabla). El script siempre usa la File API para video | [G2][G5] |
| Video: tipos | mp4, mpeg, mov, avi, x-flv, mpg, webm, wmv, 3gpp | [G2] |
| Video: muestreo y audio | 1 fps por defecto; `videoMetadata{startOffset,endOffset,fps}` (fps 0–24); el audio se procesa (32 tokens/s) | [G2][G9] |
| Video: coste | ≈ 100 tokens/s en resolución baja; ≈ 300 tokens/s en alta | [G2] |
| `processing: "agentic"` | Existe (API Interactions, parte de video): navega el video gastando hasta un 88 % menos de tokens en videos largos. El script usa generateContent y **no** lo usa | [G2] |
| JSON estructurado | `generationConfig.responseMimeType = "application/json"`. `responseJsonSchema` existe, pero los esquemas grandes o muy anidados devuelven 400: el script envía el catálogo de campos en el prompt y **valida localmente** | [G6][G9] |
| Context caching | Implícito por defecto; explícito solo Gemini 3 y 2.5 con generateContent; mínimo 4.096 tokens (Gemini 4 y 3) | [G8] |
| Precio (USD / 1M tokens, entrada/salida) | carbon 4,00/20,00 · neon 3,00/15,00 · hydrogen 1,50/7,50 · 3.8-flash 0,75/3,75 hasta el 2026-12-31 (1,50/7,50 desde 2027) · 3.5-flash-lite 0,30/2,50 | [G7] |

## GroqCloud

| Dato | Valor | Fuente |
| --- | --- | --- |
| Modelos con visión | `qwen/qwen3.8-27b` (**preview**: solo evaluación, puede retirarse con poco aviso; 131.072 de contexto, 16.384 de salida); `meta-models/muse-spark-open` (preview limitada, con solicitud de acceso). Ningún modelo de producción con visión | [Q1][Q2][Q3] |
| Retirados | `qwen/qwen3.6-27b` (2026-09-14), llama-4-scout, llama-4-maverick | [Q4] |
| Endpoint | `POST https://api.groq.com/openai/v1/chat/completions` | [Q5] |
| Autenticación y variable | `Authorization: Bearer $GROQ_API_KEY` | [Q5][Q6] |
| Imágenes | `{"type":"image_url","image_url":{"url":"data:image/jpeg;base64,..."}}`; **máximo 3 por petición** con qwen3.8-27b (5 con muse-spark); 20 MB en peticiones con imagen por URL; límite base64, formatos y resolución máxima: DESCONOCIDO | [Q2][Q3] |
| Video | No admite video: el script envía hojas de contactos (máximo 3) | [Q2] |
| JSON estructurado | `response_format: {"type":"json_object"}` o `json_schema` (estricto exige todas las propiedades en `required`). El script usa `json_object` y **valida localmente** | [Q7] |
| Precio qwen3.8-27b | 0,80 entrada / 4,00 salida por 1M tokens (⚠ la misma ficha muestra un dato que no cuadra); 2.048 tokens por imagen | [Q3] |

## Fuentes (leídas el 2026-12-10)

- [G1] https://aistudio.google.com/docs/models
- [G2] https://aistudio.google.com/docs/video-understanding
- [G3] https://aistudio.google.com/docs/image-understanding
- [G4] https://aistudio.google.com/docs/api-key
- [G5] https://aistudio.google.com/docs/files
- [G6] https://aistudio.google.com/docs/structured-output
- [G7] https://aistudio.google.com/docs/pricing
- [G8] https://aistudio.google.com/docs/caching
- [G9] https://aistudio.google.com/docs/api-reference/generate-content (lectura parcial)
- [G10] https://aistudio.google.com/docs/terms
- [Q1] https://console.groq.com/docs/models
- [Q2] https://console.groq.com/docs/vision
- [Q3] https://console.groq.com/docs/model/qwen/qwen3.8-27b
- [Q4] https://console.groq.com/docs/deprecations
- [Q5] https://console.groq.com/docs/api-reference
- [Q6] https://console.groq.com/docs/quickstart
- [Q7] https://console.groq.com/docs/structured-outputs
- [Q8] https://console.groq.com/docs/your-data
