// Medición compartida por inspeccionar.mjs y camara_ops.mjs: visibilidad de objetos, caja envolvente, encuadre
// proyectado y validación con esquema.py. Sin efectos al importarlo (solo carga three).
import './resolver_three.mjs';
import { existsSync } from 'node:fs';
import { resolve, dirname, join } from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const AQUI = dirname(fileURLToPath(import.meta.url));
const THREE = await import('three');

export const r3 = (v) => Math.round(v * 1000) / 1000;
export const redondearTodo = (v) => (typeof v === 'number' ? r3(v) : Array.isArray(v) ? v.map(redondearTodo) : v && typeof v === 'object' ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, redondearTodo(x)])) : v);
export const v3 = (a) => [a[0], a[1], a[2]].map((x) => r3(x === 0 ? 0 : x)); // evita -0

export function visibleEfectivo(g) {
  for (let o = g; o; o = o.parent) if (!o.visible) return false;
  return true;
}

// Caja envolvente en el mundo de las mallas visibles (las ocultas, o con un ancestro oculto, no cuentan).
export function cajaVisible(g) {
  const caja = new THREE.Box3();
  g.traverse((o) => {
    if (o.isMesh && o.geometry && visibleEfectivo(o)) caja.union(new THREE.Box3().setFromObject(o));
  });
  return caja;
}


// Proyecta la caja envolvente recortada contra el plano cercano y mide cuánto cae dentro del cuadro.
export function encuadre(caja, camara, [ancho, alto]) {
  const cerca = camara.near;
  const aCam = (p) => p.clone().applyMatrix4(camara.matrixWorldInverse);
  const esq = [];
  for (const x of [caja.min.x, caja.max.x]) for (const y of [caja.min.y, caja.max.y]) for (const z of [caja.min.z, caja.max.z]) esq.push(new THREE.Vector3(x, y, z));
  const c8 = esq.map(aCam);
  const aristas = [[0, 1], [0, 2], [0, 4], [1, 3], [1, 5], [2, 3], [2, 6], [3, 7], [4, 5], [4, 6], [5, 7], [6, 7]];
  const pts = c8.filter((p) => p.z <= -cerca).map((p) => p.clone());
  for (const [i, j] of aristas) { // aristas que cruzan el plano cercano: se añade el punto de corte
    const p = c8[i], q = c8[j];
    if ((p.z <= -cerca) !== (q.z <= -cerca)) pts.push(p.clone().lerp(q, (-cerca - p.z) / (q.z - p.z)));
  }
  const centro = aCam(caja.getCenter(new THREE.Vector3()));
  const centroDelante = centro.z <= -cerca;
  const c = centroDelante ? centro.clone().applyMatrix4(camara.projectionMatrix) : null;
  const centroNdc = c ? [c.x, c.y] : null;
  if (!pts.length) {
    return { en_encuadre: false, visibilidad: 'detras_camara', fraccion_visible: 0, centro_px: null, centro_ndc: null, fraccion_altura: null };
  }
  const nd = pts.map((p) => p.clone().applyMatrix4(camara.projectionMatrix)); // proyección con w=-z
  const xs = nd.map((p) => p.x), ys = nd.map((p) => p.y);
  const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  const area = Math.max(1e-12, (x1 - x0) * (y1 - y0));
  const ix = Math.max(0, Math.min(1, x1) - Math.max(-1, x0)), iy = Math.max(0, Math.min(1, y1) - Math.max(-1, y0));
  const visible = (ix * iy) / area;
  const algunaDetras = c8.some((p) => p.z > -cerca);
  let vis = 'fuera';
  if (ix * iy > 0) vis = visible >= 0.999 && !algunaDetras ? 'completo' : 'parcial';
  return {
    en_encuadre: vis !== 'fuera',
    visibilidad: vis,
    fraccion_visible: r3(visible),
    centro_px: centroNdc ? [r3((centroNdc[0] + 1) / 2 * ancho), r3((1 - centroNdc[1]) / 2 * alto)] : null,
    centro_ndc: centroNdc ? [r3(centroNdc[0]), r3(centroNdc[1])] : null,
    fraccion_altura: r3((y1 - y0) / 2), // altura proyectada (recortada contra el plano cercano) / altura de la imagen
  };
}

// Ejecuta esquema.py con argumentos (Python de .venv si existe). Variable PREVIZ_SIN_PYTHON=1 simula que no hay Python
// (solo para pruebas). Devuelve {ok, salida, sinPython}.
export function ejecutarEsquema(args) {
  if (process.env.PREVIZ_SIN_PYTHON === '1') return { ok: false, salida: '', sinPython: true };
  const REPO = resolve(AQUI, '..', '..');
  const candidatos = [join(REPO, '.venv', 'Scripts', 'python.exe'), join(REPO, '.venv', 'bin', 'python'), 'python', 'python3'];
  for (const py of candidatos) {
    if (py.includes('.venv') && !existsSync(py)) continue;
    const r = spawnSync(py, [join(AQUI, 'esquema.py'), ...args], { encoding: 'utf-8', timeout: 60000, env: { ...process.env, PYTHONIOENCODING: 'utf-8' } });
    if (r.error) continue; // este intérprete no existe: prueba el siguiente
    return { ok: r.status === 0, salida: (r.stdout || '') + (r.stderr || ''), sinPython: false };
  }
  return { ok: false, salida: '', sinPython: true };
}

// Valida un archivo de escena con esquema.py. Sin Python devuelve {ok: true, sinPython: true} (el llamador decide).
export function validarArchivo(ruta) {
  const r = ejecutarEsquema([ruta]);
  return r.sinPython ? { ok: true, salida: '', sinPython: true } : r;
}
