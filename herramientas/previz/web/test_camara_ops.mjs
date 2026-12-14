// Pruebas de camara_ops (edición de cámara). Ejecutar: node web/test_camara_ops.mjs
import '../resolver_three.mjs';
import assert from 'node:assert/strict';
import { readFileSync, writeFileSync, mkdtempSync, rmSync, mkdirSync, readdirSync, statSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { execFileSync, spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const AQUI = dirname(fileURLToPath(import.meta.url));
const PREVIZ = join(AQUI, '..');
const L = await import('../camara_lib.mjs');
const Ops = await import('../camara_ops.mjs');
const Grab = await import('./grabacion.js');

const casi = (a, b, eps = 1e-9, msg) => assert.ok(Math.abs(a - b) <= eps, msg || `${a} no es ${b} (±${eps})`);
let n = 0;
const prueba = (nombre, f) => { f(); n++; console.log('OK  ' + nombre); };
const clon = (o) => JSON.parse(JSON.stringify(o));

const base = JSON.parse(readFileSync(join(PREVIZ, 'ejemplos', 'animacion_bus.json'), 'utf-8'));
// Trayectoria de prueba: 10 s a 30 muestras/s, con temblor (para suavizar) y una panorámica lenta.
const ruido = (i) => Math.sin(i * 12.9898) * 0.5 + Math.sin(i * 78.233) * 0.5; // determinista
const muestras = [];
for (let i = 0; i <= 300; i++) {
  const t = i / 30;
  muestras.push({ t: Math.round(t * 1e4) / 1e4, posicion: [Math.round((2.6 + 0.3 * Math.sin(t) + 0.02 * ruido(i)) * 1e4) / 1e4, 1.6, 6],
    objetivo: [Math.round((-1 + 0.05 * ruido(i + 7)) * 1e4) / 1e4, 1, -9], focal_mm: 20 });
}
base.trayectorias = [{ id: 'rec_001', fps: 30, muestras }];
const escena = base;
const ctx = L.crearContexto(escena);
const tray = escena.trayectorias[0];
const antes = JSON.stringify(escena);
const op = (nombre, opciones) => L.nuevaVersion(ctx, escena, 'rec_001', nombre, opciones);
const en = (v, t) => Grab.interpolar(v, t - v.muestras[0].t);

prueba('ids de versión: rec_001_v2, y desde una versión el siguiente libre', () => {
  assert.equal(L.idVersion([{ id: 'rec_001' }], 'rec_001'), 'rec_001_v2');
  assert.equal(L.idVersion([{ id: 'rec_001' }, { id: 'rec_001_v2' }], 'rec_001'), 'rec_001_v3');
  assert.equal(L.idVersion([{ id: 'rec_001' }, { id: 'rec_001_v2' }], 'rec_001_v2'), 'rec_001_v3');
  assert.equal(L.idVersion([{ id: 'rec_001' }, { id: 'rec_001_v3' }], 'rec_001'), 'rec_001_v4'); // nunca reutiliza un número con historia
  assert.equal(L.idVersion([{ id: 'rec_001_v2', origen: 'rec_001' }], 'rec_001_v2'), 'rec_001_v3'); // original borrado
  assert.equal(L.idVersion([{ id: 'rec_001_v2', origen: 'rec_001' }], 'rec_001'), 'rec_001_v3'); // v2 ya tuvo origen rec_001
  assert.equal(L.idVersion([{ id: 'rec_001_v5', origen: 'rec_001_v4' }], 'rec_001'), 'rec_001_v6'); // v4 fue origen de la v5
  assert.equal(L.idVersion([{ id: 'rec_001' }, { id: 'rec_0010_v7' }], 'rec_001'), 'rec_001_v2'); // otras familias no cuentan
  const v = op('suavizar', { intensidad: 0.5, desde: 2, hasta: 4 });
  assert.equal(v.id, 'rec_001_v2'); assert.equal(v.origen, 'rec_001'); assert.equal(v.operacion.tipo, 'suavizar'); assert.equal(v.operacion.desde, 2);
  assert.equal(JSON.stringify(escena), antes, 'la escena de partida no se toca');
});
prueba('fuera del tramo las muestras son idénticas y en los bordes no hay saltos (todas las operaciones con mezcla)', () => {
  const casos = [['suavizar', { intensidad: 0.8 }], ['enfocar', { objeto: 'persona_3' }], ['enfocar', { objeto: 'persona_3', altura_frac: 0.3 }], ['reencuadrar', { focal_mult: 2, desplazar: [0.5, 0, 0], girar: [10, 0] }]];
  for (const [nombre, o] of casos) {
    const v = op(nombre, { desde: 5, hasta: 7, ...o });
    const fuera = (m) => m.t < 5 - 1e-9 || m.t > 7 + 1e-9;
    assert.deepEqual(v.muestras.filter(fuera), tray.muestras.filter(fuera), `${nombre}: fuera del tramo`);
    for (const t of [5, 7]) { const a = en(v, t), b = en(tray, t); for (let k = 0; k < 3; k++) { casi(a.posicion[k], b.posicion[k], 2e-4); casi(a.objetivo[k], b.objetivo[k], 2e-4); } casi(a.focal_mm, b.focal_mm, 2e-4); }
    // continuidad: el salto entre muestras vecinas dentro del tramo es parecido al de la original (nada de escalones en los bordes)
    const giro = (t) => { const a = en(v, t), b = en(v, t + 1 / 30); const da = a.objetivo.map((x, k) => x - a.posicion[k]), db = b.objetivo.map((x, k) => x - b.posicion[k]); return Math.acos(Math.min(1, (da[0] * db[0] + da[1] * db[1] + da[2] * db[2]) / (Math.hypot(...da) * Math.hypot(...db)))) * 180 / Math.PI; };
    for (const t of [4.9, 5, 6.97, 7.0]) assert.ok(giro(t) < 1, `${nombre} t=${t}: ${giro(t)}°`); // arranque y llegada suaves
    for (let t = 4.5; t < 7.5; t += 1 / 30) assert.ok(giro(t) < 8, `${nombre} t=${t.toFixed(2)}: ${giro(t)}°`);
  }
  assert.equal(JSON.stringify(escena), antes);
});
prueba('tramo que toca el inicio o el final de la toma: sin transición en ese borde (suavizar toda la toma suaviza los extremos); un tramo interior sigue mezclando', () => {
  const acelMax = (m, d, h) => { let mx = 0; for (let i = 1; i < m.length - 1; i++) if (m[i].t >= d && m[i].t <= h) { const dt = m[i + 1].t - m[i].t; for (const k of ['posicion', 'objetivo']) for (let j = 0; j < 3; j++) mx = Math.max(mx, Math.abs(m[i + 1][k][j] - 2 * m[i][k][j] + m[i - 1][k][j]) / (dt * dt)); } return mx; };
  const todo = op('suavizar', { intensidad: 0.8 });
  const centro = acelMax(todo.muestras, 4, 6);
  assert.ok(acelMax(todo.muestras, 0, 1) < centro * 3 + 0.5, `inicio ${acelMax(todo.muestras, 0, 1)} frente a centro ${centro}`);
  assert.ok(acelMax(todo.muestras, 9, 10) < centro * 3 + 0.5, `final ${acelMax(todo.muestras, 9, 10)}`);
  assert.ok(acelMax(todo.muestras, 0, 1) < acelMax(tray.muestras, 0, 1) * 0.3, 'el primer segundo sigue con el temblor original');
  assert.ok(acelMax(todo.muestras, 9, 10) < acelMax(tray.muestras, 9, 10) * 0.3, 'el último segundo sigue con el temblor original');
  // un tramo interior mezcla como antes: en el borde el valor coincide con el original
  const interior = op('suavizar', { intensidad: 0.8, desde: 2, hasta: 8 });
  for (const t of [2, 8]) casi(en(interior, t).objetivo[0], en(tray, t).objetivo[0], 2e-4);
  // un tramo que solo toca el inicio: el borde de 0 s lleva el efecto completo, el de 5 s mezcla
  const ini = op('suavizar', { intensidad: 0.8, desde: 0, hasta: 5 });
  assert.ok(Math.abs(en(ini, 0).objetivo[0] - en(tray, 0).objetivo[0]) > 1e-4 || Math.abs(en(ini, 0).posicion[0] - en(tray, 0).posicion[0]) > 1e-4, 'en t=0 debe haber efecto');
  casi(en(ini, 5).objetivo[0], en(tray, 5).objetivo[0], 2e-4);
  // enfocar y reencuadrar llegan completos al extremo
  const f = op('enfocar', { objeto: 'persona_3' });
  for (const t of [0, 10]) { L.ponerEscenaEn(ctx, t); const e = L.medirEncuadre(ctx, 'persona_3', en(f, t)); assert.ok(Math.abs(e.centro_ndc[0]) < 0.05 && Math.abs(e.centro_ndc[1]) < 0.05, `enfocar t=${t}: ${e.centro_ndc}`); }
  const r = op('reencuadrar', { focal: 50 });
  for (const t of [0, 5, 10]) casi(en(r, t).focal_mm, 50, 1e-3);
  const r2 = op('reencuadrar', { focal: 50, desde: 0, hasta: 5 });
  casi(en(r2, 0).focal_mm, 50, 1e-3); casi(en(r2, 5).focal_mm, 20, 1e-3);
});
prueba('suavizar reduce la aceleración media del tramo y conserva los extremos', () => {
  const acel = (m, d, h) => { let s = 0, c = 0; for (let i = 1; i < m.length - 1; i++) if (m[i].t >= d && m[i].t <= h) { const dt = m[i + 1].t - m[i].t; for (const k of ['objetivo', 'posicion']) for (let j = 0; j < 3; j++) { s += Math.abs(m[i + 1][k][j] - 2 * m[i][k][j] + m[i - 1][k][j]) / (dt * dt); c++; } } return s / c; };
  const v = op('suavizar', { intensidad: 0.8, desde: 2, hasta: 8 });
  const a0 = acel(tray.muestras, 2.5, 7.5), a1 = acel(v.muestras, 2.5, 7.5);
  assert.ok(a1 < a0 * 0.5, `aceleración ${a0} -> ${a1}`);
  for (const t of [2, 8]) casi(en(v, t).objetivo[0], en(tray, t).objetivo[0], 2e-4); // extremos del tramo conservados
  const suave1 = op('suavizar', { intensidad: 1, desde: 2, hasta: 8 }), suave2 = op('suavizar', { intensidad: 0.2, desde: 2, hasta: 8 });
  assert.ok(acel(suave1.muestras, 2.5, 7.5) < acel(suave2.muestras, 2.5, 7.5));
});
prueba('enfocar deja al objeto en el centro (|ndc| < 0,05) dentro del tramo y respeta altura_frac (±10 %)', () => {
  const medir = (v, t, id = 'persona_3') => { L.ponerEscenaEn(ctx, t); return L.medirEncuadre(ctx, id, en(v, t)); };
  const centro = op('enfocar', { objeto: 'persona_3', desde: 4, hasta: 8 });
  for (let t = 4.3; t <= 7.7; t += 0.1) { const e = medir(centro, t); assert.ok(Math.abs(e.centro_ndc[0]) < 0.05 && Math.abs(e.centro_ndc[1]) < 0.05, `t=${t.toFixed(1)} ndc=${e.centro_ndc}`); }
  const frac = op('enfocar', { objeto: 'persona_3', desde: 4, hasta: 8, altura_frac: 0.3 });
  for (let t = 4.3; t <= 7.7; t += 0.2) {
    const e = medir(frac, t); assert.ok(Math.abs(e.fraccion_altura / 0.3 - 1) <= 0.1, `t=${t.toFixed(1)} altura ${e.fraccion_altura}`);
    assert.ok(en(frac, t).focal_mm >= L.FOCAL_MIN && en(frac, t).focal_mm <= L.FOCAL_MAX);
  }
  for (const [enc, xs] of [['tercio_izq', -1 / 3], ['tercio_der', 1 / 3]]) {
    const v = op('enfocar', { objeto: 'persona_3', desde: 4, hasta: 8, encuadre: enc });
    for (const t of [5, 6, 7]) { const e = medir(v, t); casi(e.centro_ndc[0], xs, 0.05, `${enc} t=${t}: ${e.centro_ndc}`); }
  }
  // sigue la posición animada: persona_3 camina, así que el objetivo se mueve durante el tramo
  assert.ok(Math.abs(en(centro, 4.5).objetivo[2] - en(centro, 7.5).objetivo[2]) > 1);
  // la posición de la cámara no cambia
  for (const t of [4.5, 6, 7.5]) assert.deepEqual(en(centro, t).posicion, en(tray, t).posicion);
  // articulación: el objetivo es la cabeza (mundo)
  const cab = op('enfocar', { objeto: 'persona_3', articulacion: 'cabeza', desde: 5, hasta: 7 });
  L.ponerEscenaEn(ctx, 6); const arts = ctx.mapa.get('persona_3').userData.articulaciones;
  const p = arts.get('cabeza').getWorldPosition(new (arts.get('cabeza').position.constructor)());
  assert.ok(Math.hypot(...p.toArray().map((x, k) => x - en(cab, 6).objetivo[k])) < 1e-3);
  assert.throws(() => op('enfocar', { objeto: 'persona_3', articulacion: 'rabo' }), /articulación desconocida/);
  assert.throws(() => op('enfocar', { objeto: 'nadie' }), /objeto desconocido/);
});
prueba('reencuadrar: focal, desplazar y girar; recortar; desplazar_tiempo', () => {
  const r = op('reencuadrar', { desde: 4, hasta: 8, focal: 50, desplazar: [1, 0, 0], girar: [10, 0] });
  casi(en(r, 6).focal_mm, 50, 1e-3); casi(en(r, 6).posicion[0] - en(tray, 6).posicion[0], 1, 1e-3);
  const a = en(r, 6), o = en(tray, 6); // yaw positivo = a la izquierda: el vector de vista gira hacia -X
  const dirA = a.objetivo.map((x, k) => x - a.posicion[k]), dirO = o.objetivo.map((x, k) => x - o.posicion[k]);
  const ang = Math.atan2(dirA[0], -dirA[2]) - Math.atan2(dirO[0], -dirO[2]);
  casi(ang * 180 / Math.PI, -10, 0.2);
  casi(en(op('reencuadrar', { focal_mult: 2, desde: 4, hasta: 8 }), 6).focal_mm, 40, 1e-3);
  assert.throws(() => op('reencuadrar', {}), /necesita/);
  assert.throws(() => op('reencuadrar', { focal: 30, focal_mult: 2 }), /no los dos/);
  const rec = op('recortar', { desde: 3, hasta: 5 });
  assert.equal(rec.muestras[0].t, 0); casi(rec.muestras[rec.muestras.length - 1].t, 2, 1e-3);
  casi(rec.muestras[0].posicion[0], en(tray, 3).posicion[0], 2e-4); casi(rec.muestras[rec.muestras.length - 1].posicion[0], en(tray, 5).posicion[0], 2e-4);
  const dt = op('desplazar_tiempo', { desde: 3, hasta: 5, delta: 1 });
  for (let i = 1; i < dt.muestras.length; i++) assert.ok(dt.muestras[i].t > dt.muestras[i - 1].t, 'tiempos estrictamente crecientes');
  casi(en(dt, 4.5).posicion[0], en(tray, 3.5).posicion[0], 2e-4); // el contenido de 3–5 s queda en 4–6 s
  assert.deepEqual(dt.muestras.filter((m) => m.t < 3 - 1e-9), tray.muestras.filter((m) => m.t < 3 - 1e-9));
  assert.throws(() => op('desplazar_tiempo', { desde: 3, hasta: 5, delta: -4 }), /saca el tramo/);
  assert.throws(() => op('suavizar', { desde: 3, hasta: 3 }), /mayor que/);
  assert.throws(() => op('suavizar', { desde: 3, hasta: 50 }), /se sale/);
  assert.throws(() => op('suavizar', { intensidad: 2 }), /entre 0 y 1/);
  assert.throws(() => op('volar', {}), /operación desconocida/);
  assert.equal(JSON.stringify(escena), antes);
});
prueba('revisar: métricas por segundo, tramos bruscos con umbrales y encuadre por objeto (solo lectura)', () => {
  const brusca = clon(escena); const m = brusca.trayectorias[0].muestras;
  for (let i = 150; i < m.length; i++) m[i].objetivo[0] += 6; // giro brusco de la vista en t=5
  const ctxB = L.crearContexto(brusca);
  const r = L.revisar(ctxB, brusca.trayectorias[0], { objetos: ['persona_1', 'bus'], top: 3 });
  assert.equal(r.por_segundo.length, 10); assert.equal(r.por_segundo[0].segundo, 0);
  assert.ok(r.tramos_mas_bruscos.length >= 1 && r.tramos_mas_bruscos[0].metrica && r.tramos_mas_bruscos[0].umbral > 0);
  assert.ok(Math.abs(r.tramos_mas_bruscos[0].t - 5) < 0.1, `t=${r.tramos_mas_bruscos[0].t}`);
  assert.ok(r.por_segundo[4].vel_ang_max_gs > 60 || r.por_segundo[5].vel_ang_max_gs > 60);
  assert.equal(r.encuadre_por_segundo.length, 10); assert.ok('persona_1' in r.encuadre_por_segundo[0].objetos);
  const suaveR = L.revisar(ctx, tray, {}); assert.equal(suaveR.encuadre_por_segundo, undefined);
  assert.throws(() => L.revisar(ctx, tray, { objetos: ['nadie'] }), /objeto desconocido/);
  assert.equal(JSON.stringify(escena), antes);
});

prueba('interfaz: versiones agrupadas bajo su origen y operación legible', () => {
  assert.equal(Grab.textoOperacion({ tipo: 'enfocar', objeto: 'persona_3', desde: 5, hasta: 6 }), 'enfocar persona_3 5–6 s');
  assert.equal(Grab.textoOperacion({ tipo: 'suavizar', desde: 2.5, hasta: 4, intensidad: 0.5 }), 'suavizar 2,5–4 s intensidad 0,5');
  assert.equal(Grab.textoOperacion('a mano'), 'a mano'); assert.equal(Grab.textoOperacion(undefined), '');
  const t = (id, origen) => ({ id, origen, fps: 30, muestras: [] });
  const g = Grab.agruparVersiones([t('rec_001'), t('rec_002'), t('rec_001_v2', 'rec_001'), t('rec_002_v2', 'rec_002'), t('rec_001_v3', 'rec_001_v2'), t('rec_009_v2', 'rec_009')]);
  assert.deepEqual(g.map((x) => `${x.nivel}${x.tray.id}`), ['0rec_001', '1rec_001_v2', '1rec_001_v3', '0rec_002', '1rec_002_v2', '0rec_009_v2']);
});

prueba('reencuadrar --girar: pitch > 0 sube la vista, yaw > 0 gira a la izquierda; con vista vertical usa un eje de respaldo', () => {
  const r = op('reencuadrar', { desde: 4, hasta: 8, girar: [0, 10] });
  const a = en(r, 6), o = en(tray, 6);
  const elev = (m) => Math.atan2(m.objetivo[1] - m.posicion[1], Math.hypot(m.objetivo[0] - m.posicion[0], m.objetivo[2] - m.posicion[2])) * 180 / Math.PI;
  casi(elev(a) - elev(o), 10, 0.1, `elevación ${elev(o)} -> ${elev(a)}`);
  assert.ok(a.objetivo[1] > o.objetivo[1]);
  const abajo = op('reencuadrar', { desde: 4, hasta: 8, girar: [0, -10] }); assert.ok(en(abajo, 6).objetivo[1] < o.objetivo[1]);
  const mirandoAbajo = clon(escena); for (const m of mirandoAbajo.trayectorias[0].muestras) m.objetivo = [m.posicion[0], m.posicion[1] - 5, m.posicion[2]];
  const v = L.nuevaVersion(L.crearContexto(mirandoAbajo), mirandoAbajo, 'rec_001', 'reencuadrar', { desde: 4, hasta: 8, girar: [0, 10] });
  const m = en(v, 6); assert.ok(m.objetivo.every(Number.isFinite)); assert.ok(m.objetivo[1] > m.posicion[1] - 5);
  const tope = L.nuevaVersion(ctx, escena, 'rec_001', 'reencuadrar', { desde: 4, hasta: 8, girar: [0, 200] }); // no pasa por el cénit
  assert.ok(elev(en(tope, 6)) <= 89.01);
});
prueba('tercios con aspecto vertical 9:16 y con trayectoria que no empieza en t=0', () => {
  const vert = clon(escena); vert.camara.aspecto = '9:16'; delete vert.camara.resolucion;
  const cv = L.crearContexto(vert);
  for (const [enc, xs] of [['tercio_izq', -1 / 3], ['tercio_der', 1 / 3]]) {
    const v = L.nuevaVersion(cv, vert, 'rec_001', 'enfocar', { objeto: 'persona_3', desde: 4, hasta: 8, encuadre: enc });
    for (const t of [5, 6, 7]) { L.ponerEscenaEn(cv, t); const e = L.medirEncuadre(cv, 'persona_3', en(v, t)); casi(e.centro_ndc[0], xs, 0.05, `9:16 ${enc} t=${t}: ${e.centro_ndc}`); }
  }
  const tarde = clon(escena); for (const m of tarde.trayectorias[0].muestras) m.t = Math.round((m.t + 2) * 1e4) / 1e4; // 2–12 s
  const ct = L.crearContexto(tarde), bt = tarde.trayectorias[0];
  const v = L.nuevaVersion(ct, tarde, 'rec_001', 'enfocar', { objeto: 'persona_3', desde: 5, hasta: 7 });
  const fuera = (m) => m.t < 5 - 1e-9 || m.t > 7 + 1e-9;
  assert.deepEqual(v.muestras.filter(fuera), bt.muestras.filter(fuera)); assert.equal(v.muestras[0].t, 2);
  L.ponerEscenaEn(ct, 6); const e6 = L.medirEncuadre(ct, 'persona_3', en(v, 6)); assert.ok(Math.abs(e6.centro_ndc[0]) < 0.05);
  assert.throws(() => L.nuevaVersion(ct, tarde, 'rec_001', 'enfocar', { objeto: 'persona_3', desde: 0, hasta: 1 }), /se sale/);
  const rec = L.nuevaVersion(ct, tarde, 'rec_001', 'recortar', { desde: 5, hasta: 7 });
  assert.equal(rec.muestras[0].t, 0); assert.ok(rec.avisos.some((a) => /deja de sincronizar/.test(a.motivo)));
  assert.throws(() => L.nuevaVersion(ct, tarde, 'rec_001', 'desplazar_tiempo', { desde: 5, hasta: 7, delta: -4 }), /saca el tramo/);
  const dt = L.nuevaVersion(ct, tarde, 'rec_001', 'desplazar_tiempo', { desde: 5, hasta: 7, delta: 2 });
  assert.equal(dt.muestras[0].t, 2); casi(dt.muestras[dt.muestras.length - 1].t, 12, 1e-3);
  for (let i = 1; i < dt.muestras.length; i++) assert.ok(dt.muestras[i].t > dt.muestras[i - 1].t);
  casi(en(dt, 8).posicion[0], en(bt, 6).posicion[0], 2e-4); // el contenido de 5–7 s queda en 7–9 s
  casi(en(dt, 6).posicion[0], en(bt, 5).posicion[0], 2e-4); // el hueco [5, 7) se queda quieto en el valor de 5 s
});
prueba('t estrictamente creciente y redondeado a 4 decimales en todas las operaciones', () => {
  const casos = [['suavizar', { intensidad: 0.5, desde: 2.01, hasta: 6.333333 }], ['enfocar', { objeto: 'persona_3', desde: 2.123456, hasta: 6.98765 }], ['reencuadrar', { focal_mult: 1.5, desde: 1.0001, hasta: 3.00009 }],
    ['recortar', { desde: 1.77777, hasta: 4.123456 }], ['desplazar_tiempo', { desde: 2.333333, hasta: 4.4444, delta: 1.2345678 }], ['desplazar_tiempo', { desde: 2.5, hasta: 4.5, delta: -1.0000001 }]];
  for (const [nombre, o] of casos) {
    const v = op(nombre, o);
    for (let i = 0; i < v.muestras.length; i++) {
      assert.equal(v.muestras[i].t, Math.round(v.muestras[i].t * 1e4) / 1e4, `${nombre}: t sin redondear`);
      if (i) assert.ok(v.muestras[i].t - v.muestras[i - 1].t >= 0.001 - 1e-9, `${nombre}: t ${v.muestras[i - 1].t} -> ${v.muestras[i].t}`);
    }
    assert.ok(v.muestras.length >= 2);
  }
});
prueba('transición mínima, tramo corto, intensidad 0 y focal fuera de rango son errores claros', () => {
  assert.throws(() => op('suavizar', { desde: 2, hasta: 4, transicion: 0.01 }), /al menos 0,067/);
  assert.throws(() => op('suavizar', { desde: 2, hasta: 4, transicion: 0 }), /al menos/);
  assert.throws(() => op('suavizar', { desde: 2, hasta: 2.1 }), /demasiado corto/);
  assert.doesNotThrow(() => op('suavizar', { desde: 2, hasta: 4, transicion: 2 / 30 }));
  assert.doesNotThrow(() => op('recortar', { desde: 2, hasta: 2.05 }));
  assert.throws(() => op('suavizar', { intensidad: 0, desde: 2, hasta: 4 }), /no hay cambios/);
  assert.throws(() => op('reencuadrar', { focal: 5 }), /entre 8 y 600/); assert.throws(() => op('reencuadrar', { focal: 700 }), /entre 8 y 600/);
  assert.throws(() => op('reencuadrar', { focal_mult: 50 }), /fuera de 8–600/);
  assert.throws(() => op('reencuadrar', { focal_mult: 0 }), /mayor que 0/);
});
prueba('enfocar: objeto oculto (subido a un vehículo) mantiene el último objetivo y avisa; todo oculto es error; altura_frac fuera de límites avisa', () => {
  // figura_amarilla se sube al bus y se oculta a los 3,3 s
  const v = L.nuevaVersion(ctx, escena, 'rec_001', 'enfocar', { objeto: 'figura_amarilla', desde: 2, hasta: 5 });
  const aviso = v.avisos.find((a) => /oculto/.test(a.motivo)); assert.ok(aviso, JSON.stringify(v.avisos));
  assert.ok(aviso.desde >= 3.2 && aviso.desde <= 3.4 && aviso.hasta >= 4.8, JSON.stringify(aviso));
  const quieto = [en(v, 3.6).objetivo, en(v, 4.2).objetivo, en(v, 4.6).objetivo]; // hasta el final del tramo mezcla de vuelta, pero el objetivo no va al origen
  for (const o of quieto) assert.ok(Math.hypot(...o) > 1 && o.every(Number.isFinite));
  L.ponerEscenaEn(ctx, 3.0); const ultimo = L.medirEncuadre(ctx, 'figura_amarilla', en(v, 3.0));
  assert.throws(() => L.nuevaVersion(ctx, escena, 'rec_001', 'enfocar', { objeto: 'figura_amarilla', desde: 4, hasta: 6 }), /ningún instante/);
  const grande = L.nuevaVersion(ctx, escena, 'rec_001', 'enfocar', { objeto: 'persona_3', desde: 4, hasta: 8, altura_frac: 0.005 });
  assert.ok(grande.avisos.some((a) => /altura_frac no alcanzada/.test(a.motivo) && a.focal_mm > 0 && a.fraccion_altura > 0), JSON.stringify(grande.avisos));
  const ok = L.nuevaVersion(ctx, escena, 'rec_001', 'enfocar', { objeto: 'persona_3', desde: 4, hasta: 8, altura_frac: 0.3 });
  assert.deepEqual(ok.avisos.filter((a) => /altura_frac/.test(a.motivo)), []);
});
prueba('revisar usa los mismos errores de tramo que el resto', () => {
  assert.throws(() => L.revisar(ctx, tray, { desde: 5, hasta: 5 }), /mayor que/);
  assert.throws(() => L.revisar(ctx, tray, { desde: 5, hasta: 50 }), /se sale/);
  assert.ok(L.revisar(ctx, tray, { desde: 5, hasta: 6 }).por_segundo.length >= 1);
});
prueba('interfaz: textoOperacion tolerante, desplazar y girar; origen borrado y ciclos de origen', () => {
  for (const x of [null, undefined, 5, [], {}, { tipo: 3 }, { tipo: 'x', desde: 'a', hasta: {}, delta: NaN, desplazar: [1], girar: 'z' }, () => 1, true]) assert.doesNotThrow(() => Grab.textoOperacion(x));
  assert.equal(Grab.textoOperacion({ tipo: 'reencuadrar', desde: 3, hasta: 4, desplazar: [1, 0, 0.5], girar: [5, -2] }), 'reencuadrar 3–4 s desplazar 1, 0, 0,5 m girar 5°, -2°');
  assert.equal(Grab.textoOperacion({ tipo: 'desplazar_tiempo', delta: -1.5 }), 'desplazar_tiempo -1,5 s');
  const t = (id, origen) => ({ id, origen, fps: 30, muestras: [] });
  const g = Grab.agruparVersiones([t('a', 'b'), t('b', 'a'), t('c'), t('d', 'zz')]);
  assert.deepEqual(g.map((x) => `${x.nivel}${x.tray.id}${x.huerfana ? '*' : ''}`).sort(), ['0a', '0b', '0c', '0d*']);
  assert.equal(Grab.agruparVersiones(null).length, 0);
});

// ---------------------------------------------------------------- CLI y escritura
const CLI = join(PREVIZ, 'camara_ops.mjs');
const toma = mkdtempSync(join(tmpdir(), 'previz_camops_'));
try {
  const dir = join(toma, 'previz'); mkdirSync(dir);
  const ruta = join(dir, 'escena.json');
  const guardarBase = () => writeFileSync(ruta, JSON.stringify(escena, null, 2) + '\n', 'utf-8');
  const cli = (...args) => spawnSync(process.execPath, [CLI, '--escena', ruta, '--trayectoria', 'rec_001', ...args], { encoding: 'utf-8' });
  guardarBase();
  prueba('CLI --simular y revisar no escriben nada; un error no escribe', () => {
    const bytes = readFileSync(ruta);
    for (const args of [['enfocar', '--objeto', 'persona_3', '--desde', '5', '--hasta', '6', '--simular'], ['revisar'], ['enfocar', '--objeto', 'nadie'], ['reencuadrar'], ['enfocar', '--objeto', 'persona_3', '--desde', '5', '--hasta', '60']]) {
      const r = cli(...args);
      if (args[0] === 'enfocar' && args.includes('--simular')) { assert.equal(r.status, 0, r.stderr); assert.equal(JSON.parse(r.stdout).escrito, false); assert.equal(JSON.parse(r.stdout).id, 'rec_001_v2'); }
      if (args[0] === 'revisar') { assert.equal(r.status, 0, r.stderr); assert.ok(JSON.parse(r.stdout).por_segundo.length > 5); }
      if (args[0] === 'reencuadrar' || args.includes('nadie') || args.includes('60')) assert.notEqual(r.status, 0);
      assert.ok(readFileSync(ruta).equals(bytes), `modificó el archivo con ${args.join(' ')}`);
    }
    assert.deepEqual(readdirSync(dir).sort(), ['escena.json']); // ni copias ni temporales
  });
  prueba('CLI enfocar escribe rec_001_v2 con origen y operación; el original y el resto de la escena quedan iguales; hay copia', () => {
    const r = cli('enfocar', '--objeto', 'persona_3', '--desde', '5', '--hasta', '6');
    assert.equal(r.status, 0, r.stderr);
    const salida = JSON.parse(r.stdout); assert.equal(salida.escrito, true); assert.equal(salida.id, 'rec_001_v2');
    const d = JSON.parse(readFileSync(ruta, 'utf-8'));
    assert.deepEqual(d.trayectorias[0], escena.trayectorias[0]);
    const { trayectorias: _a, ...restoNuevo } = d, { trayectorias: _b, ...restoViejo } = escena;
    assert.deepEqual(restoNuevo, restoViejo);
    assert.equal(d.trayectorias.length, 2);
    const v = d.trayectorias[1]; assert.equal(v.id, 'rec_001_v2'); assert.equal(v.origen, 'rec_001');
    assert.equal(v.operacion.tipo, 'enfocar'); assert.equal(v.operacion.objeto, 'persona_3'); assert.equal(v.operacion.desde, 5);
    const copias = readdirSync(join(dir, '_iteraciones')); assert.equal(copias.length, 1); assert.match(copias[0], /^escena_\d{8}_\d{6}\.json$/);
    assert.deepEqual(JSON.parse(readFileSync(join(dir, '_iteraciones', copias[0]), 'utf-8')), escena); // la copia es la escena de antes
    assert.ok(!readdirSync(dir).some((f) => f.endsWith('.tmp')));
    // desde la versión 2 sale la 3; y desde el original, la siguiente libre
    const r3 = spawnSync(process.execPath, [CLI, '--escena', ruta, '--trayectoria', 'rec_001_v2', 'suavizar', '--intensidad', '0.5'], { encoding: 'utf-8' });
    assert.equal(r3.status, 0, r3.stderr); assert.equal(JSON.parse(r3.stdout).id, 'rec_001_v3');
    const r4 = cli('recortar', '--desde', '1', '--hasta', '3'); assert.equal(JSON.parse(r4.stdout).id, 'rec_001_v4');
    assert.equal(JSON.parse(readFileSync(ruta, 'utf-8')).trayectorias.length, 4);
    assert.equal(readdirSync(join(dir, '_iteraciones')).length, 3);
  });
  prueba('un resultado que no valida con esquema.py no escribe nada ni copia', () => {
    guardarBase(); rmSync(join(dir, '_iteraciones'), { recursive: true, force: true });
    const bytes = readFileSync(ruta);
    const nueva = { id: 'rec_001_v2', fps: 30, origen: 'rec_001', operacion: 'x', muestras: [{ t: 0, posicion: [0, 0, 0], objetivo: [0, 0, 1], focal_mm: 'no' }, { t: 1, posicion: [0, 0, 0], objetivo: [0, 0, 1], focal_mm: 20 }] };
    assert.throws(() => Ops.escribirVersion(ruta, nueva), /no es válida/);
    assert.throws(() => Ops.escribirVersion(ruta, { ...nueva, muestras: tray.muestras, id: 'rec_001' }), /repetido/);
    assert.throws(() => Ops.escribirVersion(ruta, { ...nueva, muestras: tray.muestras, origen: 'rec_001_v2' }), /su propio origen/);
    assert.throws(() => Ops.escribirVersion(ruta, { ...nueva, muestras: [tray.muestras[1], tray.muestras[0]] }), /estrictamente creciente/);
    assert.throws(() => Ops.escribirVersion(ruta, { ...nueva, muestras: tray.muestras, operacion: { objeto: 'x' } }), /necesita «tipo»/);
    assert.ok(readFileSync(ruta).equals(bytes)); assert.deepEqual(readdirSync(dir).sort(), ['escena.json']);
    Ops.escribirVersion(ruta, { ...nueva, muestras: tray.muestras }); // válido: se escribe
    assert.equal(JSON.parse(readFileSync(ruta, 'utf-8')).trayectorias.length, 2);
  });
  prueba('argumentos: valores vacíos o no numéricos, opciones que no aplican, focal, top y ruta de escena dan error 2 claro', () => {
    guardarBase();
    const casos = [[['enfocar', '--nada', '1'], /desconocida/], [['reencuadrar', '--desplazar', '1,2'], /3 números/], [['reencuadrar', '--desplazar', '1,,2'], /3 números/], [['suavizar', '--intensidad', 'x'], /número/],
      [['suavizar', '--intensidad'], /falta el valor/], [['suavizar', '--intensidad', ''], /vacío/], [['suavizar', '--desde', ''], /vacío/], [['suavizar', '--desde', '--hasta', '4'], /falta el valor/],
      [['suavizar', '--objeto', 'persona_3'], /no admite --objeto.*válidas: --desde, --hasta, --transicion, --intensidad/], [['recortar', '--transicion', '0.5'], /no admite --transicion/],
      [['revisar', '--top', '0'], /mayor o igual que 1/], [['revisar', '--top', '1.5'], /entero/], [['reencuadrar', '--focal', '5'], /entre 8 y 600/], [['volar'], /operación desconocida/]];
    for (const [args, patron] of casos) { const r = cli(...args); assert.equal(r.status, 2, `${args.join(' ')} -> ${r.status} ${r.stderr}`); assert.match(r.stderr, patron, args.join(' ')); }
    const sinTray = spawnSync(process.execPath, [CLI, '--escena', ruta, 'suavizar'], { encoding: 'utf-8' }); assert.equal(sinTray.status, 2);
    // ruta de escena: debe ser previz/escena.json
    const otra = join(toma, 'otra.json'); writeFileSync(otra, '{}'); assert.equal(spawnSync(process.execPath, [CLI, '--escena', otra, '--trayectoria', 'rec_001', 'suavizar'], { encoding: 'utf-8' }).status, 2);
    mkdirSync(join(toma, 'otra')); const otra2 = join(toma, 'otra', 'escena.json'); writeFileSync(otra2, '{}');
    const r2 = spawnSync(process.execPath, [CLI, '--escena', otra2, '--trayectoria', 'rec_001', 'suavizar'], { encoding: 'utf-8' }); assert.equal(r2.status, 2); assert.match(r2.stderr, /carpeta previz/);
    // E/S distinguido de JSON inválido
    const rotos = join(toma, 'rotos', 'previz'); mkdirSync(rotos, { recursive: true }); writeFileSync(join(rotos, 'escena.json'), '{ no json');
    const r3 = spawnSync(process.execPath, [CLI, '--escena', join(rotos, 'escena.json'), '--trayectoria', 'rec_001', 'suavizar'], { encoding: 'utf-8' }); assert.equal(r3.status, 2); assert.match(r3.stderr, /no es JSON válido/);
    const r4 = spawnSync(process.execPath, [CLI, '--escena', join(toma, 'nada', 'previz', 'escena.json'), '--trayectoria', 'rec_001', 'suavizar'], { encoding: 'utf-8' }); assert.equal(r4.status, 2); assert.match(r4.stderr, /no existe/);
    assert.ok(readFileSync(ruta).equals(Buffer.from(JSON.stringify(escena, null, 2) + '\n')) && !readdirSync(dir).some((f) => f.endsWith('.tmp')));
  });
  prueba('escritura concurrente: si escena.json cambió (mtime/tamaño) desde que se leyó, no escribe nada y no deja copias ni temporales', () => {
    guardarBase(); rmSync(join(dir, '_iteraciones'), { recursive: true, force: true });
    const firma = Ops.leerFirma(ruta);
    const v = op('suavizar', { intensidad: 0.5, desde: 2, hasta: 4 }); const { avisos, ...nueva } = v;
    writeFileSync(ruta, JSON.stringify({ ...escena, camara: { ...escena.camara, focal_mm: 24 } }) + '\n'); // la previz guardó mientras tanto
    const bytes = readFileSync(ruta);
    assert.throws(() => Ops.escribirVersion(ruta, nueva, { firma }), /cambió mientras se calculaba/);
    assert.ok(readFileSync(ruta).equals(bytes)); assert.deepEqual(readdirSync(dir).sort(), ['escena.json']);
    // con la firma actual sí escribe, con temporal de nombre propio (no escena.json.tmp) que desaparece
    const r = Ops.escribirVersion(ruta, nueva, { firma: Ops.leerFirma(ruta) }); assert.equal(r.escrito, true);
    assert.ok(!readdirSync(dir).some((f) => f.endsWith('.tmp')));
    guardarBase();
  });
  prueba('sin Python no se escribe (error claro, código 2); --simular funciona avisando de que no se validó', () => {
    guardarBase(); const bytes = readFileSync(ruta); const ncopias = readdirSync(join(dir, '_iteraciones')).length; const env = { ...process.env, PREVIZ_SIN_PYTHON: '1' };
    const r = spawnSync(process.execPath, [CLI, '--escena', ruta, '--trayectoria', 'rec_001', 'suavizar', '--intensidad', '0.5', '--desde', '2', '--hasta', '4'], { encoding: 'utf-8', env });
    assert.equal(r.status, 2); assert.match(r.stderr, /Python/); assert.ok(readFileSync(ruta).equals(bytes)); assert.ok(!readdirSync(dir).some((f) => f.endsWith('.tmp'))); assert.equal(readdirSync(join(dir, '_iteraciones')).length, ncopias);
    const s = spawnSync(process.execPath, [CLI, '--escena', ruta, '--trayectoria', 'rec_001', 'suavizar', '--intensidad', '0.5', '--desde', '2', '--hasta', '4', '--simular'], { encoding: 'utf-8', env });
    assert.equal(s.status, 0, s.stderr); const o = JSON.parse(s.stdout); assert.equal(o.validado, false); assert.equal(o.escrito, false); assert.ok(o.avisos.some((x) => /NO se validó/.test(x)));
    assert.ok(readFileSync(ruta).equals(bytes));
  });
} finally { rmSync(toma, { recursive: true, force: true }); }
console.log(`${n} pruebas OK`);
