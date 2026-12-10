#!/usr/bin/env python3
"""Compara fichas de referencia con el criterio común (skill analisis-visual). Determinista.

Dos modos, que se eligen solos:
  - Varias referencias (VREF distintos) → síntesis común: rasgos COMUNES (candidatos a ADN del
    estilo), VARIABLES (variables permitidas), INCOMPLETOS (algún DESCONOCIDO) y TEXTO (campos
    libres que Claude sintetiza a mano).
  - Misma referencia con distintos motores (p. ej. VREF_001.json y VREF_001.gemini_api.json) →
    cruce: COINCIDE / DIFIERE / FALTA por campo.

Uso:
  python -I comparar_fichas.py fichas/VREF_001.json fichas/VREF_002.json ... --out sintesis_comun
  (escribe sintesis_comun.json y sintesis_comun.md)
"""
import argparse
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True  # no dejar __pycache__ en la skill
sys.path.insert(0, HERE)
import ficha_lib as fl  # noqa: E402

COMPARABLE = {"enum", "enum_list", "number"}


def label(v):
    if isinstance(v, list):
        if v and isinstance(v[0], dict):
            return f"{len(v)} elementos"
        return ", ".join(str(x) for x in v) if v else "—"
    return str(v)


def compare_refs(sheets, schema):
    out = {"mode": "MULTI_REFERENCE", "refs": [s["vref_id"] for s in sheets], "fields": [], "measured": {}}
    for sname, fname, spec in fl.fields(schema):
        kind = spec["x-kind"]
        vals = {s["vref_id"]: fl.field_value(s, sname, fname) for s in sheets}
        applicable = {k: v for k, v in vals.items() if v != fl.NOT_APPLICABLE}
        row = {"key": f"{sname}.{fname}", "title": spec["title"], "kind": kind, "values": vals}
        if not applicable:
            row["status"] = "NO_APLICA"
        elif kind not in COMPARABLE:
            row["status"] = "TEXTO"
        elif len(applicable) == 1 and len(sheets) > 1:
            row["status"] = "SOLO_UNA"  # p. ej. campo de video cuando solo una referencia es video
        elif any(v == fl.UNKNOWN for v in applicable.values()):
            known = [v for v in applicable.values() if v != fl.UNKNOWN]
            row["status"] = "INCOMPLETO"
            row["known_agree"] = len({fl.normalize(v) for v in known}) <= 1 if known else None
        elif kind == "enum_list":
            sets = [set(v) for v in applicable.values()]
            common = set.intersection(*sets)
            row["common_items"] = sorted(common)
            row["all_items"] = sorted(set.union(*sets))
            row["status"] = "COMUN" if sets and all(s == sets[0] for s in sets) else ("PARCIAL" if common else "VARIABLE")
        elif kind == "number":
            nums = list(applicable.values())
            row["range"] = [min(nums), max(nums)]
            row["status"] = "COMUN" if len(set(nums)) == 1 else "VARIABLE"
        else:
            row["status"] = "COMUN" if len({fl.normalize(v) for v in applicable.values()}) == 1 else "VARIABLE"
        out["fields"].append(row)
    for k in sheets[0]["measured"]:
        nums = [s["measured"][k] for s in sheets if isinstance(s["measured"].get(k), (int, float)) and not isinstance(s["measured"].get(k), bool)]
        if nums:
            out["measured"][k] = {"min": min(nums), "median": round(statistics.median(nums), 4), "max": max(nums), "n": len(nums)}
    return out


def compare_engines(sheets, schema):
    names = [f"{s['vref_id']}:{s['engine']}" for s in sheets]
    out = {"mode": "CROSS_ENGINE", "refs": names, "fields": []}
    for sname, fname, spec in fl.fields(schema):
        vals = {n: fl.field_value(s, sname, fname) for n, s in zip(names, sheets)}
        known = {k: v for k, v in vals.items() if v not in fl.SPECIAL}
        row = {"key": f"{sname}.{fname}", "title": spec["title"], "kind": spec["x-kind"], "values": vals,
               "evidence": {n: (s.get(sname, {}).get(fname) or {}).get("evidence") for n, s in zip(names, sheets)}}
        if all(v == fl.NOT_APPLICABLE for v in vals.values()):
            row["status"] = "NO_APLICA"
        elif len(known) < len(vals):
            row["status"] = "FALTA"
        elif spec["x-kind"] not in COMPARABLE:
            row["status"] = "TEXTO"
        else:
            row["status"] = "COINCIDE" if len({fl.normalize(v) for v in known.values()}) == 1 else "DIFIERE"
        out["fields"].append(row)
    return out


