# NovelClaw — iLearn-Lab/NovelClaw

| Campo | Valor |
| --- | --- |
| Categoría | 02-historias |
| Ruta local | `banco-skills/externos/02-historias/NovelClaw/` |
| Licencia | MIT (permite leer, adaptar ideas y copiar fragmentos conservando el aviso de copyright y la licencia) |
| Commit revisado | `eac2fda` |
| Apoya a | `runtimevideosoq` (persistencia y trazabilidad); marginalmente `desarrollo-historias` (fase 01) |
| Valor para RuntimeVideos | BAJO |
| Estado | REVISADO · NO RECOMENDADO (solo como referencia conceptual) |

## Qué es

Aplicación web multiagente (FastAPI, Docker) para escribir ficción larga por capítulos, con sesiones de
conversación, tablero de trama, vistas de personajes/mundo y "bancos de memoria" editables. En la copia
local solo hay documentación, `requirements*.txt` y `docker-compose.yml`: no hay código de agentes ni
prompts, así que no aporta técnica narrativa, solo ideas de arquitectura.

## Qué contiene de útil (rutas concretas)

| Ruta dentro del repo | Qué aporta | Para qué paso de nuestro flujo |
| --- | --- | --- |
| `README.md` § "Runtime Artifacts" | Cada ejecución deja `status.json`, `progress.log` con eventos nombrados (esquema global, plan por capítulo, instantánea de memoria, ajustes de personaje/mundo escritos de vuelta) | `runtimevideosoq`: idea de un registro de eventos por fase del proyecto (historia confirmada, estilo elegido, prompts generados, clips recibidos) |
| `README.md` § "Claw Mode Guide" | Flujo conversación → entrega formal → revisión → continuación en la misma sesión | `desarrollo-historias` + `runtimevideosoq`: confirma nuestro patrón de "entrevista, luego documento final, luego retomar" |
| `docs/AGENT_API.md` § "Story Workflow" | Ejemplo de API para crear historia, consultar estado y exportar | Solo como contraste: nosotros no exponemos API |

## Cuándo leerlo

- Solo si `runtimevideosoq` va a rediseñar su trazabilidad (registro de eventos por fase o "memoria" editable del proyecto).
- No consultarlo para escribir, estructurar o validar historias: no contiene metodología narrativa.

## Cómo aplicarlo sin romper nuestras skills

- Idea adoptable: un `progreso.log`/sección de historial con eventos con nombre fijo por fase, para retomar proyectos sin releer todo.
- Idea adoptable: separar "memoria" de personajes/mundo (estable) del estado de la sesión (cambiante).
- NO adoptar: la arquitectura de servicios web, Docker, base de datos SQLite/PostgreSQL, ni el modelo de proveedores LLM configurables.
- NO adoptar el enfoque de novela por capítulos ni la generación autónoma de capítulos: nuestro flujo es entrevista con el usuario y piezas de 15-120 s.

## Riesgos y advertencias

- Instrucciones de instalación y ejecución (`START_LOCAL.bat`, `docker-start.*`, `scripts/*.ps1`, `docker compose up -d`) que levantan tres servicios en puertos 8010-8012. No ejecutar.
- Requiere claves de proveedores LLM (p. ej. DeepSeek u otros compatibles con OpenAI) guardadas vía API; `docs/AGENT_API.md` muestra cómo enviar una clave por `curl`. No introducir credenciales.
- Expone una API con `APP_AGENT_API_KEY` (valor de ejemplo débil en la doc) para que agentes CLI la controlen.
- Promociona una plataforma en línea externa (colong-idea-studio.cloud); no enviar ahí datos del proyecto.
- No se encontraron prompts dirigidos a nuestro agente ni hooks.

## Notas

- La copia local está incompleta a propósito (solo texto); el valor real del proyecto está en código que no se descargó.
