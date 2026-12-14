// Evaluador de animación de escena: puro (three, sin DOM). Lo comparten la vista, la grabación, la
// exportación y la inspección en Node, de modo que lo que mide el agente es lo que se ve y se exporta.
//
// Formato (escena.animacion): {duracion_s, pistas[], acciones[]}. Cada pista anima UNA propiedad de UN
// objeto con claves {t, valor[], interp}. El interp de una clave gobierna el tramo que LLEGA a ella:
// 'suave' (smoothstep, por defecto), 'lineal' o 'escalon' (mantiene el valor anterior hasta t y salta).
// Antes de la primera clave y después de la última se mantiene el valor de la clave extrema.
//
// Orden de evaluación: escena base -> acciones (etapa A2) -> pistas de claves,
// que mandan sobre todo lo anterior.
import * as THREE from 'three';
import * as Man from './maniquies.js';
import * as Loc from './locomocion.js';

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

// ---------------------------------------------------------------- acciones (etapa A2)
// Acciones de alto nivel que se expanden de forma determinista en función de t (sin estado):
//   caminar / correr {ruta, desde, hasta | velocidad, y}, girar_cabeza {yaw, pitch}, mirar_a {objetivo},
//   pose {preset, mantener}, mover {a | delta, curva}, orientar {rotacion_grados, curva},
//   subirse_a {vehiculo, punto, ocultar} y aparecer / ocultar {en}.
// Orden de evaluación por objeto: base -> acciones (por `desde`; las de mirada al final, para ver ya la posición
// definitiva) -> pistas de claves, que mandan sobre todo lo anterior.
// Continuidad: nada teletransporta. Una locomoción que empieza lejos de ruta[0] antepone un tramo desde la posición
// que tenga el objeto en `desde` (la base o donde acabó la acción anterior) y subirse_a llega a pie hasta la puerta.
export const TIPOS_ACCION = ['caminar', 'correr', 'girar_cabeza', 'mirar_a', 'pose', 'mover', 'orientar', 'subirse_a', 'aparecer', 'ocultar'];
const TIPOS_MIRADA = ['girar_cabeza', 'mirar_a'];
const TRANSICION = 0.25;
const LIM_CUELLO = { yaw: 80, pitch: 45 };
const FRACCION_CUELLO = 0.35; // del giro total, el cuello; el resto, la cabeza
const PIVOTE_MEZCLA = 0.6;    // s: subida del peso del ciclo de paso al arrancar
const TOL_CONECTOR = 0.02;    // m: por debajo, el objeto ya está en ruta[0]
const DIST_SUBIDA_CORTA = 0.5, T_SUBIDA_CORTA = 0.4;
export const UMBRAL_PASO_M = 3.5 / 30 + 0.03; // salto máximo de posición entre fotogramas a 30 fps
export const UMBRAL_GIRO_GRADOS = 15;         // giro máximo entre fotogramas a 30 fps
const CURVAS = {
  suave: (u) => u * u * (3 - 2 * u), lineal: (u) => u, acelera: (u) => u * u, frena: (u) => 1 - (1 - u) * (1 - u),
};
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const mezclar = (a, b, w) => a.map((v, i) => v + ((b[i] ?? v) - v) * w);
const suaveU = (u) => { u = clamp(u, 0, 1); return u * u * (3 - 2 * u); };

const instanteAccion = (a) => (a.en !== undefined ? a.en : a.desde);
function alturaObjeto(d) { return d.altura_m || (Man.definicion(d.tipo) || {}).altura_defecto || 1.7; }
const esCuadrupedo = (d) => d.tipo === 'maniqui_cuadrupedo';
const esNum = (v) => typeof v === 'number' && Number.isFinite(v);
const rutaValida = (a) => Array.isArray(a.ruta) && a.ruta.length >= 2 && a.ruta.every((p) => Array.isArray(p) && p.length === 2 && esNum(p[0]) && esNum(p[1]));
// Giro de pivote (s) para encarar la marcha: 0,3 s más 0,5 s por media vuelta (velocidad angular acotada).
const duracionPivote = (dif) => 0.3 + (Math.abs(dif) / Math.PI) * 0.5;