def warnings(sheets):
    w = []
    if len({s["criteria_version"] for s in sheets}) > 1:
        w.append("Las fichas usan versiones distintas del criterio: la comparación de campos automáticos no es fiable.")
    for s in sheets:
        if s["engine"] == "SCRIPT":
            w.append(f"{s['vref_id']}: ficha solo pre-rellenada (engine SCRIPT); faltan los campos observados.")
    if len({s["media_type"] for s in sheets}) > 1:
        w.append("Se mezclan imágenes y videos: los campos de video solo comparan los videos.")
    return w


def to_markdown(res):
    lines = []
    if res["mode"] == "MULTI_REFERENCE":
        lines += [f"# Síntesis común — {', '.join(res['refs'])}", "",
                  "> Generado por `scripts/comparar_fichas.py`. COMUN = candidato a ADN; VARIABLE/PARCIAL = variable permitida; "
                  "SOLO_UNA = solo aplica a una referencia (no es ADN demostrado); "
                  "INCOMPLETO = falta información en alguna referencia; TEXTO = síntesis manual.", ""]
    else:
        lines += [f"# Cruce de motores — {', '.join(res['refs'])}", "",
                  "> Generado por `scripts/comparar_fichas.py`. Gana la afirmación con más evidencia (`analisis-con-ia-externa.md` §3).", ""]
    for w in res.get("warnings", []):
        lines.append(f"> ⚠ {w}")
    if res.get("warnings"):
        lines.append("")
    order = (["COMUN", "PARCIAL", "VARIABLE", "SOLO_UNA", "INCOMPLETO", "TEXTO"] if res["mode"] == "MULTI_REFERENCE"
             else ["DIFIERE", "FALTA", "COINCIDE", "TEXTO"])
    refs = res["refs"]
    for st in order:
        rows = [r for r in res["fields"] if r["status"] == st]
        if not rows:
            continue
        lines += [f"## {st} ({len(rows)})", "", "| Campo | " + " | ".join(refs) + " |", "| --- |" + " --- |" * len(refs)]
        for r in rows:
            extra = f" — comunes: {', '.join(r['common_items'])}" if r.get("common_items") and st == "PARCIAL" else ""
            cells = [label(r["values"][ref]).replace("|", "/") for ref in refs]
            lines.append(f"| {r['title']} (`{r['key']}`){extra} | " + " | ".join(cells) + " |")
        lines.append("")
    if res.get("measured"):
        lines += ["## Mediciones [MED]", "", "| Medida | mín | mediana | máx | n |", "| --- | --- | --- | --- | --- |"]
        for k, v in res["measured"].items():
            lines.append(f"| {k} | {v['min']} | {v['median']} | {v['max']} | {v['n']} |")
        lines.append("")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("fichas", nargs="+")
    ap.add_argument("--out", required=True, help="Ruta base de salida, sin extensión")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    schema = fl.load_schema()
    sheets = []
    for p in a.fichas:
        s = fl.load_json(p)
        errs = fl.validate(s, schema)
        if errs:
            sys.exit(f"{p} no cumple el esquema:\n" + "\n".join(errs[:15]))
        sheets.append(s)
    if len(sheets) < 2:
        sys.exit("Hacen falta al menos 2 fichas")
    same_ref = len({s["vref_id"] for s in sheets}) == 1
    res = compare_engines(sheets, schema) if same_ref else compare_refs(sheets, schema)
    res["warnings"] = warnings(sheets) if not same_ref else []
    res["criteria_versions"] = sorted({s["criteria_version"] for s in sheets})
    fl.write_json(a.out + ".json", res)
    with open(a.out + ".md", "w", encoding="utf-8", newline="\n") as fh:
        fh.write(to_markdown(res))
    counts = {}
    for r in res["fields"]:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    print({"mode": res["mode"], "counts": counts, "out": [a.out + ".json", a.out + ".md"]})


if __name__ == "__main__":
    main()
