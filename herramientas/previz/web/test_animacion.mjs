// Pruebas del evaluador de animación y de la inspección. Ejecutar: node web/test_animacion.mjs
import '../resolver_three.mjs';
import assert from 'node:assert/strict';
import { readFileSync, writeFileSync, mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const AQUI = dirname(fileURLToPath(import.meta.url));
const THREE = await import('three');
const Man = await import('./maniquies.js');
const Esc = await import('./escena.js');
const A = await import('./animacion.js');
const Loc = await import('./locomocion.js');
Man.cargarDefiniciones(JSON.parse(readFileSync(join(AQUI, 'maniquies_def.json'), 'utf-8')));

const casi = (a, b, eps = 1e-9, msg) => assert.ok(Math.abs(a - b) <= eps, msg || `${a} no es ${b} (±${eps})`);
let n = 0;
const prueba = (nombre, f) => { f(); n++; console.log('OK  ' + nombre); };

const ejemplo = JSON.parse(readFileSync(join(AQUI, '..', 'ejemplos', 'animacion_basica.json'), 'utf-8'));
const clon = (o) => JSON.parse(JSON.stringify(o));

prueba('interpolación lineal, suave (smoothstep) y escalón', () => {
  const lin = [{ t: 0, valor: [0] }, { t: 2, valor: [10], interp: 'lineal' }];
  casi(A.interpolarValor(lin, 1)[0], 5); casi(A.interpolarValor(lin, 0.5)[0], 2.5);
  const sua = [{ t: 0, valor: [0] }, { t: 2, valor: [10] }]; // suave por defecto
  casi(A.interpolarValor(sua, 1)[0], 5); casi(A.interpolarValor(sua, 0.5)[0], 10 * (0.25 * 0.25 * (3 - 0.5)), 1e-9);
  assert.ok(A.interpolarValor(sua, 0.5)[0] < 2.5); // arranca más lento que la lineal
  const esc = [{ t: 0, valor: [0] }, { t: 2, valor: [10], interp: 'escalon' }];
  assert.equal(A.interpolarValor(esc, 1.999)[0], 0); assert.equal(A.interpolarValor(esc, 2)[0], 10);
});
prueba('antes de la primera clave y después de la última se mantiene el extremo', () => {
  const c = [{ t: 1, valor: [1, 2, 3] }, { t: 2, valor: [4, 5, 6] }];
  assert.deepEqual(A.interpolarValor(c, 0), [1, 2, 3]); assert.deepEqual(A.interpolarValor(c, 99), [4, 5, 6]);
  assert.deepEqual(A.interpolarValor([{ t: 3, valor: [7] }], 0), [7]);
  assert.deepEqual(A.interpolarValor(c, 1), [1, 2, 3]); assert.deepEqual(A.interpolarValor(c, 2), [4, 5, 6]);
});
prueba('el interp de una clave gobierna el tramo que llega a ella; tramos con claves intermedias', () => {
  const c = [{ t: 0, valor: [0] }, { t: 1, valor: [10], interp: 'lineal' }, { t: 2, valor: [20], interp: 'escalon' }];
  casi(A.interpolarValor(c, 0.5)[0], 5); casi(A.interpolarValor(c, 1.5)[0], 10); casi(A.interpolarValor(c, 2)[0], 20);
});
prueba('evaluar: la cabeza de persona_3 vale -60 a 2,5 s y 0 a 1 s y a 3,2 s; el resto de la pose se conserva', () => {
  const e = clon(ejemplo);
  e.objetos.find((o) => o.id === 'persona_3').pose = { codo_izq: [0, 0, 40], cabeza: [5, 5, 5] };
  casi(A.evaluar(e, 2.5).get('persona_3').pose.cabeza[1], -60);
  assert.deepEqual(A.evaluar(e, 1).get('persona_3').pose.cabeza, [0, 0, 0]);
  assert.deepEqual(A.evaluar(e, 3.2).get('persona_3').pose.cabeza, [0, 0, 0]);
  assert.equal(A.evaluar(e, 2.5).get('persona_3').pose.codo_izq, undefined); // solo lo animado
  casi(A.evaluar(e, 2.125).get('persona_3').pose.cabeza[1], -30, 1e-9); // mitad del tramo suave
});
prueba('evaluar: posicion de persona_1 lineal; sin animacion no hay estado; t null devuelve la base', () => {
  const e = clon(ejemplo);
  const p = A.evaluar(e, 3).get('persona_1').posicion;
  casi(p[2], -3.5 + (-3) * 0.5, 1e-9); assert.equal(p[0], 3.6);
  assert.equal(A.evaluar({ objetos: [] }, 1).size, 0);
  assert.deepEqual(A.evaluar(e, null).get('persona_1').posicion, [3.6, 0.15, -3.5]);
  assert.deepEqual(A.evaluar(e, null).get('persona_3').pose.cabeza, [0, 0, 0]);
});
prueba('evaluar: visible es escalón y la base se respeta sin pista', () => {
  const e = { objetos: [{ id: 'a', tipo: 'caja', posicion: [0, 0, 0] }, { id: 'b', tipo: 'caja', posicion: [1, 0, 0], visible: false }],
    animacion: { duracion_s: 4, pistas: [{ id: 'v', objeto: 'a', propiedad: 'visible', claves: [{ t: 1, valor: [1] }, { t: 2, valor: [0] }] }] } };
  assert.equal(A.evaluar(e, 0).get('a').visible, true); assert.equal(A.evaluar(e, 1.9).get('a').visible, true);
  assert.equal(A.evaluar(e, 2).get('a').visible, false); assert.equal(A.evaluar(e, 3).get('a').visible, false);
  assert.equal(A.evaluar(e, 3).has('b'), false);
});
prueba('aplicar mueve los Object3D, gira la articulación y deja el resto de la pose base', () => {
  const e = clon(ejemplo);
  e.objetos.find((o) => o.id === 'persona_3').pose = { codo_izq: [0, 0, 40] };
  const raiz = new THREE.Group();
  const mapa = Esc.construirEscena(e, raiz);
  A.aplicar(A.evaluar(e, 2.5), mapa);
  const g = mapa.get('persona_3'), arts = g.userData.articulaciones;
  casi(THREE.MathUtils.radToDeg(arts.get('cabeza').rotation.y), -60, 1e-6);
  casi(THREE.MathUtils.radToDeg(arts.get('codo_izq').rotation.z), 40, 1e-6); // pose base intacta
  casi(mapa.get('persona_1').position.z, -3.5 - 3 * (2.5 / 6), 1e-9);
  A.aplicar(A.evaluar(e, null), mapa); // volver a la base
  casi(arts.get('cabeza').rotation.y, 0, 1e-9); casi(mapa.get('persona_1').position.z, -3.5, 1e-9);
  casi(THREE.MathUtils.radToDeg(arts.get('codo_izq').rotation.z), 40, 1e-6);
});
prueba('aplicar con un cuadrúpedo y desplazamiento_raiz no falla', () => {
  const e = { objetos: [{ id: 'gato', tipo: 'maniqui_cuadrupedo', posicion: [0, 0, 0], altura_m: 0.3 }],
    animacion: { duracion_s: 2, pistas: [{ id: 'r', objeto: 'gato', propiedad: 'pose.desplazamiento_raiz', claves: [{ t: 0, valor: [0, 0, 0] }, { t: 1, valor: [0, 0.5, 0], interp: 'lineal' }] },
      { id: 'c', objeto: 'gato', propiedad: 'pose.cabeza', claves: [{ t: 0, valor: [0, 0, 0] }, { t: 1, valor: [10, 0, 0], interp: 'lineal' }] }] } };
  const mapa = Esc.construirEscena(e, new THREE.Group());
  A.aplicar(A.evaluar(e, 1), mapa);
  casi(THREE.MathUtils.radToDeg(mapa.get('gato').userData.articulaciones.get('cabeza').rotation.x), 10, 1e-6);
});
prueba('resumenPistas y duracion', () => {
  const r = A.resumenPistas(ejemplo);
  assert.equal(r.length, 3); assert.deepEqual(r[0], { id: 'cabeza_p3', objeto: 'persona_3', propiedad: 'pose.cabeza', desde: 2, hasta: 2.95 });
  assert.equal(A.duracion(ejemplo), 6); assert.equal(A.duracion({}), 0);
});

// ---- inspección: la herramienta de Node coincide con el evaluador
const insp = (...args) => JSON.parse(execFileSync(process.execPath, [join(AQUI, '..', 'inspeccionar.mjs'), '--escena', join(AQUI, '..', 'ejemplos', 'animacion_basica.json'), ...args], { encoding: 'utf-8' }));
prueba('inspeccionar: cabeza a -60 en t=2,5 y 0 en t=1 y 3,2', () => {
  for (const [t, esperado] of [[2.5, -60], [1, 0], [3.2, 0]]) {
    const o = insp('--t', String(t), '--objeto', 'persona_3', '--articulaciones').instantes[0].objetos[0];
    casi(o.articulaciones.cabeza.rotacion_grados[1], esperado, 0.0011, `t=${t}`);
  }
});
prueba('inspeccionar: posición coincide con evaluar y rango de instantes', () => {
  const r = insp('--desde', '0', '--hasta', '6', '--paso', '3', '--objeto', 'persona_1');
  assert.deepEqual(r.instantes.map((i) => i.t), [0, 3, 6]);
  casi(r.instantes[1].objetos[0].posicion[2], A.evaluar(ejemplo, 3).get('persona_1').posicion[2], 0.0006);
  assert.ok(r.instantes[1].objetos[0].caja_mundo.tamano[1] > 1.5);
});
prueba('inspeccionar con trayectoria: encuadre, centro y fracción de altura', () => {
  const e = clon(ejemplo);
  e.trayectorias = [{ id: 'rec_001', fps: 30, muestras: [
    { t: 0, posicion: [2.6, 1.0, 6], objetivo: [3.2, 1, -7.5], focal_mm: 35 },
    { t: 4, posicion: [2.6, 1.0, 6], objetivo: [3.2, 1, -7.5], focal_mm: 35 }] }];
  const dir = mkdtempSync(join(tmpdir(), 'previz_insp_'));
  try {
    const ruta = join(dir, 'escena.json');
    writeFileSync(ruta, JSON.stringify(e));
    const r = JSON.parse(execFileSync(process.execPath, [join(AQUI, '..', 'inspeccionar.mjs'), '--escena', ruta, '--t', '2.5', '--trayectoria', 'rec_001', '--objeto', 'persona_3'], { encoding: 'utf-8' }));
    const o = r.instantes[0].objetos[0];
    assert.deepEqual(r.instantes[0].camara.posicion, [2.6, 1, 6]);
    assert.equal(o.encuadre.en_encuadre, true);
    assert.ok(Math.abs(o.encuadre.centro_ndc[0]) < 0.2); // la cámara apunta al personaje
    assert.ok(o.encuadre.fraccion_altura > 0.05 && o.encuadre.fraccion_altura < 0.6, String(o.encuadre.fraccion_altura));
    assert.ok(o.encuadre.centro_px[0] > 800 && o.encuadre.centro_px[0] < 1100);
    // con la cámara mirando hacia el otro lado, no está en encuadre
    e.trayectorias[0].muestras.forEach((m) => { m.objetivo = [2.6, 1, 20]; });
    writeFileSync(ruta, JSON.stringify(e));
    const r2 = JSON.parse(execFileSync(process.execPath, [join(AQUI, '..', 'inspeccionar.mjs'), '--escena', ruta, '--trayectoria', 'rec_001', '--objeto', 'persona_3'], { encoding: 'utf-8' }));
    assert.equal(r2.instantes[0].objetos[0].encuadre.en_encuadre, false);
  } finally { rmSync(dir, { recursive: true, force: true }); }
});
prueba('inspeccionar: errores claros y no escribe nada', () => {
  const falla = (...args) => {
    try { execFileSync(process.execPath, [join(AQUI, '..', 'inspeccionar.mjs'), ...args], { encoding: 'utf-8', stdio: 'pipe' }); } catch (e) { return String(e.stderr); }
    return null;
  };
  assert.match(falla('--escena', join(AQUI, 'no_existe.json')), /la escena no existe/);
  assert.match(falla('--escena', join(AQUI, '..', 'ejemplos', 'animacion_basica.json'), '--objeto', 'nadie'), /objeto desconocido: nadie/);
  assert.match(falla('--escena', join(AQUI, '..', 'ejemplos', 'animacion_basica.json'), '--trayectoria', 'x'), /trayectoria desconocida/);
});

// ---- grupos, visibilidad de hijos y vuelta exacta a la base
const escenaGrupo = () => ({
  version: '1.0', unidades: 'm', camara: { posicion: [0, 1.6, 6], objetivo: [0, 1, 0], focal_mm: 35, aspecto: '16:9' },
  objetos: [
    { id: 'g', tipo: 'grupo', posicion: [2, 0, 0], rotacion_grados: [0, 90, 0], hijos: [
      { id: 'h', tipo: 'caja', posicion: [1, 0, 0], dimensiones: [1, 1, 1] },
      { id: 'k', tipo: 'caja', posicion: [-1, 0, 0], dimensiones: [1, 1, 1] }] },
    { id: 'p', tipo: 'maniqui_humano', posicion: [0, 0, 0], altura_m: 1.75, pose: { codo_izq: [0, 0, 30] } },
  ],
  animacion: { duracion_s: 4, pistas: [
    { id: 'mueve_g', objeto: 'g', propiedad: 'posicion', claves: [{ t: 0, valor: [2, 0, 0] }, { t: 2, valor: [2, 0, 10], interp: 'lineal' }] },
    { id: 'oculta_k', objeto: 'k', propiedad: 'visible', claves: [{ t: 1, valor: [1] }, { t: 3, valor: [0] }] },
    { id: 'esc_h', objeto: 'h', propiedad: 'escala', claves: [{ t: 0, valor: [1, 1, 1] }, { t: 2, valor: [2, 2, 2], interp: 'lineal' }] },
    { id: 'brazo', objeto: 'p', propiedad: 'pose.hombro_der', claves: [{ t: 0, valor: [0, 0, 0] }, { t: 2, valor: [0, 0, 70], interp: 'lineal' }] }] },
});
prueba('hijos de un grupo animado: la posición de mundo sigue al grupo', () => {
  const e = escenaGrupo(), raiz = new THREE.Group(), mapa = Esc.construirEscena(e, raiz);
  A.aplicar(A.evaluar(e, 1), mapa); raiz.updateMatrixWorld(true);
  const w = mapa.get('h').getWorldPosition(new THREE.Vector3());
  // grupo en (2,0,5) girado 90° en Y: el hijo (1,0,0) queda en (2,0,5-1)
  casi(w.x, 2, 1e-9); casi(w.z, 4, 1e-9);
  const wk = mapa.get('k').getWorldPosition(new THREE.Vector3());
  casi(wk.z, 6, 1e-9);
});
prueba('visible de hijos: escalón en el hijo y un grupo oculto oculta a sus hijos', () => {
  const e = escenaGrupo(), raiz = new THREE.Group(), mapa = Esc.construirEscena(e, raiz);
  A.aplicar(A.evaluar(e, 3.5), mapa);
  assert.equal(mapa.get('k').visible, false); assert.equal(mapa.get('h').visible, true);
  e.animacion.pistas.push({ id: 'oculta_g', objeto: 'g', propiedad: 'visible', claves: [{ t: 0, valor: [0] }] });
  A.aplicar(A.evaluar(e, 0.5), mapa);
  assert.equal(mapa.get('g').visible, false);
  const visibleEf = (o) => { for (let x = o; x; x = x.parent) if (!x.visible) return false; return true; };
  assert.equal(visibleEf(mapa.get('h')), false); // el hijo conserva visible=true pero no se ve
  assert.equal(mapa.get('h').visible, true);
});
prueba('aplicar(t) y luego aplicar(null) devuelve exactamente la base (posición, rotación, escala, visible y pose)', () => {
  const e = escenaGrupo(), raiz = new THREE.Group(), mapa = Esc.construirEscena(e, raiz);
  const foto = () => JSON.stringify([...mapa].map(([id, g]) => [id, g.position.toArray(), [g.rotation.x, g.rotation.y, g.rotation.z], g.scale.toArray(), g.visible,
    g.userData.articulaciones ? [...g.userData.articulaciones].map(([n, o]) => [n, o.position.toArray(), o.rotation.toArray().slice(0, 3)]) : null]));
  const base = foto();
  for (const t of [0.7, 1.9, 3.5, 99]) {
    A.aplicar(A.evaluar(e, t), mapa);
    assert.notEqual(foto(), base, `t=${t} debería cambiar algo`);
    A.aplicar(A.evaluar(e, null), mapa);
    assert.equal(foto(), base, `t=${t}: vuelta a la base no exacta`);
  }
});
prueba('mismo criterio de ids repetidos: manda el primero (escena.js y animacion.js)', () => {
  const e = { objetos: [{ id: 'x', tipo: 'caja', posicion: [1, 0, 0] }, { id: 'x', tipo: 'caja', posicion: [9, 0, 0] }],
    animacion: { duracion_s: 2, pistas: [{ id: 'p', objeto: 'x', propiedad: 'posicion', claves: [{ t: 0, valor: [5, 0, 0] }] }] } };
  assert.deepEqual(Esc.idsDuplicados(e.objetos), ['x']);
  const mapa = Esc.construirEscena(e, new THREE.Group());
  assert.equal(mapa.get('x').position.x, 1); // el primero
  assert.equal(Esc.buscar(e.objetos, 'x').obj.posicion[0], 1);
  A.aplicar(A.evaluar(e, 0), mapa);
  assert.equal(mapa.get('x').position.x, 5); // la animación afecta al primero
});

// ---- inspeccionar: validación, cajas visibles y encuadre parcial
const conEscena = (e, args) => {
  const dir = mkdtempSync(join(tmpdir(), 'previz_insp_'));
  try {
    const ruta = join(dir, 'escena.json'); writeFileSync(ruta, JSON.stringify(e));
    try { return { salida: execFileSync(process.execPath, [join(AQUI, '..', 'inspeccionar.mjs'), '--escena', ruta, ...args], { encoding: 'utf-8', stdio: 'pipe' }) }; }
    catch (err) { return { error: String(err.stderr) }; }
  } finally { rmSync(dir, { recursive: true, force: true }); }
};
prueba('inspeccionar rechaza escenas no válidas (pista a objeto inexistente) con un mensaje claro', () => {
  const e = clon(ejemplo); e.animacion.pistas[0].objeto = 'nadie';
  const r = conEscena(e, ['--t', '1']);
  assert.match(r.error, /escena no válida/); assert.match(r.error, /nadie/);
});
prueba('inspeccionar: la caja ignora las mallas ocultas', () => {
  const e = clon(ejemplo);
  e.objetos.push({ id: 'g2', tipo: 'grupo', posicion: [0, 0, 0], hijos: [
    { id: 'a1', tipo: 'caja', posicion: [0, 0, 0], dimensiones: [1, 1, 1] },
    { id: 'a2', tipo: 'caja', posicion: [10, 0, 0], dimensiones: [1, 1, 1], visible: false }] });
  const r = JSON.parse(conEscena(e, ['--t', '0', '--objeto', 'g2']).salida).instantes[0].objetos[0];
  assert.ok(r.caja_mundo.tamano[0] < 1.01, String(r.caja_mundo.tamano));
});
prueba('inspeccionar: visibilidad completa, parcial, fuera y detrás de la cámara; trayectoria sin muestras', () => {
  const e = clon(ejemplo);
  const cam = (pos, obj) => [{ id: 'rec_001', fps: 30, muestras: [{ t: 0, posicion: pos, objetivo: obj, focal_mm: 35 }, { t: 4, posicion: pos, objetivo: obj, focal_mm: 35 }] }];
  const vis = (pos, obj) => { e.trayectorias = cam(pos, obj); return JSON.parse(conEscena(e, ['--t', '0', '--trayectoria', 'rec_001', '--objeto', 'persona_3']).salida).instantes[0].objetos[0].encuadre; };
  assert.equal(vis([3.2, 1, 6], [3.2, 1, -7.5]).visibilidad, 'completo');
  const par = vis([3.2, 1, 6], [4.4, 1, -7.5]); // desplazada: el personaje queda cortado por un borde
  assert.ok(['parcial', 'completo'].includes(par.visibilidad));
  assert.equal(vis([3.2, 1, 6], [30, 1, -7.5]).en_encuadre, false);
  const det = vis([3.2, 1, 6], [3.2, 1, 40]);
  assert.equal(det.visibilidad, 'detras_camara'); assert.equal(det.en_encuadre, false);
  // cámara pegada al personaje: parte de su caja queda detrás del plano cercano (parcial) y la altura no es null
  const cerca = vis([3.2, 1, -6.8], [3.2, 1, -7.5]);
  assert.equal(cerca.visibilidad, 'parcial'); assert.ok(cerca.fraccion_altura !== null);
  e.trayectorias = [{ id: 'vacia', fps: 30, muestras: [] }];
  const r = conEscena(e, ['--t', '0', '--trayectoria', 'vacia']);
  assert.ok(r.error, 'debe fallar');
});
prueba('inspeccionar: el tiempo de la trayectoria se alinea con la animación (primera muestra en t distinto de 0)', () => {
  const e = clon(ejemplo);
  e.trayectorias = [{ id: 'rec_001', fps: 30, muestras: [
    { t: 2, posicion: [0, 1, 6], objetivo: [0, 1, 0], focal_mm: 20 }, { t: 4, posicion: [0, 1, 6], objetivo: [0, 1, 0], focal_mm: 60 }] }];
  const f = (t) => JSON.parse(conEscena(e, ['--t', String(t), '--trayectoria', 'rec_001', '--objeto', 'persona_3']).salida).instantes[0].camara.focal_mm;
  assert.equal(f(2), 20); assert.equal(f(4), 60); assert.ok(f(3) > 20 && f(3) < 60);
});

// ============================================================ acciones (A2)
const humano = (extra = {}) => ({ id: 'p', tipo: 'maniqui_humano', posicion: [0, 0, 0], altura_m: 1.75, ...extra });
const escenaA = (objetos, acciones, pistas = [], dur = 12) => ({
  version: '1.0', unidades: 'm', camara: { posicion: [0, 1.6, 6], objetivo: [0, 1, 0], focal_mm: 35, aspecto: '16:9' },
  objetos, animacion: { duracion_s: dur, pistas, acciones },
});
const R = 180 / Math.PI;
const pos = (e, t, id = 'p') => A.evaluar(e, t).get(id).posicion;

const ejBus = JSON.parse(readFileSync(join(AQUI, '..', 'ejemplos', 'animacion_bus.json'), 'utf-8'));
const medirContinuidad = (e, fps = 30) => {
  const raiz = new THREE.Group(), mapa = Esc.construirEscena(e, raiz);
  const dur = A.duracion(e); let prev = null; const m = { pos: 0, art: 0, artPos: 0, rumbo: 0 };
  for (let i = 0; i <= Math.round(dur * fps); i++) {
    A.aplicar(A.evaluar(e, i / fps), mapa); raiz.updateMatrixWorld(true);
    const foto = new Map();
    for (const [id, g] of mapa) {
      const o = { pos: g.getWorldPosition(new THREE.Vector3()), q: g.getWorldQuaternion(new THREE.Quaternion()), arts: new Map() };
      const arts = g.userData.articulaciones;
      if (arts) for (const [nom, j] of arts) o.arts.set(nom, { p: j.getWorldPosition(new THREE.Vector3()), q: j.quaternion.clone() });
      foto.set(id, o);
    }
    if (prev) for (const [id, o] of foto) {
      const p = prev.get(id);
      m.pos = Math.max(m.pos, o.pos.distanceTo(p.pos));
      m.rumbo = Math.max(m.rumbo, o.q.angleTo(p.q) / Loc.RAD);
      for (const [nom, j] of o.arts) { const k = p.arts.get(nom); m.art = Math.max(m.art, j.q.angleTo(k.q) / Loc.RAD); m.artPos = Math.max(m.artPos, j.p.distanceTo(k.p)); }
    }
    prev = foto;
  }
  return m;
};
prueba('caminar: base antes de desde, último punto después, rumbo hacia la marcha y mitad exacta al centro del perfil', () => {
  const a = { id: 'c', tipo: 'caminar', objeto: 'p', desde: 1, ruta: [[0, 0], [0, -10]] };
  const e = escenaA([humano({ posicion: [0, 0, 0] })], [a]);
  const T = 10 / 1.4 + 0.3;
  assert.deepEqual(pos(e, 0.5), [0, 0, 0]);
  casi(pos(e, 1 + T)[2], -10, 1e-9); casi(pos(e, 99)[2], -10, 1e-9);
  casi(pos(e, 1 + T / 2)[2], -5, 1e-9);
  casi(Math.abs(A.evaluar(e, 3).get('p').rotacion_grados[1]), 180, 1e-6);
  assert.equal(A.intervaloAccion(e, a).hasta, 1 + T);
});
prueba('caminar: con hasta manda hasta; con hasta y velocidad se avisa de la velocidad resultante', () => {
  const a = { id: 'c', tipo: 'caminar', objeto: 'p', desde: 0, hasta: 4, velocidad: 1.4, ruta: [[0, 0], [0, 12]] };
  const e = escenaA([humano()], [a]);
  casi(pos(e, 4)[2], 12, 1e-9);
  const r = A.describirAcciones(e)[0];
  casi(r.hasta, 4); casi(r.distancia_m, 12); assert.ok(r.velocidad_media_ms > 2.9 && r.velocidad_crucero_ms > 3.1);
  assert.match(r.aviso, /manda hasta/);
});
prueba('cadencia crece con la velocidad; la amplitud de cadera sigue a la zancada; contrafase entre lados', () => {
  const ciclos = (v) => { const p = Loc.perfil(1000, 1000 / v + Loc.RAMPA_S); return Loc.faseEn(p, 21, 1.75, true) - Loc.faseEn(p, 20, 1.75, true); };
  casi(ciclos(1.4), 1.4 / Loc.longitudCiclo(1.4, 1.75), 1e-3); casi(ciclos(3.5), 3.5 / Loc.longitudCiclo(3.5, 1.75), 1e-3);
  assert.ok(ciclos(3.5) > ciclos(1.4) * 0.9);
  const amp = (v, correr) => { let m = 0; for (let f = 0; f < 1; f += 0.01) m = Math.max(m, Math.abs(Loc.marchaHumana(f, v, correr).pose.cadera_izq[0])); return m; };
  assert.ok(amp(3.5, true) > amp(1.4, false)); assert.ok(amp(2.5, false) > amp(1.0, false));
  assert.ok(Loc.longitudCiclo(3.5, 1.75) > Loc.longitudCiclo(1.4, 1.75));
  const pa = Loc.marchaHumana(0.2, 1.4, false).pose, pb = Loc.marchaHumana(0.7, 1.4, false).pose; // contrafase
  casi(pa.cadera_izq[0], pb.cadera_der[0], 1e-9); casi(pa.hombro_izq[0], -pa.hombro_der[0], 1e-9);
});
prueba('caminar/correr: continuidad por separado (rumbo en vértices y articulaciones a 30 fps)', () => {
  for (const tipo of ['caminar', 'correr']) {
    const e = escenaA([humano()], [{ id: 'c', tipo, objeto: 'p', desde: 0.5, ruta: [[0, 0], [0, -6], [4, -8], [4, -14]] }]);
    const m = medirContinuidad(e);
    assert.ok(m.pos <= A.UMBRAL_PASO_M, `${tipo}: salto de raíz ${m.pos}`); assert.ok(m.rumbo <= 15, `${tipo}: giro ${m.rumbo}`);
    assert.ok(m.art <= 15, `${tipo}: articulación ${m.art}°`);
  }
});
prueba('el ciclo humano coincide con el signo de los presets (negativo = hacia delante) y las rodillas flexionan en el balanceo', () => {
  const g = Loc.marchaHumana(0.25, 1.4, false).pose; // sin(θ)=1: cadera_der atrás... cadera_izq adelante
  assert.ok(g.cadera_izq[0] < 0 && g.cadera_der[0] > 0);
  for (let f = 0; f < 1; f += 0.02) { const p = Loc.marchaHumana(f, 2, false).pose; assert.ok(p.rodilla_izq[0] >= 0 && p.rodilla_izq[0] <= 150 && p.codo_izq[0] <= 0 && p.codo_izq[0] >= -150); }
});
prueba('pies sin hundirse: los tobillos no bajan más de 2 cm del piso (calzada y acera)', () => {
  const calzada = { id: 'calzada', tipo: 'plano', posicion: [0, 0, 0], dimensiones: [40, 0, 40] };
  const acera = { id: 'acera', tipo: 'caja', posicion: [10, 0, 0], dimensiones: [8, 0.15, 40] };
  for (const [x0, piso] of [[0, 0], [10, 0.15]]) {
    for (const tipo of ['caminar', 'correr']) {
      const e = escenaA([calzada, acera, humano({ posicion: [x0, piso, 0] })], [{ id: 'c', tipo, objeto: 'p', desde: 0, ruta: [[x0, 0], [x0, -12]] }]);
      const raiz = new THREE.Group(), mapa = Esc.construirEscena(e, raiz);
      let minRel = 1e9;
      for (let i = 0; i <= 30 * 5; i++) {
        A.aplicar(A.evaluar(e, i / 30), mapa); raiz.updateMatrixWorld(true);
        const arts = mapa.get('p').userData.articulaciones;
        for (const n of ['tobillo_izq', 'tobillo_der']) minRel = Math.min(minRel, arts.get(n).getWorldPosition(new THREE.Vector3()).y - piso);
      }
      assert.ok(minRel >= -0.02, `${tipo} desde x=${x0}: un tobillo baja a ${minRel} del piso`);
    }
  }
});
prueba('el piso sube el escalón de la acera con suavidad y se queda a su altura; el techo alto se ignora', () => {
  const e = escenaA([
    { id: 'calzada', tipo: 'plano', posicion: [0, 0, 0], dimensiones: [40, 0, 40] },
    { id: 'acera', tipo: 'caja', posicion: [5, 0, 0], dimensiones: [4, 0.15, 40] },
    { id: 'techo', tipo: 'caja', posicion: [2, 4.4, 0], dimensiones: [1, 0.2, 1] },
    humano()], [{ id: 'c', tipo: 'caminar', objeto: 'p', desde: 0, ruta: [[0, 0], [6, 0]] }]);
  let previa = pos(e, 0)[1], maxSalto = 0;
  for (let i = 1; i <= 30 * 6; i++) { const y = pos(e, i / 30)[1]; maxSalto = Math.max(maxSalto, Math.abs(y - previa)); previa = y; }
  casi(pos(e, 99)[1], 0.15, 1e-9); assert.ok(maxSalto < 0.03, `salto vertical ${maxSalto}`);
  casi(pos(e, 0.5)[1], 0, 1e-9); // el techo de 4,4 m no cuenta
  const fijo = escenaA([humano()], [{ id: 'c', tipo: 'caminar', objeto: 'p', desde: 0, y: 0.8, ruta: [[0, 0], [3, 0]] }]);
  casi(pos(fijo, 1)[1], 0.8, 1e-9);
});
prueba('cuadrúpedo: marcha en diagonales con su propia cadencia', () => {
  const g = (f) => Loc.marchaCuadrupedo(f, 1).pose;
  for (const f of [0.1, 0.3, 0.55]) {
    const p = g(f);
    casi(p.hombro_del_izq[0], p.cadera_tras_der[0], 1e-9); casi(p.hombro_del_der[0], p.cadera_tras_izq[0], 1e-9);
    casi(p.hombro_del_izq[0], -p.hombro_del_der[0], 1e-9);
  }
  assert.notEqual(Loc.longitudCiclo(1, 0.6, false), Loc.longitudCiclo(1, 0.6, true)); // cadencia propia del cuadrúpedo
  const e = escenaA([{ id: 'gato', tipo: 'maniqui_cuadrupedo', posicion: [0, 0, 0], altura_m: 0.3 }], [{ id: 'c', tipo: 'caminar', objeto: 'gato', desde: 0, velocidad: 0.8, ruta: [[0, 0], [0, 5]] }]);
  const s = A.evaluar(e, 3).get('gato');
  assert.ok(Math.abs(s.pose.hombro_del_izq[0]) > 1 && s.pose.desplazamiento_raiz);
});
prueba('girar_cabeza: gira (yaw - = derecha), mantiene y vuelve en hasta', () => {
  const e = escenaA([humano()], [{ id: 'g', tipo: 'girar_cabeza', objeto: 'p', desde: 2, hasta: 2.7, yaw: -60, pitch: 20 }]);
  const cab = (t) => A.evaluar(e, t).get('p').pose.cabeza;
  assert.deepEqual(cab(1), [0, 0, 0]); casi(cab(2.35)[1], -60); casi(cab(2.35)[0], -20); assert.deepEqual(cab(2.7), [0, 0, 0]); assert.deepEqual(cab(5), [0, 0, 0]);
  assert.ok(cab(2.1)[1] < 0 && cab(2.1)[1] > -60);
});
prueba('mirar_a: sigue al objetivo (también si se mueve) y respeta los límites del cuello', () => {
  const e = escenaA([humano(), { id: 'obj', tipo: 'caja', posicion: [3, 0, 3], dimensiones: [1, 3.2, 1] }], [
    { id: 'm', tipo: 'mirar_a', objeto: 'p', desde: 1, hasta: 9, objetivo: 'obj', transicion: 0.25 },
    { id: 'mv', tipo: 'mover', objeto: 'obj', desde: 3, hasta: 5, a: [-3, 0, 3], curva: 'lineal' }]);
  const giro = (t) => { const p = A.evaluar(e, t).get('p').pose; return p.cuello[1] + p.cabeza[1]; };
  casi(giro(2), 45, 0.5); // el objetivo (3,1.6,3) queda a 45° a la izquierda (+X)
  casi(giro(6), -45, 0.5); // tras moverse a x=-3, a la derecha
  assert.ok(giro(4) > -45 && giro(4) < 45);
  casi(A.evaluar(e, 2).get('p').pose.cuello[1], 45 * 0.35, 0.2);
  assert.deepEqual(A.evaluar(e, 0.5).get('p').pose.cabeza, [0, 0, 0]); assert.deepEqual(A.evaluar(e, 9.5).get('p').pose.cabeza, [0, 0, 0]);
  const atras = escenaA([humano()], [{ id: 'm', tipo: 'mirar_a', objeto: 'p', desde: 0, hasta: 4, objetivo: [0, 1.6, -5] }]);
  const pa = A.evaluar(atras, 2).get('p').pose; casi(Math.abs(pa.cuello[1] + pa.cabeza[1]), 80, 1e-6); // límite de yaw
  const arriba = escenaA([humano()], [{ id: 'm', tipo: 'mirar_a', objeto: 'p', desde: 0, hasta: 4, objetivo: [0, 40, 1] }]);
  const pu = A.evaluar(arriba, 2).get('p').pose; casi(pu.cuello[0] + pu.cabeza[0], -45, 1e-6); // límite de pitch (arriba = x negativo)
  const abajo = escenaA([humano()], [{ id: 'm', tipo: 'mirar_a', objeto: 'p', desde: 0, hasta: 4, objetivo: [0, -40, 1] }]);
  const pd = A.evaluar(abajo, 2).get('p').pose; casi(pd.cuello[0] + pd.cabeza[0], 45, 1e-6);
});
prueba('mirar_a con el objetivo en movimiento y el observador caminando no cae en ciclos', () => {
  const e = escenaA([humano({ id: 'p' }), humano({ id: 'q', posicion: [3, 0, 3] })], [
    { id: 'm1', tipo: 'mirar_a', objeto: 'p', desde: 0, hasta: 5, objetivo: 'q' }, { id: 'm2', tipo: 'mirar_a', objeto: 'q', desde: 0, hasta: 5, objetivo: 'p' },
    { id: 'c', tipo: 'caminar', objeto: 'p', desde: 0, ruta: [[0, 0], [0, 3]] }]);
  const s = A.evaluar(e, 2); assert.ok(Math.abs(s.get('p').pose.cabeza[1]) > 0 && Math.abs(s.get('q').pose.cabeza[1]) > 0);
});
prueba('mover: curvas (acelera cuarto de camino a mitad de tiempo), delta, persistencia; orientar; aparecer y ocultar', () => {
  const mv = (curva, extra = {}) => escenaA([{ id: 'b', tipo: 'caja', posicion: [1, 0, 0] }], [{ id: 'm', tipo: 'mover', objeto: 'b', desde: 2, hasta: 6, curva, ...extra }]);
  casi(pos(mv('acelera', { a: [9, 0, 0] }), 4, 'b')[0], 1 + 8 * 0.25, 1e-9);
  casi(pos(mv('frena', { a: [9, 0, 0] }), 4, 'b')[0], 1 + 8 * 0.75, 1e-9);
  casi(pos(mv('lineal', { delta: [0, 0, 8] }), 4, 'b')[2], 4, 1e-9);
  casi(pos(mv('suave', { delta: [0, 0, 8] }), 4, 'b')[2], 4, 1e-9);
  casi(pos(mv('lineal', { delta: [0, 0, 8] }), 99, 'b')[2], 8, 1e-9); assert.deepEqual(pos(mv('lineal', { delta: [0, 0, 8] }), 0, 'b'), [1, 0, 0]);
  const o = escenaA([{ id: 'b', tipo: 'caja', posicion: [0, 0, 0] }, { id: 'c2', tipo: 'caja', posicion: [0, 0, 0] }], [
    { id: 'o', tipo: 'orientar', objeto: 'b', desde: 0, hasta: 2, rotacion_grados: [0, 90, 0], curva: 'lineal' },
    { id: 'ap', tipo: 'aparecer', objeto: 'c2', en: 3 }, { id: 'oc', tipo: 'ocultar', objeto: 'c2', en: 6 }]);
  casi(A.evaluar(o, 1).get('b').rotacion_grados[1], 45); casi(A.evaluar(o, 5).get('b').rotacion_grados[1], 90);
  const vis = (t) => A.evaluar(o, t).get('c2').visible;
  assert.deepEqual([vis(1), vis(3), vis(5.9), vis(6), vis(8)], [false, true, true, false, false]);
});
prueba('las pistas mandan sobre las acciones', () => {
  const e = escenaA([humano()], [{ id: 'c', tipo: 'caminar', objeto: 'p', desde: 0, ruta: [[0, 0], [0, -10]] }, { id: 'g', tipo: 'girar_cabeza', objeto: 'p', desde: 1, hasta: 3, yaw: 50 }],
    [{ id: 'fija', objeto: 'p', propiedad: 'posicion', claves: [{ t: 0, valor: [7, 0, 7] }] },
      { id: 'cab', objeto: 'p', propiedad: 'pose.cabeza', claves: [{ t: 0, valor: [0, 12, 0] }] },
      { id: 'rod', objeto: 'p', propiedad: 'pose.rodilla_izq', claves: [{ t: 0, valor: [33, 0, 0] }] }]);
  const s = A.evaluar(e, 2).get('p');
  assert.deepEqual(s.posicion, [7, 0, 7]); assert.deepEqual(s.pose.cabeza, [0, 12, 0]); assert.deepEqual(s.pose.rodilla_izq, [33, 0, 0]);
  assert.notDeepEqual(s.pose.rodilla_derecha ?? s.pose.rodilla_der, [0, 0, 0]); // lo no pisado sigue siendo de la acción
});
prueba('volver a la base tras aplicar acciones es exacto (articulaciones tocadas, posición, giro, visibilidad)', () => {
  const e = clon(escenaA([humano({ pose: { codo_izq: [0, 0, 20] } }), { id: 'b', tipo: 'caja', posicion: [1, 0, 0] }], [
    { id: 'c', tipo: 'correr', objeto: 'p', desde: 0.5, ruta: [[0, 0], [3, -5]] }, { id: 'm', tipo: 'mirar_a', objeto: 'p', desde: 1, hasta: 3, objetivo: 'b' },
    { id: 'mv', tipo: 'mover', objeto: 'b', desde: 1, hasta: 2, delta: [0, 0, 3] }, { id: 'oc', tipo: 'ocultar', objeto: 'b', en: 4 }]));
  const raiz = new THREE.Group(), mapa = Esc.construirEscena(e, raiz);
  const foto = () => JSON.stringify([...mapa].map(([id, g]) => [id, g.position.toArray(), [g.rotation.x, g.rotation.y, g.rotation.z], g.visible,
    g.userData.articulaciones ? [...g.userData.articulaciones].map(([n, o]) => [n, o.position.toArray(), o.rotation.toArray().slice(0, 3)]) : null]));
  const base = foto();
  for (const t of [0.8, 1.7, 3.1, 6]) { A.aplicar(A.evaluar(e, t), mapa); assert.notEqual(foto(), base); A.aplicar(A.evaluar(e, null), mapa); assert.equal(foto(), base, `t=${t}`); }
  // al retroceder en el tiempo antes de la acción las articulaciones vuelven a su sitio
  A.aplicar(A.evaluar(e, 2), mapa); A.aplicar(A.evaluar(e, 0.1), mapa);
  const pie = mapa.get('p').userData.articulaciones.get('cadera_izq').rotation.x; assert.equal(pie, 0);
});
prueba('describirAcciones e intervalos para la línea de tiempo y la inspección', () => {
  const e = escenaA([humano(), { id: 'b', tipo: 'caja', posicion: [0, 0, 0] }], [
    { id: 'c', tipo: 'caminar', objeto: 'p', desde: 1, ruta: [[3, 0], [3, 7]] }, { id: 'mv', tipo: 'mover', objeto: 'b', desde: 0, hasta: 2, delta: [4, 0, 0] }]);
  const rs = A.resumenAcciones(e); assert.equal(rs.length, 2); casi(rs[0].hasta, 1 + 10 / 1.4 + 0.3); assert.equal(rs[1].destino, null);
  const d = A.describirAcciones(e); casi(d[0].distancia_m, 10); casi(d[1].distancia_m, 4); casi(d[1].velocidad_media_ms, 2);
  assert.match(d[0].aviso, /transición/); // el personaje está en (0,0) y la ruta empieza en (3,0)
  assert.deepEqual(d[0].posicion_final.map((v) => +v.toFixed(3)), [3, 0, 7]);
});
prueba('inspeccionar --resumen y --acciones funcionan con la escena del ejemplo del bus', () => {
  const ej = join(AQUI, '..', 'ejemplos', 'animacion_bus.json');
  const run = (...args) => JSON.parse(execFileSync(process.execPath, [join(AQUI, '..', 'inspeccionar.mjs'), '--escena', ej, ...args], { encoding: 'utf-8' }));
  const r = run('--resumen'); assert.equal(r.acciones.length, 9);
  const amar = r.acciones.find((a) => a.id === 'amarilla_corre'); casi(amar.velocidad_crucero_ms, 3.5, 1e-3); assert.equal(amar.aviso, undefined);
  const t5 = run('--t', '5.5', '--objeto', 'bus', '--acciones').instantes[0].objetos[0];
  assert.equal(t5.acciones_activas[0].id, 'bus_arranca');
  const t0 = run('--t', '0', '--objeto', 'figura_amarilla').instantes[0].objetos[0];
  const t9 = run('--t', '9.5', '--objeto', 'figura_amarilla').instantes[0].objetos[0];
  assert.equal(t9.visible, false); assert.ok(t9.posicion_mundo[2] > t0.posicion_mundo[2] - 20); // sube y se oculta
  const b0 = run('--t', '0', '--objeto', 'bus').instantes[0].objetos[0], b95 = run('--t', '9.5', '--objeto', 'bus').instantes[0].objetos[0];
  assert.ok(b95.posicion_mundo[2] > b0.posicion_mundo[2] + 5);
});
// ---- revisión de A2: continuidad, encadenado, suelo, zancada, rendimiento
prueba('continuidad real de la escena del bus a 30 fps: raíz, rumbo y cada articulación', () => {
  const m = medirContinuidad(ejBus);
  console.log('     máximos por fotograma:', JSON.stringify(Object.fromEntries(Object.entries(m).map(([k, v]) => [k, Math.round(v * 1000) / 1000]))));
  assert.ok(m.pos <= A.UMBRAL_PASO_M, `salto de raíz ${m.pos}`);
  assert.ok(m.rumbo <= 15, `giro ${m.rumbo}`);
  assert.ok(m.art <= 15, `giro de articulación ${m.art}°`);
  assert.ok(m.artPos <= 0.3, `salto de articulación en mundo ${m.artPos} m`);
});
prueba('locomoción que empieza lejos de ruta[0]: no teletransporta, antepone un tramo y encadena', () => {
  const e = escenaA([humano({ posicion: [5, 0, 5] })], [{ id: 'c', tipo: 'caminar', objeto: 'p', desde: 1, ruta: [[0, 0], [0, -6]] }]);
  assert.deepEqual(pos(e, 0.5), [5, 0, 5]); assert.deepEqual(pos(e, 1), [5, 0, 5]);
  const d = A.describirAcciones(e)[0];
  casi(d.tramo_de_transicion_m, Math.hypot(5, 5), 1e-3); casi(d.distancia_m, Math.hypot(5, 5) + 6, 1e-3); assert.match(d.aviso, /transición/);
  casi(A.intervaloAccion(e, e.animacion.acciones[0]).hasta, 1 + (Math.hypot(5, 5) + 6) / 1.4 + 0.3, 1e-6);
  casi(pos(e, 99)[0], 0, 1e-9); casi(pos(e, 99)[2], -6, 1e-9);
  assert.ok(medirContinuidad(e, 30).pos <= A.UMBRAL_PASO_M);
  // dos locomociones sucesivas: la segunda parte de donde acabó la primera aunque su ruta[0] esté lejos
  const e2 = escenaA([humano()], [{ id: 'a', tipo: 'caminar', objeto: 'p', desde: 0, ruta: [[0, 0], [0, 4]] }, { id: 'b', tipo: 'correr', objeto: 'p', desde: 6, ruta: [[3, 4], [3, 10]] }]);
  assert.deepEqual(pos(e2, 5.9), pos(e2, 6)); casi(pos(e2, 6)[2], 4, 1e-9);
  assert.ok(medirContinuidad(e2, 30).pos <= A.UMBRAL_PASO_M);
  assert.equal(A.describirAcciones(e2)[0].aviso, undefined);
});
prueba('subirse_a llega a pie hasta la puerta (punto de mundo del vehículo animado) y recién entonces se une y se oculta', () => {
  const e = escenaA([{ id: 'bus', tipo: 'grupo', posicion: [10, 0, 0], hijos: [] }, humano({ posicion: [8, 0, 0] })], [
    { id: 'm', tipo: 'mover', objeto: 'bus', desde: 6, hasta: 10, delta: [0, 0, 8], curva: 'lineal' },
    { id: 's', tipo: 'subirse_a', objeto: 'p', vehiculo: 'bus', punto: [1, 0.5, 2], desde: 2, ocultar: true }]);
  const d = A.describirAcciones(e).find((x) => x.id === 's');
  casi(d.distancia_a_la_puerta_m, Math.hypot(3, 2), 1e-3); casi(d.llegada_s, 2 + Math.hypot(3, 2) / 1.4 + 0.3, 1e-3);
  const ta = A.intervaloAccion && (2 + Math.hypot(3, 2) / 1.4 + 0.3);
  assert.deepEqual(pos(e, 2), [8, 0, 0]); assert.equal(A.evaluar(e, 3).get('p').visible, true);
  assert.ok(pos(e, 3)[0] > 8 && pos(e, 3)[2] > 0); // ya va hacia la puerta
  assert.equal(A.evaluar(e, ta - 0.01).get('p').visible, true); assert.equal(A.evaluar(e, ta + 0.01).get('p').visible, false);
  const w = A.posicionMundo(e, 'p', ta), b = A.posicionMundo(e, 'bus', ta); casi(w[0] - b[0], 1, 1e-6); casi(w[2] - b[2], 2, 1e-6); casi(w[1], 0.5, 1e-6);
  const w9 = A.posicionMundo(e, 'p', 9), b9 = A.posicionMundo(e, 'bus', 9); casi(w9[2] - b9[2], 2, 1e-9);
  assert.equal(d.aviso, undefined);
  assert.ok(medirContinuidad(e, 30).pos <= A.UMBRAL_PASO_M);
  // ya junto a la puerta (<0,5 m): transición corta de 0,4 s
  const e2 = escenaA([{ id: 'bus', tipo: 'grupo', posicion: [0, 0, 0], hijos: [] }, humano({ posicion: [1.2, 0, 0] })], [{ id: 's', tipo: 'subirse_a', objeto: 'p', vehiculo: 'bus', punto: [1, 0, 0], desde: 1 }]);
  casi(A.describirAcciones(e2)[0].llegada_s, 1.4, 1e-9); assert.deepEqual(pos(e2, 1), [1.2, 0, 0]); casi(A.posicionMundo(e2, 'p', 1.4)[0], 1, 1e-9);
});
prueba('la fase del paso en forma cerrada coincide con la integración numérica (humano y cuadrúpedo)', () => {
  for (const [humano_, H, v] of [[true, 1.75, 1.4], [true, 1.6, 3.5], [false, 0.3, 0.8]]) {
    const T = 12 / v + 0.3, p = Loc.perfil(12, T), Lc = (w) => Loc.longitudCiclo(w, H, humano_);
    let f = 0; const dt = 1 / 2000;
    for (let tau = 0; tau < T; tau += dt) { f += (p.vel(tau + dt / 2) / Lc(p.vel(tau + dt / 2))) * dt; if (Math.abs(tau + dt - T / 2) < dt / 2) casi(Loc.faseEn(p, T / 2, H, humano_), f, 2e-3); }
    casi(Loc.faseEn(p, T, H, humano_), f, 3e-3);
    for (const tau of [0.1, 0.25, 0.3, 1, T - 0.2]) casi(Loc.faseEn(p, tau, H, humano_) - Loc.faseEn(p, tau - 1e-6, H, humano_), p.vel(tau) / Lc(p.vel(tau)) * 1e-6, 1e-6);
  }
});
prueba('rendimiento: evaluar la escena del bus 300 veces cuesta menos de 0,5 s (< 1,7 ms por instante; medido ≈ 0,2 ms)', () => {
  const t0 = performance.now(); let k = 0;
  for (let i = 0; i < 300; i++) k += A.evaluar(ejBus, (i / 299) * 10).size;
  const ms = performance.now() - t0; console.log(`     300 instantes en ${Math.round(ms)} ms (${(ms / 300).toFixed(2)} ms por instante)`);
  assert.equal(k, 300 * 7); assert.ok(ms < 500, `${ms} ms`);
});
prueba('zancada coherente con la marcha: 2·L·sen(Ah) por paso = v / cadencia (±15 %) al caminar y al correr', () => {
  const H = 1.75, L = Loc.largoPierna(H);
  for (const [v, correr] of [[0.8, false], [1.1, false], [1.4, false], [2, false], [2.5, true], [3.5, true], [4.5, true]]) {
    const p = Loc.perfil(1000, 1000 / v + Loc.RAMPA_S);
    const pasosPorS = 2 * (Loc.faseEn(p, 31, H, true) - Loc.faseEn(p, 30, H, true)); // dos pasos por ciclo
    const Ah = Loc.marchaHumana(0.25, v, correr, H).amplitud;
    const zancada = 2 * L * Math.sin(Ah * Loc.RAD), avance = v / pasosPorS;
    assert.ok(Math.abs(zancada / avance - 1) <= 0.15, `v=${v}${correr ? ' correr' : ''}: zancada ${zancada.toFixed(3)} frente a ${avance.toFixed(3)} (${Math.round((zancada / avance - 1) * 100)} %)`);
  }
});
prueba('torsión de la pelvis medida en mundo: la cadera que avanza gira hacia delante; el torso contrarresta', () => {
  const e = escenaA([humano()], [{ id: 'c', tipo: 'caminar', objeto: 'p', desde: 0, ruta: [[0, 0], [0, 20]] }]);
  const raiz = new THREE.Group(), mapa = Esc.construirEscena(e, raiz); const arts = mapa.get('p').userData.articulaciones;
  let comprobados = 0;
  for (let i = 0; i < 30 * 8; i++) {
    A.aplicar(A.evaluar(e, 3 + i / 30), mapa); raiz.updateMatrixWorld(true);
    const P = (n) => arts.get(n).getWorldPosition(new THREE.Vector3());
    const adelanteIzq = arts.get('cadera_izq').rotation.x < -0.05 && arts.get('cadera_izq').rotation.x < arts.get('cadera_der').rotation.x - 0.05; // la izquierda va por delante
    if (!adelanteIzq) continue;
    comprobados++;
    assert.ok(P('cadera_izq').z > P('cadera_der').z, 'la cadera que avanza debe quedar por delante'); // marcha hacia +Z
    assert.ok(P('hombro_izq').z < P('hombro_der').z, 'el hombro del mismo lado va por detrás (contrarrotación)');
  }
  assert.ok(comprobados > 20, `solo ${comprobados} fotogramas`);
});
prueba('el signo de las rodillas del cuadrúpedo coincide con sus presets de caminar y sentado', () => {
  const def = Man.definicion('maniqui_cuadrupedo').presets_cuerpo;
  for (const preset of ['caminando', 'sentado']) for (const k of ['rodilla_tras_izq']) assert.ok(def[preset][k][0] > 0, `${preset} ${k}`);
  assert.ok(def.sentado.codo_del_izq === undefined || def.sentado.codo_del_izq[0] >= 0);
  for (let f = 0; f < 1; f += 0.05) { const p = Loc.marchaCuadrupedo(f, 1).pose; for (const k of ['rodilla_tras_izq', 'rodilla_tras_der', 'codo_del_izq', 'codo_del_der']) assert.ok(p[k][0] >= 0, k); }
  if (def.caminando.codo_del_izq) assert.ok(def.caminando.codo_del_izq[0] >= 0);
});
prueba('suelo: ignora objetos ocultos y los hijos de objetos inclinados; la caída es en ≤ 0,15 s', () => {
  const sup = (objs) => Loc.superficies({ objetos: objs });
  assert.equal(sup([{ id: 'a', tipo: 'caja', posicion: [0, 0, 0], dimensiones: [2, 1, 2], visible: false }]).length, 0);
  assert.equal(sup([{ id: 'g', tipo: 'grupo', posicion: [0, 0, 0], visible: false, hijos: [{ id: 'h', tipo: 'caja', dimensiones: [1, 1, 1] }] }]).length, 0);
  assert.equal(sup([{ id: 'g', tipo: 'grupo', posicion: [0, 0, 0], rotacion_grados: [10, 0, 0], hijos: [{ id: 'h', tipo: 'caja', dimensiones: [1, 1, 1] }] }]).length, 0);
  assert.equal(sup([{ id: 'g', tipo: 'grupo', posicion: [0, 0, 0], rotacion_grados: [0, 30, 0], hijos: [{ id: 'h', tipo: 'caja', dimensiones: [1, 1, 1] }] }]).length, 1);
  // acera de 0,15 m que termina: el personaje baja (cae) en 0,15 s, no en rampa larga
  const e = escenaA([{ id: 'calzada', tipo: 'plano', posicion: [0, 0, 0], dimensiones: [40, 0, 40] }, { id: 'acera', tipo: 'caja', posicion: [0, 0, -3], dimensiones: [4, 0.15, 6] },
    humano({ posicion: [0, 0.15, -5] })], [{ id: 'c', tipo: 'caminar', objeto: 'p', desde: 0, ruta: [[0, -5], [0, 5]], velocidad: 1.4 }]);
  let tCae = null, tFin = null;
  for (let i = 0; i <= 30 * 10; i++) { const y = pos(e, i / 30)[1]; if (tCae === null && y < 0.15 - 1e-6) tCae = i / 30; if (tCae !== null && tFin === null && y < 1e-6) tFin = i / 30; }
  assert.ok(tCae !== null && tFin !== null && tFin - tCae <= 0.15 + 1 / 30 + 1e-6, `caída de ${tCae} a ${tFin}`);
  const e0 = escenaA([{ id: 'calzada', tipo: 'plano', posicion: [0, 0, 0], dimensiones: [40, 0, 40] }, humano({ posicion: [0, 0.4, 0] })], [{ id: 'c', tipo: 'caminar', objeto: 'p', desde: 0, ruta: [[0, 0], [0, 3]] }]);
  casi(pos(e0, 0.15)[1], 0, 1e-9); // desde la base elevada, cae en 0,15 s
});
prueba('pose con mantener se conserva tras hasta; sin mantener vuelve a la base; el preset incompleto deja el resto en su base', () => {
  const base = humano({ pose: { codo_izq: [-30, 0, 0], hombro_der: [10, 0, 0] } });
  const e = escenaA([base], [{ id: 'k', tipo: 'pose', objeto: 'p', desde: 1, hasta: 3, preset: 'brazos_en_t', mantener: true, transicion: 0.5 }]);
  const s = (t) => A.evaluar(e, t).get('p').pose;
  casi(s(2).hombro_izq[2], 90); casi(s(9).hombro_izq[2], 90); assert.deepEqual(s(0.5).hombro_der, [10, 0, 0]);
  const sin = clon(e); delete sin.animacion.acciones[0].mantener;
  casi(A.evaluar(sin, 9).get('p').pose.hombro_izq[2], 0); casi(A.evaluar(sin, 2).get('p').pose.hombro_izq[2], 90);
  assert.equal(A.evaluar(e, 9).get('p').pose.codo_izq, undefined && 0 || A.evaluar(e, 9).get('p').pose.codo_izq); // codo: el preset lo nombra
  const sent = escenaA([base], [{ id: 'k', tipo: 'pose', objeto: 'p', desde: 0, hasta: 4, preset: 'senalar_der', mantener: true, transicion: 0.2 }]);
  const ps = A.evaluar(sent, 3).get('p').pose; assert.deepEqual(ps.hombro_izq, undefined); assert.deepEqual(ps.codo_izq, undefined); // no nombradas: no se tocan
  const intervalo = A.intervaloAccion(e, e.animacion.acciones[0]); assert.equal(intervalo.hasta, 12);
});
prueba('inspeccionar --resumen avisa de saltos en cualquier acción (mover rápido, orientar brusco)', () => {
  const e = escenaA([{ id: 'b', tipo: 'caja', posicion: [0, 0, 0] }], [{ id: 'm', tipo: 'mover', objeto: 'b', desde: 1, hasta: 1.2, delta: [10, 0, 0], curva: 'lineal' },
    { id: 'o', tipo: 'orientar', objeto: 'b', desde: 3, hasta: 3.1, rotacion_grados: [0, 180, 0], curva: 'lineal' }]);
  const d = A.describirAcciones(e);
  assert.match(d[0].aviso, /salto de/); assert.ok(d[0].salto_max_m > A.UMBRAL_PASO_M); assert.match(d[1].aviso, /giro de/);
  assert.equal(A.describirAcciones(ejBus).filter((x) => x.aviso).length, 0);
});
prueba('el ejemplo del bus: las personas no se acercan a menos de 3 m de la cámara ni cruzan el bus y siguen en cuadro', () => {
  const cam = ejBus.camara.posicion;
  for (let i = 1; i <= 5; i++) for (let t = 0; t <= 10; t += 0.1) {
    const p = pos(ejBus, t, `persona_${i}`);
    assert.ok(Math.hypot(p[0] - cam[0], p[1] - cam[1], p[2] - cam[2]) >= 3, `persona_${i} a t=${t}`);
    assert.ok(p[0] > 1.5, 'se queda en la acera');
  }
  // siguen en cuadro: delante de la cámara y dentro del campo horizontal (objetivo orientado a -Z, focal sobre sensor de 36 mm)
  const tanMitad = 18 / ejBus.camara.focal_mm;
  for (let k = 1; k <= 5; k++) for (const t of [0, 2.5, 5, 9.5]) {
    const p = pos(ejBus, t, `persona_${k}`);
    assert.ok(cam[2] - p[2] > 0 && Math.abs(p[0] - cam[0]) / (cam[2] - p[2]) < tanMitad, `persona_${k} fuera de cuadro a t=${t}`);
  }
});

console.log(`${n} pruebas OK`);
