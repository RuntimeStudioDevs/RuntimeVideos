// Grabación de trayectorias de cámara: muestreo, compactado, interpolación e ids. Sin dependencias de three.
export const LIMITE_GRABACION_S = 120;
export const MAX_MUESTRAS_POR_S = 30;
export const FPS_SALIDA = [24, 25, 30];

const r4 = (v) => Math.round(v * 10000) / 10000;
const igualesV = (a, b) => a[0] === b[0] && a[1] === b[1] && a[2] === b[2];
const igualesM = (a, b) => igualesV(a.posicion, b.posicion) && igualesV(a.objetivo, b.objetivo) && a.focal_mm === b.focal_mm;

// Limita la tasa de muestreo: conserva la primera y la última y deja como mucho maxPorS muestras por segundo.
export function remuestrear(muestras, maxPorS = MAX_MUESTRAS_POR_S) {
  if (muestras.length < 3) return muestras.slice();
  const dt = 1 / maxPorS - 1e-9;
  const salida = [muestras[0]];
  for (let i = 1; i < muestras.length - 1; i++) {
    if (muestras[i].t - salida[salida.length - 1].t >= dt) salida.push(muestras[i]);
  }
  salida.push(muestras[muestras.length - 1]);
  return salida;
}

// Redondea a 4 decimales y descarta muestras repetidas consecutivas idénticas, conservando la primera,
// la última y los extremos de cada tramo constante (así se mantienen las pausas de cámara).
export function compactar(muestras) {
  const m = muestras.map((x) => ({
    t: r4(x.t), posicion: x.posicion.map(r4), objetivo: x.objetivo.map(r4), focal_mm: r4(x.focal_mm),
  }));
  return m.filter((x, i) => i === 0 || i === m.length - 1 || !igualesM(x, m[i - 1]) || !igualesM(x, m[i + 1]));
}

export function duracion(tray) {
  const m = tray.muestras;
  return m.length ? m[m.length - 1].t - m[0].t : 0;
}

export function totalFotogramas(tray, fps) {
  return Math.floor(duracion(tray) * fps + 1e-9) + 1;
}

// Texto legible de la operación con la que se creó una versión (camara_ops): «enfocar persona_3 5–6 s».
// Tolera cualquier forma (nunca lanza): lo que no entiende se omite.
export function textoOperacion(op) {
  try {
    if (op === null || op === undefined) return '';
    if (typeof op === 'string') return op;
    if (typeof op !== 'object' || Array.isArray(op)) return '';
    const fin = (v) => typeof v === 'number' && Number.isFinite(v);
    const num = (v) => String(Math.round(v * 100) / 100).replace('.', ',');
    const lista = (v, n) => Array.isArray(v) && v.length === n && v.every(fin);
    const partes = [typeof op.tipo === 'string' && op.tipo ? op.tipo : 'operación'];
    if (typeof op.objeto === 'string') partes.push(op.objeto + (typeof op.articulacion === 'string' ? ` (${op.articulacion})` : ''));
    if (fin(op.desde) && fin(op.hasta)) partes.push(`${num(op.desde)}–${num(op.hasta)} s`);
    if (fin(op.intensidad)) partes.push(`intensidad ${num(op.intensidad)}`);
    if (typeof op.encuadre === 'string' && op.encuadre !== 'centro') partes.push(op.encuadre.replace('_', ' '));
    if (fin(op.altura_frac)) partes.push(`altura ${num(op.altura_frac)}`);
    if (fin(op.focal)) partes.push(`focal ${num(op.focal)} mm`);
    if (fin(op.focal_mult)) partes.push(`focal ×${num(op.focal_mult)}`);
    if (lista(op.desplazar, 3)) partes.push(`desplazar ${op.desplazar.map(num).join(', ')} m`);
    if (lista(op.girar, 2)) partes.push(`girar ${num(op.girar[0])}°, ${num(op.girar[1])}°`);
    if (fin(op.delta)) partes.push(`${op.delta > 0 ? '+' : ''}${num(op.delta)} s`);
    return partes.join(' ');
  } catch (e) {
    return '';
  }
}