// Plan de una locomoción: ruta completa (con tramo de transición si hace falta), duración y perfil de velocidad.
function planLocomocion(ctx, a, d, id) {
  if (ctx.planes.has(a)) return ctx.planes.get(a);
  const previo = estadoObjeto(ctx, id, a.desde, { sinMirada: true, excluir: a.id });
  const vel = esNum(a.velocidad) && a.velocidad > 0 ? a.velocidad : (a.tipo === 'correr' ? Loc.VEL_CORRER : Loc.VEL_CAMINAR);
  const p0 = [previo.posicion[0], previo.posicion[2]];
  const conector = Math.hypot(p0[0] - a.ruta[0][0], p0[1] - a.ruta[0][1]);
  const completa = conector > TOL_CONECTOR ? [p0, ...a.ruta] : a.ruta;
  const rt = Loc.prepararRuta(completa);
  const T = Loc.duracionLocomocion(rt.largo, vel, esNum(a.hasta) ? a.hasta - a.desde : 0);
  const plan = { rt, T, hasta: a.desde + T, perfil: Loc.perfil(rt.largo, T), H: alturaObjeto(d), humano: !esCuadrupedo(d), correr: a.tipo === 'correr',
    conector: conector > TOL_CONECTOR ? conector : 0, y0: previo.posicion[1], velocidad: vel };
  ctx.planes.set(a, plan);
  return plan;
}

function puntoMundoVehiculo(ctx, a, t) {
  return new THREE.Vector3().fromArray(a.punto).applyMatrix4(matrizMundo(ctx, a.vehiculo, t));
}
const guinadaMundo = (ctx, id, t) => new THREE.Euler().setFromQuaternion(new THREE.Quaternion().setFromRotationMatrix(matrizMundo(ctx, id, t)), 'YXZ').y / Loc.RAD;

// Plan de subirse_a: camina desde la posición en `desde` hasta la puerta (punto de mundo) a 1,4 m/s, o con una
// transición de 0,4 s si ya está a menos de 0,5 m; al llegar (ta) queda unido al vehículo.
function planSubida(ctx, a, d, id) {
  if (ctx.planes.has(a)) return ctx.planes.get(a);
  const previo = estadoObjeto(ctx, id, a.desde, { sinMirada: true, excluir: a.id });
  // Punto de encuentro: la puerta se mueve si el vehículo está animado, así que se itera la distancia hasta donde
  // estará la puerta en el instante de llegada (4 iteraciones bastan con velocidades de vehículo razonables).
  let T = T_SUBIDA_CORTA, W = puntoMundoVehiculo(ctx, a, a.desde), dx = 0, dz = 0, dist = 0, caminar = false;
  for (let k = 0; k < 5; k++) {
    dx = W.x - previo.posicion[0]; dz = W.z - previo.posicion[2]; dist = Math.hypot(dx, dz);
    caminar = dist >= DIST_SUBIDA_CORTA;
    T = caminar ? dist / Loc.VEL_CAMINAR + Loc.RAMPA_S : T_SUBIDA_CORTA;
    W = puntoMundoVehiculo(ctx, a, a.desde + T);
  }
  dx = W.x - previo.posicion[0]; dz = W.z - previo.posicion[2]; dist = Math.hypot(dx, dz);
  const rumbo = dist > 0.05 ? Math.atan2(dx, dz) / Loc.RAD : previo.rotacion_grados[1];
  const plan = { previo, dist, caminar, T, ta: a.desde + T, rumbo, perfil: Loc.perfil(Math.max(dist, 1e-6), T), H: alturaObjeto(d), humano: !esCuadrupedo(d),
    relativo: rumbo - guinadaMundo(ctx, a.vehiculo, a.desde + T) };
  ctx.planes.set(a, plan);
  return plan;
}

// Intervalo [desde, hasta] de una acción (en las de ruta, calculado con la velocidad si no hay `hasta`; en las de
// pose con `mantener` y en subirse_a, hasta el final de la animación).
export function intervaloAccion(escena, a, ctx = crearContexto(escena)) {
  const d = ctx.objetos.get(a.objeto) || {};
  if (a.tipo === 'caminar' || a.tipo === 'correr') {
    if (!rutaValida(a)) return { desde: a.desde, hasta: a.desde };
    return { desde: a.desde, hasta: planLocomocion(ctx, a, d, a.objeto).hasta };
  }
  if (a.tipo === 'subirse_a') return { desde: a.desde, hasta: duracion(escena) };
  if (a.tipo === 'pose' && a.mantener) return { desde: a.desde, hasta: duracion(escena) };
  if (a.en !== undefined) return { desde: a.en, hasta: a.en };
  return { desde: a.desde, hasta: a.hasta };
}

