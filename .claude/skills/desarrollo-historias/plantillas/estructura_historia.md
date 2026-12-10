# Plantilla — Especificación final de la historia

Estructura obligatoria del documento final. Se usa **solo** cuando la validación de
[continuidad_y_coherencia.md §5](../metodologia/continuidad_y_coherencia.md) pasa (o el usuario
pide entregar con pendientes declarados). Todo su contenido sale de la ficha de trabajo
([ficha_de_especificaciones.md](ficha_de_especificaciones.md)).

## Reglas de redacción

- Idioma del usuario.
- Solo datos CONFIRMADOS y DEFINIDOS POR CLAUDE. Los DEFINIDOS POR CLAUDE se listan en la
  sección 13. Nada PROPUESTO puede aparecer como hecho.
- Los detalles menores sin definir se declaran en la sección 13, nunca se rellenan en silencio.
- Sección 2 en prosa narrativa, presente, cronológica: debe leerse como historia.
- Secciones 3–11: precisas, sin adornos, en listas o tablas.
- Prohibido: prompts de imagen/video, planos, encuadres, movimientos de cámara, instrucciones
  de edición, animación, audio o software.
- Omite subsecciones que no apliquen escribiendo «No aplica» (p. ej. sin vehículos).

---

```markdown
# ESPECIFICACIÓN FINAL DE LA HISTORIA — <Título>

## 1. Información general
- **Título:** …
- **Concepto central:** …
- **Premisa narrativa:** …
- **Género:** …
- **Tono:** …
- **Duración prevista:** … segundos
- **Formato narrativo:** <visual puro / con diálogo / con narrador; papel conceptual del sonido>
- **Descripción general:** <3–5 líneas>

## 2. Narrativa completa
<Relato en prosa, de principio a fin, en orden cronológico, integrando personajes, lugares,
objetos, colores, luz y acciones confirmadas. Debe explicar todo lo que ocurre.>

## 3. Especificación de personajes
### 3.1 <Nombre> — <rol>
- **Identidad:** edad aparente, presentación de género, rol.
- **Físico:** estatura, complexión, tono de piel, rostro, rasgos, cabello, barba, rasgos distintivos.
- **Vestuario:** cada prenda con color, material, textura, ajuste y estado; calzado; accesorios.
- **Comportamiento:** personalidad en acciones, expresiones, lenguaje corporal, forma de moverse, estado emocional por momento.
- **Relaciones:** …

## 4. Especificación de locaciones
### 4.1 <Locación>
- **Contexto geográfico:** …
- **Inmueble y arquitectura:** tipo, estilo, pisos, estructura.
- **Exterior:** fachada, materiales, colores, puertas, ventanas, techo, garaje, jardín, patio, rejas.
- **Entradas y salidas:** …
- **Interior:** espacios, mobiliario, decoración.
- **Distribución:** conexiones entre espacios.

## 5. Especificación de vehículos
### 5.1 Vehículo 1 — <marca modelo>
- **Modelo y año:** …
- **Tipo y carrocería:** …
- **Color y acabado:** …
- **Accesorios / modificaciones:** …
- **Rasgos reconocibles:** …
- **Estado:** …
- **Posición, orientación y rol:** …

## 6. Especificación de objetos y utilería
| ID | Objeto | Cant. | Aspecto (forma · color · material · tamaño) | Estado | Posición inicial | Posición final | Propósito |
| --- | --- | --- | --- | --- | --- | --- | --- |

## 7. Identidad visual y entorno
- **Momento:** hora, fecha, estación.
- **Clima y atmósfera:** …
- **Luz natural:** …
- **Luz artificial:** fuente, ubicación, color, intensidad, efecto y sombras.
- **Paleta:** dominantes, secundarios, acentos (HEX aproximado solo si aporta).
- **Materiales clave:** …
- **Estado de ánimo general:** …

## 8. Desglose cronológico de eventos
### E01 — <nombre> (≈ … s, acumulado … s)
- **Situación inicial:** …
- **Personajes:** …
- **Locación:** …
- **Acciones:** …
- **Objetos:** …
- **Resultado:** …
- **Transición:** …

## 9. Acciones e interacciones de personajes
### <Acción> (E0X)
- **Quién / qué / dónde / cómo:** …
- **Objetos:** …
- **Posición inicial → dirección → posición final:** …
- **Interacción con el entorno y otros personajes:** …
- **Resultado e inmediatamente después:** …

## 10. Relaciones espaciales
<Posiciones relativas de entradas, espacios, mobiliario, vehículos, objetos y personajes;
recorridos principales con origen y destino.>

## 11. Reglas de continuidad
- **Elementos invariables:** <lo que no cambia en toda la historia>
- **Cambios de estado:** `<elemento>: A → B (E0X, causa)`
- **Reglas del mundo:** <qué es posible y qué no>

## 12. Validación narrativa y lógica
| # | Criterio | Resultado | Nota |
| --- | --- | --- | --- |
| 1 | Idea central clara | ✅ | |
| 2 | Duración establecida | ✅ | |
| … | (los 16 criterios de la validación final) | | |

- **Duración:** suma de eventos … s vs. duración prevista … s.
- **Coherencia:** …
- **Viabilidad dentro del mundo ficticio:** …

## 13. Especificaciones finales
- **Rasgos fijos que definen la historia:** <5–10 puntos imprescindibles>
- **Decisiones definidas por Claude (delegadas):** …
- **Detalles intencionalmente sin definir:** …
```
