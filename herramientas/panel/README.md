# Panel de configuración de RuntimeVideos

Ventana pequeña para Windows que reúne la configuración local de RuntimeVideos. Es portable (vive
en el repositorio), usa solo la biblioteca estándar de Python (tkinter) y no se instala.

**Abrir:** doble clic en `panel.pyw` (se abre con `pythonw`, sin consola). Para tenerlo a mano,
crea un acceso directo en el escritorio o ánclalo a la barra de tareas.

## Pestañas

| Pestaña | Qué hace |
| --- | --- |
| Herramientas | Estado y versión de cada herramienta (obligatorias, recomendadas, opcionales), avisos (por ejemplo, dos FFmpeg en el PATH) y botón **Instalar…**, que muestra antes el comando y el tamaño |
| Claves API | Guarda, muestra (enmascarada) y borra las claves BYOK de análisis (Groq, Gemini) y de generación de imágenes/video (Cloudflare, Pollinations, Fal.ai, Replicate, LTX) |
| Proyectos | Proyectos de `runtimeVideosProjects/` con su fase y estado; abrir la carpeta y copiar la frase para retomarlo en tu agente de IA. **Solo lectura:** nunca modifica `project.json` |
| Ubicaciones | Carpetas locales (proyectos, perfil, `.venv`, modelos, externos, configuración) con su tamaño |

No sondea en segundo plano: comprueba al abrir y al pulsar **Actualizar**.

## Claves API: dónde se guardan

Por orden de lectura (lo usan `analisis-visual/scripts/motor_externo.py` y `generacion-medios/scripts/`):

1. **Administrador de credenciales de Windows**, con el prefijo `RuntimeVideos/<NOMBRE>` para:
   - Análisis / Gemini: `GROQ_API_KEY`, `GEMINI_API_KEY`, `GOOGLE_API_KEY`.
   - Imágenes y video (BYOK): `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID`,
     `POLLINATIONS_API_KEY`, `FAL_KEY`, `REPLICATE_API_TOKEN`, `LTX_API_KEY`.
2. **`configuracion/claves.json`**: respaldo cifrado con DPAPI para tu usuario de Windows. Está
   en `.gitignore`, y en otra cuenta u otro equipo no se puede descifrar.
3. **Variable de entorno**: opcional. El panel la escribe en tus variables de usuario si marcas
   la casilla, y solo la ven los programas que abras después.

Las claves nunca se guardan en texto plano ni se muestran completas. Cada usuario configura solo los
proveedores que quiera utilizar y respeta la política de privacidad de cada plataforma (`AGENTS.md` §5).

## Sin ventana (agentes y skills)

```powershell
python -I herramientas/panel/doctor.py          # resumen legible
python -I herramientas/panel/doctor.py --json   # JSON: herramientas, avisos, ubicaciones, proyectos y claves (solo fuentes)
python -I herramientas/panel/credenciales.py estado
```

## Archivos

| Archivo | Qué es |
| --- | --- |
| `panel.pyw` | Interfaz (tkinter) |
| `doctor.py` | Diagnóstico e instalación |
| `credenciales.py` | Administrador de credenciales, DPAPI y variables de usuario, mediante `ctypes` |
| `catalogo.json` | **Fuente única** de las herramientas: cómo detectarlas e instalarlas. Para añadir una herramienta se edita este archivo, no el código |
| `../../configuracion/` | Local, fuera de git: `claves.json` (cifrado) y `panel.json` (tamaño, posición y pestaña de la ventana) |
