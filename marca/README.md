<p align="center"><img src="logo/runtimevideos-logo-neon-1024.png" width="320" alt="RuntimeVideos"></p>

# Marca RuntimeVideos

Identidad visual del proyecto. **Versión principal: neón** (contornos sobre negro con acento
morado neón). La versión sólida original se conserva como alternativa.

## Archivos

| Archivo | Uso |
| --- | --- |
| [logo/runtimevideos-logo-neon-1024.png](logo/runtimevideos-logo-neon-1024.png) | **Logo principal** (cuadrado, fondo negro) |
| [logo/runtimevideos-isotipo-neon.svg](logo/runtimevideos-isotipo-neon.svg) | Isotipo neón vectorial, con capas para animación |
| [logo/runtimevideos-isotipo-neon-1800.png](logo/runtimevideos-isotipo-neon-1800.png) | Isotipo neón con fondo transparente |
| [logo/runtimevideos-avatar-neon-512.png](logo/runtimevideos-avatar-neon-512.png) | Avatar (GitHub, redes) |
| [logo/runtimevideos-wordmark-neon.png](logo/runtimevideos-wordmark-neon.png) | Palabra «RuntimeVideos» con «Videos» en neón |
| [logo/runtimevideos-logo-original.jpg](logo/runtimevideos-logo-original.jpg) | **Original** aportado por el usuario (referencia maestra; no se modifica) |
| [logo/runtimevideos-logo-1024.png](logo/runtimevideos-logo-1024.png) · [logo/runtimevideos-avatar-512.png](logo/runtimevideos-avatar-512.png) | Versión sólida (alternativa) |
| [logo/runtimevideos-isotipo.svg](logo/runtimevideos-isotipo.svg) · [logo/runtimevideos-isotipo-1680.png](logo/runtimevideos-isotipo-1680.png) | Isotipo sólido vectorial y transparente |
| [logo/runtimevideos-logo.svg](logo/runtimevideos-logo.svg) | Logo sólido vectorial; el texto depende de la fuente instalada (usa los PNG si necesitas exactitud) |
| [logo/runtimevideos-wordmark.png](logo/runtimevideos-wordmark.png) | Palabra sólida, recortada del original |
| [banners/runtimevideos-banner.png](banners/runtimevideos-banner.png) | Cabecera del README (1600×480) |
| [banners/runtimevideos-social-preview.png](banners/runtimevideos-social-preview.png) | Vista previa social de GitHub (1280×640) |
| [fuentes-de-trabajo/](fuentes-de-trabajo/) | Filtros, textos y script para regenerar los banners |

Los SVG son una **recreación vectorial** del logo original, ajustada por comparación visual
píxel a píxel. Si hay diferencias, manda el original.

## Colores

| Uso | Color |
| --- | --- |
| Fondo | Negro `#000000` |
| Primario | Blanco `#FFFFFF` (contornos neón: `#F2F2F2`) |
| Acento sólido (degradado izquierda → derecha) | `#6E32B8` → `#9B51E0` |
| Acento neón (contorno y resplandor) | `#8A3FFC` → `#C77DFF` |
| Relleno cristal | `#1C1C22` → `#050507` (blanco) · `#1A0B2E` → `#2A1050` (morado) |

## Tipografía

- Palabra: sans-serif geométrica en negrita (estilo Poppins, Montserrat o Inter Bold), tal como
  aparece en el original. «Runtime» en blanco y «Videos» en morado.
- Textos de los banners: Segoe UI (Semilight y Regular), del sistema. No se incluye en el
  repositorio por licencia; el script la toma de `C:\Windows\Fonts`.

## Reglas de uso

- Sobre fondo negro o muy oscuro. No sobre fondos claros sin una versión adaptada.
- No deformar, rotar ni cambiar los colores del isotipo.
- Margen libre alrededor del logo: como mínimo, la altura de un corchete.
- Para animar, el SVG tiene las capas `layer-bracket-left`, `layer-play-white`,
  `layer-wave-purple` y `layer-bracket-right`.

## Regenerar los banners

```powershell
powershell -ExecutionPolicy Bypass -File marca\fuentes-de-trabajo\regenerar-banners.ps1
```

Requiere FFmpeg compilado con librsvg. Para cambiar textos, edita los `texto-*.txt` de
`fuentes-de-trabajo/`.
