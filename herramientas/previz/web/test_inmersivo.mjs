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
prueba('temblor: acotado, sin roll, determinista por semilla y proporcional a la intensidad', () => {
  for (let i = 0; i < 4000; i++) {
    const r = L.temblor(i * 0.013, 1, 3);
    assert.ok(!('roll' in r) && !('droll' in r));
    assert.ok(Math.abs(r.dx) <= L.TEMBLOR_MAX.pos && Math.abs(r.dy) <= L.TEMBLOR_MAX.dy);
    assert.ok(Math.abs(r.dyaw) <= L.TEMBLOR_MAX.giro && Math.abs(r.dpitch) <= L.TEMBLOR_MAX.giro);
    assert.equal(r.dz, 0);
  }
  assert.deepEqual(L.temblor(1.234, 0.7, 5), L.temblor(1.234, 0.7, 5));
  assert.notDeepEqual(L.temblor(1.234, 0.7, 5), L.temblor(1.234, 0.7, 6));
  casi(L.temblor(2.2, 0.5, 4).dy * 2, L.temblor(2.2, 1, 4).dy, 1e-12);
});
prueba('balanceo: cero con amplitud 0 o intensidad 0; amplitud 0 con velocidad 0', () => {
  assert.deepEqual(L.balanceoPaso(0.3, 0, 0.5), { dy: 0, dlat: 0, dpitch: 0, dyaw: 0 });
  assert.deepEqual(L.balanceoPaso(0.3, 1, 0), { dy: 0, dlat: 0, dpitch: 0, dyaw: 0 });
  assert.equal(L.amplitudBalanceo(0), 0);
  casi(L.amplitudBalanceo(1.4), 1);
  assert.equal(L.amplitudBalanceo(10), L.AMP_BALANCEO_MAX);
});
prueba('balanceo: acotado, sin roll y pico a pico vertical ~2,5 cm al caminar (intensidad 0,5)', () => {
  let mn = Infinity, mx = -Infinity, lat = 0;
  for (let i = 0; i <= 4000; i++) {
    const b = L.balanceoPaso(i * 0.002, 1, 0.5);
    assert.ok(!('roll' in b));
    mn = Math.min(mn, b.dy); mx = Math.max(mx, b.dy); lat = Math.max(lat, Math.abs(b.dlat));
  }
  casi(mx - mn, 0.025, 1e-4); casi(lat, 0.0175, 1e-4);
  for (let i = 0; i < 2000; i++) {
    const b = L.balanceoPaso(i * 0.01, L.AMP_BALANCEO_MAX, 1);
    assert.ok(Math.abs(b.dy) <= L.BALANCEO_MAX.dy && Math.abs(b.dlat) <= L.BALANCEO_MAX.dlat);
    assert.ok(Math.abs(b.dpitch) <= L.BALANCEO_MAX.giro && Math.abs(b.dyaw) <= L.BALANCEO_MAX.giro);
  }
  let a = Infinity, z = -Infinity;
  for (let i = 0; i <= 2000; i++) { const d = L.balanceoPaso(i * 0.002, 1.6, 0.5).dy; a = Math.min(a, d); z = Math.max(z, d); }
  assert.ok(z - a > 0.039 && z - a < 0.041, `corriendo ${z - a}`);
});
prueba('balanceo: un ciclo vertical por paso y uno lateral por zancada', () => {
  const dy = (f) => L.balanceoPaso(f, 1, 0.5).dy, dl = (f) => L.balanceoPaso(f, 1, 0.5).dlat;
  for (const f of [0.1, 0.37, 0.8]) { casi(dy(f), dy(f + 1), 1e-12); casi(dl(f), dl(f + 2), 1e-12); casi(dl(f + 1), -dl(f), 1e-12); }
  assert.ok(dy(0) < dy(0.5) && dy(1) < dy(0.5)); // más bajo en el apoyo (fase entera), más alto a mitad de paso
  casi(dy(0), dy(1), 1e-12);
  // 4 pasos (fase 0..4): el nivel medio se cruza 8 veces
  const nivel = L.balanceoPaso(0, 1, 0.5).dy + 0.0125;
  let cruces = 0, prev = dy(0) > nivel;
  for (let i = 1; i <= 4000; i++) { const s = dy(i * 0.001) > nivel; if (s !== prev) cruces++; prev = s; }
  assert.equal(cruces, 8);
});
prueba('balanceo: cadencia acotada y continua; la fase acumulada no salta al cambiar de velocidad', () => {
  casi(L.cadencia(1.4), 1.9, 1e-9); casi(L.cadencia(3.5), 2.7, 1e-9);
  assert.equal(L.cadencia(0), 1.6); assert.equal(L.cadencia(20), 3.0);
  let fase = 0, prev = L.balanceoPaso(0, 1, 0.5), maxSalto = 0;
  for (let i = 0; i < 600; i++) {
    const v = i < 300 ? 1.4 : 3.5; // cambio brusco de velocidad
    fase += (1 / 60) * L.cadencia(v);
    const b = L.balanceoPaso(fase, L.amplitudBalanceo(v), 0.5);
    maxSalto = Math.max(maxSalto, Math.abs(b.dy - prev.dy)); prev = b;
  }
  assert.ok(maxSalto < 0.006, `salto máximo ${maxSalto}`);
});
prueba('balanceo: el desplazamiento lateral va en el vector derecho según el yaw', () => {
  const yaw = 0.9, b = L.balanceoPaso(0.5, 1, 0.5); // sin(π/2) = 1: máximo lateral
  const rx = Math.cos(yaw), rz = -Math.sin(yaw);
  const p = [rx * b.dlat, rz * b.dlat];
  const f = [-Math.sin(yaw), -Math.cos(yaw)]; // adelante
  casi(p[0] * f[0] + p[1] * f[1], 0, 1e-12); // perpendicular al avance
  casi(Math.hypot(...p), Math.abs(b.dlat), 1e-12);
});
prueba('normalizarAjustes: balanceo activado por defecto y acotado', () => {
  const def = { balanceo: true, balanceo_intensidad: 0.5 };
  assert.deepEqual(L.normalizarAjustes({}, def), def);
  assert.equal(L.normalizarAjustes({ balanceo: false }, def).balanceo, false);
  assert.equal(L.normalizarAjustes({ balanceo_intensidad: 3 }, def).balanceo_intensidad, 0.5);
  assert.equal(L.normalizarAjustes({ balanceo_intensidad: 1 }, def).balanceo_intensidad, 1);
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
