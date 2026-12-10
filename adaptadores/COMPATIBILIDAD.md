# Compatibilidad por herramienta (verificado en documentación oficial)

> **Verificado:** 2026-12-09, solo documentación oficial (fuentes al final de cada fila). Lo no
> documentado figura como **NO DOCUMENTADO**. Estas convenciones cambian rápido: revalida si
> tienen más de 60 días o si una herramienta deja de cargar algo.

## Nivel 1 — adaptador completo

| Herramienta | Instrucciones | Skills | Agente orquestador | Permisos del repo |
| --- | --- | --- | --- | --- |
| **Claude Code** | `CLAUDE.md` (generado) importa `AGENTS.md` con `@AGENTS.md`. Claude solo lee `AGENTS.md` por su cuenta si no hay `CLAUDE.md` [C1] | `.claude/skills/` (canónicas) [C2] | `.claude/agents/runtimevideosoq.md` (canónico) [C3] | `.claude/settings.json` → `permissions.ask` [C4] |
| **Antigravity** (editor) y **`agy`** (Antigravity CLI) | `AGENTS.md` nativo; límite 24 KB por archivo y 20.000 tokens en total [A1] | `.agents/skills/` (copias generadas) [A2] | `.agents/agents/runtimevideosoq.md` [A3] | **NO DOCUMENTADO** en el repo; solo ajustes de usuario (ver README §4) [A4] |
| **Gemini CLI** | `AGENTS.md` mediante `.gemini/settings.json` → `context.fileName` [G1] | `.agents/skills/` (alias con prioridad sobre `.gemini/skills/`) [G2] | `.gemini/agents/runtimevideosoq.md` (subagentes activos por defecto) [G3] | Las políticas de proyecto **no tienen efecto** actualmente; solo de usuario (ver README §4) [G4] |
| **Codex CLI** | `AGENTS.md` nativo (límite 32 KiB) [X1] | `.agents/skills/` [X2] | `.codex/agents/runtimevideosoq.toml` [X3] | `.codex/rules/runtimevideos.rules` (`prefix_rule`, `prompt`). Solo se carga si el proyecto es **de confianza** [X4] |
| **OpenCode** | `AGENTS.md` nativo [O1] | Lee `.claude/skills/` **y** `.agents/skills/` [O2] | `.opencode/agents/runtimevideosoq.md` (`mode: all`) [O3] | No generado: no está documentado que respete la configuración del proyecto [O4] |
| **GitHub Copilot** (VS Code, CLI, cloud agent) | `AGENTS.md` nativo (también `CLAUDE.md`) [P1] | Lee `.github/skills/`, `.claude/skills/` y `.agents/skills/` [P2] | `.github/agents/runtimevideosoq.agent.md` [P3] | NO DOCUMENTADO en esta revisión |

## Nivel 2 — funcionan con `AGENTS.md` y `.agents/skills/`

| Herramienta | Instrucciones | Skills | Nota |
| --- | --- | --- | --- |
| Cursor (redirige a docs.grok.com; cambio de nombre sin fuente oficial) | `AGENTS.md` [N1] | `.agents/skills/`, también `.claude/skills/` [N2] | — |
| Windsurf / Devin Desktop | `AGENTS.md` [N3] | `.agents/skills/` [N4] | — |
| Cline | `AGENTS.md` [N5] | `.claude/skills/` [N6] | — |
| Roo Code | `AGENTS.md` [N7] | `.agents/skills/` [N8] | Documentación sin actualizar desde mayo de 2026 |
| Kiro | `AGENTS.md` [N9] | `.agents/skills/` (CLI 3.7.1+) [N10] | — |
| Zed | `AGENTS.md` (si no hay antes `.rules` u otros) [N11] | `.agents/skills/` en worktrees de confianza [N12] | — |
| Amp | `AGENTS.md` [N13] | `.agents/skills/` y `.claude/skills/` [N14] | — |
| Qwen Code | `AGENTS.md` mediante `.qwen/settings.json` (generado) [N15] | `.agents/skills/` [N16] | — |
| Aider | `AGENTS.md` mediante `.aider.conf.yml` (generado) [N17] | NO DOCUMENTADO | Sin skills ni agentes: sigue `AGENTS.md` §0 a mano |
| Continue | NO DOCUMENTADO (`.continue/rules/`) [N18] | NO DOCUMENTADO | Pídele que lea `AGENTS.md` |
| **Groq** | — | — | Es un proveedor de modelos, no un agente. Úsalo dentro de OpenCode, Cline o Roo Code [N19] |

