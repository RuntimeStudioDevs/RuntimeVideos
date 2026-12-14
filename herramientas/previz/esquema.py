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


_REQUERIDOS = {
    "caminar": ("objeto", "desde", "ruta"), "correr": ("objeto", "desde", "ruta"),
    "girar_cabeza": ("objeto", "desde", "hasta"), "mirar_a": ("objeto", "desde", "hasta", "objetivo"),
    "pose": ("objeto", "desde", "hasta", "preset"), "mover": ("objeto", "desde", "hasta"),
    "orientar": ("objeto", "desde", "hasta", "rotacion_grados"), "subirse_a": ("objeto", "desde", "vehiculo", "punto"),
    "aparecer": ("objeto", "en"), "ocultar": ("objeto", "en"),
}
_RAMPA_LOCOMOCION = 0.3
_TOL_CONECTOR = 0.02
_LOCOMOCION = ("caminar", "correr")
_MANIQUIES = ("maniqui_humano", "maniqui_cuadrupedo")
_LIM_YAW, _LIM_PITCH = 80, 45  # grados, igual que mirar_a en el evaluador


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and v == v and abs(v) != float("inf")


def _vec(v, n):
    return isinstance(v, list) and len(v) == n and all(_num(x) for x in v)


def _ruta_ok(r):
    return isinstance(r, list) and len(r) >= 2 and all(_vec(p, 2) for p in r)


def _largo_ruta(ruta):
    import math
    return sum(math.hypot(ruta[i][0] - ruta[i - 1][0], ruta[i][1] - ruta[i - 1][1]) for i in range(1, len(ruta)))


def _intervalos_objeto(acciones, obj, dur):
    """{indice: (desde, hasta)} de las acciones de UN objeto, tolerante a campos ausentes o con tipo erróneo.
    Espeja al evaluador: una locomoción que empieza lejos de ruta[0] antepone un tramo desde la posición que tenga
    el objeto (la base o donde acabó la acción anterior); subirse_a y pose con mantener llegan hasta el final."""
    import math
    pos = (obj.get("posicion", [0, 0, 0])[0], obj.get("posicion", [0, 0, 0])[2]) if _vec(obj.get("posicion"), 3) else (0, 0)
    res = {}
    orden = sorted(acciones, key=lambda ia: (ia[1].get("en", ia[1].get("desde")) if _num(ia[1].get("en", ia[1].get("desde"))) else 1e18, ia[0]))
    for i, a in orden:
        tipo, desde = a.get("tipo"), a.get("desde")
        if tipo in _LOCOMOCION:
            if not _num(desde) or not _ruta_ok(a.get("ruta")):
                continue
            ruta = a["ruta"]
            largo = _largo_ruta(ruta)
            if math.hypot(pos[0] - ruta[0][0], pos[1] - ruta[0][1]) > _TOL_CONECTOR:
                largo += math.hypot(pos[0] - ruta[0][0], pos[1] - ruta[0][1])
            vel = a.get("velocidad")
            if not _num(vel) or vel <= 0:
                vel = 3.5 if tipo == "correr" else 1.4
            res[i] = (desde, a["hasta"] if _num(a.get("hasta")) else desde + largo / vel + _RAMPA_LOCOMOCION)
            pos = (ruta[-1][0], ruta[-1][1])
        elif tipo == "subirse_a" and _num(desde):
            res[i] = (desde, dur if _num(dur) else desde)
        elif tipo == "pose" and _num(desde) and a.get("mantener") is True:
            res[i] = (desde, dur if _num(dur) else desde)
        elif tipo in ("aparecer", "ocultar") and _num(a.get("en")):
            res[i] = (a["en"], a["en"])
        elif _num(desde) and _num(a.get("hasta")):
            res[i] = (desde, a["hasta"])
            if tipo == "mover" and _num(desde):
                if _vec(a.get("a"), 3):
                    pos = (a["a"][0], a["a"][2])
                elif _vec(a.get("delta"), 3):
                    pos = (pos[0] + a["delta"][0], pos[1] + a["delta"][2])
    return res


def _es_descendiente(objeto, buscado):
    for h in objeto.get("hijos", []) if isinstance(objeto.get("hijos"), list) else []:
        if isinstance(h, dict) and (h.get("id") == buscado or _es_descendiente(h, buscado)):
            return True
    return False