// Peso 0..1 con subida de `trans` s desde `desde` y bajada que termina en `hasta`.
function pesoTramo(t, desde, hasta, trans) {
  if (t <= desde || t >= hasta) return 0;
  const tr = Math.min(trans, (hasta - desde) / 2);
  return Math.min(tr > 0 ? suaveU((t - desde) / tr) : 1, tr > 0 ? suaveU((hasta - t) / tr) : 1);
}

function articulacionesDeAccion(a, d) {
  const def = Man.definicion(d.tipo);
  switch (a.tipo) {
    case 'caminar': case 'correr': return [...(esCuadrupedo(d) ? Loc.ARTICULACIONES_CUADRUPEDO : Loc.ARTICULACIONES_HUMANO), def ? def.traslacion_raiz : 'desplazamiento_raiz'];
    case 'subirse_a': return [...(esCuadrupedo(d) ? Loc.ARTICULACIONES_CUADRUPEDO : Loc.ARTICULACIONES_HUMANO), def ? def.traslacion_raiz : 'desplazamiento_raiz'];
    case 'girar_cabeza': return ['cabeza'];
    case 'mirar_a': return ['cuello', 'cabeza'];
    case 'pose': { const p = def && def.presets_cuerpo && def.presets_cuerpo[a.preset]; return p ? Object.keys(p) : []; }
    default: return [];
  }
}

function crearContexto(escena) {
  const objetos = new Map(), padres = new Map();
  const rec = (lista, padre) => { for (const o of lista || []) { if (!objetos.has(o.id)) { objetos.set(o.id, o); padres.set(o.id, padre); } rec(o.hijos, o.id); } };
  rec(escena.objetos, null);
  const ctx = { escena, objetos, padres, memo: new Map(), pila: new Set(), sup: null, planes: new Map() };
  ctx.superficies = () => (ctx.sup ??= Loc.superficies(escena));
  return ctx;
}

function matrizLocal(e) {
  const rad = THREE.MathUtils.degToRad;
  const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(rad(e.rotacion_grados[0]), rad(e.rotacion_grados[1]), rad(e.rotacion_grados[2]), 'XYZ'));
  return new THREE.Matrix4().compose(new THREE.Vector3().fromArray(e.posicion), q, new THREE.Vector3().fromArray(e.escala));
}
function matrizPadre(ctx, id, t) {
  const p = ctx.padres.get(id);
  return p ? matrizMundo(ctx, p, t) : new THREE.Matrix4();
}
function matrizMundo(ctx, id, t) {
  const e = estadoObjeto(ctx, id, t, { sinMirada: true });
  if (!e) return new THREE.Matrix4();
  return matrizPadre(ctx, id, t).multiply(matrizLocal(e));
}

function posicionObjetivo(ctx, id, t) { // punto al que se mira: cabeza de un maniquí o centro de otro objeto
  const d = ctx.objetos.get(id);
  const p = new THREE.Vector3().setFromMatrixPosition(matrizMundo(ctx, id, t));
  if (!d) return p;
  if (Man.esManiqui(d.tipo)) p.y += 0.92 * alturaObjeto(d);
  else if (d.dimensiones) p.y += d.dimensiones[1] / 2;
  return p;
}

// Ciclo de paso sobre la pose del estado `e`, con el perfil de velocidad de la locomoción.
function aplicarMarcha(e, plan, tau) {
  const v = plan.perfil.vel(tau);
  // Peso del ciclo frente a la pose previa: sigue a la velocidad (al frenar el ciclo se apaga con ella) y al arrancar
  // se suma una subida más lenta, para que el paso desde una pose base muy distinta no supere ~15° por fotograma.
  const w = Loc.suave(v / Math.max(1e-9, plan.perfil.vc)) * Loc.suave(tau / PIVOTE_MEZCLA) * Loc.suave((plan.perfil.T - tau) / PIVOTE_MEZCLA);
  if (w <= 0) return;
  const fase = Loc.faseEn(plan.perfil, tau, plan.H, plan.humano);
  const m = plan.humano ? Loc.marchaHumana(fase, v, plan.correr, plan.H) : Loc.marchaCuadrupedo(fase, v);
  for (const [art, val] of Object.entries(m.pose)) if (e.pose[art]) e.pose[art] = mezclar(e.pose[art], val, w);
  const raiz = Object.keys(e.pose).find((k) => k === 'desplazamiento_raiz');
  if (raiz) e.pose[raiz] = e.pose[raiz].map((x, i) => x + m.raiz[i] * w);
}
// Giro suave desde el rumbo actual hasta h1 (rad) durante la duración de pivote.
function guinadaHacia(e, h1, tau, T) {
  const h0 = e.rotacion_grados[1] * Loc.RAD, dif = Loc.difAng(h0, h1);
  return (h0 + dif * Loc.suave(tau / Math.min(T, duracionPivote(dif)))) / Loc.RAD; // el giro termina como muy tarde en T
}

