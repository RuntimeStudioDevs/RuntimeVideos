// Maniquíes por piezas articulados (humano y cuadrúpedo). Datos en maniquies_def.json.
// Convención: Y arriba, frente +z, izquierda del maniquí = +x. Origen = centro de la base en el suelo.
// Distancias y dimensiones de la definición son fracciones de altura_m.
import * as THREE from 'three';

export const TIPOS_MANIQUI = ['maniqui_humano', 'maniqui_cuadrupedo'];
let DEFS = null;

export function cargarDefiniciones(json) { DEFS = json; }
export const hayDefiniciones = () => DEFS !== null;
export const esManiqui = (tipo) => TIPOS_MANIQUI.includes(tipo);
export const definicion = (tipo) => (DEFS ? DEFS[tipo] || null : null);
export const alturaPorDefecto = (tipo) => (definicion(tipo) || {}).altura_defecto || null;
export const colorPorDefecto = (tipo) => (definicion(tipo) || {}).color_defecto || '#b0b0b0';

// Etiquetas en español tomadas de maniquies_def.json (campo etiqueta y etiquetas_presets_*).
export function etiqueta(tipo, nombre) {
  const def = definicion(tipo);
  if (!def) return nombre;
  if (nombre === def.traslacion_raiz) return def.etiqueta_traslacion_raiz || nombre;
  const a = def.articulaciones.find((x) => x.nombre === nombre);
  return (a && a.etiqueta) || nombre;
}
export function etiquetaPreset(tipo, grupo, nombre) {
  const def = definicion(tipo);
  return (def && def[`etiquetas_presets_${grupo}`] && def[`etiquetas_presets_${grupo}`][nombre]) || nombre;
}

const rad = THREE.MathUtils.degToRad;
const redondear3 = (v) => Math.round(v * 1000) / 1000;

function geometria(forma) {
  switch (forma) {
    case 'caja': return new THREE.BoxGeometry(1, 1, 1);
    case 'esfera': return new THREE.SphereGeometry(0.5, 12, 8);
    case 'cilindro': return new THREE.CylinderGeometry(0.5, 0.5, 1, 12);
    case 'cono': return new THREE.ConeGeometry(0.5, 1, 12);
    default: return new THREE.BoxGeometry(1, 1, 1);
  }
}

// Devuelve un THREE.Group con la jerarquía de articulaciones. userData.articulaciones: Map nombre -> Object3D.
export function construir(d) {
  const def = definicion(d.tipo);
  if (!def) return null;
  const H = d.altura_m || def.altura_defecto;
  const raiz = new THREE.Group();
  raiz.userData.maniqui = true;
  raiz.userData.def = def;
  raiz.userData.altura = H;
  const color = new THREE.Color(d.color || def.color_defecto);
  const oscuro = color.clone().multiplyScalar(0.6);
  const arts = new Map();
  let pendientes = [...def.articulaciones];
  while (pendientes.length) {
    const resto = [];
    for (const a of pendientes) {
      if (a.padre && !arts.has(a.padre)) { resto.push(a); continue; }
      const o = new THREE.Object3D();
      o.name = a.nombre;
      o.userData.articulacion = a.nombre;
      o.position.set(a.desplazamiento[0] * H, a.desplazamiento[1] * H, a.desplazamiento[2] * H);
      o.userData.reposo = o.position.clone();
      (a.padre ? arts.get(a.padre) : raiz).add(o);
      arts.set(a.nombre, o);
      const mats = [];
      for (const p of a.piezas || []) {
        const m = new THREE.MeshLambertMaterial({ color });
        mats.push(m);
        const malla = new THREE.Mesh(geometria(p.forma), m);
        malla.scale.set(p.dimensiones[0] * H, p.dimensiones[1] * H, p.dimensiones[2] * H);
        malla.position.set(p.desplazamiento[0] * H, p.desplazamiento[1] * H, p.desplazamiento[2] * H);
        if (p.rotacion_grados) malla.rotation.set(rad(p.rotacion_grados[0]), rad(p.rotacion_grados[1]), rad(p.rotacion_grados[2]));
        malla.userData.articulacion = a.nombre;
        o.add(malla);
      }
      if (!a.sin_esfera) {
        const m = new THREE.MeshLambertMaterial({ color: oscuro });
        mats.push(m);
        const esf = new THREE.Mesh(new THREE.SphereGeometry(0.5, 10, 8), m);
        const r = 0.032 * H;
        esf.scale.set(r, r, r);
        esf.userData.articulacion = a.nombre;
        o.add(esf);
      }
      o.userData.materiales = mats;
    }
    if (resto.length === pendientes.length) break; // padre inexistente: se omite el resto
    pendientes = resto;
  }
  raiz.userData.articulaciones = arts;
  aplicarPose(raiz, d.pose);
  return raiz;
}

function nombreRaiz(def) { return def.articulaciones.find((a) => !a.padre).nombre; }

export function aplicarArticulacion(raiz, nombre, v) {
  const def = raiz.userData.def;
  const H = raiz.userData.altura;
  const v3 = v || [0, 0, 0];
  if (nombre === def.traslacion_raiz) {
    const o = raiz.userData.articulaciones.get(nombreRaiz(def));
    o.position.copy(o.userData.reposo).add(new THREE.Vector3(v3[0] * H, v3[1] * H, v3[2] * H));
    return;
  }
  const o = raiz.userData.articulaciones.get(nombre);
  if (o) o.rotation.set(rad(v3[0]), rad(v3[1]), rad(v3[2]), 'XYZ');
}

