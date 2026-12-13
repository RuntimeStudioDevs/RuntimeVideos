# Visión local (`herramientas/vision_local/`)

Herramientas locales de procesamiento y segmentación de imagen con **OpenCV (`cv2`), NumPy y SciPy**
usando el entorno `.venv/` del repositorio (sin APIs externas ni descargas de modelos pesados).

## Cuándo debe usarla un agente automáticamente

- **Integraciones en foto real donde el sujeto generado por IA queda más nítido («Full HD») que el fondo:**
  permite segmentar **solo la silueta del sujeto** (evitando tocar el fondo) para degradar su nitidez,
  igualar su grano analógico/VHS o ajustar su exposición/saturación sin bordes visibles.
- **Verificación visual previa con el usuario:** el subcomando `delinear` genera un preview temporal con
  el contorno rojo pegado a la silueta del sujeto para confirmar la máscara antes de aplicar cualquier filtro.
- **Postproducción selectiva rápida y reproducible:** cuando un resultado de IA ya clavó pose, escala y
  composición y solo falta igualar textura/grano/enfoque sin arriesgarse a regenerar.

## Requisitos (en `.venv/`)

Listados en `herramientas/requirements.txt` y verificados en `herramientas/panel/catalogo.json`:
- `opencv-python` (`cv2`)
- `numpy`
- `scipy`

## Uso de `segmentar_sujeto.py`

### 1. Delinear el sujeto y generar máscara + vista previa temporal

```powershell
.\.venv\Scripts\python.exe herramientas/vision_local/segmentar_sujeto.py delinear `
  --imagen <ruta_imagen> `
  --rect x,y,w,h `
  --escala 1200x900 `
  --mascara <salida_mascara.png> `
  --preview <salida_preview_rojo.jpg>
```

Opciones útiles para afinar la silueta:
- `--fondo <foto_base>`: si la imagen es una edición Modo A sobre una foto real, usa la diferencia contra el fondo original para separar el sujeto con mayor precisión.
- `--fg "x,y,r;x2,y2,r2"` y `--bg "x,y,r;x2,y2,r2"`: círculos de semillas de primer plano seguro o fondo seguro.
- `--dilatar N`: expande (`+N`) o contrae (`-N`) la máscara en píxeles.

### 2. Aplicar filtro selectivo (baja calidad / blur / grano monocromo) usando la máscara

```powershell
.\.venv\Scripts\python.exe herramientas/vision_local/segmentar_sujeto.py aplicar-filtro `
  --imagen <ruta_imagen> `
  --mascara <salida_mascara.png> `
  --salida <salida_final.jpg> `
  --escala-trabajo 1200x900 `
  --salida-tam 1440x1080 `
  --feather 5 `
  --baja-calidad 0.58 `
  --blur 0.65 `
  --grano-sujeto 16 `
  --grano-global 14 `
  --saturacion 0.50 `
  --contraste 0.94 `
  --brillo 4
```

## Reglas de seguridad y flujo óptimo (menos iteraciones)

- El script **nunca sobrescribe** la imagen de entrada (`--imagen` ≠ `--salida`).
- Las vistas previas con contorno rojo son temporales (guardarlas en `_iteraciones/` y eliminarlas tras la aprobación si el usuario lo pide).
- **Flujo probado con éxito (`rtvp_imbengal_ai/ESC_012`, 2026-12-13):**
  1. Delinear el sujeto con `--rect` ajustado + semillas `--fg`/`--bg` y `--grosor 1` (contorno ultrafino) + `--min-comp 0.30` para descartar manchas del fondo.
  2. Sacar un **recorte con zoom** alrededor del sujeto para verificar al píxel mejillas, orejas, hombros, extremidades y cola antes de filtrar.
  3. Medir la energía de alta frecuencia/grano real de un parche liso del fondo (`wall_hp.std()`) vs. el sujeto (`subj_hp.std()`).
  4. Aplicar `aplicar-filtro` con **`--grano-global 0`** (deja intacto el fondo real que ya tiene su textura natural), `--feather 3`, `--baja-calidad ~0.50`, `--blur ~0.85` y `--grano-sujeto` calibrado al grano físico del fondo (`--escala-grano ~0.62`), logrando una fusión invisible en 1 solo pase.
