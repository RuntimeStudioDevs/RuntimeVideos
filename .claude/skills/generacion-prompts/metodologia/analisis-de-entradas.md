# Etapa 0 — Análisis y validación de entradas

Objetivo: reunir las fuentes de verdad sin pedir al usuario lo que ya está disponible y detectar
los conflictos antes de escribir prompts.

---

## 1. Dónde buscar (en este orden)

1. **Conversación actual:** documento final de `desarrollo-historias`, estilo citado o pegado,
   imágenes adjuntas, modelos o duraciones que se hayan mencionado.
2. **Carpeta de producción** `producciones/<slug>/00_estado.md` (ver [orquestacion.md](orquestacion.md)).
3. **Archivos del proyecto:** documentos con «ESPECIFICACIÓN FINAL DE LA HISTORIA» u otra
   historia guardada (búscalos con Glob y Grep).
4. **Biblioteca de estilos:** `.claude/skills/estilos/SKILL.md`, que contiene el catálogo, y la
   ficha `estilo_XX/ESTILO.md` del estilo elegido. Lee `analisis_referencia.md` solo si
   necesitas un detalle fino.

Solo si una fuente esencial no aparece, pídela de forma concreta: «No encuentro la historia
final. ¿Me la pegas o me indicas el archivo?».

## 2. Lista de entradas

| Entrada | Esencial | Qué hacer si falta |
| --- | --- | --- |
| Historia completa (narrativa + desglose cronológico) | Sí | Pedirla. Si es solo una idea, recomendar pasar antes por `desarrollo-historias` |
| Estilo visual | Sí | Pedir qué estilo del catálogo usar. No elegirlo por tu cuenta |
| Fichas de personajes, locaciones, vehículos y objetos | Sí para la Etapa 1 | Extraerlas de la historia; si faltan datos, preguntar solo los esenciales |
| Duración total | Sí para la Etapa 2 | Tomarla de la historia o preguntar |
| Duración de cada clip | Sí para la Etapa 2 | Preguntar |
| Modelo de imagen | Condicional | Preguntar si cambia el formato, la longitud o el soporte de grids |
| Modelo de video | Condicional | Preguntar si cambia la duración, las referencias o el formato |
| Imágenes de referencia existentes | No | Registrarlas si las hay |

## 3. Validar la historia

- ¿Es una historia **especificada** y no solo una idea? Para comprobarlo, mira si hay
  personajes con apariencia definida, locaciones, eventos con orden y una duración.
- ¿Hay datos marcados como PROPUESTO o PENDIENTE? No los trates como confirmados. Si son
  esenciales para una referencia, pregúntalos.
- ¿Hay detalles «intencionalmente sin definir»? Para una referencia visual tienen que concretarse.
  Pregunta o propón, y marca lo propuesto.

## 4. Validar el estilo

- Identifica la ficha y distingue su **ADN**, que es obligatorio, de su **contenido
  intercambiable**. Por ejemplo, en `estilo_01` el ADN es noche con nieve, formato vertical,
  look de celular y contraste frío contra cálido; el carro colgado es contenido de ejemplo.
- Aplica el ADN a la historia. **Nunca** metas en la historia el contenido de ejemplo del estilo.

## 5. Detección de conflictos

| Tipo | Ejemplo | Acción |
| --- | --- | --- |
| Historia contra estilo | La historia ocurre a mediodía soleado y el estilo exige noche con nieve | Señalar y pedir al usuario que decida cuál prevalece |
| Historia contra modelo | La historia dura 60 s y el modelo solo hace clips de 5 s con un máximo de 3 referencias | Informar el impacto (12 clips, referencias limitadas) y seguir si se acepta |
| Estilo contra formato | El estilo es vertical 9:16 y el usuario pide video horizontal | Preguntar |
| Interna de la historia | La moto es roja en una sección y azul en otra | Preguntar, sin corregir |
| Imagen contra especificación | La referencia generada muestra otro color | Ver el registro de imágenes del módulo 01 |

Aplica la precedencia del orquestador para decidir quién manda. Ante cualquier duda, el
usuario decide.

## 6. Capacidades del modelo

- No inventes límites ni parámetros. Usa lo que diga el usuario o la documentación oficial
  actual, que puedes buscar en la web si es necesario, y cita la fuente en `00_estado.md`.
- Datos a registrar por modelo:
  - Duraciones de clip que admite.
  - Longitud máxima del prompt.
  - Número y tipo de imágenes de referencia (primer fotograma, último fotograma, referencias de
    personaje o de estilo).
  - Si admite prompt negativo.
  - Proporciones de imagen disponibles.
  - Si respeta marcas de tiempo.
- Si no se pueden verificar, trabaja con un formato genérico y avisa de esa limitación.

## 7. Resultado de la Etapa 0

Un resumen breve para el usuario:

- Fuentes encontradas, con la ruta o el origen de cada una.
- Conflictos y su estado.
- Datos que faltan, separados en esenciales y menores.
- Etapa que se va a ejecutar.

Guarda el resumen en `00_estado.md`.