function aplicarLocomocion(ctx, e, d, a, t, id) {
  if (!rutaValida(a)) return;
  const plan = planLocomocion(ctx, a, d, id);
  const tau = t - a.desde;
  const s = plan.perfil.dist(tau);
  const p = Loc.puntoEn(plan.rt, s);
  e.posicion[0] = p[0]; e.posicion[2] = p[1];
  e.posicion[1] = esNum(a.y) ? plan.y0 + (a.y - plan.y0) * Loc.suave(tau / Loc.RAMPA_S)
    : Loc.alturaRuta(ctx.superficies(), plan.rt, plan.perfil, tau, plan.y0);
  e.rotacion_grados[1] = guinadaHacia(e, Loc.rumboEn(plan.rt, s), tau, plan.T);
  aplicarMarcha(e, plan, tau);
}

function aplicarSubida(ctx, e, d, a, t, id) {
  if (t < a.desde || !ctx.objetos.has(a.vehiculo)) return;
  const pl = planSubida(ctx, a, d, id);
  const W = puntoMundoVehiculo(ctx, a, t);
  if (t >= pl.ta) { // unido al vehículo
    e.posicion = W.toArray();
    e.rotacion_grados[1] = guinadaMundo(ctx, a.vehiculo, t) + pl.relativo;
    if (a.ocultar) e.visible = false;
    return;
  }
  const tau = t - a.desde;
  const u = pl.caminar ? pl.perfil.dist(tau) / Math.max(pl.dist, 1e-6) : Loc.suave(tau / pl.T);
  const o = pl.previo.posicion;
  e.posicion = [o[0] + (W.x - o[0]) * u, o[1] + (W.y - o[1]) * u, o[2] + (W.z - o[2]) * u];
  e.rotacion_grados[1] = guinadaHacia(e, pl.rumbo * Loc.RAD, tau, pl.T);
  if (pl.caminar) aplicarMarcha(e, pl, tau);
}

function aplicarMirarA(ctx, e, d, a, t, id) {
  const w = pesoTramo(t, a.desde, a.hasta, a.transicion ?? TRANSICION);
  if (w <= 0) return;
  const Mobs = matrizPadre(ctx, id, t).multiply(matrizLocal(e));
  const destino = typeof a.objetivo === 'string' ? posicionObjetivo(ctx, a.objetivo, t) : new THREE.Vector3().fromArray(a.objetivo);
  const local = destino.applyMatrix4(Mobs.clone().invert());
  local.y -= 0.92 * alturaObjeto(d); // desde la altura de los ojos
  let yaw = Math.atan2(local.x, local.z) / Loc.RAD;
  let pitch = Math.atan2(local.y, Math.hypot(local.x, local.z)) / Loc.RAD;
  yaw = clamp(yaw, -LIM_CUELLO.yaw, LIM_CUELLO.yaw);
  pitch = clamp(pitch, -LIM_CUELLO.pitch, LIM_CUELLO.pitch);
  const f = FRACCION_CUELLO;
  e.pose.cuello = mezclar(e.pose.cuello, [-pitch * f, yaw * f, 0], w);
  e.pose.cabeza = mezclar(e.pose.cabeza, [-pitch * (1 - f), yaw * (1 - f), 0], w);
}

