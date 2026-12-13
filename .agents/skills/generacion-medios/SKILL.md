---
name: generacion-medios
description: Ejecuta la generación opcional de imágenes de referencia (Fase 03 → 04_referencias/imagenes/) y clips de video (Fase 04 → FinalClips/fc_###.mp4) mediante APIs REST con claves propias del usuario (BYOK): Cloudflare Workers AI, Google AI Studio (Gemini Image), Pollinations.ai, Fal.ai, Replicate y Lightricks LTX API v2. Incluye estimación previa offline (dry-run), modo adaptativo de vistas individuales con montaje de hoja mediante FFmpeg para modelos ligeros, control de privacidad y costo, protección de archivos existentes, verificación con FFprobe y registro trazable. Úsala cuando el usuario ya tenga prompts generados y quiera generar las imágenes o clips automáticamente por API ("genera las imágenes con Cloudflare", "genera los clips con LTX", "usa Fal.ai para las referencias", "estima el costo antes de generar", "monta la hoja de vistas individuales"). No escribe historia, no diseña prompts (eso es generacion-prompts) y no monta el video final (eso es edicion-video).
---
<!-- GENERADO por adaptadores/generar_adaptadores.py. No editar: edita la fuente canónica y vuelve a generar. Fuente: .claude/skills/generacion-medios/SKILL.md -->

> **Copia generada.** La skill canónica está en `.claude/skills/generacion-medios/`. Resuelve **todas** las rutas relativas que cite este archivo desde `.claude/skills/generacion-medios/` (por ejemplo, `metodologia/x.md` es `.claude/skills/generacion-medios/metodologia/x.md` y `../learn-about-me/` es `.claude/skills/learn-about-me/`). El perfil del usuario vive solo en `.claude/skills/learn-about-me/knowledge/`: no crees otro.


# Generación de medios por API (BYOK)

Skill opcional de ejecución del ecosistema RuntimeVideos. Toma los prompts ya preparados por
`generacion-prompts` y ejecuta llamadas REST reales hacia proveedores externos usando las claves
API del propio usuario (**BYOK — Bring Your Own Key**), guardadas de forma cifrada mediante
`herramientas/panel/panel.pyw` (`credenciales.py`).

No reemplaza el modo manual: el usuario siempre puede generar imágenes o clips fuera del sistema
(por ejemplo, en Hugging Face Spaces, LTX Studio o apps web) y depositarlos en el proyecto.

## Perfil del usuario (`learn-about-me`)

Antes de trabajar, carga `../learn-about-me/knowledge/USER_RULES.md`, `TECHNICAL_PREFERENCES.md` y
`VIDEO_PRODUCTION_PREFERENCES.md` (si no existen, sigue sin ellos). Aplica las entradas `ACTIVE`
cuyo `Applies to` incluya `generacion-medios` o `ALL`.

## Fuentes de verdad y precedencia

1. Decisiones explícitas del usuario (proveedor, modelo, costo aprobado, modo grid vs vistas).
2. Guías verificadas del banco:
   - `../../../banco-skills/propios/limites-de-modelos-de-imagen.md`
   - `../../../banco-skills/propios/limites-de-modelos-de-video.md`
3. Entregables del proyecto:
   - Imágenes: `04_referencias/plan_grids.json`, `04_referencias/registry.json`, `04_referencias/prompts_imagenes.md`.
   - Video: `05_videos/configuracion.json`, `05_videos/plan_clips.json`, `05_videos/prompts/clip_###.md`.
4. Metodología de esta skill: [metodologia/proveedores-y-modos.md](metodologia/proveedores-y-modos.md).

## Scripts (solo biblioteca estándar de Python)

| Script | Propósito |
| --- | --- |
| [scripts/generar_imagen.py](scripts/generar_imagen.py) | `listar`, `estimar`, `generar`, `montar-hoja` — Cloudflare Workers AI, Gemini Image, Fal.ai, Replicate y Pollinations |
| [scripts/generar_video.py](scripts/generar_video.py) | `listar`, `estimar`, `generar` — Lightricks LTX API v2, Fal.ai, Replicate y Pollinations |
| [scripts/comun.py](scripts/comun.py) | Resolución de credenciales, cliente HTTP, verificación FFprobe, lectura de prompts y bitácora |
| [../../../herramientas/vision_local/segmentar_sujeto.py](../../../herramientas/vision_local/segmentar_sujeto.py) | Postproducción local selectiva con OpenCV (`cv2`): `delinear` silueta de un sujeto e igualar nitidez/grano/color (`aplicar-filtro`) sobre fondos reales sin regenerar |

## Flujo obligatorio (siempre estimar antes de gastar)

1. **Comprobar claves disponibles (sin leer valores):**
   ```powershell
   python -I .claude/skills/generacion-medios/scripts/generar_imagen.py listar
   python -I .claude/skills/generacion-medios/scripts/generar_video.py listar
   ```
   Si faltan claves para el proveedor elegido, indica al usuario abrir `herramientas/panel/panel.pyw`
   (pestaña **Claves API**) o configurar su variable de entorno. Nunca pidas pegar claves en el chat.
2. **Estimar antes de llamar a la API (dry-run offline):**
   ```powershell
   python -I .claude/skills/generacion-medios/scripts/generar_imagen.py estimar --proyecto runtimeVideosProjects/rtvp_<slug> --proveedor cloudflare
   python -I .claude/skills/generacion-medios/scripts/generar_video.py estimar --proyecto runtimeVideosProjects/rtvp_<slug> --proveedor ltx --modelo ltx-2-5-fast
   ```
   Revisa con el usuario:
   - cantidad de elementos a generar;
   - alertas de longitud de prompt (p. ej. límite de **2.048 caracteres** en Cloudflare `flux-1-schnell` o longitud URL en Pollinations);
   - si conviene **modo adaptativo de vistas individuales** + `montar-hoja` con FFmpeg;
   - consumo o costo estimado del proveedor elegido.
3. **Confirmación explícita (`AGENTS.md` §4 y §5):**
   - Recuerda en una línea la política de datos del proveedor elegido y anonimización de datos sensibles.
   - Si el proveedor consume créditos o factura (`gemini`, `fal`, `replicate`, `ltx`), pide confirmación explícita del gasto antes de ejecutar.
4. **Ejecutar generación:**
   - **Imágenes:** usa `generar_imagen.py generar ... --confirmo-privacidad` (y `--confirmo-costo` si es de pago). Para vistas individuales de modelos ligeros, genera cada vista y opcionalmente ensambla la hoja con `generar_imagen.py montar-hoja`.
   - **Video:** usa `generar_video.py generar ... --confirmo-privacidad --confirmo-costo`. Descarga los clips a `FinalClips/fc_###.mp4` sin sobrescribir archivos existentes.
5. **Verificación y cierre:**
   - Confirma que cada archivo existe en disco, supera `ffprobe` (dimensiones/duración válidas) y quedó registrado en `04_referencias/generacion_log.json` o `05_videos/generacion_log.json`.
   - En Fase 03, devuelve los archivos a `generacion-prompts` (módulo 01) para revisión visual y registro formal en `registry.json` (`GENERATED` → `REGISTERED` → `VALIDATED`).
   - En Fase 04→05, notifica a `runtimevideosoq` que los clips están listos en `FinalClips/` para iniciar `edicion-video`.
   - Declara siempre que todo archivo generado con estos scripts es **contenido generado con IA** (`AGENTS.md` §5).

## Reglas estrictas

- **Nunca** pidas, imprimas, guardes en texto plano ni registres en logs el valor de una API key.
- **Nunca** sobrescribas una imagen existente en `04_referencias/imagenes/` ni un clip existente en `FinalClips/` sin autorización explícita (`--sobrescribir`).
- **Nunca** lances un lote de pago sin haber ejecutado `estimar` y recibido confirmación del usuario.
- **Nunca** inventes capacidades de un modelo ni asumas cuotas no verificadas en `banco-skills/propios/`.
- **Nunca** modifiques `historia_final.md`, el estilo ni los prompts canónicos en silencio: si un prompt excede el límite de un proveedor ligero, usa modo de vistas individuales o pide confirmación para adaptarlo.

## Fuera de alcance

No desarrollas historias, no defines estilos, no diseñas grids ni prompts desde cero, no editas ni
mezclas el video final y no gestionas cuentas o pagos externos.
