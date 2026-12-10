# Mejora local de clips: interpolación, escalado, ruido y estabilización

> Hueco 12 · Apoya a: `edicion-video` (normalización de segmentos)

## Alcance

- **Cubre:** las mejoras técnicas que se pueden hacer con FFmpeg instalado, y cuándo **no**
  hacerlas.
- **No cubre:** herramientas de IA externas (RIFE, Real-ESRGAN, Topaz y similares): requieren
  instalación o servicio, y por tanto la autorización del usuario.

## Principio

Cada mejora debe resolver un **problema medido o visto** en el análisis del clip. Sin hallazgo,
no hay mejora. Ninguna mejora añade detalle real: escalar o interpolar **inventa** píxeles o
fotogramas.

## Recetas (filtros verificados en el FFmpeg instalado)

| Problema `[OBS]`/`[MED]` | Receta | Riesgo |
| --- | --- | --- |
| FPS distinto al de salida | `fps=24` (duplica o descarta fotogramas, seguro) | Leve tartamudeo en paneos |
| Cámara lenta suave pedida por el plan | `minterpolate=fps=48:mi_mode=mci:mc_mode=aobmc:vsbmc=1` y después `setpts` | Artefactos de deformación en bordes y manos: revisar fotograma a fotograma |
| Resolución menor a la de salida | `scale=W:H:flags=lanczos`, más un enfoque leve opcional con `cas=0.3` | Solo agranda; no recupera detalle |
| Ruido o grano no deseado | `hqdn3d=2:1:3:3` (rápido) o `nlmeans=s=2` (lento) | Piel plastificada si se exagera |
| Temblor de cámara no intencional | Dos pasadas: `vidstabdetect=result=06_edicion/trabajo/t.trf` y `vidstabtransform=input=06_edicion/trabajo/t.trf:smoothing=15:zoom=2` | Recorta bordes (zoom); no usar si el temblor es parte del estilo |
| Parpadeo de exposición | `deflicker=size=5` | Puede suavizar cambios de luz intencionales |

## Reglas duras

- NUNCA apliques una mejora «por defecto» a todos los clips.
- NUNCA estabilices si el ADN del estilo incluye cámara en mano o temblor.
- NUNCA presentes un clip escalado o interpolado como si tuviera más calidad de origen:
  regístralo en `plan_edicion.json` (`risks`) y en el informe.
- NUNCA instales ni uses herramientas de IA externas sin autorización explícita.

## Verificación

| Control | PASS si |
| --- | --- |
| Causa | Cada mejora referencia un hallazgo (`FND_###_##`) |
| Resultado | Comparación de fotogramas antes y después sin artefactos nuevos visibles |
| Duración | La duración del segmento tras la mejora es igual a la planificada (± 1 fotograma) |
| Registro | Filtro exacto y motivo en `plan_edicion.json` |