def validar_acciones(data):
    """Acciones de A2: tipos y parámetros por tipo, tiempos, objetos compatibles y solapamientos incompatibles.
    Tolera campos ausentes o con tipo erróneo (los marca como error, nunca lanza)."""
    errores = []
    anim = data.get("animacion") if isinstance(data, dict) else None
    if not isinstance(anim, dict) or not isinstance(anim.get("acciones"), list):
        return errores
    dur = anim.get("duracion_s") if _num(anim.get("duracion_s")) else None
    objetos = _objetos_por_id(data.get("objetos", []) if isinstance(data.get("objetos"), list) else [])
    padres = {}

    def reg(lista, padre):
        for o in lista if isinstance(lista, list) else []:
            if isinstance(o, dict):
                padres.setdefault(o.get("id"), padre)
                reg(o.get("hijos", []), o.get("id"))
    reg(data.get("objetos", []), None)
    try:
        with open(_DEFS_MANIQUIES, encoding="utf-8") as f:
            defs = json.load(f)
    except (OSError, ValueError):
        defs = {}
    pistas = anim.get("pistas", []) if isinstance(anim.get("pistas"), list) else []
    ids = {p.get("id") for p in pistas if isinstance(p, dict) and isinstance(p.get("id"), str)}
    validas = []
    for i, a in enumerate(anim["acciones"]):
        if not isinstance(a, dict):
            continue
        ruta = f"$.animacion.acciones[{i}]"
        aid, tipo = a.get("id"), a.get("tipo")
        if isinstance(aid, str):
            if aid in ids:
                errores.append(f"{ruta}.id: {aid!r} repetido (los ids de pistas y acciones son únicos)")
            ids.add(aid)
        if tipo not in _REQUERIDOS:
            continue  # el esquema ya marcó el tipo desconocido
        for req in _REQUERIDOS[tipo]:
            if req not in a:
                errores.append(f"{ruta}.{req}: falta (obligatorio en {tipo})")
        obj_id = a.get("objeto")
        obj = objetos.get(obj_id) if isinstance(obj_id, str) else None
        if isinstance(obj_id, str) and obj is None:
            errores.append(f"{ruta}.objeto: {obj_id!r} no existe en la escena")
        tipo_obj = obj.get("tipo") if obj else None
        es_maniqui = tipo_obj in _MANIQUIES
        if obj is not None and tipo in _LOCOMOCION + ("girar_cabeza", "mirar_a", "pose", "subirse_a") and not es_maniqui:
            errores.append(f"{ruta}.objeto: {tipo} solo admite maniquíes ({obj_id!r} es {tipo_obj})")
        if obj is not None and tipo in _LOCOMOCION + ("subirse_a",) and padres.get(obj_id) is not None:
            errores.append(f"{ruta}.objeto: {tipo} solo admite objetos de primer nivel ({obj_id!r} está dentro de un grupo)")
        # tiempos
        for k in ("desde", "hasta", "en"):
            v = a.get(k)
            if _num(v) and dur is not None and v > dur:
                errores.append(f"{ruta}.{k}: {v} supera duracion_s ({dur})")
        if _num(a.get("desde")) and _num(a.get("hasta")) and a["hasta"] <= a["desde"]:
            errores.append(f"{ruta}.hasta: debe ser mayor que desde ({a['desde']})")
        # parámetros por tipo
        if tipo in _LOCOMOCION and "ruta" in a:
            pts = a["ruta"]
            if not _ruta_ok(pts):
                errores.append(f"{ruta}.ruta: necesita 2 puntos [x,z] o más, todos con 2 números")
            else:
                for j in range(1, len(pts)):
                    if pts[j][0] == pts[j - 1][0] and pts[j][1] == pts[j - 1][1]:
                        errores.append(f"{ruta}.ruta[{j}]: repite el punto anterior")
        if tipo == "girar_cabeza":
            if _num(a.get("yaw")) and abs(a["yaw"]) > _LIM_YAW:
                errores.append(f"{ruta}.yaw: {a['yaw']} fuera de ±{_LIM_YAW}° (límite del cuello, como mirar_a)")
            if _num(a.get("pitch")) and abs(a["pitch"]) > _LIM_PITCH:
                errores.append(f"{ruta}.pitch: {a['pitch']} fuera de ±{_LIM_PITCH}° (límite del cuello, como mirar_a)")
        if tipo == "pose" and es_maniqui:
            presets = (defs.get(tipo_obj) or {}).get("presets_cuerpo") or {}
            if isinstance(a.get("preset"), str) and a["preset"] not in presets:
                errores.append(f"{ruta}.preset: {a['preset']!r} no existe en {tipo_obj} (hay: {', '.join(sorted(presets))})")
        if tipo == "mover":
            if ("a" in a) == ("delta" in a):
                errores.append(f"{ruta}: mover necesita exactamente uno de a o delta")
            for k in ("a", "delta"):
                if k in a and not _vec(a[k], 3):
                    errores.append(f"{ruta}.{k}: necesita 3 números [x,y,z]")
        if tipo == "orientar" and "rotacion_grados" in a and not _vec(a["rotacion_grados"], 3):
            errores.append(f"{ruta}.rotacion_grados: necesita 3 números")
        if tipo == "mirar_a" and "objetivo" in a:
            o = a["objetivo"]
            if isinstance(o, str):
                if o not in objetos:
                    errores.append(f"{ruta}.objetivo: {o!r} no existe en la escena")
                elif o == obj_id:
                    errores.append(f"{ruta}.objetivo: un objeto no puede mirarse a sí mismo")
            elif isinstance(o, list):
                if not _vec(o, 3):
                    errores.append(f"{ruta}.objetivo: un punto necesita 3 números")
            else:
                errores.append(f"{ruta}.objetivo: debe ser un id de objeto o un punto [x,y,z]")
        if tipo == "subirse_a":
            if "punto" in a and not _vec(a["punto"], 3):
                errores.append(f"{ruta}.punto: necesita 3 números [x,y,z] (coordenadas del vehículo)")
            v = a.get("vehiculo")
            if isinstance(v, str):
                if v not in objetos:
                    errores.append(f"{ruta}.vehiculo: {v!r} no existe en la escena")
                elif v == obj_id:
                    errores.append(f"{ruta}.vehiculo: un objeto no puede subirse a sí mismo")
                elif obj is not None and _es_descendiente(obj, v):
                    errores.append(f"{ruta}.vehiculo: {v!r} es parte del propio personaje")
                elif objetos[v].get("tipo") in _MANIQUIES:
                    errores.append(f"{ruta}.vehiculo: {v!r} es un maniquí; el vehículo debe ser un objeto o grupo")
        validas.append((i, a, tipo, obj_id))

    # tiempos de las acciones por objeto (con el tramo de transición de las locomociones)
    iv = {}
    for objeto in {v[3] for v in validas if isinstance(v[3], str) and v[3] in objetos}:
        iv.update(_intervalos_objeto([(i, a) for i, a, _, o in validas if o == objeto], objetos[objeto], dur))
    for i, a, tipo, _ in validas:
        if tipo in _LOCOMOCION and i in iv and dur is not None and iv[i][1] > dur + 1e-9 and not _num(a.get("hasta")):
            errores.append(f"$.animacion.acciones[{i}]: {tipo} termina en {round(iv[i][1], 2)} s y supera duracion_s ({dur}); acorta la ruta, sube la velocidad o amplía la animación")

    # solapamientos incompatibles por objeto
    grupos = {"posicion": _LOCOMOCION + ("mover", "subirse_a"), "rumbo": _LOCOMOCION + ("orientar", "subirse_a"),
              "cuerpo": _LOCOMOCION + ("pose",), "cabeza": ("girar_cabeza", "mirar_a")}
    informados = set()  # un par de acciones se informa una sola vez aunque coincida en varios grupos
    for objeto in {v[3] for v in validas if isinstance(v[3], str)}:
        mias = [v for v in validas if v[3] == objeto]
        for nombre, tipos in grupos.items():
            lista = [(i, tipo, iv[i], a.get("id")) for i, a, tipo, _ in mias if tipo in tipos and i in iv]
            for x in range(len(lista)):
                for y in range(x + 1, len(lista)):
                    a1, a2 = lista[x], lista[y]
                    if a1[2][0] < a2[2][1] and a2[2][0] < a1[2][1] and (a1[0], a2[0]) not in informados:  # se solapan (tocarse en un extremo no cuenta)
                        informados.add((a1[0], a2[0]))
                        errores.append(f"$.animacion.acciones[{a2[0]}]: {a2[1]} ({a2[3]}) se solapa con {a1[1]} ({a1[3]}) del mismo objeto {objeto!r}; no son compatibles")
        # tras subirse_a el objeto ya no puede moverse por su cuenta
        for i, tipo, (d, h), aid in [(i, t, iv[i], a.get("id")) for i, a, t, _ in mias if t == "subirse_a" and i in iv]:
            for j, a2, tipo2, _ in mias:
                if tipo2 in _LOCOMOCION + ("mover",) and j in iv and iv[j][1] > d + 1e-9 and iv[j][0] >= d - 1e-9 and j != i:
                    errores.append(f"$.animacion.acciones[{j}]: {tipo2} ({a2.get('id')}) empieza después de subirse_a ({aid}) del mismo objeto")
    return errores


