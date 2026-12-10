# Actualización y registro de cambios

## 1. Operaciones

| Operación | Cuándo | Qué se hace |
| --- | --- | --- |
| **Alta** | Candidata validada y nueva | Nueva entrada con el siguiente ID libre `LAM-####` (cuatro dígitos, global para todos los documentos; nunca se reutiliza) |
| **Refuerzo** | Nueva evidencia de una entrada existente | Se añade la evidencia, se actualiza `Updated` y, si corresponde, la confianza o el estado |
| **Actualización** | El usuario matiza algo ya registrado | Se edita el enunciado; la versión anterior queda en el changelog |
| **Sustitución** | Una instrucción nueva reemplaza a una anterior | Nueva entrada; la anterior pasa a `SUPERSEDED by LAM-####` y se queda en el documento, al final, en la sección «Superseded» |
| **Retiro** | El usuario pide olvidar algo, o una hipótesis se refuta | `RETIRED` con motivo; si el usuario pide borrar, se elimina del documento y el changelog solo guarda el ID y la fecha, sin el contenido |

## 2. Reglas de escritura

- Edita el documento con cambios puntuales; nunca reescribas un documento entero de memoria.
- Fechas del sistema (`Get-Date -Format o`); nunca inventadas.
- Antes de dar un ID, busca el máximo `LAM-` existente en `knowledge/` y en el changelog.
- Después de escribir, vuelve a leer la entrada para verificar que quedó guardada.

## 3. Changelog (`logs/KNOWLEDGE_CHANGELOG.md`)

Plantilla al crearlo:

```markdown
# Knowledge changelog

| Date | ID | Operation | Document | Summary |
| --- | --- | --- | --- | --- |
```

Una fila por operación. El resumen tiene como máximo una línea y no duplica el contenido
completo de la entrada.
