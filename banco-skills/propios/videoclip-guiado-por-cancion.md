# Videoclip guiado por la canción (estructura, letra y emoción)

> Huecos 8 y 17 · Apoya a: `desarrollo-historias` (fase 01, cuando el video es un videoclip) y
> `edicion-video` (sincronización y plan de edición)

## Alcance

- **Cubre:**
  - alinear la narrativa y el montaje con la estructura de la canción (secciones, energía,
    letra);
  - usar el silencio y la música como herramientas narrativas.
- **No cubre:** elegir la canción ni descargarla (eso lo decide el usuario y lo autoriza
  `edicion-video`).

## Entradas obligatorias

1. La canción en `06_edicion/musica/` (o su archivo local en la fase 01), con derechos confirmados.
2. `estructura_musical.json`: secciones con tiempos, energía y eventos medidos. **Sin medición no
   hay mapa:** no se suponen tiempos.
3. La letra, solo si el usuario la aporta o autoriza transcribirla (marcada como `ESTIMADA`).

## Procedimiento

1. **Mapa canción → historia** (en la fase 01, antes de cerrar la historia, si es un videoclip):

   | Sección (tiempos medidos) | Energía | Función narrativa propuesta | Eventos de la historia |
   | --- | --- | --- | --- |
   | Intro 0:00–0:12 | Baja | Presentación del mundo o del personaje | EVENT_001 |
   | Estrofa 1 | Media | Planteamiento | … |
   | Estribillo 1 | Alta | Motivo visual principal (imagen que se repetirá en cada estribillo) | … |
   | Puente | Variable | Giro o revelación | … |
   | Estribillo final | Máxima | Clímax y resolución | … |
   | Outro | Baja | Cierre o eco del inicio | … |

   El usuario aprueba el mapa. `desarrollo-historias` sigue siendo dueña de la historia: esta
   tabla solo **propone** la estructura.
2. **Relación con la letra** (se elige una por proyecto y se registra): `LITERAL` (la imagen
   ilustra la letra), `CONTRAPUNTO` (la imagen contrasta con la letra) o `INDEPENDIENTE` (la
   letra no guía la imagen). **Por defecto:** se pregunta.
3. **Densidad de cortes por sección.**
   - Baja energía: planos largos (3–6 s).
   - Alta energía: cortes en compases o medios compases (cada 2 beats como mínimo, nunca cada
     beat seguido durante más de 4 compases).
   - Los cambios de sección coinciden con cambios de plano, escena o luz.
4. **Silencio y pausas.** Una pausa o *break* de la canción es un momento de máxima atención: se
   reserva para una imagen clave (mirada, revelación) y se sostiene sin corte.
5. **Motivo del estribillo.** El mismo encuadre, objeto o color vuelve en cada estribillo, con
   variación de intensidad. Es lo que da unidad al videoclip.

## Reglas duras

- NUNCA supongas tiempos de sección o BPM: salen de `estructura_musical.json` (`[MED]`) o se
  marcan como `PENDIENTE`.
- NUNCA cambies la historia aprobada para encajarla en la canción sin la aprobación del usuario.
- NUNCA cortes en cada beat de forma continuada ni cortes a mitad de una acción solo por el
  ritmo.
- NUNCA reproduzcas la letra completa con derechos en los documentos: cita por verso y tiempo,
  como máximo una línea corta.

## Verificación

| Control | PASS si |
| --- | --- |
| Mapa | Cada sección medida tiene función y eventos asignados, aprobados por el usuario |
| Cortes | Cada cambio de sección coincide con un corte, un cambio de escena o un cambio de luz (± 1 fotograma) |
| Ritmo | No hay más de 4 compases seguidos con corte en cada beat |
| Motivo | El motivo del estribillo aparece en todos los estribillos |
| Relación con la letra | El modo elegido está registrado y se cumple |