## Riesgos conocidos

- **Skills duplicadas:** OpenCode, Copilot, Cursor y Amp leen `.claude/skills/` **y**
  `.agents/skills/`. Las copias tienen el mismo `name` y el mismo frontmatter. Cómo resuelve cada
  herramienta el duplicado está **NO DOCUMENTADO**; se debe comprobar en la prueba guiada del
  README §3.
- **Descripciones largas:** Antigravity recomienda `description` ≤ 1.024 caracteres. Superan esa
  cifra `analisis-visual` (1.175), `generacion-prompts` (1.190) y `runtimevideosoq` (1.097). Es
  una recomendación, no un límite, y no se recortan para no cambiar las skills.
- **Los permisos no son una barrera de seguridad:** `Bash(git push *)` no detecta variantes como
  `git -C . push` [C4]. La regla vinculante es `AGENTS.md` §4.
- **Perfil `learn-about-me`:** es local. Los agentes en la nube (Copilot cloud agent, Codex en la
  nube) no lo ven.

## Fuentes

- [C1] https://code.claude.com/docs/en/memory · [C2] https://code.claude.com/docs/en/skills · [C3] https://code.claude.com/docs/en/sub-agents · [C4] https://code.claude.com/docs/en/permissions
- [A1] https://antigravity.google/docs/rules · [A2] https://antigravity.google/docs/skills · [A3] https://antigravity.google/docs/subagents · [A4] https://antigravity.google/docs/permissions · CLI: https://antigravity.google/docs/cli/reference
- [G1] https://geminicli.com/docs/cli/gemini-md/ · [G2] https://geminicli.com/docs/cli/skills/ · [G3] https://geminicli.com/docs/core/subagents/ · [G4] https://geminicli.com/docs/reference/policy-engine/
- [X1] https://learn.chatgpt.com/docs/agent-configuration/agents-md · [X2] https://learn.chatgpt.com/docs/build-skills · [X3] https://learn.chatgpt.com/docs/agent-configuration/subagents.md · [X4] https://learn.chatgpt.com/docs/agent-configuration/rules.md
- [O1] https://opencode.ai/docs/rules/ · [O2] https://opencode.ai/docs/skills/ · [O3] https://opencode.ai/docs/agents/ · [O4] https://opencode.ai/docs/permissions/
- [P1] https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions · [P2] https://code.visualstudio.com/docs/agents/reference/agent-skills-reference · [P3] https://docs.github.com/en/copilot/reference/custom-agents-configuration
- [N1] https://docs.grok.com/build/agents-window/rules · [N2] https://docs.grok.com/build/agents-window/skills · [N3] https://docs.devin.ai/desktop/cascade/memories.md · [N4] https://docs.devin.ai/desktop/cascade/skills.md · [N5] https://docs.cline.bot/customization/cline-rules · [N6] https://docs.cline.bot/customization/skills · [N7] https://roocodeinc.github.io/Roo-Code/features/custom-instructions · [N8] https://roocodeinc.github.io/Roo-Code/features/skills · [N9] https://kiro.dev/docs/steering/ · [N10] https://kiro.dev/docs/skills/ · [N11] https://zed.dev/docs/ai/instructions · [N12] https://zed.dev/docs/ai/skills · [N13] https://ampcode.com/docs/customize/agents-md · [N14] https://ampcode.com/docs/customize/skills · [N15] https://qwenlm.github.io/qwen-code-docs/en/users/configuration/settings/ · [N16] https://qwenlm.github.io/qwen-code-docs/en/users/features/skills/ · [N17] https://aider.chat/docs/usage/conventions.html · [N18] https://docs.continue.dev/customize/deep-dives/rules · [N19] https://console.groq.com/docs/coding-with-groq
