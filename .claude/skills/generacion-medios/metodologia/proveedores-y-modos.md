# Proveedores, modo adaptativo y controles de ejecución

Guía operativa de la skill `generacion-medios`. Todas las capacidades y precios provienen de
`banco-skills/propios/limites-de-modelos-de-imagen.md` y
`banco-skills/propios/limites-de-modelos-de-video.md` (verificados el 2026-12-10).

---

## 1. Proveedores soportados (BYOK)

Cada usuario configura en `herramientas/panel/panel.pyw` solo las claves de los proveedores que
vaya a usar. Ningún proveedor es obligatorio.

### Imágenes (`scripts/generar_imagen.py`)

| ID | Proveedor | Claves requeridas | Modelo por defecto | Nivel de costo | Modo Fase 03 |
| --- | --- | --- | --- | --- | --- |
| `cloudflare` | Cloudflare Workers AI | `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID` | `@cf/black-forest-labs/flux-1-schnell` | Gratis diario (10.000 Neurons/día) | **Vistas individuales** (límite 2.048 chars) |
| `gemini` | Google AI Studio (Gemini API) | `GOOGLE_API_KEY` o `GEMINI_API_KEY` | *(exige `--modelo`, p. ej. `gemini-3.1-flash-image`)* | Pago (facturación requerida) | Grid completo o vistas individuales |
| `fal` | Fal.ai (Queue API) | `FAL_KEY` | *(exige `--modelo`, p. ej. `fal-ai/flux/dev`)* | Pago por uso | Grid completo (Dev/Pro) o vistas (Schnell) |
| `replicate` | Replicate | `REPLICATE_API_TOKEN` | *(exige `--modelo`, p. ej. `black-forest-labs/flux-schnell`)* | Pago por uso | Grid completo (Pro/Dev) o vistas |
| `pollinations` | Pollinations.ai | `POLLINATIONS_API_KEY` *(opcional con `--sin-clave`)* | `flux` | Fair-use gratis / créditos Pollen | **Vistas individuales** (prompts cortos por URL) |

### Video (`scripts/generar_video.py`)

| ID | Proveedor | Claves requeridas | Modelo por defecto | Nivel de costo | Flujo |
| --- | --- | --- | --- | --- | --- |
| `ltx` | Lightricks LTX API v2 | `LTX_API_KEY` | *(exige `--modelo`, p. ej. `ltx-2-5-fast` o `ltx-2-5-pro`)* | Pago por segundo | `POST /v2/text-to-video` o `/v2/image-to-video` + polling |
| `fal` | Fal.ai (Queue API) | `FAL_KEY` | *(exige `--modelo`, p. ej. `fal-ai/ltx-video`)* | Pago por uso | `POST queue.fal.run/{model}` + polling |
| `replicate` | Replicate | `REPLICATE_API_TOKEN` | *(exige `--modelo`, `owner/name` o `owner/name:version`)* | Pago por uso | `POST /v1/models/{model}/predictions` + polling |
| `pollinations` | Pollinations.ai | `POLLINATIONS_API_KEY` *(opcional con `--sin-clave`)* | *(según `/v1/models`)* | Fair-use / créditos Pollen | `GET /video/{prompt}` (prompts cortos) |

> **Modo Manual siempre disponible:** Hugging Face Spaces (ZeroGPU), LTX Studio web u otras apps
> siguen funcionando sin scripts: el usuario guarda las imágenes en `04_referencias/imagenes/` y los
> clips en `FinalClips/fc_###.mp4`.

---

## 2. Modo adaptativo en Fase 03 (grid completo vs. vistas individuales)

Los prompts de `generacion-prompts` (módulo 01) describen hojas de hasta 24 celdas con 18 bloques
de detalle. Los modelos ligeros o con límites estrictos de prompt no mantienen consistencia en una
sola imagen de 24 celdas:

1. **Modelos capaces (`gemini`, `fal` con `flux/dev` o `flux-pro`, `replicate` con `flux-1.1-pro`):**
   - Pueden intentar el **grid completo** directamente desde `04_referencias/prompts_imagenes.md`.
