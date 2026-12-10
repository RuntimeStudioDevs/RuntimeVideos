# Plantilla — Inventario de activos

Base común de las dos etapas. Los IDs que se crean aquí se usan sin cambios en las hojas de
referencia, en los prompts de video y en el registro de continuidad. Se guarda como
`producciones/<slug>/01_inventario-de-activos.md`.

## Convención de IDs

| Categoría | Formato | Ejemplo |
| --- | --- | --- |
| Personaje | `CHARACTER_NN` | `CHARACTER_01` |
| Locación / ambiente | `LOCATION_NN` | `LOCATION_02` |
| Vehículo (uno por unidad) | `VEHICLE_NN` | `VEHICLE_01` |
| Objeto / utilería | `PROP_NN` | `PROP_03` |
| Elemento especial | `SPECIAL_NN` | `SPECIAL_01` |

Los IDs no se reutilizan. Si un activo se elimina, su ID queda retirado.

**Especificación canónica:** es el bloque de texto en inglés (o en el idioma de los prompts) que
se copia **literalmente** en todos los prompts donde aparece el activo. Se escribe una sola vez y
solo se cambia si el usuario cambia la historia.

---

```markdown
# Inventario de activos — <título>

Fuentes: historia <ruta/origen, fecha> · estilo <estilo_XX>
Estados de dato: [C] confirmado · [D] definido por Claude (delegado) · [P] propuesto · [?] pendiente

## Resumen
| ID | Nombre | Categoría | Importancia | Clips donde aparece | Hoja(s) |
| --- | --- | --- | --- | --- | --- |
| CHARACTER_01 | … | Personaje | Crítico | … | BOARD_CHAR_01 |

## A. Personajes
### CHARACTER_01 — <nombre>
- Rol: … [ ]
- Importancia: Crítico / Principal / Secundario
- Edad aparente, complexión, estatura: … [ ]
- Rostro y rasgos: … [ ]
- Cabello / vello facial: … [ ]
- Vestuario (prenda · color + HEX · material · ajuste): … [ ]
- Calzado: … [ ] · Accesorios: … [ ]
- Rasgos distintivos: … [ ]
- Expresiones necesarias: … 
- Variaciones necesarias: …
- **Especificación canónica:**
  > <descripción completa y autocontenida, en el idioma de los prompts>

## B. Locaciones
### LOCATION_01 — <nombre>
- Tipo (exterior / interior / habitación): … [ ]
- Arquitectura y materiales: … [ ]
- Colores: … [ ]
- Distribución y accesos: … [ ]
- Mobiliario / elementos fijos: … [ ]
- Luz (fuentes, color, intensidad) y clima: … [ ]
- **Especificación canónica:**
  > …

## C. Vehículos
### VEHICLE_01 — <marca modelo>
- Marca / modelo / año: … [ ]
- Color + acabado + HEX: … [ ]
- Carrocería / configuración: … [ ]
- Accesorios / modificaciones: … [ ]
- Diferencias con otras unidades: … [ ]
- Ángulos en que se verá: …
- **Especificación canónica:**
  > …

## D. Objetos
### PROP_01 — <nombre>
- Cantidad: … [ ] · Tamaño / escala: … [ ]
- Forma, color, material, textura: … [ ]
- Estado: … [ ] · Posición inicial: … [ ]
- Propósito narrativo: …
- **Especificación canónica:**
  > …

## E. Especiales
### SPECIAL_01 — <nombre>
- Tipo: … · Descripción: … [ ]
- **Especificación canónica:**
  > …

## Pendientes y conflictos
- …
```
