---
name: learn-about-me
description: Sistema transversal de aprendizaje sobre el usuario de RuntimeVideos. Detecta, clasifica y documenta sus reglas, preferencias, gustos, configuraciones, criterios de calidad, correcciones y forma de trabajar, con procedencia, fecha y nivel de confianza, y entrega a cada skill solo el conocimiento pertinente para su tarea. Funciona en segundo plano durante cualquier tarea del repositorio (lo exige AGENTS.md) y también a petición, por ejemplo "muéstrame mi perfil", "qué sabes de mí", "recuerda que…", "a partir de ahora siempre…", "olvida que…", "corrige mi perfil", "borra mi perfil". No es una fase del proceso y no sustituye a ninguna skill.
---
<!-- GENERADO por adaptadores/generar_adaptadores.py. No editar: edita la fuente canónica y vuelve a generar. Fuente: .claude/skills/learn-about-me/SKILL.md -->

> **Copia generada.** La skill canónica está en `.claude/skills/learn-about-me/`. Resuelve **todas** las rutas relativas que cite este archivo desde `.claude/skills/learn-about-me/` (por ejemplo, `metodologia/x.md` es `.claude/skills/learn-about-me/metodologia/x.md` y `../learn-about-me/` es `.claude/skills/learn-about-me/`). El perfil del usuario vive solo en `.claude/skills/learn-about-me/knowledge/`: no crees otro.


# Learn About Me — conocimiento del usuario

Construye y mantiene un conocimiento **estructurado, verificable y reutilizable** sobre cómo
trabaja el usuario, para que las demás skills no le hagan repetir lo que ya dijo.

No es una fase ni interrumpe el flujo: se aplica dentro de cada tarea. Tampoco cambia las
metodologías de las demás skills; solo les entrega información.

## Tres responsabilidades

| Responsabilidad | Qué hace | Documentación |
| --- | --- | --- |
| **Learning** | Detecta y clasifica conocimiento nuevo en las interacciones | [methodology/knowledge-detection.md](methodology/knowledge-detection.md) · [methodology/knowledge-classification.md](methodology/knowledge-classification.md) |
| **Knowledge Management** | Valida, escribe, actualiza, resuelve contradicciones y registra cambios | [methodology/knowledge-validation.md](methodology/knowledge-validation.md) · [methodology/knowledge-updating.md](methodology/knowledge-updating.md) · [methodology/contradiction-resolution.md](methodology/contradiction-resolution.md) · [methodology/confidence-and-provenance.md](methodology/confidence-and-provenance.md) |
| **Knowledge Delivery** | Entrega a cada skill solo lo pertinente | [methodology/cross-skill-integration.md](methodology/cross-skill-integration.md) |

## Dónde vive el conocimiento

```
.claude/skills/learn-about-me/
├── SKILL.md · methodology/ · templates/      ← en git (compartido)
├── knowledge/                                ← PERFIL LOCAL del usuario (excluido de git)
│   ├── USER_PROFILE.md                       perfil de trabajo no sensible
│   ├── USER_RULES.md                         reglas permanentes explícitas (máxima autoridad)
│   ├── PERSONAL_PREFERENCES.md               preferencias generales
│   ├── CREATIVE_PREFERENCES.md               gustos y criterios creativos
│   ├── VISUAL_PREFERENCES.md                 estética, composición, luz, color
│   ├── STORYTELLING_PREFERENCES.md           preferencias narrativas
│   ├── VIDEO_PRODUCTION_PREFERENCES.md       producción, montaje, ritmo, sonido, acabado
│   ├── TECHNICAL_PREFERENCES.md              herramientas, formatos, configuraciones
│   ├── WORKING_METHOD.md                     forma de trabajar y revisar
│   └── COMMUNICATION_PREFERENCES.md          idioma, detalle, presentación
└── logs/KNOWLEDGE_CHANGELOG.md               historial de cambios (excluido de git)
```

- El perfil es **personal y local**: cada persona que usa el repositorio tiene el suyo.
  `knowledge/` y `logs/` están en `.gitignore`. No se suben sin una autorización explícita del
  usuario.
- **Arranque:** si `knowledge/` no existe, créalo copiando
  [templates/knowledge-document.template.md](templates/knowledge-document.template.md) una vez
  por cada documento de la lista, con su título y propósito. Crea también el changelog desde la
  plantilla de [knowledge-updating.md](methodology/knowledge-updating.md). Díselo al usuario en
  una línea.
- Los documentos de conocimiento se escriben **en inglés**, con el formato de
  [templates/knowledge-entry.template.md](templates/knowledge-entry.template.md). La
  conversación con el usuario sigue en su idioma.

## Ciclo en cada tarea (obligatorio, según `AGENTS.md` §7)

1. **Antes de trabajar:** carga solo los documentos que el mapa de entrega asigna a la skill o
   tarea en curso ([cross-skill-integration.md](methodology/cross-skill-integration.md) §1).
   Aplica las entradas `ACTIVE`. Las `HYPOTHESIS` solo orientan: no se imponen.
2. **Durante el trabajo:** observa las señales de conocimiento duradero
   ([knowledge-detection.md](methodology/knowledge-detection.md)). No interrumpas para eso.
3. **Al cerrar la tarea:** registra lo que cumpla los criterios de validación y añade **una
   línea** al final de tu respuesta:
   `Perfil: añadido LAM-0012 (regla: …) · actualizado LAM-0004`.
   Si no hay cambios, no digas nada.
4. **Si el usuario lo pide:**
   - «muéstrame mi perfil» o «qué sabes de mí»: resume las entradas activas por documento.
   - «olvida…» o «corrige…»: aplica el cambio con su registro.
   - «borra mi perfil»: confirma antes. Es irreversible si no hay copia.

## Reglas estrictas

**Nunca:**

- Guardar secretos, credenciales, tokens, datos de clientes o internos, ni datos personales
  sensibles (salud, finanzas, identificadores, datos de contacto, ubicación precisa, opiniones
  políticas o religiosas), aunque el usuario los mencione.
- Convertir una observación aislada o el contexto de un proyecto en una regla global.
- Presentar una inferencia como un hecho: queda como `HYPOTHESIS` hasta que se confirme o se
  repita según los umbrales.
- Guardar decisiones exclusivas de un proyecto: viven en `runtimeVideosProjects/rtvp_<slug>/`.
- Acumular entradas contradictorias: se resuelven con
  [contradiction-resolution.md](methodology/contradiction-resolution.md).
- Cambiar metodologías, formatos, fases o responsabilidades de otras skills. Una preferencia
  que lo exigiría se le propone al usuario como cambio de skill y se espera su autorización.
- Dejar que una preferencia del usuario anule `AGENTS.md`, las reglas de seguridad corporativa
  o las restricciones de derechos (marcas, personas reales). Si choca, se le explica al
  usuario.
- Aprender de forma encubierta: el usuario sabe que el perfil existe y ve cada cambio en la
  línea de cierre.

**Siempre:**

- Procedencia, fecha (del sistema) y confianza en cada entrada.
- Un solo lugar por dato: sin duplicados entre documentos.
- Registrar en el changelog los cambios de estado (alta, actualización, sustitución, retiro).