2. **Modelos ligeros (`cloudflare` con `flux-1-schnell`, `pollinations`, `fal` con `flux/schnell`):**
   - Usa el **modo de vistas individuales**:
     - Genera 1 imagen por cada vista clave del activo (p. ej. frente, perfil, tres cuartos, espalda)
       con prompts breves y enfocados (≤ 2.048 caracteres en Cloudflare; ≤ 1.000 en Pollinations).
     - Guarda las vistas en `04_referencias/imagenes/vistas/<REFERENCE_ID>/v01.jpg`, `v02.jpg`, …
     - Si deseas entregar una hoja unificada al modelo de video o para revisión visual, ejecuta:
       ```powershell
       python -I .claude/skills/generacion-medios/scripts/generar_imagen.py montar-hoja `
         --carpeta runtimeVideosProjects/rtvp_<slug>/04_referencias/imagenes/vistas/REFERENCE_001 `
         --salida runtimeVideosProjects/rtvp_<slug>/04_referencias/imagenes/REF_001.jpg `
         --cols 4 --lado 512
       ```
     - El comando usa el filtro `tile` de FFmpeg para ensamblar la hoja de contactos sin degradar las
       vistas individuales originales.

---

## 3. Protección de archivos, privacidad y costos

- **Protección de originales:** ningún comando sobrescribe un archivo ya existente en
  `04_referencias/imagenes/` ni en `FinalClips/` salvo que el usuario pase explícitamente
  `--sobrescribir`. Así nunca se pierden renders aprobados ni clips entregados a mano.
- **Privacidad (`--confirmo-privacidad`):** obligatorio en toda llamada a red. El agente debe haber
  advertido al usuario antes de enviar prompts o imágenes de referencia a servidores de terceros.
- **Costo (`--confirmo-costo`):** obligatorio en proveedores de pago o consumo de créditos
  (`gemini`, `fal`, `replicate`, `ltx`). Siempre se ejecuta `estimar` primero.
- **Verificación (`ffprobe`):** toda imagen o video descargado se inspecciona con `ffprobe` para
  confirmar formato, resolución y (en video) duración y pistas reales antes de registrar `OK` en
  `generacion_log.json`.
- **Trazabilidad:** cada ejecución añade una entrada en `04_referencias/generacion_log.json` o
  `05_videos/generacion_log.json` con proveedor, modelo, archivo, dimensiones/duración medidas
  (`MED`), fecha ISO-8601 y marca `"ai_generated": true`. Nunca incluye claves API.

---

## 4. Control de calidad, topes de reintentos y escalera de arreglo

Antes de aprobar una imagen de referencia o pasar de fase, y antes de reintentar una generación de
pago, aplica estos controles (adaptados de `mojomast/open-higgsfield-skills`: `still-qa`,
`image-edit` y `video-director/references/quality-playbook.md`, MIT; revisado el 2026-12-14):

### 4.1 Topes duros de presupuesto y reintentos
- Define con el usuario un tope máximo por activo/clip (recomendado por defecto: **≤ 3 intentos**
  por imagen de referencia o clip) y un tope global de renders por tanda cuando el proveedor sea de
  pago.
- Al alcanzar el tope, **detente explícitamente** (`cap_hit`), registra los intentos realizados
  (prompt/ajuste, semilla si aplica, puntuación y archivo) en `generacion_log.json` y pide decisión
  al usuario antes de gastar más créditos.
- **Primero los stills, luego el video:** nunca lances generación de video sobre una imagen clave
  que no haya pasado el control visual abajo.

### 4.2 Rúbrica cuantitativa de stills (escala 1–5)
Evalúa cada imagen generada abriéndola visualmente en 5 ejes:

| Eje | Qué comprueba |
| --- | --- |
| Fidelidad al prompt | Sujeto, acción, entorno y cantidades coinciden con la ficha |
| Identidad | Rostro, vestuario, proporciones o vehículo coinciden con las referencias previas |
| Artefactos | Ausencia de deformaciones anatómicas, texto corrupto o fusiones |
| Composición | Encuadre, jerarquía visual y zonas seguras (9:16 si aplica) |
| Estilo | Respeto al ADN de color, luz y textura de `estilo_seleccionado.json` |

- **Criterio de aprobación:** media **≥ 3,5** y **ningún eje < 3**.
- **Lista anti-«slop» (descarta o corrige si aparece):** piel cérea o plástica, dedos/extremidades
  extra, texto deformado, rostros repetidos en multitudes, sujeto clavado siempre en el centro sin
  intención, nitidez HDR artificial o dominante *teal-orange* genérica que ignora el estilo.

### 4.3 Escalera de arreglo más barata (en vez de regenerar a ciegas)
- **Fallo de identidad:** corrige con edición guiada por referencia (o ajusta el ancla canónica).
- **Fallo de composición o encuadre:** ajusta el prompt (añade restricción concreta) antes de
  reintentar.
- **Artefacto puntual con buena composición:** cambia solo la semilla (`seed+1`) o haz **1 cambio
  por pasada** declarando explícitamente qué elementos NO deben cambiar, y vuelve a evaluar contra
  la referencia.
- **Cambio de iluminación:** corrige la luz en el fotograma clave antes de pasar a imagen-a-video.
