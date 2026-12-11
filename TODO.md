# TODO — RuntimeVideos

Última actualización: 2026-12-11 10:21 · Proyecto activo: `runtimeVideosProjects/rtvp_ts_infmoreno_ai`
(«ts.infmoreno.ai», influencer de Instagram `@imBengal.ai`). Solo imágenes, sin video.

## Pendiente — fase 03, hojas de referencia del personaje

Estado: 83 de 83 vistas guardadas y revisadas (`04_referencias/revision_vistas.json`). Cola vacía. **Fase 03 cerrada:** 9 hojas aprobadas.

- [x] Generar `BOARD_CHAR_05/C07` (luz disponible, cabeza).
- [x] Generar `BOARD_CHAR_05/C08` (luz disponible, sentado relajado).
- [x] Repetir `BOARD_CHAR_03/C02` con el teléfono actualizado → se guardó como `C02.jpg` (el `.png` sigue).
- [x] Repetir `BOARD_CHAR_04/C04` con el teléfono actualizado → `C04.jpg`.
- [x] Repetir `BOARD_CHAR_04/C05` con el teléfono actualizado → `C05.jpg`.

Después:

- [x] **Decisión del usuario (2026-12-11): sí.** ¿Repetir `BOARD_CHAR_05` C01–C04 (fila de flash)? Salieron con luz
      suave de estudio sobre negro; no se lee el flash directo del estilo (sombra dura, punto quemado,
      eyeshine). Recomendado: sí, reforzando el bloque de flash en su prompt.
- [x] Revisar las vistas nuevas y que el usuario elija (eligió las tres `.jpg` nuevas) entre `Cxx.png` y `Cxx_v2.png` en las del
      teléfono. **Nunca borrar** la versión descartada sin su permiso.
- [x] Montar las hojas 01–04 y revisarlas (desde copia de las vistas elegidas).
- [x] Aprobar el bloque de flash reforzado para `BOARD_CHAR_05` C01–C04, regenerarlas y revisarlas.
- [x] Montar la hoja 05 y revisarla.
- [x] Actualizar `04_referencias/registry.json`, `project.json` y `README.md` (2026-12-11).
- [x] Repetir `BOARD_CHAR_03/C02` con el teléfono a escala (`C02_v3.jpg`, hoja `BOARD_CHAR_03_hoja_v2.png`).
- [x] Cerrar la fase 03: el usuario aprobó las 5 hojas (2026-12-11).
- [x] Hoja nueva `BOARD_CHAR_06` (placas de reemplazo): proxys grises, estudio blanco con cruces y maniquíes
      sin rasgos (bloque de maniquíes v2). Repetidas C05 (correr erguido) y C07. Aprobada.
- [x] Hoja nueva `BOARD_CHAR_07` (escala y perspectiva): ciudad, coches y muebles de bloque, y maniquíes.
      Repetidas C01, C03 (hasta v5) y C08 (v4) por escala. C03 y C08 se corrigieron con un análisis de
      escala hecho por Gemini, y C03_v5 adjuntando C01_v2 y C03_v4 como referencias de escala. Aprobada.
- [x] Cerrar de nuevo la fase 03 con las 7 hojas (2026-12-11).
- [x] Hoja nueva `BOARD_CHAR_08` (tomas de móvil): estudio blanco con cruces, flash y luz disponible alternos,
      zoom digital con grano. C02, C04 y C05 repetidas con el prompt reforzado; el usuario aprobó las dos
      versiones de cada una. Hoja 4×3 con 11 vistas. C05–C08 se generaron con la cuenta /u/0 (la /u/1 llegó a su límite).
- [x] Cerrar la fase 03 con 8 hojas (2026-12-11).
- [x] Estilo ampliado con el lenguaje de metraje encontrado (conversación del usuario con Gemini):
      `03_estilo/estilo_aplicado.md` §9 y guardado en la biblioteca como `estilo_05` (cierra ISSUE_009).
- [x] Hoja de prueba `BOARD_CHAR_09` (efectos de metraje encontrado, lugares reales) generada; repetidas
      C01 (v2), C05, C06 y C08 (v2). Resultado anotado en el estilo §9.10 y en `estilo_05`: lo borroso
      (movimiento y autofoco) no sale en Gemini. `C02_v2` rechazada por Gemini 3 veces.
- [x] Hoja 09 aprobada con las 12 vistas (todas las versiones); fase 03 cerrada con 9 hojas (2026-12-11).
- [x] Modo ojo de pez circular añadido al estilo y a `estilo_05`: regla IA/edición y receta FFmpeg; la variante 9:16
      (`04_referencias/pruebas_efectos/09_C07_ojo_de_pez_v4.jpg`) aprobada por el usuario (2026-12-11).
- [ ] Aprobación formal del estilo para cerrar la fase 02.

