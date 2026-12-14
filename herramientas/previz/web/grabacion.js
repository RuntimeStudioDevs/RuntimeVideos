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
