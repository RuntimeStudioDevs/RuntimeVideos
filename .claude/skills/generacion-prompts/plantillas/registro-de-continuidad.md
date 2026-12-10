# Plantilla — Registro de continuidad

Estado de inicio y de fin de cada clip, y comparación del traspaso. Reglas en
[continuidad-entre-clips.md](../metodologia/continuidad-entre-clips.md). Se guarda como
`producciones/<slug>/06_registro-de-continuidad.md`.

---

```markdown
# Registro de continuidad — <título>

## Invariables del proyecto (no cambian en ningún clip salvo evento declarado)
| Activo | Rasgos invariables |
| --- | --- |
| CHARACTER_01 | <rostro, cabello, ropa completa, accesorios> |
| VEHICLE_01 | <modelo, color, accesorios> |
| LOCATION_01 | <arquitectura, colores, mobiliario fijo> |
| Global | <hora/noche continua, clima, formato> |

## Estado por clip

### CLIP_01 · 00:00–00:10 · Transición de entrada: APERTURA
| Elemento | Estado inicial | Estado final | Cambio y causa |
| --- | --- | --- | --- |
| CHARACTER_01 | Acera, a 6 m de la reja, de frente a la casa, saco al hombro derecho | Frente a la reja cerrada, quieto, saco al hombro | Camina hacia la reja (00:01–00:05) |
| VEHICLE_01 | Garaje, de frente a la puerta, apagada | Sin cambio | — |
| PROP_01 (regalos ×3) | Dentro del saco | Dentro del saco | — |
| Entorno | Noche, llovizna, farol encendido | Sin cambio | — |

### CLIP_02 · 00:10–00:20 · Transición de entrada: CONTINUA
| Elemento | Estado inicial | Estado final | Cambio y causa |
| --- | --- | --- | --- |
| … | … | … | … |

## Traspasos
| Par | Tipo de transición | ¿Inicio N+1 = Final N (+ transición)? | Diferencias y justificación |
| --- | --- | --- | --- |
| CLIP_01 → CLIP_02 | CONTINUA | ✅ | — |

## Contadores
| Objeto | Total inicial | Por clip (ubicación) | Total final |
| --- | --- | --- | --- |
| Regalos | 3 | C01: saco 3 · C03: árbol 2, saco 1 · … | 3 |

## Incidencias
- <error detectado, clip afectado, corrección aplicada, clips revisados en cascada>
```
