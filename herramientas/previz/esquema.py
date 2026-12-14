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


_LONGITUD_PROPIEDAD = {"posicion": 3, "rotacion_grados": 3, "escala": 3, "visible": 1}
_DEFS_MANIQUIES = Path(__file__).resolve().parent / "web" / "maniquies_def.json"


def _articulaciones_por_tipo():
    """tipo de maniquí -> conjunto de articulaciones (incluye la traslación de la raíz)."""
    try:
        with open(_DEFS_MANIQUIES, encoding="utf-8") as f:
            defs = json.load(f)
    except (OSError, ValueError):
        return None
    out = {}
    for tipo, d in defs.items():
        if isinstance(d, dict) and isinstance(d.get("articulaciones"), list):
            nombres = {a["nombre"] for a in d["articulaciones"] if isinstance(a, dict) and isinstance(a.get("nombre"), str)}
            if isinstance(d.get("traslacion_raiz"), str):
                nombres.add(d["traslacion_raiz"])
            out[tipo] = nombres
    return out


def _objetos_por_id(objetos, acum=None):
    acum = {} if acum is None else acum
    for o in objetos if isinstance(objetos, list) else []:
        if isinstance(o, dict):
            if isinstance(o.get("id"), str):
                acum.setdefault(o["id"], o)
            _objetos_por_id(o.get("hijos", []), acum)
    return acum


def _ids_duplicados(data):
    vistos, repetidos = set(), []

    def rec(lista):
        for o in lista if isinstance(lista, list) else []:
            if isinstance(o, dict):
                if o.get("id") in vistos and o["id"] not in repetidos:
                    repetidos.append(o["id"])
                vistos.add(o.get("id"))
                rec(o.get("hijos", []))
    rec(data.get("objetos", []) if isinstance(data, dict) else [])
    return [f"$.objetos: id repetido {i!r} (los ids de objeto deben ser únicos en todo el árbol)" for i in repetidos]


def validar_animacion(data):
    """Comprobaciones que el esquema no expresa: claves ordenadas y dentro de [0, duracion_s], objeto y
    articulación existentes, longitud del valor según la propiedad e ids de pista únicos."""
    errores = []
    anim = data.get("animacion") if isinstance(data, dict) else None
    if not isinstance(anim, dict) or not isinstance(anim.get("pistas"), list):
        return errores
    dur = anim.get("duracion_s")
    objetos = _objetos_por_id(data.get("objetos", []))
    artic = None
    ids, pares = set(), set()
    for i, p in enumerate(anim["pistas"]):
        if not isinstance(p, dict):
            continue
        ruta = f"$.animacion.pistas[{i}]"
        pid, obj_id, prop = p.get("id"), p.get("objeto"), p.get("propiedad")
        if isinstance(pid, str):
            if pid in ids:
                errores.append(f"{ruta}.id: {pid!r} repetido")
            ids.add(pid)
        if isinstance(obj_id, str) and isinstance(prop, str):
            if (obj_id, prop) in pares:
                errores.append(f"{ruta}: ya hay otra pista para {obj_id} · {prop}")
            pares.add((obj_id, prop))
        obj = objetos.get(obj_id) if isinstance(obj_id, str) else None
        if isinstance(obj_id, str) and obj is None:
            errores.append(f"{ruta}.objeto: {obj_id!r} no existe en la escena")
        esperado = None
        if isinstance(prop, str):
            if prop.startswith("pose."):
                esperado = 3
                if obj is not None:
                    tipo = obj.get("tipo")
                    if artic is None:
                        artic = _articulaciones_por_tipo() or {}
                    if tipo not in artic:
                        errores.append(f"{ruta}.propiedad: {obj_id!r} ({tipo}) no es un maniquí, no admite pose")
                    elif prop[5:] not in artic[tipo]:
                        errores.append(f"{ruta}.propiedad: la articulación {prop[5:]!r} no existe en {tipo}")
            else:
                esperado = _LONGITUD_PROPIEDAD.get(prop)
        previo = None
        claves = p.get("claves")
        for j, c in enumerate(claves if isinstance(claves, list) else []):
            if not isinstance(c, dict):
                continue
            t, v = c.get("t"), c.get("valor")
            rc = f"{ruta}.claves[{j}]"
            if isinstance(t, (int, float)) and not isinstance(t, bool):
                if previo is not None and t <= previo:
                    errores.append(f"{rc}.t: {t} no es mayor que la clave anterior ({previo}); deben estar ordenadas y sin repetir")
                if isinstance(dur, (int, float)) and t > dur:
                    errores.append(f"{rc}.t: {t} supera duracion_s ({dur})")
                previo = t
            if esperado is not None and isinstance(v, list) and len(v) != esperado:
                errores.append(f"{rc}.valor: {prop} necesita {esperado} números, hay {len(v)}")
    return errores


def validate(data, schema=None):
    """Devuelve la lista de errores (vacía si la escena cumple el esquema y la animación es coherente)."""
    schema = schema or load_schema()
    errors = []
    _validate(schema, schema, data, "$", errors)
    if not errors:
        errors.extend(_ids_duplicados(data))
        errors.extend(validar_animacion(data))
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
