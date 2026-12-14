"""Validador mínimo de JSON Schema para escena.json (sin dependencias).

Sigue el patrón de .claude/skills/analisis-visual/scripts/ficha_lib.py.
Soporta: type, required, properties, additionalProperties, items, enum, const,
minimum, maximum, minItems, maxItems, pattern y $ref "#/$defs/..." (con recursión).
"""
import json
import re
from pathlib import Path

SCHEMA_PATH = Path(__file__).resolve().parent / "escena.schema.json"


class ValidationError(Exception):
    pass


def load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as f:
        return json.load(f)


def _resolve(root, node):
    while isinstance(node, dict) and "$ref" in node:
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
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in node and value < node["minimum"]:
            errors.append(f"{path}: {value} es menor que el mínimo {node['minimum']}")
        if "maximum" in node and value > node["maximum"]:
            errors.append(f"{path}: {value} es mayor que el máximo {node['maximum']}")
    if isinstance(value, dict):
        props = node.get("properties", {})
        for req in node.get("required", []):
            if req not in value:
                errors.append(f"{path}.{req}: falta")
        addl = node.get("additionalProperties")
        for k, v in value.items():
            if k in props:
                _validate(root, props[k], v, f"{path}.{k}", errors)
            elif addl is False:
                errors.append(f"{path}.{k}: propiedad no permitida")
            elif isinstance(addl, dict):
                _validate(root, addl, v, f"{path}.{k}", errors)
    if isinstance(value, list):
        if "minItems" in node and len(value) < node["minItems"]:
            errors.append(f"{path}: debe tener al menos {node['minItems']} elementos")
        if "maxItems" in node and len(value) > node["maxItems"]:
            errors.append(f"{path}: debe tener como máximo {node['maxItems']} elementos")
        if "items" in node:
            for i, item in enumerate(value):
                _validate(root, node["items"], item, f"{path}[{i}]", errors)


def validate(data, schema=None):
    """Devuelve la lista de errores (vacía si la escena cumple el esquema)."""
    schema = schema or load_schema()
    errors = []
    _validate(schema, schema, data, "$", errors)
    return errors


def main():
    """python esquema.py <escena.json> [...]: valida escenas contra el esquema."""
    import sys
    if len(sys.argv) < 2:
        sys.exit("Uso: python esquema.py <escena.json> [...]")
    schema = load_schema()
    bad = 0
    for p in sys.argv[1:]:
        with open(p, encoding="utf-8") as f:
            errs = validate(json.load(f), schema)
        bad += bool(errs)
        print(f"{'OK ' if not errs else 'ERR'} {p}" + "".join(f"\n    {e}" for e in errs[:30]))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