export function aplicarPose(raiz, pose) {
  const def = raiz.userData.def;
  const p = pose || {};
  for (const nombre of raiz.userData.articulaciones.keys()) aplicarArticulacion(raiz, nombre, p[nombre]);
  aplicarArticulacion(raiz, def.traslacion_raiz, p[def.traslacion_raiz]);
}

// Articulaciones de la pose que no existen en la definición (se conservan al guardar).
export function articulacionesDesconocidas(tipo, pose) {
  const def = definicion(tipo);
  if (!def || !pose) return [];
  const conocidas = new Set(def.articulaciones.map((a) => a.nombre));
  conocidas.add(def.traslacion_raiz);
  return Object.keys(pose).filter((k) => !conocidas.has(k));
}

export function listaArticulaciones(tipo) {
  const def = definicion(tipo);
  return def ? [...def.articulaciones.map((a) => a.nombre), def.traslacion_raiz] : [];
}
export function esTraslacion(tipo, nombre) { const def = definicion(tipo); return !!def && def.traslacion_raiz === nombre; }
export function limites(tipo, nombre) {
  const def = definicion(tipo);
  const a = def && def.articulaciones.find((x) => x.nombre === nombre);
  return (a && a.limites) || {};
}

// Lee la rotación actual de una articulación como [x,y,z] en grados (3 decimales).
export function leerArticulacion(raiz, nombre) {
  const o = raiz.userData.articulaciones.get(nombre);
  const e = o.rotation;
  return [e.x, e.y, e.z].map((r) => redondear3(THREE.MathUtils.radToDeg(r)));
}

// Escribe v en d.pose[nombre] (si es [0,0,0] la elimina; si la pose queda vacía, la quita).
export function escribirPose(d, nombre, v) {
  const nulo = v.every((x) => Math.abs(x) < 0.0005);
  if (nulo) {
    if (d.pose) { delete d.pose[nombre]; if (!Object.keys(d.pose).length) delete d.pose; }
    return;
  }
  if (!d.pose) d.pose = {};
  d.pose[nombre] = v.map(redondear3);
}

function espejoDer(pose) { // pose de la mano izquierda -> derecha: [x,-y,-z]
  const out = {};
  for (const [k, v] of Object.entries(pose)) out[k.replace(/_izq$/, '_der')] = [v[0], -v[1], -v[2]];
  return out;
}
function esMano(def, nombre) {
  const a = def.articulaciones.find((x) => x.nombre === nombre);
  return !!a && !!a.grupo;
}

function conocidas(def) {
  const c = new Set(def.articulaciones.map((a) => a.nombre));
  c.add(def.traslacion_raiz);
  return c;
}

// Aplica un preset de cuerpo. Conserva las articulaciones de las manos y las claves desconocidas;
// el resto de la pose se sustituye por el preset. Si el preset no trae desplazamiento_raiz, queda en 0
// (no se escribe, porque solo se guardan valores distintos de cero).
export function aplicarPresetCuerpo(d, nombre) {
  const def = definicion(d.tipo);
  const preset = def && def.presets_cuerpo[nombre];
  if (!preset) return;
  const conocidasSet = conocidas(def);
  const nueva = {};
  for (const [k, v] of Object.entries(d.pose || {})) if (!conocidasSet.has(k) || esMano(def, k)) nueva[k] = v;
  for (const [k, v] of Object.entries(preset)) nueva[k] = [...v];
  if (Object.keys(nueva).length) d.pose = nueva; else delete d.pose;
}

// Restablece todo lo conocido (cuerpo, manos y desplazamiento_raiz) a cero; conserva las claves desconocidas.
export function restablecerPose(d) {
  const def = definicion(d.tipo);
  if (!d.pose || !def) { delete d.pose; return; }
  const conocidasSet = conocidas(def);
  const nueva = {};
  for (const [k, v] of Object.entries(d.pose)) if (!conocidasSet.has(k)) nueva[k] = v;
  if (Object.keys(nueva).length) d.pose = nueva; else delete d.pose;
}

// Aplica un preset de mano ('izq' o 'der'): reemplaza solo las articulaciones de esa mano.
export function aplicarPresetMano(d, nombre, lado) {
  const def = definicion(d.tipo);
  const preset = def && def.presets_mano && def.presets_mano[nombre];
  if (!preset) return;
  const pose = d.pose || {};
  for (const a of def.articulaciones) if (a.grupo === `mano_${lado}`) delete pose[a.nombre];
  const nuevo = lado === 'izq' ? preset : espejoDer(preset);
  for (const [k, v] of Object.entries(nuevo)) pose[k] = [...v];
  if (Object.keys(pose).length) d.pose = pose; else delete d.pose;
}

// Resalta una articulación (o ninguna) cambiando la emisión de sus materiales.
export function resaltar(raiz, nombre) {
  for (const [n, o] of raiz.userData.articulaciones) {
    for (const m of o.userData.materiales || []) m.emissive.setHex(n === nombre ? 0xaa7700 : 0x000000);
  }
}