// Ordena las trayectorias para mostrarlas: cada raíz seguida de sus versiones (descendientes por `origen`). Una versión
// cuyo origen ya no existe, y cualquier ciclo de orígenes, se muestran como raíz. Devuelve [{tray, nivel, huerfana}]
// (nivel 0 = raíz, 1 = versión; huerfana = tiene origen pero ese origen no existe).
export function agruparVersiones(trayectorias) {
  const lista = (trayectorias || []).filter((t) => t && typeof t === 'object');
  const porId = new Map(lista.map((t) => [t.id, t]));
  const raizDe = (t) => { // sube por `origen`; null si hay ciclo
    const visto = new Set([t.id]);
    let c = t;
    while (c.origen && porId.has(c.origen)) { c = porId.get(c.origen); if (visto.has(c.id)) return null; visto.add(c.id); }
    return c;
  };
  const salida = [], puestas = new Set();
  const poner = (t, nivel) => { if (puestas.has(t)) return; puestas.add(t); salida.push({ tray: t, nivel, huerfana: !!(t.origen && !porId.has(t.origen)) }); };
  for (const r of lista) {
    if (r.origen && porId.has(r.origen)) continue;
    poner(r, 0);
    for (const t of lista) if (t !== r && raizDe(t) === r) poner(t, 1);
  }
  for (const t of lista) poner(t, 0); // lo que quede (ciclos) se muestra como raíz
  return salida;
}

export function siguienteId(trayectorias) {
  const usados = new Set((trayectorias || []).map((t) => t.id));
  let n = 1;
  while (usados.has(`rec_${String(n).padStart(3, '0')}`)) n++;
  return `rec_${String(n).padStart(3, '0')}`;
}

const lerp = (a, b, k) => a + (b - a) * k;

// Interpola posición, objetivo y focal en el instante t (en segundos desde el inicio de la trayectoria).
// Fuera de rango se mantiene la primera o la última muestra. Admite muestras con intervalos irregulares.
export function interpolar(tray, t) {
  const m = tray.muestras;
  const t0 = m[0].t;
  const tt = t0 + t;
  if (tt <= m[0].t) return copia(m[0]);
  const ult = m[m.length - 1];
  if (tt >= ult.t) return copia(ult);
  let i = 0;
  while (i < m.length - 2 && m[i + 1].t <= tt) i++;
  const a = m[i], b = m[i + 1];
  const k = b.t === a.t ? 1 : (tt - a.t) / (b.t - a.t);
  return {
    posicion: a.posicion.map((v, j) => lerp(v, b.posicion[j], k)),
    objetivo: a.objetivo.map((v, j) => lerp(v, b.objetivo[j], k)),
    focal_mm: lerp(a.focal_mm, b.focal_mm, k),
  };
}
function copia(x) {
  return { posicion: [...x.posicion], objetivo: [...x.objetivo], focal_mm: x.focal_mm };
}

export function formatoTiempo(s) {
  const m = Math.floor(s / 60);
  const r = s - m * 60;
  return `${String(m).padStart(2, '0')}:${r.toFixed(1).padStart(4, '0')}`;
}

// Grabadora: llamar a tick(ahoraMs) en cada fotograma; leer() devuelve {posicion, objetivo, focal_mm}.
export class Grabadora {
  constructor(leer) {
    this.leer = leer;
    this.muestras = [];
    this.inicio = null;
  }
  tick(ahoraMs) {
    if (this.inicio === null) this.inicio = ahoraMs;
    const c = this.leer();
    this.muestras.push({ t: (ahoraMs - this.inicio) / 1000, posicion: [...c.posicion], objetivo: [...c.objetivo], focal_mm: c.focal_mm });
  }
  get transcurrido() {
    return this.muestras.length ? this.muestras[this.muestras.length - 1].t : 0;
  }
  detener() {
    return compactar(remuestrear(this.muestras));
  }
}