function aplicarAccion(ctx, e, d, a, t, id) {
  const curva = CURVAS[a.curva] || CURVAS.suave;
  switch (a.tipo) {
    case 'caminar': case 'correr':
      if (t >= a.desde) aplicarLocomocion(ctx, e, d, a, t, id);
      break;
    case 'pose': {
      // Con `mantener` la pose se alcanza en `transicion` s y se conserva después de `hasta`; si no, vuelve a la
      // base con la misma transición. Las articulaciones que el preset no nombra conservan su valor base.
      const tr = a.transicion ?? TRANSICION;
      const w = a.mantener ? (t > a.desde ? suaveU((t - a.desde) / Math.max(tr, 1e-9)) : 0) : pesoTramo(t, a.desde, a.hasta, tr);
      const def = Man.definicion(d.tipo), preset = def && def.presets_cuerpo && def.presets_cuerpo[a.preset];
      if (w > 0 && preset) for (const art of Object.keys(preset)) if (e.pose[art]) e.pose[art] = mezclar(e.pose[art], preset[art], w);
      break;
    }
    case 'girar_cabeza': {
      const w = pesoTramo(t, a.desde, a.hasta, a.transicion ?? TRANSICION);
      const yaw = clamp(a.yaw || 0, -LIM_CUELLO.yaw, LIM_CUELLO.yaw), pitch = clamp(a.pitch || 0, -LIM_CUELLO.pitch, LIM_CUELLO.pitch);
      if (w > 0) e.pose.cabeza = [e.pose.cabeza[0] - pitch * w, e.pose.cabeza[1] + yaw * w, e.pose.cabeza[2]];
      break;
    }
    case 'mirar_a': aplicarMirarA(ctx, e, d, a, t, id); break;
    case 'mover': {
      if (t < a.desde) break;
      const p0 = [...e.posicion];
      const p1 = a.a ? [...a.a] : p0.map((v, i) => v + a.delta[i]);
      const u = t >= a.hasta ? 1 : curva((t - a.desde) / (a.hasta - a.desde));
      e.posicion = mezclar(p0, p1, u);
      break;
    }
    case 'orientar': {
      if (t < a.desde) break;
      const u = t >= a.hasta ? 1 : curva((t - a.desde) / (a.hasta - a.desde));
      e.rotacion_grados = mezclar(e.rotacion_grados, a.rotacion_grados, u);
      break;
    }
    case 'aparecer': e.visible = t >= a.en; break;
    case 'ocultar': if (t >= a.en) e.visible = false; break;
    case 'subirse_a': aplicarSubida(ctx, e, d, a, t, id); break;
    default: break;
  }
}

function aplicarPistas(ctx, e, d, id, t) {
  for (const p of ctx.escena.animacion.pistas || []) {
    if (p.objeto !== id || !p.claves || !p.claves.length) continue;
    if (p.propiedad.startsWith('pose.')) e.pose[p.propiedad.slice(5)] = interpolarValor(p.claves, t);
    else if (p.propiedad === 'visible') {
      // La visibilidad no se interpola: es el valor de la última clave alcanzada (escalón).
      let v = p.claves[0].valor[0];
      for (const c of p.claves) if (c.t <= t) v = c.valor[0];
      e.visible = v >= 0.5;
    } else e[p.propiedad] = interpolarValor(p.claves, t);
  }
}

// Estado de un objeto en t (null = base). opciones: sinMirada (omite girar_cabeza y mirar_a: no cambian la
// posición y evitan ciclos entre personajes que se miran), excluir (id de una acción que se omite).
function estadoObjeto(ctx, id, t, opciones = {}) {
  const clave = `${id}|${t}|${opciones.sinMirada ? 1 : 0}|${opciones.excluir || ''}`;
  if (ctx.memo.has(clave)) return ctx.memo.get(clave);
  const d = ctx.objetos.get(id);
  if (!d) return null;
  const e = estadoBase(d);
  if (ctx.pila.has(clave)) return e; // ciclo: se devuelve la base
  ctx.pila.add(clave);
  const anim = ctx.escena.animacion;
  const acciones = (anim.acciones || []).filter((a) => a.objeto === id && TIPOS_ACCION.includes(a.tipo) && a.id !== opciones.excluir);
  const base = (art) => [...((d.pose && d.pose[art]) || [0, 0, 0])];
  const tocadas = new Set();
  for (const a of acciones) for (const art of articulacionesDeAccion(a, d)) tocadas.add(art);
  for (const p of anim.pistas || []) if (p.objeto === id && p.propiedad.startsWith('pose.')) tocadas.add(p.propiedad.slice(5));
  for (const art of tocadas) e.pose[art] = base(art);
  if (t !== null) {
    const orden = acciones.map((a, i) => [a, i]).sort((x, y) => instanteAccion(x[0]) - instanteAccion(y[0]) || x[1] - y[1]).map((x) => x[0]);
    for (const a of orden) if (!TIPOS_MIRADA.includes(a.tipo)) aplicarAccion(ctx, e, d, a, t, id);
    if (!opciones.sinMirada) for (const a of orden) if (TIPOS_MIRADA.includes(a.tipo)) aplicarAccion(ctx, e, d, a, t, id);
    aplicarPistas(ctx, e, d, id, t);
  }
  ctx.pila.delete(clave);
  ctx.memo.set(clave, e);
  return e;
}

