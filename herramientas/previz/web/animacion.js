// Evaluador de animación de escena: puro (three, sin DOM). Lo comparten la vista, la grabación, la
// exportación y la inspección en Node, de modo que lo que mide el agente es lo que se ve y se exporta.
//
// Formato (escena.animacion): {duracion_s, pistas[], acciones[]}. Cada pista anima UNA propiedad de UN
// objeto con claves {t, valor[], interp}. El interp de una clave gobierna el tramo que LLEGA a ella:
// 'suave' (smoothstep, por defecto), 'lineal' o 'escalon' (mantiene el valor anterior hasta t y salta).
// Antes de la primera clave y después de la última se mantiene el valor de la clave extrema.
//
// Orden de evaluación: escena base -> acciones (etapa A2, aún no implementadas) -> pistas de claves,
// que mandan sobre todo lo anterior.
import * as THREE from 'three';
import * as Man from './maniquies.js';

export const INTERPOLACIONES = ['suave', 'lineal', 'escalon'];

export const suave = (u) => u * u * (3 - 2 * u);

// Valor de una lista de claves [{t, valor[], interp}] (ordenadas por t) en el instante t.
export function interpolarValor(claves, t) {
  const n = claves.length;
  if (!n) return null;
  if (t <= claves[0].t || n === 1) return [...claves[0].valor];
  if (t >= claves[n - 1].t) return [...claves[n - 1].valor];
  let k = 0;
  while (k + 1 < n && claves[k + 1].t <= t) k++; // claves[k].t <= t < claves[k+1].t
  const a = claves[k], b = claves[k + 1];
  const modo = b.interp || 'suave';
  if (modo === 'escalon') return [...a.valor];
  let u = (t - a.t) / (b.t - a.t);
  if (modo === 'suave') u = suave(u);
  return a.valor.map((v, i) => v + ((b.valor[i] ?? v) - v) * u);
}

function recorrer(objetos, fn) {
  for (const o of objetos || []) { fn(o); if (o.hijos) recorrer(o.hijos, fn); }
}
export function indexarObjetos(escena) {
  const m = new Map();
  recorrer(escena.objetos, (o) => { if (!m.has(o.id)) m.set(o.id, o); });
  return m;
}

export const duracion = (escena) => (escena && escena.animacion ? escena.animacion.duracion_s : 0);

// Resumen para la línea de tiempo: [{id, objeto, propiedad, desde, hasta}].
export function resumenPistas(escena) {
  const a = escena && escena.animacion;
  if (!a) return [];
  return (a.pistas || []).map((p) => ({
    id: p.id, objeto: p.objeto, propiedad: p.propiedad,
    desde: p.claves[0].t, hasta: p.claves[p.claves.length - 1].t,
  }));
}

function estadoBase(d) {
  return {
    posicion: [...(d.posicion || [0, 0, 0])],
    rotacion_grados: [...(d.rotacion_grados || [0, 0, 0])],
    escala: [1, 1, 1],
    visible: d.visible !== false,
    pose: {},
  };
}

// Hueco para la etapa A2: las acciones (caminar, girar_cabeza, subirse_a...) se expandirán aquí, sobre
// el estado base y antes de las pistas. Por ahora no hace nada.
function aplicarAcciones(/* estado, escena, t, tocar */) {}

// Estado de los objetos animados en t: Map id -> {posicion, rotacion_grados, escala, visible, pose}.
// Solo incluye los objetos con alguna pista. `pose` contiene únicamente las articulaciones animadas:
// el resto de la pose base no se toca. Con t === null devuelve los valores BASE de lo animado (sirve
// para volver a la escena sin animación).
export function evaluar(escena, t) {
  const estado = new Map();
  const anim = escena && escena.animacion;
  if (!anim) return estado;
  const objetos = indexarObjetos(escena);
  const tocar = (id) => {
    if (estado.has(id)) return estado.get(id);
    const d = objetos.get(id);
    if (!d) return null;
    const e = estadoBase(d);
    estado.set(id, e);
    return e;
  };
  aplicarAcciones(estado, escena, t, tocar);
  for (const p of anim.pistas || []) {
    const e = tocar(p.objeto);
    if (!e || !p.claves || !p.claves.length) continue;
    const d = objetos.get(p.objeto);
    if (p.propiedad.startsWith('pose.')) {
      const art = p.propiedad.slice(5);
      e.pose[art] = t === null ? [...((d.pose && d.pose[art]) || [0, 0, 0])] : interpolarValor(p.claves, t);
    } else if (t === null) {
      // base: ya está en e
    } else if (p.propiedad === 'visible') {
      // La visibilidad no se interpola: es el valor de la última clave alcanzada (escalón).
      let v = p.claves[0].valor[0];
      for (const c of p.claves) if (c.t <= t) v = c.valor[0];
      e.visible = v >= 0.5;
    } else {
      e[p.propiedad] = interpolarValor(p.claves, t);
    }
  }
  return estado;
}

// Coloca los Object3D del `mapa` (id -> Group, de Esc.construirEscena) según el estado.
export function aplicar(estado, mapa) {
  const rad = THREE.MathUtils.degToRad;
  for (const [id, e] of estado) {
    const g = mapa.get(id);
    if (!g) continue;
    g.position.fromArray(e.posicion);
    g.rotation.set(rad(e.rotacion_grados[0]), rad(e.rotacion_grados[1]), rad(e.rotacion_grados[2]), 'XYZ');
    g.scale.fromArray(e.escala);
    g.visible = e.visible;
    const m = g.userData.maniqui;
    if (m && m.userData.def) for (const [art, v] of Object.entries(e.pose)) Man.aplicarArticulacion(m, art, v);
  }
}

// Atajo: evalúa y aplica.
export function aplicarEn(escena, t, mapa) {
  aplicar(evaluar(escena, t), mapa);
}
