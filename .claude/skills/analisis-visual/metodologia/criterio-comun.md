# Criterio común: la ficha por referencia

Todas las referencias se analizan con **los mismos campos y las mismas escalas**, sean imágenes
o videos y las rellene el motor que sea (Claude, Gemini manual, Gemini API o Groq API). Así un
estilo creado con varias referencias sale de comparar datos equivalentes, no textos redactados
cada vez de una forma.

| Pieza | Ruta | Función |
| --- | --- | --- |
| Esquema de la ficha | [../esquemas/reference-sheet.schema.json](../esquemas/reference-sheet.schema.json) | **Fuente única** de campos y valores permitidos |
| Umbrales | [../esquemas/criterio-umbrales.json](../esquemas/criterio-umbrales.json) | Convierte mediciones en valores de escala |
| Validador | `python -I scripts/ficha_lib.py validar <ficha.json>` | Comprueba la ficha contra el esquema |

## 1. Forma de cada campo

```json
"hardness": { "value": "SOFT", "evidence": "OBS", "note": "sombras de borde difuso bajo el vehículo" }
```

- `value`: uno de los valores permitidos del esquema (o lista, texto o número según el campo).
- `evidence`: `OBS` observado · `MED` medido · `INF` inferido · `EST` estimado · `NONE`.
- `note`: el indicio. Obligatorio en la práctica para `INF` y `EST`.
- `DESCONOCIDO` (evidencia `NONE`): no se puede saber con lo disponible. Nunca se rellena por
  suposición.
- `NO_APLICA`: el campo no corresponde (montaje y audio en una imagen; audio en un video mudo).

Los nombres de campo y los valores van en inglés porque los rellenan también IA externas; las
notas, en el idioma del usuario.

## 2. Campos automáticos (`x-auto`): los decide la medición

Se calculan en `scripts/preparar_referencia.py` con los umbrales de `criterio-umbrales.json`. La
misma entrada da siempre el mismo valor. Ningún motor los cambia: si un motor opina distinto, se
conserva la medición y el conflicto queda en `confidence.limitations`.

| Campo | Medida | Escala (criterio v1.0) |
| --- | --- | --- |
| `light.key` | mediana de luminancia (p50) | LOW ≤ 0,30 < MEDIUM ≤ 0,65 < HIGH |
| `light.contrast` | rango p5–p95 de luminancia | LOW ≤ 0,45 < MEDIUM ≤ 0,75 < HIGH |
| `color.saturation` | saturación media | MUTED ≤ 0,20 < MODERATE ≤ 0,45 < HIGH |
| `color.temperature` | R−B en medios tonos | VERY_COLD ≤ −0,10 < COLD ≤ −0,03 < NEUTRAL ≤ 0,03 < WARM ≤ 0,10 < VERY_WARM |
| `color.split_toning` | sombras y altas con temperatura de signo opuesto | YES / NO |
| `texture.vignette` | caída de luminancia esquinas/centro | NO ≤ 0,15 < YES |
| `editing.pace` | duración media de plano (s) | FRANTIC ≤ 0,8 < FAST ≤ 2 < MEDIUM ≤ 4 < SLOW |
| `audio.loudness` | sonoridad integrada (LUFS, EBU R128) | QUIET ≤ −23 < NORMAL ≤ −12 < LOUD |

En video, las medidas de luz y color son la **mediana de un fotograma clave por plano**, y la
paleta sale de la hoja de contactos (todos los planos).

Los umbrales de contraste, saturación, temperatura extrema, ritmo y sonoridad se propusieron con
pocas mediciones previas y el usuario los aprobó como v1.0 el 2026-12-10; conviene recalibrarlos
cuando haya más referencias analizadas. Si se ajustan, se sube `criteria_version`: el
comparador avisa si mezcla fichas de versiones distintas.

## 3. Campos observados: cómo decidir el valor

Regla general: elige el valor que describe **la mayor parte del tiempo o del encuadre**. Si en un
video conviven varios con peso parecido, usa `MIXED` (cuando existe) y detalla en la nota.

**Contenido**
- `time_of_day`: `GOLDEN_HOUR` = sol bajo y cálido con sombras largas; `BLUE_HOUR` = cielo azul
  sin sol directo, antes del amanecer o tras el ocaso; `INDOOR_UNDEFINED` = interior sin pistas.
- `era`: la que sugieren vestuario, vehículos y tecnología; `TIMELESS` si nada la fija.

**Composición**
- `framing_rule`: `NEGATIVE_SPACE` cuando el vacío ocupa más de la mitad del encuadre a
  propósito; `CHAOTIC` cuando no hay organización reconocible (típico de captura espontánea).
- `density`: `MINIMAL` (1–2 elementos), `BALANCED`, `DENSE` (muchos elementos compitiendo).