// Estado de los objetos animados en t: Map id -> {posicion, rotacion_grados, escala, visible, pose}.
// Incluye los objetos con alguna pista o acción. `pose` contiene únicamente las articulaciones que alguna pista
// o acción puede tocar (con su valor base cuando no actúan): el resto de la pose base no se toca. Con t === null
// devuelve los valores BASE de lo animado (sirve para volver a la escena sin animación).
export function evaluar(escena, t) {
  const estado = new Map();
  const anim = escena && escena.animacion;
  if (!anim) return estado;
  const ctx = crearContexto(escena);
  const ids = [];
  for (const p of anim.pistas || []) if (!ids.includes(p.objeto)) ids.push(p.objeto);
  for (const a of anim.acciones || []) if (TIPOS_ACCION.includes(a.tipo) && !ids.includes(a.objeto)) ids.push(a.objeto);
  for (const id of ids) {
    const e = estadoObjeto(ctx, id, t);
    if (e) estado.set(id, e);
  }
  return estado;
}

// Posición de mundo de un objeto en t (con padres animados); útil para inspección y pruebas.
export function posicionMundo(escena, id, t) {
  const ctx = crearContexto(escena);
  if (!ctx.objetos.has(id)) return null;
  if (!escena.animacion) { // sin animación: composición de la base
    const m = new THREE.Matrix4();
    const cadena = [];
    for (let k = id; k; k = ctx.padres.get(k)) cadena.unshift(k);
    for (const k of cadena) m.multiply(matrizLocal(estadoBase(ctx.objetos.get(k))));
    return new THREE.Vector3().setFromMatrixPosition(m).toArray();
  }
  return new THREE.Vector3().setFromMatrixPosition(matrizMundo(ctx, id, t)).toArray();
}

const fmtPunto = (p) => `[${p.map((v) => Math.round(v * 100) / 100).join(', ')}]`;
// Resumen de acciones para la línea de tiempo: [{id, tipo, objeto, destino, desde, hasta}].
// `destino`: vehículo (subirse_a) u objetivo (mirar_a: id o punto).
export function resumenAcciones(escena) {
  const a = escena && escena.animacion;
  if (!a) return [];
  const ctx = crearContexto(escena);
  return (a.acciones || []).filter((x) => TIPOS_ACCION.includes(x.tipo)).map((x) => {
    const { desde, hasta } = intervaloAccion(escena, x, ctx);
    const destino = x.tipo === 'subirse_a' ? x.vehiculo : x.tipo === 'mirar_a' ? (Array.isArray(x.objetivo) ? fmtPunto(x.objetivo) : x.objetivo) : null;
    return { id: x.id, tipo: x.tipo, objeto: x.objeto, destino, desde, hasta };
  });
}

// Mayor salto entre fotogramas (a 30 fps) de la posición y la guiñada de mundo de un objeto en [t0, t1] (ampliado
// un fotograma por cada lado). Es la misma medida que usan las pruebas de continuidad.
export function continuidad(escena, id, t0, t1, ctx = crearContexto(escena)) {
  const dt = 1 / 30, fin = Math.min(duracion(escena), t1 + dt);
  let prev = null, paso = 0, giro = 0;
  for (let t = Math.max(0, t0 - dt); t <= fin + 1e-9; t += dt) {
    const m = matrizMundo(ctx, id, t);
    const pos = new THREE.Vector3().setFromMatrixPosition(m);
    const yaw = new THREE.Euler().setFromQuaternion(new THREE.Quaternion().setFromRotationMatrix(m), 'YXZ').y / Loc.RAD;
    if (prev) { paso = Math.max(paso, pos.distanceTo(prev.pos)); giro = Math.max(giro, Math.abs(Loc.difAng(prev.yaw * Loc.RAD, yaw * Loc.RAD)) / Loc.RAD); }
    prev = { pos, yaw };
  }
  return { paso_max_m: paso, giro_max_grados: giro };
}

