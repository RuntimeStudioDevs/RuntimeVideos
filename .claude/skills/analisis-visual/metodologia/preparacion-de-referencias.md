# Preparación de referencias

## 1. Qué puede llegar

| Entrada | Tratamiento |
| --- | --- |
| Imagen adjunta en el chat | Se analiza directamente. Si hay que medirla, pide que también la guarde como archivo, porque el script necesita una ruta |
| Imagen en disco (jpg, png, webp, heic, tiff) | Se copia a `originales/` y se mide |
| Video en disco (mp4, mov, webm, mkv) | Se prepara con `scripts/preparar_referencia.py` (§5) y se analiza con la ficha común |
| Enlace a un video o a una imagen (Reel, TikTok, Short, YouTube…) | Se descarga directamente con yt-dlp (§6) |
| Varias referencias del mismo estilo | Cada una con su `VREF_###`; al final, síntesis común (ver §4) |

## 2. Registro

Cada referencia recibe:

- `VREF_###`: ID estable de 3 dígitos.
- Nombre y ruta original.
- Ruta de la copia.
- SHA-256 (`certutil -hashfile <archivo> SHA256` en Windows o `sha256sum`).
- Tipo (`IMAGE` o `VIDEO`).
- Origen (archivo aportado o enlace).

Todo esto se guarda en `analisis.json` → `references[]`.

**El original no se toca.** Los recortes, fotogramas y conversiones van a carpetas de trabajo.

## 3. Privacidad

- Antes de enviar a una IA externa: aviso corporativo de `AGENTS.md` §5 (una línea). Si la
  referencia muestra datos de clientes, documentos o pantallas con datos, propón recortarla o
  desenfocarla.
- No identifiques a personas reales por su cara. Describe su apariencia: edad aparente, ropa,
  postura y expresión.

## 4. Varias referencias

Si el usuario trae varias referencias para **un mismo estilo** (videos, fotos o mezcla):

1. Cada una recibe su `VREF_###`, se prepara con el mismo umbral y el mismo criterio, y tiene su
   ficha definitiva (todas con la misma `criteria_version`).
2. `python -I scripts/comparar_fichas.py fichas/VREF_001.final.json fichas/VREF_002.json … --out sintesis_comun`
   genera la tabla de rasgos: `COMUN` (aparecen en todas: candidatos a ADN), `VARIABLE` y
   `PARCIAL` (variables permitidas), `SOLO_UNA` (p. ej. campos de video si solo una es video) e
   `INCOMPLETO` (falta información).
3. El estilo resultante se construye con los rasgos comunes. Las discrepancias se documentan
   como «variables permitidas». Los campos de texto libre (`TEXTO`) se sintetizan a mano.

## 5. Preparación automática (imágenes y videos)

```
python -I ".claude/skills/analisis-visual/scripts/preparar_referencia.py" "<archivo>" --vref VREF_001 --dest "<carpeta 00_referencia>" [--detalle 2,5] [--idioma es]
```

- Copia el original a `originales/` y comprueba el SHA-256 de la copia (el original no se toca).
- Mide luz, color y nitidez (`medir_referencia.py`).
- **Video:** detecta los cortes (`select='gt(scene,0.30)'`; umbral en `criterio-umbrales.json`
  o `--umbral-escena`), saca **un fotograma por plano** (`kf_###.jpg`, lado mayor 480 px), arma
  **hojas de contactos** de hasta 24 planos (`hoja_##.jpg`), extrae el audio a WAV, mide la
  sonoridad (EBU R128) y transcribe voz y letras con Whisper local (`small`, sin descargas).
  `--detalle` saca a resolución completa los planos que necesiten mirarse de cerca (letras
  pequeñas, texturas).
- **Imagen:** prepara `imagen_analisis.jpg` (lado mayor 1536 px) para los motores.
- Escribe `preparacion/VREF_###.json` y la ficha pre-rellenada `fichas/VREF_###.json`.

**Ahorro de tokens:** el motor recibe las hojas de contactos (y, si hace falta, los fotogramas de
detalle), nunca todos los fotogramas. Con Claude, abre primero la hoja y después solo los
fotogramas que aporten algo.

- Si el video es largo (más de 2 minutos), avisa: la transcripción en CPU tarda y puede convenir
  trabajar por secciones.
- PySceneDetect no está instalado ni hace falta. **No lo instales sin autorización.**

## 6. Enlaces: descarga con yt-dlp

Si el usuario da un enlace, se descarga directamente (aportar el enlace ya es la petición):

```
yt-dlp --no-playlist --restrict-filenames -o "<carpeta>/descargas/%(id)s.%(ext)s" "<enlace>"
```

- Registra en `analisis.json` → `references[]`: `source_url` y `downloaded_at` (fecha y hora).
  Después se prepara como cualquier archivo local.
- Si el enlace es una lista o un perfil, descarga solo lo que el usuario pidió.
- Si yt-dlp falla (contenido privado, que exige iniciar sesión o plataforma no admitida), dilo
  tal cual y pide el archivo al usuario.