def serializar(datos):
    """Texto exacto con el que el servidor guarda escena.json (sangría 2, sin escapar acentos, salto final).
    camara_ops.mjs escribe con esta misma función, así que ambos producen el mismo formato."""
    return json.dumps(datos, indent=2, ensure_ascii=False) + "\n"


def validar_trayectorias(data):
    """Ids de trayectoria únicos y `origen` distinto del propio id (el origen puede no existir: borrar el original
    no borra sus versiones)."""
    errores = []
    lista = data.get("trayectorias") if isinstance(data, dict) else None
    if not isinstance(lista, list):
        return errores
    vistos = set()
    for i, t in enumerate(lista):
        if not isinstance(t, dict):
            continue
        tid = t.get("id")
        if isinstance(tid, str):
            if tid in vistos:
                errores.append(f"$.trayectorias[{i}].id: {tid!r} repetido")
            vistos.add(tid)
            if t.get("origen") == tid:
                errores.append(f"$.trayectorias[{i}].origen: una trayectoria no puede ser su propio origen")
        op = t.get("operacion")
        if isinstance(op, dict) and not (isinstance(op.get("tipo"), str) and op["tipo"]):
            errores.append(f"$.trayectorias[{i}].operacion: si es un objeto necesita «tipo» (texto)")
        if isinstance(op, str) and not op.strip():
            errores.append(f"$.trayectorias[{i}].operacion: el texto no puede estar vacío")
        previo = None
        for j, m in enumerate(t.get("muestras") if isinstance(t.get("muestras"), list) else []):
            tm = m.get("t") if isinstance(m, dict) else None
            if _num(tm):
                if previo is not None and tm <= previo:
                    errores.append(f"$.trayectorias[{i}].muestras[{j}].t: {tm} no es mayor que la muestra anterior ({previo}); t debe ser estrictamente creciente")
                previo = tm
    return errores


