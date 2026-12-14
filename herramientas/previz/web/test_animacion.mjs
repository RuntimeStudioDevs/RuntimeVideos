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
console.log(`${n} pruebas OK`);
