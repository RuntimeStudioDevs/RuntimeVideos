// Inspección de una escena de previz en Node, sin navegador: mide lo que se vería en cada instante.
// Uso: node herramientas/previz/inspeccionar.mjs --escena <escena.json>
//        [--t 5.2 | --desde 0 --hasta 10 --paso 0.5] [--objeto persona_3] [--articulaciones]
//        [--trayectoria rec_001] [--acciones]
//      node herramientas/previz/inspeccionar.mjs --escena <escena.json> --resumen   (resumen de cada acción)
// t es el tiempo de la escena: la animación y las muestras de la trayectoria comparten ese tiempo.
// La escena se valida con esquema.py (mismas reglas que el servidor).
// Escribe JSON por la salida estándar. No modifica ningún archivo.
// Medidas en metros y grados, redondeadas a 0,001 (1 mm). Los modelos importados se miden con su marcador.
import './resolver_three.mjs';
import { readFileSync, existsSync } from 'node:fs';
import { resolve, dirname, join } from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const AQUI = dirname(fileURLToPath(import.meta.url));
const THREE = await import('three');
const Man = await import('./web/maniquies.js');
const Esc = await import('./web/escena.js');
const Cam = await import('./web/camara.js');
const Grab = await import('./web/grabacion.js');
const Anim = await import('./web/animacion.js');

const r3 = (v) => Math.round(v * 1000) / 1000;
const redondearTodo = (v) => (typeof v === 'number' ? r3(v) : Array.isArray(v) ? v.map(redondearTodo) : v && typeof v === 'object' ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, redondearTodo(x)])) : v);
const v3 = (a) => [a[0], a[1], a[2]].map((x) => r3(x === 0 ? 0 : x)); // evita -0
const fallo = (msg) => { console.error('Error: ' + msg); process.exit(2); };

function leerArgs(argv) {
  const a = { articulaciones: false, acciones: false, resumen: false };
  for (let i = 0; i < argv.length; i++) {
    const k = argv[i];
    if (k === '--articulaciones') { a.articulaciones = true; continue; }
    if (k === '--acciones') { a.acciones = true; continue; }
    if (k === '--resumen') { a.resumen = true; continue; }
    if (!k.startsWith('--')) fallo(`argumento no reconocido: ${k}`);
    const nombre = k.slice(2);
    if (!['escena', 't', 'desde', 'hasta', 'paso', 'objeto', 'trayectoria'].includes(nombre)) fallo(`opción desconocida: ${k}`);
    if (i + 1 >= argv.length) fallo(`falta el valor de ${k}`);
    a[nombre] = argv[++i];
  }
  for (const n of ['t', 'desde', 'hasta', 'paso']) {
    if (a[n] !== undefined) {
      a[n] = Number(a[n]);
      if (!Number.isFinite(a[n])) fallo(`--${n} debe ser un número`);
    }
  }
  return a;
}

function instantes(a, escena) {
  if (a.t !== undefined) return [a.t];
  if (a.desde !== undefined || a.hasta !== undefined || a.paso !== undefined) {
    const d = a.desde ?? 0;
    const h = a.hasta ?? (Anim.duracion(escena) || d);
    const p = a.paso ?? 0.5;
    if (p <= 0) fallo('--paso debe ser mayor que 0');
    if (h < d) fallo('--hasta debe ser mayor o igual que --desde');
    const n = Math.floor((h - d) / p + 1e-9);
    if (n > 20000) fallo('demasiados instantes: aumente --paso');
    const out = [];
    for (let i = 0; i <= n; i++) out.push(r3(d + i * p));
    return out;
  }
  return [0];
}

function visibleEfectivo(g) {
  for (let o = g; o; o = o.parent) if (!o.visible) return false;
  return true;
}

// Caja envolvente en el mundo de las mallas visibles (las ocultas, o con un ancestro oculto, no cuentan).
function cajaVisible(g) {
  const caja = new THREE.Box3();
  g.traverse((o) => {
    if (o.isMesh && o.geometry && visibleEfectivo(o)) caja.union(new THREE.Box3().setFromObject(o));
  });
  return caja;
}

function medirObjeto(g, id, opciones, camara, tamano, t) {
  const d = g.userData.datos;
  const caja = cajaVisible(g);
  const mundo = new THREE.Vector3();
  g.getWorldPosition(mundo);
  const rad = THREE.MathUtils.radToDeg;
  const o = {
    id, tipo: d.tipo,
    posicion: v3(g.position.toArray()),
    posicion_mundo: v3(mundo.toArray()),
    rotacion_grados: v3([rad(g.rotation.x), rad(g.rotation.y), rad(g.rotation.z)]),
    escala: v3(g.scale.toArray()),
    visible: visibleEfectivo(g),
  };
  if (!caja.isEmpty()) {
    const tam = caja.getSize(new THREE.Vector3());
    o.caja_mundo = { min: v3(caja.min.toArray()), max: v3(caja.max.toArray()), tamano: v3(tam.toArray()) };
  }
  if (opciones.acciones) {
    o.acciones_activas = (accionesPorObjeto.get(id) || []).filter((x) => t >= x.desde - 1e-9 && t <= x.hasta + 1e-9)
      .map((x) => ({ id: x.id, tipo: x.tipo, progreso: x.hasta > x.desde ? r3((t - x.desde) / (x.hasta - x.desde)) : 1 }));
  }
  if (opciones.articulaciones && g.userData.articulaciones) {
    o.articulaciones = {};
    for (const [nombre, art] of g.userData.articulaciones) {
      const p = art.getWorldPosition(new THREE.Vector3());
      o.articulaciones[nombre] = {
        rotacion_grados: v3([rad(art.rotation.x), rad(art.rotation.y), rad(art.rotation.z)]),
        posicion_mundo: v3(p.toArray()),
      };
    }
  }
  if (camara && !caja.isEmpty()) o.encuadre = encuadre(caja, camara, tamano);
  return o;
}

