# Informe de edición — __PROJECT_NAME__

> Proyecto `__PROJECT_ID__` · Fase 05 (edición) · Versión del plan __PLAN_VERSION__ · __FECHA__
> Este informe es la versión legible de `plan_edicion.json`, `exportaciones.json` y los
> análisis. Si algo no coincide, mandan los JSON.

## 1. Resumen

| Campo | Valor |
| --- | --- |
| Video final | `06_edicion/renders/final/__ARCHIVO__` (`RENDER_###`) |
| Duración | __DURACION__ s |
| Formato | __ANCHO__×__ALTO__ · __FPS__ fps · __ASPECTO__ · __CODECS__ |
| Sonoridad | __LUFS__ LUFS integrados · pico verdadero __TP__ dBTP |
| Modo | SUPERVISADO / AUTOMÁTICO |
| Motor | FFmpeg / Concat / mixto |
| Estado | QC_PASSED / APPROVED / QC_FAILED |
| Origen | **Contenido generado con IA** (AGENTS.md §5). Márcalo como tal al publicarlo |

## 2. Clips recibidos

| Clip | Archivo | Duración | Formato | Correspondencia | Estado |
| --- | --- | --- | --- | --- | --- |
| CLIP_001 | fc_001.mp4 | … | … | MATCH / PARTIAL / MISMATCH / UNVERIFIED | VALID / ISSUES / UNUSABLE |

Huecos o archivos inesperados: …

## 3. Hallazgos previos y su tratamiento

| Hallazgo | Clip y tramo | Tipo y gravedad | Tratamiento | Decidido por |
| --- | --- | --- | --- | --- |
| FND_003_01 | CLIP_003 · 06.0–08.0 | CHARACTER_CHANGE · MAJOR | Recortado en 06.0 | usuario |

## 4. Montaje

| Segmento | Origen (entrada → salida) | Línea de tiempo | Transición | Eventos | Justificación |
| --- | --- | --- | --- | --- | --- |
| SEG_001 | CLIP_001 0.00→… | 0.00→… | Corte | EVENT_001 | … |

**Descartes:** … (clip o tramo, motivo y quién lo decidió)

**Cobertura narrativa:** todos los `EVENT_###` cubiertos / ausencias aprobadas: …

## 5. Música y sincronización

- Fuente: archivo local / enlace (derechos confirmados el …) / sin música.
- BPM __BPM__ (confianza …), compás …, tonalidad … (estimada).
- Estructura: secciones con sus tiempos.
- Sincronías clave:

| Momento musical | Tiempo | Momento visual | Justificación |
| --- | --- | --- | --- |
| MRK_004 golpe | 00:12.50 | Cierre de la puerta (SEG_003) | Acento coincide con el impacto |

- Letra: no aplica / estimada (revisar) / revisada por el usuario.

## 6. Color

- Grupos de escena: …
- Corrección técnica por segmento: … (filtros y medidas antes y después)
- Gradación creativa: cómo se aplicó el ADN del estilo `estilo_XX`.

## 7. Audio

- Audio original: conservado, atenuado o silenciado por segmento, con su motivo.
- Música: tramo usado, ganancia, fundidos y atenuación.
- Efectos y silencios: … (con procedencia y licencia).
- Masterización: objetivo y valores medidos.

## 8. Control de calidad

| Control | Resultado | Detalle |
| --- | --- | --- |
| TECH_01 Decodificación | PASS | |
| … | | |
| SRC_01 Originales intactos | PASS | SHA-256 iguales al inventario |

## 9. Herramientas y autorizaciones

| Herramienta | Versión | Uso |
| --- | --- | --- |
| ffmpeg | … | … |

Autorizaciones: instalaciones, modelos descargados, descarga de audio (fecha y alcance).

## 10. Pendientes y recomendaciones

- Clips que conviene regenerar (`CLIP_###`, motivo y evento afectado).
- `WARNING` aceptadas y su impacto.
- Siguientes pasos.
