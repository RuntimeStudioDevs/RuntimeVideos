#!/usr/bin/env python3
"""Genera el informe Markdown de una referencia a partir de su ficha (skill analisis-visual).

La estructura es siempre la misma para todas las referencias, porque sale del esquema
`esquemas/reference-sheet.schema.json`. Las recetas de recreación no se generan aquí: se
redactan aparte con `metodologia/recetas-de-recreacion.md`.

Uso:
  python -I informe_desde_ficha.py fichas/VREF_001.json --out analisis_VREF_001.md
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True  # no dejar __pycache__ en la skill
sys.path.insert(0, HERE)
import ficha_lib as fl  # noqa: E402

TAG = {"OBS": "`[OBS]`", "MED": "`[MED]`", "INF": "`[INF]`", "EST": "`[EST]`", "NONE": "—"}


def cell(text):
    return str(text).replace("|", "/").replace("\n", " ")


def fmt_value(v):
    if isinstance(v, list):
        if not v:
            return "—"
        if isinstance(v[0], dict):
            return f"ver detalle ({len(v)})"
        return ", ".join(str(x) for x in v)
    return str(v)


def tc(t):
    m, s = divmod(float(t), 60)
    return f"{int(m):02d}:{s:05.2f}"


def render(sheet, schema):
    L = [f"# Análisis de referencia — {sheet['vref_id']}", "",
         f"> Tipo: **{sheet['media_type']}** · Motor: **{sheet['engine']}**"
         + (f" (`{sheet['engine_model']}`)" if sheet.get("engine_model") else "")
         + f" · Criterio: v{sheet['criteria_version']} · Ficha: {sheet['created_at']}",
         "> Generado desde la ficha con `scripts/informe_desde_ficha.py`. Etiquetas: `[OBS]` observado · `[MED]` medido · "
         "`[INF]` inferido · `[EST]` estimado. `DESCONOCIDO` = no se puede saber con lo disponible; `NO_APLICA` = no corresponde.", ""]
    t = sheet["technical"]
    L += ["## Ficha técnica `[MED]`", "", "| Dato | Valor |", "| --- | --- |"]
    for k, lab in (("width", "Ancho"), ("height", "Alto"), ("aspect_ratio", "Aspecto"), ("orientation", "Orientación"),
                   ("fps", "FPS"), ("duration_s", "Duración (s)"), ("has_audio", "Audio")):
        L.append(f"| {lab} | {t[k] if t[k] is not None else '—'} |")
    L += ["", "## Mediciones `[MED]`", "", "| Medida | Valor |", "| --- | --- |"]
    for k, v in sheet["measured"].items():
        L.append(f"| {k} | {v if v is not None else '—'} |")
    L.append("")
    details = []
    for sname, sec in fl.sections(schema):
        L += [f"## {sec['title']}", "", "| Campo | Valor | Origen | Nota |", "| --- | --- | --- | --- |"]
        for fname, spec in sec["properties"].items():
            f = sheet[sname][fname]
            L.append(f"| {spec['title']} | {cell(fmt_value(f['value']))} | {TAG.get(f['evidence'], f['evidence'])} | {cell(f.get('note', ''))} |")
            if isinstance(f["value"], list) and f["value"] and isinstance(f["value"][0], dict):
                details.append((spec["title"], spec["x-kind"], f["value"]))
        L.append("")
        if sname == "audio":
            sp = sheet["speech"]
            L += ["## Voz y letras (Whisper local) `[MED]`", "", f"Estado: **{sp['status']}**"
                  + (f" · idioma `{sp['language']}`" if sp.get("language") else "")
                  + (f" · {sp['model']}" if sp.get("model") else ""), ""]
            if sp.get("note"):
                L += [f"> {sp['note']}", ""]
            if sp.get("segments"):
                L += ["| Entrada | Salida | Texto |", "| --- | --- | --- |"]
                L += [f"| {tc(s['start'])} | {tc(s['end'])} | {cell(s['text'])} |" for s in sp["segments"]]
                L.append("")
    for title, kind, items in details:
        L += [f"### Detalle: {title}", ""]
        if kind == "palette":
            L += ["| HEX | Rol | % |", "| --- | --- | --- |"]
            L += [f"| `{c['hex']}` | {c['role']} | {c.get('share_pct', '—')} |" for c in items]
        elif kind == "beats":
            L += ["| Entrada | Salida | Función | Descripción |", "| --- | --- | --- | --- |"]
            L += [f"| {tc(b['start'])} | {tc(b['end'])} | {b['function']} | {cell(b['description'])} |" for b in items]
        else:
            L += ["| Entrada | Salida | Texto |", "| --- | --- | --- |"]
            L += [f"| {tc(x['start'])} | {tc(x['end'])} | {cell(x['text'])} |" for x in items]
        L.append("")
    c = sheet["confidence"]
    L += ["## Confianza y limitaciones", "", f"Confianza global: **{c['overall']}**", ""]
    L += [f"- {x}" for x in c["limitations"]] or ["- —"]
    unknown = [f"{spec['title']}" for s, f, spec in fl.fields(schema) if sheet[s][f]["value"] == fl.UNKNOWN]
    if unknown:
        L += ["", f"Campos en `DESCONOCIDO` ({len(unknown)}): " + ", ".join(unknown) + "."]
    L.append("")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ficha")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    schema = fl.load_schema()
    sheet = fl.load_json(a.ficha)
    errs = fl.validate(sheet, schema)
    if errs:
        sys.exit(f"{a.ficha} no cumple el esquema:\n" + "\n".join(errs[:15]))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(render(sheet, schema))
    print(a.out)


if __name__ == "__main__":
    main()