// Proyecta la caja envolvente recortada contra el plano cercano y mide cuánto cae dentro del cuadro.
function encuadre(caja, camara, [ancho, alto]) {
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

// Validación con las mismas reglas que el servidor: esquema.py (con el Python de .venv si existe).
// Si no hay Python, solo se comprueban en JS las pistas (objeto existente).
function validarEscena(ruta, escena) {
  const ids = Anim.indexarObjetos(escena);
  for (const p of (escena.animacion && escena.animacion.pistas) || []) {
    if (!ids.has(p.objeto)) fallo(`escena no válida: la pista ${p.id} apunta al objeto inexistente ${p.objeto}`);
  }
  const REPO = resolve(AQUI, '..', '..');
  const candidatos = [join(REPO, '.venv', 'Scripts', 'python.exe'), join(REPO, '.venv', 'bin', 'python'), 'python', 'python3'];
  for (const py of candidatos) {
    if (py.includes('.venv') && !existsSync(py)) continue;
    const r = spawnSync(py, [join(AQUI, 'esquema.py'), ruta], { encoding: 'utf-8', timeout: 30000 });
    if (r.error) continue; // este intérprete no existe: prueba el siguiente
    if (r.status !== 0) fallo(`escena no válida según esquema.py:\n${(r.stdout || '') + (r.stderr || '')}`);
    return;
  }
  console.error('Aviso: no se encontró Python; la escena no se validó con esquema.py');
}

const a = leerArgs(process.argv.slice(2));
if (!a.escena) fallo('falta --escena <escena.json>');
const ruta = resolve(a.escena);
if (!existsSync(ruta)) fallo(`la escena no existe: ${ruta}`);
let escena;
try { escena = JSON.parse(readFileSync(ruta, 'utf-8')); } catch (e) { fallo(`escena.json no es JSON válido: ${e.message}`); }
validarEscena(ruta, escena);
Man.cargarDefiniciones(JSON.parse(readFileSync(resolve(AQUI, 'web', 'maniquies_def.json'), 'utf-8')));

const ids = Anim.indexarObjetos(escena);
if (a.objeto && !ids.has(a.objeto)) fallo(`objeto desconocido: ${a.objeto} (hay: ${[...ids.keys()].join(', ')})`);
let tray = null;
if (a.trayectoria) {
  tray = (escena.trayectorias || []).find((x) => x.id === a.trayectoria);
  if (tray && !(tray.muestras && tray.muestras.length)) fallo(`la trayectoria ${tray.id} no tiene muestras`);
  if (!tray) fallo(`trayectoria desconocida: ${a.trayectoria} (hay: ${(escena.trayectorias || []).map((x) => x.id).join(', ') || 'ninguna'})`);
}

const raiz = new THREE.Group();
const mapa = Esc.construirEscena(escena, raiz);
const aspecto = escena.camara.aspecto;
const tamano = Cam.ajustarResolucion(escena.camara.resolucion || Cam.RESOLUCIONES[aspecto], aspecto).res;
const camara = new THREE.PerspectiveCamera(50, Cam.ASPECTOS[aspecto] || 16 / 9, 0.1, 2000);

const accionesPorObjeto = new Map();
for (const ac of Anim.resumenAcciones(escena)) {
  if (!accionesPorObjeto.has(ac.objeto)) accionesPorObjeto.set(ac.objeto, []);
  accionesPorObjeto.get(ac.objeto).push(ac);
}
if (a.resumen) {
  console.log(JSON.stringify({ escena: ruta, duracion_animacion_s: Anim.duracion(escena) || null, acciones: Anim.describirAcciones(escena).map((x) => redondearTodo(x)) }, null, 2));
  process.exit(0);
}
const salida = {
  escena: ruta, duracion_animacion_s: Anim.duracion(escena) || null,
  trayectoria: tray ? tray.id : null, resolucion: tamano, instantes: [],
};
for (const t of instantes(a, escena)) {
  Anim.aplicar(Anim.evaluar(escena, null), mapa); // vuelve a la base antes de evaluar t (por si algo no se anima en t)
  Anim.aplicar(Anim.evaluar(escena, t), mapa);
  raiz.updateMatrixWorld(true);
  const inst = { t };
  let cam = null;
  if (tray) {
    const m = Grab.interpolar(tray, t - tray.muestras[0].t); // las muestras están en el mismo tiempo que la animación
    camara.position.fromArray(m.posicion);
    camara.lookAt(new THREE.Vector3().fromArray(m.objetivo));
    Cam.fijarFocal(camara, { ...escena.camara, focal_mm: m.focal_mm });
    camara.updateMatrixWorld(true);
    camara.matrixWorldInverse.copy(camara.matrixWorld).invert();
    cam = camara;
    inst.camara = { posicion: v3(m.posicion), objetivo: v3(m.objetivo), focal_mm: r3(m.focal_mm) };
  }
  inst.objetos = [];
  for (const [id, g] of mapa) {
    if (a.objeto && id !== a.objeto) continue;
    inst.objetos.push(medirObjeto(g, id, a, cam, tamano, t));
  }
  salida.instantes.push(inst);
}
console.log(JSON.stringify(salida, null, 2));
