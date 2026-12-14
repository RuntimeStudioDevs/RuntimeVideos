// Edición de trayectorias de cámara (lógica pura de camara_ops.mjs): suavizar, enfocar, reencuadrar, recortar,
// desplazar en el tiempo y revisar. Trabaja sobre muestras {t, posicion, objetivo, focal_mm} con t en el tiempo
// de la escena (el mismo que la animación). Nunca modifica la trayectoria de partida: devuelve datos nuevos.
import './resolver_three.mjs';
import { readFileSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { r3, cajaVisible, visibleEfectivo, encuadre } from './medicion.mjs';

const AQUI = dirname(fileURLToPath(import.meta.url));
const THREE = await import('three');
const Man = await import('./web/maniquies.js');
const Esc = await import('./web/escena.js');
const Cam = await import('./web/camara.js');
const Grab = await import('./web/grabacion.js');
const Anim = await import('./web/animacion.js');

export const PASO_S = 1 / 30;            // frecuencia de trabajo dentro del tramo
export const TRANSICION_DEFECTO = 0.3;   // s de mezcla en cada borde del tramo
export const FOCAL_MIN = 8, FOCAL_MAX = 600;
export const TRANSICION_MIN = 2 / 30;      // s: una mezcla más corta que dos fotogramas es un salto
export const MARGEN_CERCA_M = 0.1;          // enfocar: un sujeto más cerca que esto de la cámara no se puede encuadrar
// Umbrales de `revisar` (documentados en el README): a partir de aquí un instante se considera brusco.
export const UMBRALES = {
  aceleracion_pos_ms2: 6,       // m/s² de la posición de la cámara
  velocidad_angular_gs: 60,     // °/s de giro de la dirección de la vista
  aceleracion_angular_gs2: 400, // °/s²
  cambio_focal_rel_s: 0.4,      // fracción de la focal por segundo
};
const RAD = Math.PI / 180;
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const suave = (u) => { u = clamp(u, 0, 1); return u * u * (3 - 2 * u); };
const mezclar = (a, b, w) => a.map((v, i) => v + (b[i] - v) * w);
const copiaM = (m) => ({ t: m.t, posicion: [...m.posicion], objetivo: [...m.objetivo], focal_mm: m.focal_mm });

export class ErrorOperacion extends Error {}

// ------------------------------------------------------------------ contexto de escena (animación + cámara)
export function crearContexto(escena) {
  Man.cargarDefiniciones(JSON.parse(readFileSync(resolve(AQUI, 'web', 'maniquies_def.json'), 'utf-8')));
  const raiz = new THREE.Group();
  const mapa = Esc.construirEscena(escena, raiz);
  const aspecto = escena.camara.aspecto;
  const tamano = Cam.ajustarResolucion(escena.camara.resolucion || Cam.RESOLUCIONES[aspecto], aspecto).res;
  const camara = new THREE.PerspectiveCamera(50, Cam.ASPECTOS[aspecto] || 16 / 9, 0.1, 2000);
  return { escena, raiz, mapa, tamano, camara, objetos: Anim.indexarObjetos(escena) };
}
export function ponerEscenaEn(ctx, t) {
  Anim.aplicar(Anim.evaluar(ctx.escena, null), ctx.mapa);
  Anim.aplicar(Anim.evaluar(ctx.escena, t), ctx.mapa);
  ctx.raiz.updateMatrixWorld(true);
}
export function ponerCamara(ctx, m) {
  const c = ctx.camara;
  c.position.fromArray(m.posicion);
  c.lookAt(new THREE.Vector3().fromArray(m.objetivo));
  Cam.fijarFocal(c, { ...ctx.escena.camara, focal_mm: m.focal_mm });
  c.updateMatrixWorld(true);
  c.matrixWorldInverse.copy(c.matrixWorld).invert();
  return c;
}
// Encuadre del objeto con la cámara dada (misma medida que inspeccionar.mjs). Requiere ponerEscenaEn antes.
export function medirEncuadre(ctx, id, m) {
  const g = ctx.mapa.get(id);
  const caja = cajaVisible(g);
  if (caja.isEmpty()) return null;
  return encuadre(caja, ponerCamara(ctx, m), ctx.tamano);
}

// ------------------------------------------------------------------ utilidades de tiempo y versiones
export function limitesTray(tray) { return [tray.muestras[0].t, tray.muestras[tray.muestras.length - 1].t]; }
const enTray = (tray, t) => Grab.interpolar(tray, t - tray.muestras[0].t);

// Instantes de trabajo del tramo [d, h]: cada PASO_S, con d y h exactos.
export function instantesTramo(d, h) {
  const n = Math.max(1, Math.ceil((h - d) / PASO_S - 1e-9));
  const out = [];
  for (let k = 0; k < n; k++) out.push(d + k * PASO_S);
  out.push(h);
  return out;
}

// Id de la versión siguiente: rec_001 -> rec_001_v2, rec_001_v2 -> rec_001_v3. Nunca reutiliza un número que ya haya
// tenido una versión: toma el máximo _v<n> de la familia (ids existentes y orígenes citados) y suma 1.
export function idVersion(trayectorias, origen) {
  const base = origen.replace(/_v\d+$/, '');
  const patron = new RegExp(`^${base.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}_v(\\d+)$`);
  let max = 1;
  for (const t of trayectorias || []) for (const id of [t.id, t.origen]) { const m = typeof id === 'string' && id.match(patron); if (m) max = Math.max(max, Number(m[1])); }
  return `${base}_v${max + 1}`;
}

// Ordena por t, redondea t a 4 decimales (como compactar) y descarta duplicados o casi iguales (< 1 ms).
export function normalizarMuestras(muestras) {
  const orden = muestras.map((m) => ({ ...copiaM(m), t: Math.round(m.t * 1e4) / 1e4 })).sort((a, b) => a.t - b.t);
  const out = [];
  for (const m of orden) if (!out.length || m.t - out[out.length - 1].t >= 0.001) out.push(m);
  return out;
}

// Resuelve el tramo y la transición: por defecto toda la toma; valida los límites.
export function resolverTramo(tray, { desde, hasta, transicion } = {}, { mezcla = true } = {}) {
  const [t0, t1] = limitesTray(tray);
  const d = desde ?? t0, h = hasta ?? t1;
  if (![d, h].every(Number.isFinite)) throw new ErrorOperacion('--desde y --hasta deben ser números');
  if (d < t0 - 1e-9 || h > t1 + 1e-9) throw new ErrorOperacion(`el tramo ${d}–${h} s se sale de la trayectoria (${r3(t0)}–${r3(t1)} s)`);
  if (h <= d) throw new ErrorOperacion('--hasta debe ser mayor que --desde');
  const tr = transicion ?? TRANSICION_DEFECTO;
  if (mezcla) {
    if (!(tr >= TRANSICION_MIN - 1e-9)) throw new ErrorOperacion(`--transicion debe ser al menos ${String(r3(TRANSICION_MIN)).replace('.', ',')} s (dos fotogramas a 30/s); con menos hay un salto visible`);
    if (h - d < 2 * TRANSICION_MIN - 1e-9) throw new ErrorOperacion(`el tramo es demasiado corto (${r3(h - d)} s): necesita al menos ${String(r3(2 * TRANSICION_MIN)).replace('.', ',')} s para mezclar sus dos bordes`);
  }
  return { d: Math.max(d, t0), h: Math.min(h, t1), tr: Math.min(tr, (h - d) / 2) };
}

// Sustituye el tramo [d, h] por muestras a PASO_S calculadas por fn(t, original) -> efecto completo; se mezcla con
// el original con un peso suave que vale 0 en d y h (fuera del tramo no cambia nada, en el borde no hay saltos);
// salvo en los bordes que coinciden con el inicio o el final de la toma, donde el peso es 1 hasta el extremo.
function editarTramo(tray, { d, h, tr }, fn) {
  const m = tray.muestras;
  const antes = m.filter((x) => x.t < d - 1e-9).map(copiaM);
  const despues = m.filter((x) => x.t > h + 1e-9).map(copiaM);
  // En un borde que coincide con el inicio o el final de la toma no hay nada fuera con qué mezclar: sin transición ahí.
  const [t0, t1] = limitesTray(tray);
  const sinIni = d <= t0 + 1e-9, sinFin = h >= t1 - 1e-9;
  const dentro = instantesTramo(d, h).map((t) => {
    const o = enTray(tray, t);
    const e = fn(t, o);
    const w = suave(Math.min(sinIni ? Infinity : (t - d) / tr, sinFin ? Infinity : (h - t) / tr, 1));
    return {
      t, posicion: mezclar(o.posicion, e.posicion, w), objetivo: mezclar(o.objetivo, e.objetivo, w),
      focal_mm: o.focal_mm + (e.focal_mm - o.focal_mm) * w,
    };
  });
  return normalizarMuestras([...antes, ...Grab.compactar(dentro), ...despues]);
}

// ------------------------------------------------------------------ operaciones
export function suavizar(tray, tramo, { intensidad = 0.5 } = {}) {
  if (!(intensidad >= 0 && intensidad <= 1)) throw new ErrorOperacion('--intensidad debe estar entre 0 y 1');
  if (intensidad === 0) throw new ErrorOperacion('suavizar con --intensidad 0 no hace nada: no hay cambios que escribir');
  const sigma = intensidad * 0.6; // s: desviación del filtro gaussiano (simétrico: no introduce desfase)
  const [t0, t1] = limitesTray(tray);
  const k = Math.ceil((3 * sigma) / PASO_S);
  const pesos = [];
  for (let i = -k; i <= k; i++) pesos.push(Math.exp(-0.5 * ((i * PASO_S) / Math.max(sigma, 1e-9)) ** 2));
  return editarTramo(tray, tramo, (t, o) => {
    let sp = [0, 0, 0], so = [0, 0, 0], sf = 0, sw = 0;
    for (let i = -k; i <= k; i++) {
      const q = enTray(tray, clamp(t + i * PASO_S, t0, t1)), w = pesos[i + k];
      for (let j = 0; j < 3; j++) { sp[j] += q.posicion[j] * w; so[j] += q.objetivo[j] * w; }
      sf += q.focal_mm * w; sw += w;
    }
    return { posicion: sp.map((v) => v / sw), objetivo: so.map((v) => v / sw), focal_mm: sf / sw };
  });
}

function puntoDelObjeto(ctx, id, articulacion) {
  const g = ctx.mapa.get(id);
  if (articulacion) {
    const art = g.userData.articulaciones && g.userData.articulaciones.get(articulacion);
    if (!art) {
      const hay = g.userData.articulaciones ? [...g.userData.articulaciones.keys()].join(', ') : 'ninguna (no es un maniquí)';
      throw new ErrorOperacion(`articulación desconocida «${articulacion}» en ${id} (hay: ${hay})`);
    }
    return art.getWorldPosition(new THREE.Vector3());
  }
  const caja = cajaVisible(g);
  return caja.isEmpty() ? g.getWorldPosition(new THREE.Vector3()) : caja.getCenter(new THREE.Vector3());
}

const ENCUADRES = { centro: 0, tercio_izq: -1 / 3, tercio_der: 1 / 3 };
// Junta instantes consecutivos con el mismo motivo en rangos {motivo, desde, hasta, ...}.
function rangos(lista) {
  const out = [];
  for (const x of lista) {
    const u = out[out.length - 1];
    if (u && u.motivo === x.motivo && x.t - u.hasta <= PASO_S * 1.5) { u.hasta = r3(x.t); if (x.focal_mm !== undefined) { u.focal_mm = x.focal_mm; u.fraccion_altura = x.fraccion_altura; } }
    else out.push({ ...x, desde: r3(x.t), hasta: r3(x.t) });
  }
  return out.map(({ t, ...r }) => r);
}

export function enfocar(ctx, tray, tramo, { objeto, articulacion, encuadre: enc = 'centro', altura_frac: frac } = {}, avisos = []) {
  if (!objeto || !ctx.objetos.has(objeto)) throw new ErrorOperacion(`objeto desconocido: ${objeto} (hay: ${[...ctx.objetos.keys()].join(', ')})`);
  if (!(enc in ENCUADRES)) throw new ErrorOperacion(`--encuadre debe ser ${Object.keys(ENCUADRES).join(', ')}`);
  if (frac !== undefined && !(frac > 0 && frac <= 1.5)) throw new ErrorOperacion('--altura_frac debe estar entre 0 y 1,5');
  if (articulacion && frac !== undefined) throw new ErrorOperacion('--altura_frac mide la caja del objeto; no se combina con --articulacion');
  const xs = ENCUADRES[enc];
  const g = ctx.mapa.get(objeto);
  if (articulacion) puntoDelObjeto(ctx, objeto, articulacion); // valida el nombre antes de recorrer el tramo
  const resultados = new Map();
  const invalidos = [], noAlcanza = [];
  for (const t of instantesTramo(tramo.d, tramo.h)) {
    const o = enTray(tray, t);
    ponerEscenaEn(ctx, t);
    if (!visibleEfectivo(g) || (!articulacion && cajaVisible(g).isEmpty())) { resultados.set(t, null); invalidos.push({ t, motivo: 'objeto oculto o inexistente en la escena (se mantiene el último objetivo válido)' }); continue; }
    const sujeto = puntoDelObjeto(ctx, objeto, articulacion);
    const pos = new THREE.Vector3().fromArray(o.posicion);
    if (sujeto.distanceTo(pos) < MARGEN_CERCA_M) { resultados.set(t, null); invalidos.push({ t, motivo: `el objeto está a menos de ${MARGEN_CERCA_M} m de la cámara (se mantiene el último objetivo válido)` }); continue; }
    let focal = o.focal_mm;
    const girar = (f) => { // dirección hacia el sujeto girada para que caiga en el tercio pedido
      ponerCamara(ctx, { posicion: o.posicion, objetivo: sujeto.toArray(), focal_mm: f });
      if (!xs) return sujeto.clone();
      const tanMitad = 1 / ctx.camara.projectionMatrix.elements[0];
      const dir = sujeto.clone().sub(pos);
      dir.applyAxisAngle(new THREE.Vector3(0, 1, 0), Math.atan(xs * tanMitad));
      return pos.clone().add(dir);
    };
    if (frac !== undefined) {
      let med = null, ajustada = false;
      for (let i = 0; i < 8; i++) { // la altura proyectada es casi proporcional a la focal: secante corto
        med = medirEncuadre(ctx, objeto, { posicion: o.posicion, objetivo: girar(focal).toArray(), focal_mm: focal });
        if (!med || !med.fraccion_altura) break;
        const nueva = clamp(focal * (frac / med.fraccion_altura), FOCAL_MIN, FOCAL_MAX);
        if (Math.abs(med.fraccion_altura / frac - 1) < 0.01) { ajustada = true; break; }
        if (Math.abs(nueva - focal) < 0.01) { focal = nueva; break; }
        focal = nueva;
      }
      const m2 = medirEncuadre(ctx, objeto, { posicion: o.posicion, objetivo: girar(focal).toArray(), focal_mm: focal });
      const real = m2 ? m2.fraccion_altura : 0;
      if (!ajustada && Math.abs(real / frac - 1) > 0.02) {
        const limite = focal <= FOCAL_MIN + 1e-6 ? 'límite mínimo' : focal >= FOCAL_MAX - 1e-6 ? 'límite máximo' : 'sin converger';
        noAlcanza.push({ t, motivo: `altura_frac no alcanzada (${limite} de focal)`, focal_mm: r3(focal), fraccion_altura: r3(real) });
      }
    }
    resultados.set(t, { objetivo: girar(focal).toArray(), focal_mm: focal });
  }
  const validos = [...resultados.values()].filter(Boolean);
  if (!validos.length) throw new ErrorOperacion(`enfocar no puede encuadrar ${objeto} en ningún instante del tramo (oculto, inexistente o pegado a la cámara)`);
  // los instantes inválidos mantienen el último objetivo válido (o el primero válido si el tramo empieza inválido)
  let ultimo = validos[0];
  for (const [t, r] of resultados) { if (r) ultimo = r; else resultados.set(t, ultimo); }
  avisos.push(...rangos(invalidos), ...rangos(noAlcanza));
  return editarTramo(tray, tramo, (t, o) => ({ posicion: o.posicion, objetivo: resultados.get(t).objetivo, focal_mm: resultados.get(t).focal_mm }));
}

export function reencuadrar(tray, tramo, { focal, focal_mult, desplazar, girar } = {}) {
  if (focal === undefined && focal_mult === undefined && !desplazar && !girar) throw new ErrorOperacion('reencuadrar necesita --focal, --focal_mult, --desplazar o --girar');
  if (focal !== undefined && focal_mult !== undefined) throw new ErrorOperacion('use --focal o --focal_mult, no los dos');
  const fuera = (f) => !(f >= FOCAL_MIN && f <= FOCAL_MAX);
  if (focal !== undefined && fuera(focal)) throw new ErrorOperacion(`--focal debe estar entre ${FOCAL_MIN} y ${FOCAL_MAX} mm`);
  if (focal_mult !== undefined && !(focal_mult > 0)) throw new ErrorOperacion('--focal_mult debe ser mayor que 0');
  const d3 = desplazar ? desplazar : [0, 0, 0];
  const [dyaw, dpitch] = girar || [0, 0];
  return editarTramo(tray, tramo, (t, o) => {
    const pos = o.posicion.map((v, i) => v + d3[i]);
    let obj = o.objetivo.map((v, i) => v + d3[i]);
    if (dyaw || dpitch) {
      const dir = new THREE.Vector3().fromArray(obj).sub(new THREE.Vector3().fromArray(pos));
      dir.applyAxisAngle(new THREE.Vector3(0, 1, 0), dyaw * RAD); // yaw positivo = a la izquierda
      const largoH = Math.hypot(dir.x, dir.z);
      // eje derecho horizontal = dirección × arriba; si la vista es vertical se usa +X como eje de respaldo
      const eje = largoH > 1e-6 ? new THREE.Vector3(-dir.z / largoH, 0, dir.x / largoH) : new THREE.Vector3(1, 0, 0);
      const elev = Math.atan2(dir.y, largoH) / RAD;
      const tope = clamp(elev + dpitch, -89, 89) - elev; // la vista no pasa por el cénit
      dir.applyAxisAngle(eje, tope * RAD); // pitch positivo = hacia arriba
      obj = new THREE.Vector3().fromArray(pos).add(dir).toArray();
    }
    let f = o.focal_mm;
    if (focal !== undefined) f = focal;
    if (focal_mult !== undefined) {
      f = o.focal_mm * focal_mult;
      if (fuera(f)) throw new ErrorOperacion(`--focal_mult ${focal_mult} deja la focal en ${r3(f)} mm (t=${r3(t)} s), fuera de ${FOCAL_MIN}–${FOCAL_MAX} mm`);
    }
    return { posicion: pos, objetivo: obj, focal_mm: f };
  });
}

// Deja solo el tramo y reinicia t a 0 (sin mezcla).
export function recortar(tray, { d, h }) {
  const dentro = tray.muestras.filter((x) => x.t > d + 1e-9 && x.t < h - 1e-9);
  const ini = { t: d, ...enTray(tray, d) }, fin = { t: h, ...enTray(tray, h) };
  return normalizarMuestras(Grab.compactar([ini, ...dentro, fin].map((x) => ({ ...copiaM(x), t: x.t - d }))));
}

// Mueve las muestras del tramo `delta` segundos. Comportamiento (seguro): la trayectoria conserva su primer y su último
// instante; el tramo movido tiene que caber dentro de [t inicial, t final] (si no, error); las muestras del resto que
// el tramo pisa se descartan y el hueco que deja (si el tramo se adelanta o se retrasa) queda con la cámara quieta
// en el valor del borde, de modo que la posición es continua. Para mover la cámara en el espacio usa reencuadrar.
export function desplazarTiempo(tray, { d, h }, { delta } = {}) {
  if (!Number.isFinite(delta) || delta === 0) throw new ErrorOperacion('desplazar_tiempo necesita --delta distinto de 0 (segundos)');
  const [t0, t1] = limitesTray(tray);
  if (d + delta < t0 - 1e-9 || h + delta > t1 + 1e-9) throw new ErrorOperacion(`--delta ${delta} saca el tramo de la trayectoria (${r3(t0)}–${r3(t1)} s): quedaría en ${r3(d + delta)}–${r3(h + delta)} s`);
  const m = tray.muestras;
  const tramo = [{ t: d, ...enTray(tray, d) }, ...m.filter((x) => x.t > d + 1e-9 && x.t < h - 1e-9), { t: h, ...enTray(tray, h) }]
    .map((x) => ({ ...copiaM(x), t: x.t + delta }));
  const nd = d + delta, nh = h + delta;
  const antes = m.filter((x) => x.t < d - 1e-9 && x.t < nd - 1e-9).map(copiaM);
  const despues = m.filter((x) => x.t > h + 1e-9 && x.t > nh + 1e-9).map(copiaM);
  const hueco = [];
  const ini = { t: d, ...enTray(tray, d) }, fin = { t: h, ...enTray(tray, h) };
  if (delta > 0) hueco.push(copiaM(ini), { ...copiaM(ini), t: nd - 1e-3 }); // el hueco [d, d+delta): se queda quieta en el valor de d
  else hueco.push({ ...copiaM(fin), t: nh + 1e-3 }, copiaM(fin));            // el hueco (h+delta, h]: quieta en el valor de h
  const tope = (x) => x.t >= t0 - 1e-9 && x.t <= t1 + 1e-9;
  return normalizarMuestras([...antes, ...hueco.filter((x) => x.t > Math.min(d, nd) - 1e-9 && tope(x)), ...tramo, ...despues]);
}

// ------------------------------------------------------------------ revisar (solo lectura)
export function revisar(ctx, tray, { desde, hasta, objetos = [], top = 5 } = {}) {
  const { d, h } = resolverTramo(tray, { desde, hasta }, { mezcla: false });
  const ts = instantesTramo(d, h);
  const pos = ts.map((t) => enTray(tray, t));
  const dir = (m) => new THREE.Vector3().fromArray(m.objetivo).sub(new THREE.Vector3().fromArray(m.posicion)).normalize();
  const dirs = pos.map(dir);
  const n = ts.length;
  const vel = [], velAng = [], acel = [], acelAng = [], dFocal = [];
  for (let i = 1; i < n; i++) {
    const dt = ts[i] - ts[i - 1];
    vel.push(new THREE.Vector3().fromArray(pos[i].posicion).sub(new THREE.Vector3().fromArray(pos[i - 1].posicion)).divideScalar(dt));
    velAng.push((dirs[i].angleTo(dirs[i - 1]) / RAD) / dt);
    dFocal.push(Math.abs(pos[i].focal_mm - pos[i - 1].focal_mm) / pos[i - 1].focal_mm / dt);
  }
  for (let i = 1; i < vel.length; i++) {
    const dt = ts[i + 1] - ts[i];
    acel.push(vel[i].clone().sub(vel[i - 1]).length() / dt);
    acelAng.push(Math.abs(velAng[i] - velAng[i - 1]) / dt);
  }
  // índice del intervalo i (entre ts[i] y ts[i+1]) -> métricas; la aceleración usa el instante ts[i+1]
  const filas = [];
  const seg0 = Math.floor(d);
  for (let s = seg0; s < Math.ceil(h - 1e-9); s++) {
    const idx = [];
    for (let i = 0; i < vel.length; i++) if (ts[i] >= s - 1e-9 && ts[i] < s + 1 - 1e-9) idx.push(i);
    if (!idx.length) continue;
    const med = (a) => a.reduce((x, y) => x + y, 0) / a.length;
    const sel = (arr) => idx.filter((i) => i < arr.length).map((i) => arr[i]);
    const velM = sel(vel).map((v) => v.length()), va = sel(velAng), ac = sel(acel), aa = sel(acelAng), df = sel(dFocal);
    const fo = idx.map((i) => pos[i].focal_mm);
    const fila = {
      segundo: s,
      vel_pos_media_ms: r3(med(velM)), vel_pos_max_ms: r3(Math.max(...velM)),
      vel_ang_media_gs: r3(med(va)), vel_ang_max_gs: r3(Math.max(...va)),
      acel_pos_max_ms2: ac.length ? r3(Math.max(...ac)) : 0, acel_ang_max_gs2: aa.length ? r3(Math.max(...aa)) : 0,
      focal_min_mm: r3(Math.min(...fo)), focal_max_mm: r3(Math.max(...fo)), cambio_focal_max_rel_s: df.length ? r3(Math.max(...df)) : 0,
    };
    filas.push(fila);
  }
  const brusco = [];
  const marca = (nombre, valor, umbral, i, t) => { if (valor > umbral) brusco.push({ t: r3(t), metrica: nombre, valor: r3(valor), umbral }); };
  for (let i = 0; i < vel.length; i++) {
    marca('velocidad_angular_gs', velAng[i], UMBRALES.velocidad_angular_gs, i, ts[i]);
    marca('cambio_focal_rel_s', dFocal[i], UMBRALES.cambio_focal_rel_s, i, ts[i]);
  }
  for (let i = 0; i < acel.length; i++) {
    marca('aceleracion_pos_ms2', acel[i], UMBRALES.aceleracion_pos_ms2, i, ts[i + 1]);
    marca('aceleracion_angular_gs2', acelAng[i], UMBRALES.aceleracion_angular_gs2, i, ts[i + 1]);
  }
  brusco.sort((a, b) => b.valor / b.umbral - a.valor / a.umbral);
  const res = { tramo: [r3(d), r3(h)], umbrales: UMBRALES, por_segundo: filas, tramos_mas_bruscos: brusco.slice(0, top), instantes_bruscos_total: brusco.length };
  if (objetos.length) {
    for (const id of objetos) if (!ctx.objetos.has(id)) throw new ErrorOperacion(`objeto desconocido: ${id} (hay: ${[...ctx.objetos.keys()].join(', ')})`);
    res.encuadre_por_segundo = [];
    for (let s = Math.floor(d); s < Math.ceil(h - 1e-9); s++) {
      const fila = { segundo: s, objetos: {} };
      const muestras = [0, 0.25, 0.5, 0.75].map((k) => clamp(s + k, d, h));
      for (const id of objetos) {
        const peor = { visibilidad: 'completo', fraccion_visible_min: 1 };
        const orden = ['completo', 'parcial', 'fuera', 'detras_camara'];
        for (const t of muestras) {
          ponerEscenaEn(ctx, t);
          const e = medirEncuadre(ctx, id, enTray(tray, t));
          if (!e) { peor.visibilidad = 'fuera'; peor.fraccion_visible_min = 0; continue; }
          if (orden.indexOf(e.visibilidad) > orden.indexOf(peor.visibilidad)) peor.visibilidad = e.visibilidad;
          peor.fraccion_visible_min = Math.min(peor.fraccion_visible_min, e.fraccion_visible);
        }
        fila.objetos[id] = { en_encuadre: peor.visibilidad === 'completo' || peor.visibilidad === 'parcial', ...peor };
      }
      res.encuadre_por_segundo.push(fila);
    }
  }
  return res;
}

// ------------------------------------------------------------------ nueva versión
// Aplica una operación y devuelve la trayectoria nueva (sin escribir nada). `opciones` son los parámetros de la CLI.
export const OPCIONES_POR_OPERACION = {
  suavizar: ['desde', 'hasta', 'transicion', 'intensidad'],
  enfocar: ['desde', 'hasta', 'transicion', 'objeto', 'articulacion', 'encuadre', 'altura_frac'],
  reencuadrar: ['desde', 'hasta', 'transicion', 'focal', 'focal_mult', 'desplazar', 'girar'],
  recortar: ['desde', 'hasta'],
  desplazar_tiempo: ['desde', 'hasta', 'delta'],
  revisar: ['desde', 'hasta', 'objetos', 'top'],
};
// Comprueba que las opciones dadas existen para la operación; si no, error que lista las válidas.
export function comprobarOpciones(op, dadas) {
  const validas = OPCIONES_POR_OPERACION[op];
  if (!validas) throw new ErrorOperacion(`operación desconocida: ${op} (${Object.keys(OPCIONES_POR_OPERACION).join(', ')})`);
  const sobran = dadas.filter((k) => !validas.includes(k));
  if (sobran.length) throw new ErrorOperacion(`${op} no admite ${sobran.map((k) => '--' + k).join(', ')}. Opciones válidas: ${validas.map((k) => '--' + k).join(', ')}`);
}

// Aplica una operación y devuelve la trayectoria nueva (sin escribir nada) con `avisos` (la CLI los separa antes de
// guardar). `opciones` son los parámetros de la CLI.
export function nuevaVersion(ctx, escena, origenId, op, opciones = {}) {
  const tray = (escena.trayectorias || []).find((x) => x.id === origenId);
  if (!tray) throw new ErrorOperacion(`trayectoria desconocida: ${origenId} (hay: ${(escena.trayectorias || []).map((x) => x.id).join(', ') || 'ninguna'})`);
  if (tray.muestras.length < 2) throw new ErrorOperacion(`la trayectoria ${origenId} necesita al menos 2 muestras`);
  if (!OPCIONES_POR_OPERACION[op] || op === 'revisar') throw new ErrorOperacion(`operación desconocida: ${op} (suavizar, enfocar, reencuadrar, recortar, desplazar_tiempo, revisar)`);
  const tramo = resolverTramo(tray, opciones, { mezcla: !['recortar', 'desplazar_tiempo'].includes(op) });
  let muestras;
  const params = {}, avisos = [];
  switch (op) {
    case 'suavizar': muestras = suavizar(tray, tramo, opciones); params.intensidad = opciones.intensidad ?? 0.5; break;
    case 'enfocar':
      muestras = enfocar(ctx, tray, tramo, opciones, avisos);
      for (const k of ['objeto', 'articulacion', 'encuadre', 'altura_frac']) if (opciones[k] !== undefined) params[k] = opciones[k];
      break;
    case 'reencuadrar':
      muestras = reencuadrar(tray, tramo, opciones);
      for (const k of ['focal', 'focal_mult', 'desplazar', 'girar']) if (opciones[k] !== undefined) params[k] = opciones[k];
      break;
    case 'recortar':
      muestras = recortar(tray, tramo);
      avisos.push({ motivo: `recortar reinicia t a 0: esta versión deja de sincronizar con la animación (el tramo ${r3(tramo.d)}–${r3(tramo.h)} s pasa a 0–${r3(tramo.h - tramo.d)} s)` });
      break;
    case 'desplazar_tiempo': muestras = desplazarTiempo(tray, tramo, opciones); params.delta = opciones.delta; break;
  }
  const operacion = { tipo: op, desde: r3(tramo.d), hasta: r3(tramo.h) };
  if (op !== 'recortar' && op !== 'desplazar_tiempo') operacion.transicion = r3(tramo.tr);
  Object.assign(operacion, params);
  return { id: idVersion(escena.trayectorias, origenId), fps: tray.fps, muestras, origen: origenId, operacion, avisos };
}
