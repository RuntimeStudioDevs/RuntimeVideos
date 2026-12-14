# Control de calidad y validación final (Etapa 3)

Controles que aplica el orquestador en cada etapa y antes de cerrar el proyecto. Cada punto se
marca como ✅ (cumple), ⚠️ (desviación menor, se declara) o ❌ (error que hay que corregir antes
de entregar).

---

## 1. Etapa 1 — Referencias

- [ ] Todos los activos del inventario tienen cobertura (matriz sin huecos).
- [ ] La cobertura de cada activo corresponde a su nivel de importancia.
- [ ] Cada grid tiene distribución, capacidad, celdas ocupadas, proporción y orden de lectura
      declarados.
- [ ] La asignación de celdas es clara: un activo y una vista por celda, salvo las celdas de
      escala declaradas.
- [ ] Los personajes críticos tienen frente, perfil, espalda, tres cuartos y rostro.
- [ ] Las locaciones están documentadas: exterior, cada interior y la distribución si importa.
- [ ] Los vehículos se reconocen: 6 vistas mínimas por unidad y diferencias entre unidades.
- [ ] Los objetos se identifican, con la cantidad exacta.
- [ ] Los colores, materiales y proporciones coinciden con la historia.
- [ ] El estilo (su ADN) está aplicado de forma consistente.
- [ ] Cada prompt es autocontenido e incluye los 18 elementos obligatorios.
- [ ] Hay restricciones contra duplicados, variaciones y mezcla de activos.
- [ ] Ningún prompt incluye marcas comerciales de cámaras, lentes ni productos protegidos.
- [ ] Si ya hay imágenes generadas, pasaron revisión visual (media ≥ 3,5 en 5 ejes, sin eje < 3 y
      sin defectos anti-«slop»: piel plástica, dedos extra, texto deformado o *teal-orange* fuera
      de estilo).
- [ ] No hay duplicación innecesaria entre hojas.
- [ ] El registro de referencias está en estado `PROMPT_LISTO` y no afirma que haya imágenes
      generadas.

## 2. Etapa 2 — Prompts de video (por clip)

- [ ] Describe el evento correcto de la historia, sin eventos inventados.
- [ ] La progresión se entiende y las acciones caben en la duración del clip.
- [ ] El desglose temporal cubre de `00:00` a la duración del clip.
- [ ] La identidad de los personajes es estable: se copió la especificación canónica.
- [ ] Las posiciones físicas y los recorridos tienen sentido en la locación.
- [ ] Las condiciones ambientales son coherentes con el tiempo global.
- [ ] Las referencias son correctas, solo las relevantes, con IDs existentes y las pendientes
      marcadas.
- [ ] El estado final sirve de inicio al siguiente clip, o la transición está declarada.
- [ ] El prompt es autocontenido: no contiene «como antes», «el mismo» ni «la casa ya
      establecida».
- [ ] Es compatible con el modelo elegido: longitud, formato temporal y número de referencias.
- [ ] Las restricciones de la sección K son relevantes para el clip.
- [ ] Los planos detalle (*insert shots*) no arrastran etiquetas de personaje completo innecesarias,
      los cierres de acción contemplan una pausa breve (`hold`) y las transiciones en clips > 5 s
      concentran el cambio en una ventana de ~3 s.

## 3. Validación global (Etapa 3)

| Dimensión | Comprobación |
| --- | --- |
| Fidelidad narrativa | Todos los eventos de la historia están representados, en orden, sin añadidos ni omisiones |
| Fidelidad visual | El ADN del estilo y las especificaciones canónicas se respetan en todas las hojas y clips |
| Cobertura temporal | Los clips cubren de `00:00` a la duración total sin huecos ni solapes |
| Coherencia temporal | Los saltos y transiciones están declarados |
| Coherencia espacial | Las posiciones y los recorridos son posibles en la distribución definida |
| Continuidad de personajes | Mismo rostro, ropa y accesorios; entradas y salidas justificadas |
| Continuidad de objetos | Cantidades y posiciones coherentes |
| Continuidad de vehículos | Modelo, color, posición y orientación coherentes |
| Conexión con referencias | Cada activo de cada clip tiene una referencia asignada o está marcado como pendiente; todas las referencias usadas existen en el registro |
| Imágenes reales | Ninguna referencia figura como disponible sin que el usuario la haya entregado o confirmado |

## 4. Reglas de resultado

- Si hay algún ❌, no declares el proyecto como VALIDADO. Corrige y vuelve a validar.
- Las ⚠️ se listan en la entrega junto con su impacto.
- No sacrifiques la precisión narrativa por complejidad innecesaria en el prompt.
- No añadas eventos creativos ausentes de la historia sin la aprobación del usuario.
- Entrega un resumen de la validación: total de hojas, clips, cobertura, ⚠️ y pendientes
  (por ejemplo, imágenes por generar).
