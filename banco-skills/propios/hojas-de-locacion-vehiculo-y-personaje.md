# Hojas de referencia de locaciones, vehículos y personajes (vistas y celdas)

> Huecos 4 y 18 · Apoya a: `generacion-prompts` módulo 01 (fase 03) · Respeta
> `generacion-prompts/metodologia/sistema-grid-24.md`: este documento solo define **qué vistas**
> poner por tipo de entidad.

## Alcance

- **Cubre:** la selección de vistas y el contenido de las celdas por tipo de entidad, dentro del
  grid de 24 celdas.
- **No cubre:**
  - la distribución del grid ni las reglas de composición (ver `sistema-grid-24.md`);
  - el estilo, que viene de la fase 02.

## Entradas obligatorias

1. La entidad en `ficha_especificaciones.json`, con su ID.
2. Los clips donde aparece (`plan_clips.json` o `storyboard.md`), para saber qué vistas se usarán
   de verdad.

## Vistas por tipo de entidad (se eligen solo las necesarias)

| Tipo | Vistas base (obligatorias) | Vistas según uso en clips |
| --- | --- | --- |
| **Personaje** | Frente, tres cuartos, perfil y espalda (cuerpo entero, misma escala); primer plano del rostro de frente | Expresiones que exige la historia; manos u objetos que lleva; vestuario alternativo **solo si la historia lo cambia** |
| **Vehículo** | Frente, trasera, lateral izquierdo, lateral derecho, tres cuartos delantero y cenital | Interior (si se ve dentro); puertas abiertas o cerradas (si cambian); detalles únicos (daños, color) |
| **Locación exterior** | Plano general establecedor; vistas desde las 2–4 direcciones que usan los clips; plano a altura de los ojos | Puntos clave de acción; variantes de luz **solo si** la historia cambia de hora |
| **Locación interior** | Vista general desde la entrada; vista inversa (contraplano); planta o vista cenital simple | Rincones de acción; fuentes de luz prácticas visibles |
| **Objeto o utilería** | Frente, tres cuartos y detalle de su rasgo identificador; escala junto a una mano o un personaje | Estados (abierto o cerrado, lleno o vacío) si cambian en la historia |

## Reglas duras

- NUNCA pidas vistas que ningún clip va a usar: ocupan celdas y diluyen el detalle.
- NUNCA cambies la hora, el clima o la estación de una locación respecto a la historia.
- NUNCA añadas personas a las hojas de locación ni a las de vehículo, salvo la celda de escala
  declarada.
- Vehículos y objetos: **sin marcas, logotipos ni matrículas legibles**; se describen de forma
  genérica.
- SIEMPRE: misma escala, misma luz neutra (salvo en las hojas de ambiente) y mismo fondo en todas
  las vistas de una entidad.

## Verificación

| Control | PASS si |
| --- | --- |
| Vistas base | Todas las vistas obligatorias de su tipo están en el plan de celdas |
| Uso real | Cada vista extra está justificada por un clip concreto |
| Fidelidad | Cada celda cita solo rasgos de la ficha de especificaciones |
| Limpieza | Sin marcas, sin personas extra y sin celdas rellenas por el modelo |

## Salida

El plan de celdas en `04_referencias/plan_grids.json`, con el formato de `generacion-prompts`.