Más adelante (no empezar sin que el usuario lo pida):

- [ ] Planificar las 9 primeras fotos de la cuadrícula de Instagram (storyboard de contenido).
- [ ] Diseñar las pertenencias: cadena, reloj, placa (ISSUE_011).
- [ ] `analisis.json` formal de las referencias de estilo (ISSUE_008).

---

## Prompt para retomar en una sesión nueva

Copia y pega esto en Claude Code, dentro de la carpeta del repositorio:

```text
/runtimevideosoq Retoma el proyecto rtvp_ts_infmoreno_ai (influencer @imBengal.ai), fase 03.
Lee TODO.md y luego, en este orden: project.json y README.md del proyecto,
02_personaje/CHARACTER_001.md (v5: la fuente de verdad visual es la imagen maestra
04_referencias/BOARD_CHAR_01/C01.jpg; si la ficha y la maestra discrepan, manda la maestra),
03_estilo/estilo_aplicado.md, 04_referencias/revision_vistas.json y
04_referencias/cola_gemini.json. No reescribas la ficha, el estilo ni los prompts
sin mi autorización.

Cómo se genera (no lo cambies sin preguntarme):
- Herramienta: herramientas/gemini_web/gemini_web.py (Playwright conectado a Edge), sin tokens
  por imagen. Gemini web en Edge con el perfil dedicado
  %LOCALAPPDATA%\RuntimeVideos\edge_gemini y el puerto 9333. Si no responde en
  http://127.0.0.1:9333/json/version, abre Edge así:
  "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" --remote-debugging-port=9333
  --user-data-dir=%LOCALAPPDATA%\RuntimeVideos\edge_gemini --no-first-run https://gemini.google.com/u/1/app
  y espera a que yo confirme que la sesión está iniciada. Nunca manejes contraseñas.
- Cuenta: la de la posición /u/1 (--cuenta 1). La /u/0 agotó su límite diario.
- Cada trabajo adjunta la maestra, activa «Crear imagen», elige la relación de aspecto
  (3:4 cuerpo entero, 1:1 cabeza y detalles) y el formato Imagen, envía, descarga a tamaño
  completo y un hilo guardador lo mueve a 04_referencias/BOARD_CHAR_0X/C0Y.png sin
  sobrescribir (si existe, _v2). Registro: 04_referencias/registro_gemini.jsonl.
- Antes del lote, prueba 1 trabajo:
  .venv/Scripts/python.exe -I herramientas/gemini_web/gemini_web.py ejecutar
  --proyecto runtimeVideosProjects/rtvp_ts_infmoreno_ai --pestanas 1 --max 1 --cuenta 1
  Comprueba que la imagen se guardó a tamaño completo (la descarga a tamaño completo se
  corrigió al final de la sesión anterior y aún no se ha probado en un lote) y ábrela para
  verificar que es el mismo gato.
- Después lanza el resto con un subagente ligero (modelo haiku) que solo ejecute el comando
  en segundo plano con --pestanas 2 --cuenta 1 y me resuma el estado. Si imprime PARADA
  (3 fallos seguidos: límite de Gemini, rechazo o cambio de la web), no reintentes: avísame.
- No cierres ni uses las pestañas que abre el script.

Reglas del personaje que no se pueden romper: gato de aspecto real (no peluche), atigrado
con rayas (no rosetas), muy gordo, 60 cm, bípedo, sentado erguido en reposo, patas sin dedos
humanos, desnudo. En los prompts no se nombran marcas ni modelos (el teléfono va como el
bloque PHONE de la ficha §7.6, sin logo). Todo se declara como contenido generado con IA.

Cuando termine lo pendiente, haz la revisión visual de las vistas nuevas, pregúntame cuál
versión del teléfono me quedo, monta las hojas y actualiza el estado del proyecto.
Recuerda la decisión pendiente sobre repetir la fila de flash de BOARD_CHAR_05.
```

### Referencias rápidas

- Montar una hoja (modo vistas):
  `.venv\Scripts\python.exe -I .claude\skills\generacion-medios\scripts\generar_imagen.py montar-hoja --carpeta runtimeVideosProjects\rtvp_ts_infmoreno_ai\04_referencias\BOARD_CHAR_01 --salida runtimeVideosProjects\rtvp_ts_infmoreno_ai\04_referencias\BOARD_CHAR_01_hoja.png --cols 4`
  (comprobar antes cómo encaja imágenes 3:4 y su opción `--lado`).
- Ver el estado de la cola:
  `.venv\Scripts\python.exe -I herramientas\gemini_web\gemini_web.py estado --proyecto runtimeVideosProjects\rtvp_ts_infmoreno_ai`
- Selectores de Gemini y particularidades: comentarios al principio de `herramientas/gemini_web/gemini_web.py`.