// Datos medidos por acción: intervalo, distancia y velocidad media (locomoción y mover), posición inicial y final
// del objeto en el mundo, continuidad (salto máximo entre fotogramas) y avisos.
export function describirAcciones(escena) {
  const a = escena && escena.animacion;
  if (!a) return [];
  const ctx = crearContexto(escena);
  const dist = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]);
  const pos = (id, t) => new THREE.Vector3().setFromMatrixPosition(matrizMundo(ctx, id, t)).toArray();
  return (a.acciones || []).filter((x) => TIPOS_ACCION.includes(x.tipo)).map((x) => {
    const iv = intervaloAccion(escena, x, ctx);
    const r = { id: x.id, tipo: x.tipo, objeto: x.objeto, desde: iv.desde, hasta: iv.hasta };
    const avisos = [];
    const eps = 1e-4;
    let fin = iv.hasta;
    if (x.tipo === 'subirse_a' && ctx.objetos.has(x.objeto)) {
      const pl = planSubida(ctx, x, ctx.objetos.get(x.objeto), x.objeto);
      r.llegada_s = Math.round(pl.ta * 1000) / 1000; r.distancia_a_la_puerta_m = Math.round(pl.dist * 1000) / 1000;
      fin = pl.ta;
    }
    r.posicion_inicial = pos(x.objeto, Math.max(0, iv.desde) + (x.tipo === 'mover' || x.tipo === 'orientar' ? 0 : eps));
    r.posicion_final = pos(x.objeto, (x.tipo === 'subirse_a' ? fin : iv.hasta) + (x.tipo === 'subirse_a' ? 0 : eps));
    if ((x.tipo === 'caminar' || x.tipo === 'correr') && rutaValida(x)) {
      const pl = planLocomocion(ctx, x, ctx.objetos.get(x.objeto) || {}, x.objeto);
      const T = iv.hasta - iv.desde;
      r.distancia_m = Math.round(pl.rt.largo * 1000) / 1000;
      r.velocidad_media_ms = Math.round((pl.rt.largo / T) * 1000) / 1000;
      r.velocidad_crucero_ms = Math.round(pl.perfil.vc * 1000) / 1000;
      if (pl.conector > 0) {
        r.tramo_de_transicion_m = Math.round(pl.conector * 1000) / 1000;
        avisos.push(`el objeto está a ${r.tramo_de_transicion_m} m de ruta[0] en desde: se añade un tramo de transición caminando desde su posición`);
      }
      if (esNum(x.hasta) && esNum(x.velocidad) && Math.abs(pl.perfil.vc - x.velocidad) > 0.05 * x.velocidad) {
        avisos.push(`se dan hasta y velocidad: manda hasta; la velocidad de crucero resulta ${r.velocidad_crucero_ms} m/s en vez de ${x.velocidad} m/s`);
      }
    } else if (x.tipo === 'mover') {
      r.distancia_m = Math.round(dist(r.posicion_inicial, r.posicion_final) * 1000) / 1000;
      r.velocidad_media_ms = Math.round((r.distancia_m / (iv.hasta - iv.desde)) * 1000) / 1000;
    }
    if (['caminar', 'correr', 'mover', 'orientar', 'subirse_a'].includes(x.tipo) && ctx.objetos.has(x.objeto)) {
      const c = continuidad(escena, x.objeto, iv.desde, fin, ctx);
      r.salto_max_m = Math.round(c.paso_max_m * 1000) / 1000;
      r.giro_max_grados = Math.round(c.giro_max_grados * 10) / 10;
      if (c.paso_max_m > UMBRAL_PASO_M) avisos.push(`salto de ${r.salto_max_m} m entre fotogramas a 30 fps (umbral ${Math.round(UMBRAL_PASO_M * 1000) / 1000} m)`);
      if (c.giro_max_grados > UMBRAL_GIRO_GRADOS) avisos.push(`giro de ${r.giro_max_grados}° entre fotogramas a 30 fps (umbral ${UMBRAL_GIRO_GRADOS}°)`);
    }
    if (avisos.length) r.aviso = avisos.join('; ');
    return r;
  });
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
