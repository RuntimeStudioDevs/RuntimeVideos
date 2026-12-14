# Biblioteca local de LUTs (`.cube`, Apache-2.0)

Biblioteca base de 7 LUTs 3D (`LUT_3D_SIZE 33`, dominio `0..1`, espacio de entrada Rec.709 / sRGB)
para gradación creativa en `edicion-video` cuando el proyecto o el estilo lo pidan.

- **Origen:** `Trenchplanet/mogfield` (`comfyui-backlot/luts/`), obtenidos desde
  `mojomast/open-higgsfield-skills` (commit `5a1a2d4`, `skills/camera-lens-lut/assets/comfyui-backlot/luts/`).
- **Licencia:** Apache-2.0 (ver [LICENSE-Apache-2.0.txt](LICENSE-Apache-2.0.txt)). Sin modificaciones
  sobre los archivos `.cube`.

| Archivo | Look orientativo |
| --- | --- |
| `anime_pastel.cube` | Tonos pastel suaves, contraste ligero |
| `bleach_bypass.cube` | Desaturado con alto contraste |
| `nature_doc.cube` | Natural equilibrado tipo documental |
| `noir.cube` | Alto contraste monocromo / oscuro |
| `scifi_cyan.cube` | Sombras frías cian y luces limpias |
| `tungsten_night.cube` | Noche cálida con iluminación artificial |
| `western.cube` | Cálido terroso / ámbar |

## Reglas de uso

1. **Primero igualación técnica, después LUT** (ver `banco-skills/propios/color-luts-e-igualacion.md`).
2. **Máximo 1 LUT por secuencia** para mantener coherencia visual; controla la intensidad con
   `blend=all_mode=normal:all_opacity=<0.5-0.7>` y valida en `06_edicion/trabajo/color_checks/`.
3. **Nunca** apliques un LUT sobre los originales en `FinalClips/`.
