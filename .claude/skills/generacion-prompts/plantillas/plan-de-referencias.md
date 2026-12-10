# Plantilla — Plan de referencias

Matriz de cobertura y plan de grid de cada hoja. Reglas en
[sistema-grid-24.md](../metodologia/sistema-grid-24.md) y
[especificacion-de-referencias.md](../metodologia/especificacion-de-referencias.md). Se guarda
como `producciones/<slug>/02_plan-de-referencias.md`.

---

```markdown
# Plan de referencias — <título>

Modelo de imagen: <nombre> · Proporciones admitidas: … · Fuente: …

## 1. Hojas planificadas
| ID hoja | Tipo | Activos | Distribución | Capacidad | Ocupadas | Proporción imagen | Motivo de la agrupación/separación |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BOARD_CHAR_01 | Personaje | CHARACTER_01 | 8×3 | 24 | 20 | 16:9 | Protagonista crítico, hoja propia |

## 2. Matriz de cobertura
| Activo | Importancia | Hoja | Celdas | Vistas cubiertas | ¿Cobertura mínima? |
| --- | --- | --- | --- | --- | --- |
| CHARACTER_01 | Crítico | BOARD_CHAR_01 | C01–C20 | Turnaround, rostro, 4 expresiones, detalles | ✅ |

Activos sin cobertura: <ninguno / lista>

## 3. Plan de cada hoja

### BOARD_CHAR_01 — <título descriptivo>
- Distribución: <col> columnas × <fil> filas · Capacidad: 24 · Ocupadas: N
- Proporción de imagen: … · Forma de celda: …
- Orden de lectura: izquierda → derecha, arriba → abajo
- Celdas combinadas: <ninguna / C01 [2×2] = …>
- Celdas vacías a propósito: <lista> (fondo neutro liso)
- Fondo: … · Luz de la hoja: …

| Celda | Activo | Vista / ángulo | Encuadre | Detalles obligatorios |
| --- | --- | --- | --- | --- |
| C01 | CHARACTER_01 | Frente | Cuerpo entero | … |
| C02 | CHARACTER_01 | Perfil izquierdo | Cuerpo entero | … |

(Repetir el bloque para cada hoja.)

## 4. Control de calidad de la Etapa 1
<resultado de la sección 1 de control-de-calidad.md>
```
