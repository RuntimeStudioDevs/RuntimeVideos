# Adaptadores multi-IA

RuntimeVideos funciona igual en cualquier agente de IA: **mismas reglas, mismo flujo, mismas
skills y mismo agente orquestador**. Hay una sola fuente de verdad y adaptadores **generados**
para cada herramienta.

## 1. Fuente única y archivos generados

| Editas (canónico) | Se genera para |
| --- | --- |
| `AGENTS.md` (reglas) | `CLAUDE.md` (importa `AGENTS.md`), `.gemini/settings.json`, `.qwen/settings.json`, `.aider.conf.yml` |
| `.claude/skills/<n>/SKILL.md` | `.agents/skills/<n>/SKILL.md`: Codex, Gemini CLI, Antigravity / `agy`, Cursor, Windsurf, Roo, Kiro, Zed, Amp, Qwen |
| `.claude/agents/runtimevideosoq.md` | `.agents/agents/` (Antigravity / `agy`), `.gemini/agents/`, `.codex/agents/*.toml`, `.opencode/agents/`, `.github/agents/*.agent.md` (Copilot) |
| `adaptadores/permisos.json` | `.claude/settings.json` (Claude Code), `.codex/rules/runtimevideos.rules` (Codex) |

- Las copias de skills llevan solo el `SKILL.md` (mismo frontmatter) con una cabecera que manda a
  resolver las rutas desde `.claude/skills/<n>/`. El resto de archivos de cada skill se lee de
  allí: no hay duplicados que se desincronicen.
- El perfil de `learn-about-me` (`knowledge/`, `logs/`) **nunca** se copia.
- **No edites los archivos generados.** Llevan la marca «GENERADO» y su huella queda en
  `adaptadores/generados.json`.

## 2. Regenerar y comprobar

Después de cambiar `AGENTS.md`, una skill, el agente o los permisos:

```powershell
python adaptadores/generar_adaptadores.py
```

Para comprobar que nada está desactualizado (por ejemplo, antes de un commit):

```powershell
python adaptadores/generar_adaptadores.py --check
```

Sale con código 1 si un adaptador está desactualizado, fue editado a mano o quedó huérfano.
Nunca sobrescribe un archivo que exista y no haya generado él.

## 3. Prueba guiada en cada herramienta

Abre la herramienta en la raíz del repositorio y escribe:

```text
Lee INIT.md y sigue sus instrucciones para iniciar RuntimeVideos y guiarme paso a paso.
```

Comprueba que:

1. **Reglas:** responde en español y cita la secuencia de arranque de `INIT.md`.
2. **Skills:** al pedir «¿qué skills tienes de RuntimeVideos?» lista las 7, **sin duplicados**.
3. **Agente:** el orquestador `runtimevideosoq` aparece entre los agentes o subagentes.
4. **Permisos** (Claude Code y Codex): pide confirmación antes de un `git push`.
5. **Perfil:** carga `.claude/skills/learn-about-me/knowledge/USER_RULES.md`.

Anota el resultado en la tabla de [COMPATIBILIDAD.md](COMPATIBILIDAD.md). Si algo falla, no
lo parchees en el archivo generado: corrige el generador.

## 4. Permisos que solo se pueden configurar por usuario

En Gemini CLI y Antigravity / `agy`, los permisos del proyecto no tienen efecto o no están
documentados. Si los quieres, cada usuario los añade en **su propia** configuración. Son ejemplos
documentados por cada fabricante; revísalos antes de aplicarlos.

**Gemini CLI**: `~/.gemini/policies/runtimevideos.toml`

```toml
[[rule]]
toolName = "run_shell_command"
commandPrefix = "git push"
decision = "ask_user"
priority = 100
```

Repite el bloque para `git reset`, `pip install`, `npm install`, `winget install` y `rm` (la lista
canónica está en `permisos.json`; los commits y yt-dlp ya no piden confirmación).

**Antigravity CLI (`agy`)**: `~/.gemini/antigravity-cli/settings.json`

```json
{"permissions": {"ask": ["command(git)", "command(pip)", "command(npm)", "command(winget)", "command(rm)"]}}
```

## 5. Herramientas sin terminal o en la nube

- **Sin terminal** (chats web): solo sirven para las fases de preparación (historia, estilo,
  prompts). La edición necesita ejecutar FFmpeg.
- **En la nube** (Copilot cloud agent, Codex en la nube): siguen `AGENTS.md` y las skills, pero
  no ven el perfil local de `learn-about-me` ni las herramientas de `.venv/`.
- **Groq:** es un proveedor de modelos. Úsalo desde OpenCode, Cline o Roo Code.
- **Modelos pequeños:** pueden no seguir skills largas con rigor. Para las fases 01, 04 y 05, usa
  un modelo de gama alta.
