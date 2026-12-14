// Pruebas de la lógica pura del modo inmersivo. Ejecutar: node web/test_inmersivo.mjs
import assert from 'node:assert/strict';
import * as L from './inmersivo_logica.js';

const casi = (a, b, eps = 1e-9, msg) => assert.ok(Math.abs(a - b) <= eps, msg || `${a} no es ${b} (±${eps})`);
let n = 0;
const prueba = (nombre, f) => { f(); n++; console.log('OK  ' + nombre); };

prueba('suavizar con k=0 devuelve el objetivo (crudo)', () => {
  assert.equal(L.suavizar(0, 10, 0, 0.016), 10);
  assert.equal(L.suavizar(3, -2, 0, 1), -2);
});
prueba('suavizar con k>0 converge sin pasarse y es monótono', () => {
  let v = 0;
  let previo = -1;
  for (let i = 0; i < 600; i++) { v = L.suavizar(v, 1, 0.5, 1 / 60); assert.ok(v >= previo && v <= 1); previo = v; }
  casi(v, 1, 1e-4);
  assert.ok(L.suavizar(0, 1, 0.5, 1 / 60) < 1); // un paso no llega
});
prueba('suavizar es independiente de los fps (60 Hz vs 144 Hz vs 30 Hz tras 0,5 s)', () => {
  const avanzar = (hz) => { let v = 0; for (let i = 0; i < hz * 0.5; i++) v = L.suavizar(v, 1, 0.5, 1 / hz); return v; };
  const v60 = avanzar(60), v144 = avanzar(144), v30 = avanzar(30);
  casi(v60, v144, 1e-9); casi(v60, v30, 1e-9);
  casi(v60, 1 - Math.exp(-0.5 / 0.2), 1e-9); // tau = 0,5 * 0,4 = 0,2 s
});
prueba('suavizarV aplica el suavizado a cada componente', () => {
  const r = L.suavizarV([0, 10, -4], [1, 10, 4], 0, 0.016);
  assert.deepEqual(r, [1, 10, 4]);
});
prueba('el pitch se acota a ±89°', () => {
  casi(L.limitarPitch(2), 89 * Math.PI / 180, 1e-12);
  casi(L.limitarPitch(-2), -89 * Math.PI / 180, 1e-12);
  assert.equal(L.limitarPitch(0.3), 0.3);
  const d = L.direccion(0.4, 5); // pitch absurdo: se acota
  casi(d[1], Math.sin(89 * Math.PI / 180), 1e-12);
});
prueba('dirección: yaw 0 mira a -Z, yaw 90° mira a -X, pitch arriba sube', () => {
  const d0 = L.direccion(0, 0); casi(d0[0], 0); casi(d0[1], 0); casi(d0[2], -1);
  const d1 = L.direccion(Math.PI / 2, 0); casi(d1[0], -1); casi(d1[2], 0, 1e-12);
  assert.ok(L.direccion(0, 0.5)[1] > 0);
  const d = L.direccion(1.1, 0.4); casi(Math.hypot(...d), 1, 1e-12);
});
prueba('objetivo = posición + 5 m en la dirección de la mirada', () => {
  const pos = [2, 1.75, -3], yaw = 0.7, pitch = -0.2;
  const o = L.objetivoDesdeMirada(pos, yaw, pitch);
  casi(Math.hypot(o[0] - pos[0], o[1] - pos[1], o[2] - pos[2]), 5, 1e-12);
  const d = L.direccion(yaw, pitch);
  for (let i = 0; i < 3; i++) casi(o[i], pos[i] + 5 * d[i], 1e-12);
  const o2 = L.objetivoDesdeMirada(pos, yaw, pitch, 2);
  casi(Math.hypot(o2[0] - pos[0], o2[1] - pos[1], o2[2] - pos[2]), 2, 1e-12);
});
prueba('yawPitchDesdeDireccion es la inversa de direccion', () => {
  for (const [y, p] of [[0, 0], [1.2, 0.3], [-2.5, -0.6], [3, 1]]) {
    const r = L.yawPitchDesdeDireccion(L.direccion(y, p));
    casi(Math.cos(r.yaw), Math.cos(y), 1e-9); casi(Math.sin(r.yaw), Math.sin(y), 1e-9); casi(r.pitch, p, 1e-9);
  }
});
prueba('movimiento: adelante con yaw 0 va a -Z a velocidad*mult*dt', () => {
  const p = L.pasoMovimiento({ adelante: true }, 0, 'caminar', 1.4, 2.5, 1);
  casi(p[0], 0); casi(p[1], 0); casi(p[2], -3.5);
});
prueba('movimiento: la diagonal se normaliza', () => {
  const p = L.pasoMovimiento({ adelante: true, der: true }, 0, 'caminar', 2, 1, 1);
  casi(Math.hypot(...p), 2, 1e-12);
  casi(p[0], Math.SQRT2, 1e-12); casi(p[2], -Math.SQRT2, 1e-12);
});
prueba('movimiento: adelante+atrás se anulan; sin teclas no hay movimiento', () => {
  assert.deepEqual(L.pasoMovimiento({ adelante: true, atras: true }, 1, 'caminar', 1, 1, 1), [0, 0, 0]);
  assert.deepEqual(L.pasoMovimiento({}, 1, 'volar', 4, 1, 1), [0, 0, 0]);
});
prueba('movimiento: caminar ignora Q/E; volar sube y baja; strafe relativo al yaw', () => {
  assert.equal(L.pasoMovimiento({ subir: true }, 0, 'caminar', 4, 1, 1)[1], 0);
  const v = L.pasoMovimiento({ subir: true, adelante: true }, 0, 'volar', 4, 1, 1);
  casi(Math.hypot(...v), 4, 1e-12); assert.ok(v[1] > 0);
  const d = L.pasoMovimiento({ der: true }, Math.PI / 2, 'caminar', 1, 1, 1); // mirando a -X, la derecha es -Z... (+Z según yaw)
  casi(d[0], 0, 1e-12); casi(Math.abs(d[2]), 1, 1e-12);
  const e = L.pasoMovimiento({ adelante: true }, 0.8, 'caminar', 1, 1, 0.5);
  casi(Math.hypot(...e), 0.5, 1e-12);
});
prueba('piso: acera de 0,15 → sube; techo de bus de 4,4 → ignorado; sin piso → 0', () => {
  assert.equal(L.alturaPiso([0, 0.15], 0), 0.15);
  assert.equal(L.alturaPiso([4.4, 0.15, 0], 0.15), 0.15);
  assert.equal(L.alturaPiso([4.4], 0), 0);
  assert.equal(L.alturaPiso([], 1.3), 0);
});
prueba('piso: escalón de 0,5 m (admite 0,5, rechaza 0,51) y elige el más alto', () => {
  assert.equal(L.alturaPiso([0.5], 0), 0.5);
  assert.equal(L.alturaPiso([0.51], 0), 0);
  assert.equal(L.alturaPiso([0, 0.3, 0.45, 0.8], 0), 0.45);
  assert.equal(L.alturaPiso([0.15, 0.6], 0.15), 0.6); // desde la acera se puede subir 0,45 más
});
prueba('temblor: con intensidad 0 es cero', () => {
  for (const t of [0, 0.37, 5, 100]) {
    assert.deepEqual(L.temblor(t, 0, 1.4, 7), { dx: 0, dy: 0, dz: 0, dyaw: 0, dpitch: 0 });
  }
});
prueba('temblor: acotado, sin roll, determinista por semilla y mayor al caminar', () => {
  let maxQuieto = 0, maxPaso = 0;
  for (let i = 0; i < 4000; i++) {
    const t = i * 0.013;
    const q = L.temblor(t, 1, 0, 3), c = L.temblor(t, 1, 1.4, 3);
    for (const r of [q, c]) {
      assert.ok(!('roll' in r) && !('droll' in r));
      assert.ok(Math.abs(r.dx) <= L.TEMBLOR_MAX.pos && Math.abs(r.dy) <= L.TEMBLOR_MAX.dy);
      assert.ok(Math.abs(r.dyaw) <= L.TEMBLOR_MAX.giro && Math.abs(r.dpitch) <= L.TEMBLOR_MAX.giro);
      assert.equal(r.dz, 0);
    }
    maxQuieto = Math.max(maxQuieto, Math.abs(q.dy)); maxPaso = Math.max(maxPaso, Math.abs(c.dy));
  }
  assert.ok(maxPaso > 3 * maxQuieto, `bamboleo ${maxPaso} vs reposo ${maxQuieto}`);
  assert.ok(maxQuieto > 0);
  assert.deepEqual(L.temblor(1.234, 0.7, 1, 5), L.temblor(1.234, 0.7, 1, 5));
  assert.notDeepEqual(L.temblor(1.234, 0.7, 1, 5), L.temblor(1.234, 0.7, 1, 6));
  const mitad = L.temblor(2.2, 0.5, 1.4, 4), pleno = L.temblor(2.2, 1, 1.4, 4);
  casi(mitad.dy * 2, pleno.dy, 1e-12);
});
prueba('tau: 0 = crudo, 1 = TAU_MAX_S, se acota fuera de rango', () => {
  assert.equal(L.tauDesdeSuavizado(0), 0);
  casi(L.tauDesdeSuavizado(1), L.TAU_MAX_S);
  assert.equal(L.tauDesdeSuavizado(-3), 0);
  casi(L.tauDesdeSuavizado(9), L.TAU_MAX_S);
});
prueba('acciones: soltar W con ArrowUp pulsada sigue avanzando; Shift izq/der', () => {
  const c = new Set(['KeyW', 'ArrowUp', 'ShiftLeft']);
  assert.equal(L.accionesDesdeCodigos(c).teclas.adelante, true);
  c.delete('KeyW');
  assert.equal(L.accionesDesdeCodigos(c).teclas.adelante, true);
  c.delete('ArrowUp');
  assert.equal(L.accionesDesdeCodigos(c).teclas.adelante, false);
  assert.equal(L.accionesDesdeCodigos(new Set(['ShiftRight'])).rapido, true);
  assert.equal(L.accionesDesdeCodigos(new Set(['ShiftLeft', 'ShiftRight'])).rapido, true);
  assert.equal(L.accionesDesdeCodigos(new Set()).rapido, false);
  assert.equal(L.accionesDesdeCodigos(new Set(['KeyC'])).lento, true);
});
prueba('distanciaObjetivo: válida 0,5-50, si no 5', () => {
  assert.equal(L.distanciaObjetivo(12), 12);
  assert.equal(L.distanciaObjetivo(0.5), 0.5);
  for (const d of [0.1, 51, NaN, Infinity, undefined]) assert.equal(L.distanciaObjetivo(d), 5);
});
prueba('objetivo con distancia propia se mantiene a esa distancia', () => {
  const o = L.objetivoDesdeMirada([1, 2, 3], 0.3, 0.1, 12);
  casi(Math.hypot(o[0] - 1, o[1] - 2, o[2] - 3), 12, 1e-12);
});
prueba('deltaRuedaPx normaliza líneas y páginas', () => {
  assert.equal(L.deltaRuedaPx(10, 0), 10);
  assert.equal(L.deltaRuedaPx(3, 1), 48);
  assert.equal(L.deltaRuedaPx(1, 2), 800);
});
prueba('normalizarAjustes: valores inválidos o fuera de rango vuelven al defecto', () => {
  const def = { altura_ojos: 1.6, vel_caminar: 1.4, sensibilidad: 1, suavizado: 0.5, mano: false };
  const r = L.normalizarAjustes({ altura_ojos: 9, vel_caminar: 'x', sensibilidad: NaN, suavizado: 0.2, mano: 1, otro: 5 }, def);
  assert.deepEqual(r, { altura_ojos: 1.6, vel_caminar: 1.4, sensibilidad: 1, suavizado: 0.2, mano: false });
  assert.deepEqual(L.normalizarAjustes(null, def), def);
  assert.equal(L.normalizarAjustes({ altura_ojos: 0.2 }, def).altura_ojos, 0.2);
  assert.equal(L.normalizarAjustes({ vel_caminar: 0.05 }, def).vel_caminar, 1.4);
  assert.equal(L.normalizarAjustes({ mano: true }, def).mano, true);
});
console.log(`${n} pruebas OK`);
