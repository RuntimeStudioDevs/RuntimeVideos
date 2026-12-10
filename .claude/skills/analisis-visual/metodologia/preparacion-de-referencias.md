# Preparación de referencias

## 1. Qué puede llegar

| Entrada | Tratamiento |
| --- | --- |
| Imagen adjunta en el chat | Se analiza directamente. Si hay que medirla, pide que también la guarde como archivo, porque el script necesita una ruta |
| Imagen en disco (jpg, png, webp, heic, tiff) | Se copia a `originales/` y se mide |
| Video en disco (mp4, mov, webm, mkv) | Se copia, se extraen los fotogramas clave y se analizan la imagen y el movimiento |
| Enlace a un video o a una imagen | Pide al usuario que **descargue él mismo** el archivo, si tiene derecho a hacerlo, o que use una herramienta autorizada. No descargues contenido de plataformas sin su autorización expresa y sin confirmar que tiene derechos |
| Varias referencias del mismo estilo | Cada una con su `VREF_###`; al final, síntesis común (ver §4) |

## 2. Registro

Cada referencia recibe:

- `VREF_###`: ID estable de 3 dígitos.
- Nombre y ruta original.
- Ruta de la copia.
- SHA-256 (`certutil -hashfile <archivo> SHA256` en Windows o `sha256sum`).
- Tipo (`IMAGE` o `VIDEO`).
- Origen declarado por el usuario y nota de derechos.

Todo esto se guarda en `analisis.json` → `references[]`.

**El original no se toca.** Los recortes, fotogramas y conversiones van a carpetas de trabajo.

## 3. Privacidad y seguridad (obligatorio)

Antes de analizar, y sobre todo antes de enviar a una IA externa:

- Si la imagen contiene personas identificables, menores, documentos, pantallas con datos,
  matrículas legibles, datos de clientes o información interna, avísalo. Propón recortar,
  desenfocar o usar una versión anonimizada.
- Para una IA externa, solo con la **cuenta corporativa aprobada**.
- No identifiques a personas reales por su cara. Describe su apariencia: edad aparente, ropa,
  postura y expresión.

## 4. Varias referencias

Si el usuario trae varias referencias para **un mismo estilo**:

1. Analiza cada una por separado (informe propio).
2. Haz una tabla de **rasgos comunes** (aparecen en todas: candidatos a ADN) frente a
   **rasgos propios** (solo en una: contenido o variación).
3. El estilo resultante se construye con los rasgos comunes. Las discrepancias se documentan
   como «variables permitidas».

## 5. Videos: extracción de fotogramas

Usa FFmpeg y guarda en `fotogramas/VREF_###/`:

```
# Fotogramas en cada cambio de plano (umbral ajustable)
ffmpeg -v error -i "<video>" -vf "select='gt(scene,0.30)',showinfo" -vsync vfr "fotogramas/VREF_001/corte_%03d.png"

# Muestreo regular: 1 fotograma cada 2 s
ffmpeg -v error -i "<video>" -vf "fps=1/2" "fotogramas/VREF_001/t_%03d.png"

# Primer y último fotograma
ffmpeg -v error -i "<video>" -frames:v 1 "fotogramas/VREF_001/primero.png"
ffmpeg -v error -sseof -0.1 -i "<video>" -frames:v 1 "fotogramas/VREF_001/ultimo.png"
```

- Selecciona entre **6 y 12 fotogramas representativos**: un fotograma por plano distinto, el
  más nítido de cada plano y los momentos de mayor y menor luminosidad.
- Si el video es largo (más de 2 minutos), trabaja por secciones y avisa.
- Si hay PySceneDetect instalado, puede dar una lista de cortes más fiable. **No lo instales sin
  autorización.**
