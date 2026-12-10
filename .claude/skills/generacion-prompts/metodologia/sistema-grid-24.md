# Sistema de grid de 24 celdas

Estándar para diseñar las hojas de referencia. **24 es la capacidad máxima, no una obligación
de llenar todas las celdas.** Se eligió el 24 porque se reparte en muchas formas rectangulares.

---

## 1. Distribuciones

La forma de cada celda depende de la distribución **y** de la proporción de la imagen completa:
ancho de celda = ancho de imagen ÷ columnas; alto de celda = alto de imagen ÷ filas.

| Distribución (col × fil) | Imagen sugerida | Forma de la celda | Ideal para |
| --- | --- | --- | --- |
| 12 × 2 | 16:9 | Muy vertical (≈ 0,3:1) | Turnaround de cuerpo entero en fila (frente, perfil, espalda…) de 1–2 personajes |
| 8 × 3 | 16:9 | Vertical 2:3 | Personaje: vistas de cuerpo entero + rostro + detalles |
| 6 × 4 | 16:9 | Casi cuadrada, algo horizontal (≈ 1,2:1) | Objetos, rostros y expresiones, materiales |
| 6 × 4 | 3:2 | Cuadrada | Objetos y detalles mezclados |
| 4 × 6 | 9:16 | Algo vertical (≈ 0,84:1) | Personaje en hoja vertical, mezcla de vistas y detalles |
| 4 × 6 | 2:3 | Cuadrada | Hojas mixtas en vertical |
| 3 × 8 | 9:16 | Horizontal 3:2 | Vehículos o ambientes en hoja vertical |
| 2 × 12 | 9:16 | Panorámica (≈ 3,4:1) | Franjas de ambiente, fachadas, recorridos |

Usa solo proporciones que el modelo de imagen admita. Si no admite la proporción ideal, elige la
distribución cuya celda se parezca más a la forma que necesitas.

### 1.1 Celdas combinadas
Un activo importante puede ocupar un bloque de celdas, por ejemplo 2 × 2 para una vista
principal grande. Un bloque cuenta como tantas celdas como ocupa y se identifica con la celda
superior izquierda más su tamaño: `C01 [2×2] = C01, C02, C09, C10` en un grid de 8 columnas.

### 1.2 Hojas más pequeñas
Si ocupas muchas menos de 24 celdas, puedes usar un grid menor (por ejemplo 4 × 3 = 12),
siempre que sea un divisor coherente del sistema. Dilo de forma explícita: «grid reducido de
12 celdas». Las celdas sin uso quedan **vacías a propósito** (fondo neutro liso) o se eliminan
reduciendo el grid; nunca se dejan para que el modelo las rellene.

## 2. Elegir la distribución

1. Identifica el **tipo dominante** de la hoja: personaje, ambiente, vehículo, objeto o mixta.
2. Define la **forma de celda** que necesita el contenido principal:
   - Cuerpo entero: vertical.
   - Vehículo de lado: horizontal.
   - Rostros y objetos pequeños: cuadrada.
   - Ambientes: horizontal o panorámica.
3. Cuenta las celdas necesarias según [especificacion-de-referencias.md](especificacion-de-referencias.md).
4. Elige la distribución que dé esa forma de celda y su capacidad cubra el total. Si el total
   supera 24, divide la hoja en dos.
5. Revisa la **legibilidad**: si las celdas quedan tan pequeñas que el modelo perderá detalle,
   reduce las celdas por hoja o divide la hoja.

## 3. Orden de lectura y numeración

- Siempre de izquierda a derecha y de arriba abajo: `C01` arriba a la izquierda y `C24` abajo
  a la derecha en un grid completo.
- La numeración de cada celda es global dentro de la hoja: `<ID_HOJA>/C07`.
- Agrupa las vistas de un mismo activo en celdas contiguas, por fila o por bloque.

## 4. Plan de asignación (obligatorio por hoja)

Datos de cabecera:

- ID de hoja.
- Distribución (columnas × filas).
- Capacidad.
- Celdas ocupadas.
- Celdas vacías a propósito.
- Proporción de la imagen.
- Orden de lectura.

Tabla de celdas:

| Celda | Activo (ID) | Vista o ángulo | Encuadre | Detalles obligatorios |
| --- | --- | --- | --- | --- |
| C01 | CHARACTER_01 | Frente, cuerpo entero | Cabeza a pies, centrado | Ribete blanco del traje, hebilla dorada |

El plan completo se guarda con [plan-de-referencias.md](../plantillas/plan-de-referencias.md).

## 5. Reglas de composición de la hoja

- Separación clara entre celdas: líneas delgadas o margen uniforme, del mismo color en toda la
  hoja.
- Un solo activo por celda, salvo celdas de relación de escala declaradas, por ejemplo
  «CHARACTER_01 junto a VEHICLE_01 para comparar tamaños».
- La escala de un mismo activo es igual en todas sus vistas de cuerpo entero.
- Etiquetas de texto: muchos modelos generan texto ilegible o inventado. Por defecto, pide
  **ninguna etiqueta** y usa el plan de celdas como clave. Solo pide etiquetas cortas si el
  modelo renderiza texto con fiabilidad y el usuario las quiere.
- Fondo neutro y controlado, salvo en las hojas de ambiente.
- Prohibido: personajes extra, objetos extra, vehículos duplicados, variaciones no pedidas,
  rasgos de un activo mezclados con otro y celdas vacías rellenadas por el modelo.

## 6. Ejemplo

```
HOJA: BOARD_CHAR_01 — Papá Noel
Distribución: 8 columnas × 3 filas (24 celdas) · Imagen 16:9 · Celdas verticales 2:3
Ocupadas: 20 · Vacías: C21–C24 (fondo gris neutro)

Fila 1 (cuerpo entero, misma escala):
C01 Frente · C02 Perfil izquierdo · C03 Espalda · C04 Perfil derecho
C05 Tres cuartos frontal izquierdo · C06 Tres cuartos frontal derecho
C07 Tres cuartos posterior · C08 Con el saco al hombro (frente)
Fila 2 (rostro y expresiones):
C09 Primer plano del rostro, neutro · C10 Sonrisa · C11 Sorpresa · C12 Gesto de silencio
C13 Perfil del rostro · C14 Detalle de barba y bigote · C15 Gorro, vista superior · C16 Detalle de los ojos y las cejas
Fila 3 (detalles):
C17 Cinturón y hebilla · C18 Guantes · C19 Botas, frente y lado · C20 Puños y ribete del traje
C21–C24 vacías
```

## 7. Límites prácticos

- Pocos modelos de imagen mantienen 24 celdas nítidas y coherentes. Si el modelo pierde
  identidad o detalle con muchas celdas, usa hojas de 8 a 12 celdas y reparte los activos en
  más hojas. El sistema de 24 sigue siendo el marco de numeración.
- Mejor dos hojas legibles que una sobrecargada.
