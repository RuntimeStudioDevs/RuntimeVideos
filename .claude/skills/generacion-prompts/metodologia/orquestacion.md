# Orquestación del flujo

Cómo el orquestador ([../SKILL.md](../SKILL.md)) detecta la etapa, coordina los módulos y
mantiene el estado del proyecto.

---

## 1. Detección de la petición

| El usuario dice… | Operación | Acción |
| --- | --- | --- |
| «Quiero preparar todos los prompts para producir esta historia» | Flujo completo | Etapa 0 → 1 → esperar imágenes → registro → 2 → 3 |
| «Vamos a preparar las referencias visuales», «quiero crear los grids», «necesito las imágenes base» | Solo Etapa 1 | Etapa 0 → módulo 01 |
| «Ahora quiero los prompts para los videos», «voy a generar clips de 10 s», «divide en clips de 20 s» | Solo Etapa 2 | Etapa 0 → módulo 02 (con o sin referencias) |
| «Ya generé las imágenes», adjunta imágenes | Registrar imágenes | Módulo 01, sección «Registro de imágenes recibidas» |
| «Revisa los grids», «cambia la hoja de vehículos» | Actualizar prompts de imagen | Módulo 01, pasos 3–7, solo para las hojas afectadas |
| «Recalcula los clips», «ahora el modelo hace 8 s» | Recalcular segmentación | Módulo 02, operación «Recalcular» |
| «Rehaz el clip 3» | Regenerar clip | Módulo 02, operación «Regenerar el clip N» |
| «Valida la continuidad», «revisa todo» | Validación | [control-de-calidad.md](control-de-calidad.md) |

Si la petición es ambigua, por ejemplo «hazme los prompts», pregunta si se refiere a las
referencias, al video o a ambos. Cuando el usuario tiene historia y estilo pero ninguna
referencia, recomienda empezar por la Etapa 1.

## 2. Estados

Cada etapa, cada hoja de referencia y cada clip tienen un estado visible:

| Estado | Significado |
| --- | --- |
| NO INICIADA | Todavía no se ha trabajado |
| EN PROGRESO | Se está trabajando en este turno |
| PENDIENTE USUARIO | Falta una decisión o un dato del usuario |
| PENDIENTE IMÁGENES | Los prompts están listos y faltan las imágenes reales |
| COMPLETADA | Entregada y con su control de calidad aplicado |
| VALIDADA | Aprobada por el usuario o superó la Etapa 3 |
| OBSOLETA | Reemplazada por un recálculo; se conserva como historial |

Estados de cada referencia en el registro: `PLANIFICADA`, `PROMPT_LISTO`, `GENERADA`,
`VALIDADA`, `RECHAZADA`.

## 3. Carpeta de producción

El trabajo dura más de una conversación, así que el estado se guarda en archivos dentro del
proyecto:

```
producciones/<slug-del-titulo>/
├── 00_estado.md                 ← estado de etapas, decisiones y fuentes
├── 01_inventario-de-activos.md
├── 02_plan-de-referencias.md
├── 03_prompts-de-imagenes.md    ← incluye el registro de referencias
├── referencias/                 ← imágenes reales que entregue el usuario
├── 04_plan-de-clips.md
├── 05_prompts-de-video.md
└── 06_registro-de-continuidad.md
```

- La primera vez que escribas en la carpeta, avisa al usuario de la ruta.
- Si el usuario prefiere no guardar archivos, trabaja solo en la conversación.
- Al retomar un proyecto, lee primero `00_estado.md` y sigue desde allí.
- `00_estado.md` contiene:
  - Fuentes: la ruta o el origen de la historia y el estilo, con su versión o fecha.
  - Modelos elegidos y sus límites.
  - Estado de cada etapa.
  - Decisiones del usuario.
  - Decisiones delegadas.
  - Conflictos abiertos.

## 4. Transiciones entre etapas

- **0 → 1:** historia y estilo localizados, sin conflictos que bloqueen.
- **1 → espera:** prompts de imagen entregados. Pide al usuario que genere las imágenes y las
  guarde en `referencias/` con el nombre indicado.
- **Espera → 2:** imágenes registradas, o el usuario decide seguir sin todas ellas. En ese caso,
  las que falten quedan como PENDIENTE en el mapeo.
- **2 → 3:** todos los clips escritos.
- **3 → fin:** validación sin errores críticos. Si hay errores, corrige los clips afectados y
  vuelve a validar.

No bloquees sin necesidad. Si falta un dato menor, avanza con lo demás y lístalo como
pendiente.

## 5. Cambios de fuentes a mitad del flujo

Si cambia la historia o el estilo después de entregar prompts, haz lo siguiente:

1. Identifica qué activos, hojas y clips quedan afectados.
2. Márcalos como OBSOLETOS.
3. Regenera solo esos elementos y revisa la continuidad de los vecinos.
4. Registra el cambio en `00_estado.md`.
