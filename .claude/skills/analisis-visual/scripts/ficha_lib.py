"""Utilidades comunes de la ficha de referencia (skill analisis-visual).

Solo biblioteca estándar. La fuente del criterio es el esquema
`esquemas/reference-sheet.schema.json` y los umbrales `esquemas/criterio-umbrales.json`:
este módulo no define campos ni escalas propios, los lee de ahí.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(HERE, "..", "esquemas", "reference-sheet.schema.json")
THRESHOLDS_PATH = os.path.join(HERE, "..", "esquemas", "criterio-umbrales.json")
UNKNOWN = "DESCONOCIDO"
NOT_APPLICABLE = "NO_APLICA"
SPECIAL = (UNKNOWN, NOT_APPLICABLE)


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def write_json(path, data):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


def load_schema():
    return load_json(SCHEMA_PATH)


def load_thresholds():
    return load_json(THRESHOLDS_PATH)


def sections(schema):
    """Secciones con campos envueltos ({value, evidence, note}), en orden del esquema."""
    for name, sec in schema["properties"].items():
        props = sec.get("properties") or {}
        if props and all("x-kind" in f for f in props.values()):
            yield name, sec


def fields(schema):
    """(sección, campo, especificación) de todos los campos envueltos."""
    for sname, sec in sections(schema):
        for fname, spec in sec["properties"].items():
            yield sname, fname, spec


# ---------------------------------------------------------------- validación
class ValidationError(Exception):
    pass


def _resolve(root, node):
    while "$ref" in node:
        ref = node["$ref"]
        if not ref.startswith("#/"):
            raise ValidationError(f"$ref no soportado: {ref}")
        cur = root
        for part in ref[2:].split("/"):
            cur = cur[part]
        node = cur
    return node


_TYPES = {
    "object": dict, "array": list, "string": str, "boolean": bool,
    "integer": int, "number": (int, float), "null": type(None),
}


def _type_ok(value, t):
    if t in ("integer", "number") and isinstance(value, bool):
        return False
    if t == "integer" and isinstance(value, float):
        return value.is_integer()
    return isinstance(value, _TYPES[t])


def _validate(root, node, value, path, errors):
    node = _resolve(root, node)
    if "oneOf" in node:
        ok = 0
        for sub in node["oneOf"]:
            errs = []
            _validate(root, sub, value, path, errs)
            ok += not errs
        if ok != 1:
            errors.append(f"{path}: no coincide con exactamente una opción (oneOf)")
        return
    if "const" in node and value != node["const"]:
        errors.append(f"{path}: debe ser {node['const']!r}")
    if "enum" in node and value not in node["enum"]:
        errors.append(f"{path}: {value!r} no está en {node['enum']}")
    if "type" in node:
        types = node["type"] if isinstance(node["type"], list) else [node["type"]]
        if not any(_type_ok(value, t) for t in types):
            errors.append(f"{path}: tipo {type(value).__name__}, se esperaba {types}")
            return
    if isinstance(value, str) and "pattern" in node and not re.search(node["pattern"], value):
        errors.append(f"{path}: {value!r} no cumple {node['pattern']}")
    if isinstance(value, dict):
        props = node.get("properties", {})
        for req in node.get("required", []):
            if req not in value:
                errors.append(f"{path}.{req}: falta")
        for k, v in value.items():
            if k in props:
                _validate(root, props[k], v, f"{path}.{k}", errors)
            elif node.get("additionalProperties") is False:
                errors.append(f"{path}.{k}: propiedad no permitida")
    if isinstance(value, list) and "items" in node:
        for i, item in enumerate(value):
            _validate(root, node["items"], item, f"{path}[{i}]", errors)


def validate(data, schema=None):
    """Devuelve la lista de errores (vacía si la ficha cumple el esquema)."""
    schema = schema or load_schema()
    errors = []
    _validate(schema, schema, data, "$", errors)
    return errors


# ---------------------------------------------------------- clasificación
def classify(rule, measured):
    """Aplica una regla de criterio-umbrales.json a las mediciones. None si falta el dato."""
    v = measured.get(rule["metric"])
    if v is None:
        return None
    if "boolean" in rule:
        return rule["boolean"]["true" if v else "false"]
    for band in rule["bands"]:
        if "max" not in band or v <= band["max"]:
            return band["value"]
    return None


def empty_field(spec, is_video):
    if spec.get("x-video-only") and not is_video:
        return {"value": NOT_APPLICABLE, "evidence": "NONE"}
    return {"value": UNKNOWN, "evidence": "NONE"}


def apply_auto(sheet, thresholds):
    """Rellena los campos automáticos (x-auto) desde sheet['measured']. Devuelve los aplicados."""
    applied = []
    is_video = sheet["media_type"] == "VIDEO"
    for key, rule in thresholds["rules"].items():
        sname, fname = key.split(".")
        if rule.get("video_only") and not is_video:
            sheet[sname][fname] = {"value": NOT_APPLICABLE, "evidence": "NONE"}
            continue
        val = classify(rule, sheet["measured"])
        if val is None:
            sheet[sname][fname] = {"value": UNKNOWN, "evidence": "NONE", "note": f"Sin medición de {rule['metric']}."}
        else:
            sheet[sname][fname] = {"value": val, "evidence": "MED",
                                   "note": f"{rule['metric']} = {sheet['measured'][rule['metric']]} (criterio {thresholds['criteria_version']})"}
            applied.append(key)
    return applied


def field_value(sheet, sname, fname):
    f = (sheet.get(sname) or {}).get(fname)
    return None if f is None else f.get("value")


def main():
    """python -I ficha_lib.py validar <ficha.json> [...]: valida fichas contra el esquema."""
    import sys
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 3 or sys.argv[1] != "validar":
        sys.exit("Uso: python -I ficha_lib.py validar <ficha.json> [...]")
    schema = load_schema()
    bad = 0
    for p in sys.argv[2:]:
        errs = validate(load_json(p), schema)
        bad += bool(errs)
        print(f"{'OK ' if not errs else 'ERR'} {p}" + "".join(f"\n    {e}" for e in errs[:30]))
    sys.exit(1 if bad else 0)


def normalize(value):
    """Forma comparable de un valor: listas ordenadas como tupla; texto en minúsculas sin espacios extra."""
    if isinstance(value, list):
        if value and isinstance(value[0], dict):
            return None  # paletas, tiempos, beats: no se comparan por igualdad
        return tuple(sorted(normalize(v) for v in value))
    if isinstance(value, str) and value not in SPECIAL:
        return " ".join(value.lower().split())
    return value

if __name__ == "__main__":
    main()