**Cámara**
- `movement`: `HANDHELD_STABLE` = respiración leve; `HANDHELD_SHAKY` = sacudidas visibles;
  `GIMBAL` = flotante sin vibración; `DOLLY_TRACKING` = desplazamiento suave sobre un eje.
  En una imagen: lo que sugiere el desenfoque de movimiento, o `STATIC`.
- `capture_device`: `PHONE` = gran angular con HDR agresivo, nitidez procesada y aspecto 9:16
  habitual; `FILM` = grano orgánico, halación, latitud de película. Si no hay pistas, `DESCONOCIDO`.
- `lens_mm`: siempre `EST`, en rango equivalente a 35 mm («16-24»).

**Luz**
- `hardness`: `HARD` = borde de sombra nítido; `SOFT` = borde difuso; `MIXED` = ambas.
- `direction`: respecto a la cámara; `AMBIENT_DIFFUSE` si no hay dirección dominante (nublado).

**Color**
- `look`: `TEAL_ORANGE` = sombras cian y pieles/altas anaranjadas; `VINTAGE_FADED` = negros
  levantados y saturación baja; `FILM_EMULATION` = curva y grano de película sin desvaído;
  `HIGH_CONTRAST_PUNCHY` = contraste y saturación altos de redes.
- `palette`: la del script (`MED`); añade a mano los acentos pequeños importantes (`OBS`).

**Textura**
- `grain`: `FINE` solo visible al ampliar; `HEAVY` visible a tamaño normal.
- `sharpness`: `OVERSHARPENED` = halos blancos en los bordes (típico de celular).

**Montaje (video)**
- `transitions`: todas las que aparecen. `JUMP_CUT` = corte dentro del mismo plano.
- `cut_sync_to_music`: `YES` si la mayoría de cortes cae en golpes de la música; `PARTIAL` si
  algunos; `NO_MUSIC` si no hay música.
- `continuity`: `SOCIAL_JUMP_CUTS` = cortes cortos con ritmo de redes; `MONTAGE` = planos de
  ideas o momentos distintos unidos por música o tema.

**Audio (video)**
- No hay detección local de BPM ni identificación de canciones: `bpm` solo como `EST` (o
  `DESCONOCIDO`) y `genre` descriptivo («trap lento con bajos saturados»), sin nombrar obra ni
  artista.

**Voz y letras**: los rellena Whisper local (`speech`, `MED`). Es transcripción automática:
revisarla antes de citarla, y no reproducir letras completas con derechos en entregables.

**Texto en pantalla**: `items` con tiempos y el texto leído, sin marcas ni datos personales.

**Narrativa** (también en imágenes: la historia implícita de la escena)
- `hook_type` y `hook_seconds`: qué retiene la atención al inicio y cuánto dura.
- `structure`: `SETUP_PAYOFF` = preparación y remate; `ESCALATION` = la misma situación crece;
  `REVEAL` = algo oculto se descubre; `LOOP` = el final enlaza con el inicio.
- `beats`: cada tramo con su función (`HOOK`, `SETUP`, `ESCALATION`, `TWIST`, `CLIMAX`,
  `PAYOFF`, `RESOLUTION`, `CTA`, `LOOP_POINT`) y una descripción **abstracta**: «un objeto
  cotidiano aparece a escala imposible», no «el hámster gigante aplasta el bus de la calle 10».
- `premise_abstract`: la premisa en una frase reutilizable. Nunca trama, personajes ni diálogos
  de la referencia.
- `universe`: `GROUNDED_SURREAL` = mundo real con un elemento imposible tratado como real.

**Confianza**: `HIGH` solo si la referencia es nítida, completa y los campos clave son `OBS`/`MED`.

## 4. Qué se compara

`scripts/comparar_fichas.py` agrupa cada campo comparable (escalas, listas y números):

| Estado | Significado | Uso en el estilo |
| --- | --- | --- |
| `COMUN` | Mismo valor en todas las referencias | Candidato a **ADN** |
| `PARCIAL` | Listas con elementos comunes y otros propios | Lo común es ADN; el resto, flexible |
| `VARIABLE` | Valores distintos | **Variable permitida** |
| `SOLO_UNA` | Solo aplica a una referencia (p. ej. campos de video con un solo video) | No es ADN demostrado |
| `INCOMPLETO` | Alguna referencia tiene `DESCONOCIDO` | Revisar antes de decidir |
| `TEXTO` | Campo libre (sujetos, locación, premisa…) | Síntesis manual |

Entre motores de una misma referencia: `COINCIDE`, `DIFIERE`, `FALTA`, y se resuelve con las
reglas de [analisis-con-ia-externa.md](analisis-con-ia-externa.md) §3.
