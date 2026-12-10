# Plantilla — Plan de clips

Configuración, segmentación y mapeo de referencias de la Etapa 2. Reglas en
[segmentacion-temporal.md](../metodologia/segmentacion-temporal.md). Se guarda como
`producciones/<slug>/04_plan-de-clips.md`.

---

```markdown
# Plan de clips — <título>

## 1. Configuración del proyecto
| Campo | Valor | Fuente |
| --- | --- | --- |
| Título | … | historia |
| Estilo | estilo_XX — <nombre> | estilos |
| Duración total | … s | historia / usuario |
| Duración por clip | … s | usuario |
| Número de clips | N completos + <resto> | cálculo |
| Tratamiento del resto | <clip corto de X s / ajuste aprobado / no aplica> | usuario / documentación |
| Modelo de video | … | usuario |
| Límites del modelo | duraciones: … · prompt máx.: … · referencias por clip: … · tipo de referencia: … · marcas de tiempo: sí/no | documentación (enlace) / usuario |
| Formato / proporción | … | estilo / usuario |
| Disponibilidad de referencias | X de Y hojas GENERADAS/VALIDADAS | registro |

## 2. Unidades de acción de la historia
| Evento | Intervalo global | Duración | Descripción breve | ¿Duración estimada? |
| --- | --- | --- | --- | --- |
| E01 | 00:00–00:06 | 6 s | … | No |

## 3. Segmentación temporal
| Clip | Inicio global | Fin global | Duración | Eventos cubiertos | Evento narrativo principal | Transición de entrada | Tipo de corte de salida |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CLIP_01 | 00:00 | 00:10 | 10 s | E01, E02 (inicio) | … | Apertura | Movimiento continuo |

Verificación: inicio 00:00 ✅ · sin huecos ✅ · sin solapes ✅ · fin = duración total ✅ · todos
los eventos cubiertos ✅

## 4. Mapeo de referencias por clip
Máximo de referencias que admite el modelo por clip: <n>

| Clip | Activos presentes | Referencia asignada (hoja/celdas) | Estado de la referencia | Prioridad | Excluidas y motivo |
| --- | --- | --- | --- | --- | --- |
| CLIP_01 | CHARACTER_01, LOCATION_01, PROP_01 | BOARD_CHAR_01 (C01–C08), BOARD_LOC_01 (C01–C04), BOARD_PROP_01 (C01) | VALIDADA / PENDIENTE | 1, 2, 4 | — |

Prioridad: 1 identidad de personaje · 2 locación · 3 vehículo · 4 objeto · 5 estilo.
```
