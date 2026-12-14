"""Genera los adaptadores de RuntimeVideos para cada herramienta de IA desde las fuentes canónicas.

Fuentes canónicas (lo único que se edita a mano):
  AGENTS.md                       reglas del proyecto para cualquier IA
  .claude/skills/<n>/SKILL.md     skills (formato abierto Agent Skills)
  .claude/agents/<n>.md           agentes
  adaptadores/permisos.json       acciones que exigen confirmación del usuario

Uso (desde la raíz del repositorio):
  python adaptadores/generar_adaptadores.py           genera o actualiza los adaptadores
  python adaptadores/generar_adaptadores.py --check   solo comprueba; sale con 1 si hay deriva

Las convenciones de cada herramienta y sus fuentes oficiales están en adaptadores/COMPATIBILIDAD.md.
Solo usa la biblioteca estándar de Python.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MANIFIESTO = RAIZ / "adaptadores" / "generados.json"
MARCA = "GENERADO por adaptadores/generar_adaptadores.py. No editar: edita la fuente canónica y vuelve a generar."
# Nunca se copian (perfil personal local de learn-about-me, excluido de git).
EXCLUIDOS_SKILL = {"knowledge", "logs"}


# --------------------------------------------------------------------------- utilidades

def leer(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def frontmatter(texto: str) -> tuple[dict, str]:
    """Devuelve (campos simples del frontmatter, cuerpo). Solo admite 'clave: valor' en una línea."""
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n?(.*)$", texto, re.S)
    if not m:
        raise ValueError("sin frontmatter")
    campos = {}
    for linea in m.group(1).splitlines():
        if ":" in linea and not linea.startswith(" "):
            k, v = linea.split(":", 1)
            campos[k.strip()] = v.strip()
    return campos, m.group(2)


def yaml_str(v: str) -> str:
    return json.dumps(v, ensure_ascii=False)  # una cadena JSON es YAML válido


def toml_str(v: str) -> str:
    return json.dumps(v, ensure_ascii=False)  # cadena básica TOML con escapes compatibles


def skills() -> list[tuple[str, dict, str, str]]:
    out = []
    for d in sorted((RAIZ / ".claude" / "skills").iterdir()):
        f = d / "SKILL.md"
        if f.is_file():
            texto = leer(f)
            campos, cuerpo = frontmatter(texto)
            out.append((d.name, campos, cuerpo, texto))
    return out


def agentes() -> list[tuple[str, dict, str]]:
    out = []
    for f in sorted((RAIZ / ".claude" / "agents").glob("*.md")):
        campos, cuerpo = frontmatter(leer(f))
        out.append((f.stem, campos, cuerpo))
    return out


def permisos() -> list[list[str]]:
    return json.loads(leer(RAIZ / "adaptadores" / "permisos.json"))["confirmar"]


def aviso_agente(nombre: str) -> str:
    return (f"<!-- {MARCA} Fuente: .claude/agents/{nombre}.md -->\n\n"
            "> Adaptador generado. Las reglas del proyecto están en `AGENTS.md` y las skills en "
            "`.claude/skills/` (copias nativas en `.agents/skills/`). Si tu herramienta no carga "
            "una skill sola, lee su `SKILL.md` y síguelo.\n\n")


# --------------------------------------------------------------------------- generadores

def gen_claude(salida: dict) -> None:
    salida["CLAUDE.md"] = (
        "# RuntimeVideos — Claude Code\n\n"
        f"<!-- {MARCA} -->\n\n"
        "Las reglas del proyecto están en `AGENTS.md` (fuente única para todas las IA) y se importan aquí:\n\n"
        "@AGENTS.md\n\n"
        "## Notas propias de Claude Code\n\n"
        "- Skills nativas: `.claude/skills/` (fuente canónica). Agentes: `.claude/agents/` (`runtimevideosoq`, "
        "`explore` con Haiku para leer y `coder` con Sonnet para implementar).\n"
        "- Permisos del proyecto: `.claude/settings.json` (generado desde `adaptadores/permisos.json`).\n"
        "- Las copias de `.agents/skills/`, `.gemini/`, `.codex/`, `.opencode/` y `.github/` son para otras "
        "herramientas: no las edites.\n"
    )
    ask = []
    for cmd in permisos():
        texto = " ".join(cmd)
        ask += [f"Bash({texto} *)", f"PowerShell({texto} *)"]
    salida[".claude/settings.json"] = json.dumps({"permissions": {"ask": ask}}, indent=2, ensure_ascii=False) + "\n"


def gen_codex_reglas(salida: dict) -> None:
    """Codex: .codex/rules/*.rules con prefix_rule (solo se carga si el proyecto es de confianza)."""
    lineas = [f"# {MARCA} Fuente: adaptadores/permisos.json"]
    for cmd in permisos():
        patron = ", ".join(json.dumps(x) for x in cmd)
        lineas.append(f'prefix_rule(pattern=[{patron}], decision="prompt", '
                      f'justification="RuntimeVideos: requiere confirmación del usuario (AGENTS.md §4)")')
    salida[".codex/rules/runtimevideos.rules"] = "\n".join(lineas) + "\n"


def gen_skills_agents(salida: dict) -> None:
    """Copia nativa de cada skill en .agents/skills/ (Codex, Gemini CLI, Antigravity/agy, OpenCode)."""
    for nombre, _campos, cuerpo, texto in skills():
        fm = texto[: len(texto) - len(cuerpo)]
        cabecera = (
            f"<!-- {MARCA} Fuente: .claude/skills/{nombre}/SKILL.md -->\n\n"
            f"> **Copia generada.** La skill canónica está en `.claude/skills/{nombre}/`. Resuelve **todas** "
            f"las rutas relativas que cite este archivo desde `.claude/skills/{nombre}/` (por ejemplo, "
            f"`metodologia/x.md` es `.claude/skills/{nombre}/metodologia/x.md` y `../learn-about-me/` es "
            "`.claude/skills/learn-about-me/`). El perfil del usuario vive solo en "
            "`.claude/skills/learn-about-me/knowledge/`: no crees otro.\n\n"
        )
        salida[f".agents/skills/{nombre}/SKILL.md"] = fm + cabecera + cuerpo


def gen_agentes(salida: dict) -> None:
    for nombre, c, cuerpo in agentes():
        nm, desc = c.get("name", nombre), c["description"]
        aviso = aviso_agente(nombre)
        # Gemini CLI: .gemini/agents/*.md (name, description)
        salida[f".gemini/agents/{nombre}.md"] = (
            f"---\nname: {nm}\ndescription: {yaml_str(desc)}\n---\n\n{aviso}{cuerpo}")
        # Antigravity / agy: .agents/agents/*.md (name, description)
        salida[f".agents/agents/{nombre}.md"] = (
            f"---\nname: {nm}\ndescription: {yaml_str(desc)}\n---\n\n{aviso}{cuerpo}")
        # OpenCode: .opencode/agents/<id>.md (description, mode)
        salida[f".opencode/agents/{nombre}.md"] = (
            f"---\ndescription: {yaml_str(desc)}\nmode: all\n---\n\n{aviso}{cuerpo}")
        # GitHub Copilot (cloud agent, VS Code, CLI): .github/agents/*.agent.md (name, description)
        salida[f".github/agents/{nombre}.agent.md"] = (
            f"---\nname: {nm}\ndescription: {yaml_str(desc)}\n---\n\n{aviso}{cuerpo}")
        # Codex: .codex/agents/*.toml (name, description, developer_instructions)
        salida[f".codex/agents/{nombre}.toml"] = (
            f"# {MARCA} Fuente: .claude/agents/{nombre}.md\n"
            f"name = {toml_str(nm)}\ndescription = {toml_str(desc)}\n"
            f"developer_instructions = {toml_str(aviso + cuerpo)}\n")


def gen_gemini(salida: dict) -> None:
    salida[".gemini/settings.json"] = json.dumps(
        {"context": {"fileName": ["AGENTS.md"]}}, indent=2, ensure_ascii=False) + "\n"


def gen_nivel2(salida: dict) -> None:
    """Herramientas que no leen AGENTS.md por defecto."""
    # Qwen Code: context.fileName en .qwen/settings.json
    salida[".qwen/settings.json"] = json.dumps(
        {"context": {"fileName": ["AGENTS.md"]}}, indent=2, ensure_ascii=False) + "\n"
    # Aider: no carga nada solo; 'read:' en .aider.conf.yml
    salida[".aider.conf.yml"] = f"# {MARCA}\nread:\n  - AGENTS.md\n"


GENERADORES = [gen_claude, gen_codex_reglas, gen_skills_agents, gen_agentes, gen_gemini, gen_nivel2]


# --------------------------------------------------------------------------- ejecución

def construir() -> dict[str, str]:
    salida: dict[str, str] = {}
    for g in GENERADORES:
        g(salida)
    return {k: v.replace("\r\n", "\n") for k, v in salida.items()}


def sha(t: str) -> str:
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def main() -> int:
    check = "--check" in sys.argv
    salida = construir()
    anterior = json.loads(leer(MANIFIESTO)) if MANIFIESTO.exists() else {}
    problemas = []

    for ruta, contenido in salida.items():
        p = RAIZ / ruta
        actual = p.read_text(encoding="utf-8").replace("\r\n", "\n") if p.exists() else None
        if actual == contenido:
            continue
        if actual is not None and ruta in anterior and sha(actual) != anterior[ruta]:
            problemas.append(f"EDITADO A MANO (se sobrescribirá): {ruta}")
        elif actual is not None and ruta not in anterior and ruta != "CLAUDE.md":
            problemas.append(f"EXISTE Y NO ES GENERADO (no se toca): {ruta}")
            continue
        if check:
            problemas.append(f"DESACTUALIZADO: {ruta}")
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(contenido, encoding="utf-8", newline="\n")

    huerfanos = sorted(set(anterior) - set(salida))
    for ruta in huerfanos:
        if check:
            problemas.append(f"HUÉRFANO (fuente eliminada): {ruta}")
        elif (RAIZ / ruta).exists():
            (RAIZ / ruta).unlink()

    if not check:
        MANIFIESTO.write_text(json.dumps({k: sha(v) for k, v in sorted(salida.items())},
                                         indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    for p in problemas:
        print(p)
    print(f"{'Comprobados' if check else 'Generados'}: {len(salida)} archivos · problemas: {len(problemas)}")
    if check:
        return 1 if problemas else 0
    return 1 if any(p.startswith("EXISTE") for p in problemas) else 0


if __name__ == "__main__":
    sys.exit(main())