def validate(data, schema=None):
    """Devuelve la lista de errores (vacía si la escena cumple el esquema y la animación es coherente)."""
    schema = schema or load_schema()
    errors = []
    _validate(schema, schema, data, "$", errors)
    if not errors:
        errors.extend(_ids_duplicados(data))
        errors.extend(validar_trayectorias(data))
        errors.extend(validar_animacion(data))
        try:
            errors.extend(validar_acciones(data))
        except Exception as exc:  # red de seguridad: un dato inesperado es un error de validación, nunca un 500
            errors.append(f"$.animacion.acciones: no se pudieron validar ({type(exc).__name__}: {exc})")
    return errors


def anadir_trayectoria(ruta_escena, ruta_trayectoria, destino):
    """Carga la escena (conservando enteros y decimales tal como están en el archivo), le añade la trayectoria,
    la valida y, si es válida y destino != '-', la guarda con serializar(). Devuelve la lista de errores."""
    with open(ruta_escena, encoding="utf-8") as f:
        escena = json.load(f)
    with open(ruta_trayectoria, encoding="utf-8") as f:
        nueva = json.load(f)
    escena.setdefault("trayectorias", []).append(nueva)
    errores = validate(escena)
    if not errores and destino != "-":
        with open(destino, "w", encoding="utf-8") as f:  # modo texto, igual que el servidor
            f.write(serializar(escena))
    return errores


def main():
    """python esquema.py <escena.json> [...]: valida escenas contra el esquema.
    python esquema.py --anadir-trayectoria <escena.json> <trayectoria.json> <salida.json|->  (lo usa camara_ops)."""
    import sys
    if len(sys.argv) >= 2 and sys.argv[1] == "--anadir-trayectoria":
        if len(sys.argv) != 5:
            sys.exit("Uso: python esquema.py --anadir-trayectoria <escena.json> <trayectoria.json> <salida.json|->")
        errs = anadir_trayectoria(sys.argv[2], sys.argv[3], sys.argv[4])
        for e in errs[:30]:
            print(e)
        sys.exit(1 if errs else 0)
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
