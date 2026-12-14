// Lógica pura del modo inmersivo (sin three): suavizado, mirada, movimiento, suelo y cámara en mano.
// Convención de ejes de three: Y arriba; con yaw = 0 y pitch = 0 se mira hacia -Z; yaw positivo gira a la izquierda.
export const PITCH_MAX_GRADOS = 89;
export const DIST_OBJETIVO = 5;
export const TAU_MAX_S = 0.4; // constante de tiempo con el suavizado al máximo (1)

const RAD = Math.PI / 180;

// Rangos admitidos de los ajustes: [mínimo, máximo].
export const RANGOS = {
  altura_ojos: [0.2, 3], vel_caminar: [0.1, 50], vel_volar: [0.1, 50],
  sensibilidad: [0.2, 3], suavizado: [0, 1], mano_intensidad: [0, 1],
};
// Devuelve ajustes válidos: lo que no sea del tipo del valor por defecto, no sea finito o salga de rango
// vuelve al valor por defecto.
export function normalizarAjustes(entrada, porDefecto) {
  const r = { ...porDefecto };
  const g = entrada && typeof entrada === 'object' ? entrada : {};
  for (const k of Object.keys(porDefecto)) {
    const v = g[k];
    if (typeof v !== typeof porDefecto[k]) continue;
    if (typeof v === 'number') {
      if (!Number.isFinite(v)) continue;
      const rg = RANGOS[k];
      if (rg && (v < rg[0] || v > rg[1])) continue;
    }
    r[k] = v;
  }
  return r;
}

// Distancia cámara-objetivo para el modo: la actual si es válida (0,5-50 m); si no, 5 m.
export function distanciaObjetivo(d) {
  return Number.isFinite(d) && d >= 0.5 && d <= 50 ? d : DIST_OBJETIVO;
}

// Pasos de la rueda a píxeles según deltaMode (0 píxeles, 1 líneas, 2 páginas).
export function deltaRuedaPx(deltaY, deltaMode) {
  return deltaY * (deltaMode === 1 ? 16 : deltaMode === 2 ? 800 : 1);
}

// Acciones activas a partir del conjunto de e.code pulsados (soltar una tecla no corta su equivalente).
export function accionesDesdeCodigos(codes) {
  const h = (...c) => c.some((x) => codes.has(x));
  return {
    teclas: {
      adelante: h('KeyW', 'ArrowUp'), atras: h('KeyS', 'ArrowDown'), izq: h('KeyA', 'ArrowLeft'),
      der: h('KeyD', 'ArrowRight'), subir: h('KeyE'), bajar: h('KeyQ'),
    },
    rapido: h('ShiftLeft', 'ShiftRight'), lento: h('KeyC'),
  };
}

export function limitarPitch(pitch, maxGrados = PITCH_MAX_GRADOS) {
  const m = maxGrados * RAD;
  return Math.max(-m, Math.min(m, pitch));
}

// Constante de tiempo (s) a partir del deslizador 0..1; 0 = sin suavizado (crudo).
export function tauDesdeSuavizado(s) {
  return Math.max(0, Math.min(1, s)) * TAU_MAX_S;
}

// Amortiguado exponencial independiente de los fps: tras un tiempo T converge igual con cualquier dt.
export function suavizar(actual, objetivo, k, dt) {
  const tau = tauDesdeSuavizado(k);
  if (tau <= 0 || dt <= 0) return tau <= 0 ? objetivo : actual;
  const a = 1 - Math.exp(-dt / tau);
  return actual + (objetivo - actual) * a;
}
export function suavizarV(actual, objetivo, k, dt) {
  return actual.map((v, i) => suavizar(v, objetivo[i], k, dt));
}

export function direccion(yaw, pitch) {
  const p = limitarPitch(pitch);
  return [-Math.sin(yaw) * Math.cos(p), Math.sin(p), -Math.cos(yaw) * Math.cos(p)];
}
export function objetivoDesdeMirada(pos, yaw, pitch, dist = DIST_OBJETIVO) {
  const d = direccion(yaw, pitch);
  return [pos[0] + d[0] * dist, pos[1] + d[1] * dist, pos[2] + d[2] * dist];
}
export function yawPitchDesdeDireccion(d) {
  const n = Math.hypot(d[0], d[1], d[2]) || 1;
  return { yaw: Math.atan2(-d[0], -d[2]), pitch: limitarPitch(Math.asin(Math.max(-1, Math.min(1, d[1] / n)))) };
}

// teclas: {adelante, atras, izq, der, subir, bajar}. Devuelve el desplazamiento [x,y,z] en dt segundos.
// Caminar: plano XZ (Q/E no actúan). Volar: además Y con subir/bajar. La diagonal se normaliza.
export function pasoMovimiento(teclas, yaw, modo, velocidad, multiplicador, dt) {
  const fx = -Math.sin(yaw), fz = -Math.cos(yaw);
  const rx = Math.cos(yaw), rz = -Math.sin(yaw);
  const av = (teclas.adelante ? 1 : 0) - (teclas.atras ? 1 : 0);
  const la = (teclas.der ? 1 : 0) - (teclas.izq ? 1 : 0);
  const vy = modo === 'volar' ? (teclas.subir ? 1 : 0) - (teclas.bajar ? 1 : 0) : 0;
  let x = fx * av + rx * la, y = vy, z = fz * av + rz * la;
  const n = Math.hypot(x, y, z);
  if (n < 1e-9) return [0, 0, 0];
  const f = (velocidad * multiplicador * dt) / n;
  return [x * f, y * f, z * f];
}

// Piso más alto cuya altura no supere los pies actuales + escalón; si no hay ninguno, 0.
export function alturaPiso(alturas, yPies, escalonMax = 0.5) {
  let mejor = null;
  for (const h of alturas) {
    if (h <= yPies + escalonMax + 1e-9 && (mejor === null || h > mejor)) mejor = h;
  }
  return mejor === null ? 0 : mejor;
}

// Cámara en mano: suma de senos con fases derivadas de la semilla. Devuelve desplazamientos locales
// (dx a la derecha, dy arriba, dz adelante, en m) y giros dyaw/dpitch (rad). Nunca hay roll.
function fase(semilla, i) {
  const x = Math.sin((semilla + 1) * 12.9898 + i * 78.233) * 43758.5453;
  return (x - Math.floor(x)) * Math.PI * 2;
}
export function temblor(t, intensidad, velocidadPaso, semilla = 1) {
  const cero = { dx: 0, dy: 0, dz: 0, dyaw: 0, dpitch: 0 };
  if (!(intensidad > 0)) return cero;
  const I = Math.min(intensidad, 1);
  const w = 2 * Math.PI;
  const paso = Math.max(0, Math.min(1, velocidadPaso / 1.4)); // 0 en reposo, 1 al paso normal
  const f = 1.8 * (0.6 + 0.4 * paso);                          // cadencia de pasos (Hz)
  // temblor leve de reposo
  let dx = 0.002 * Math.sin(w * 0.7 * t + fase(semilla, 0)) + 0.0015 * Math.sin(w * 1.9 * t + fase(semilla, 1));
  let dy = 0.002 * Math.sin(w * 0.9 * t + fase(semilla, 2)) + 0.0015 * Math.sin(w * 2.3 * t + fase(semilla, 3));
  let dyaw = 0.0012 * Math.sin(w * 0.6 * t + fase(semilla, 4)) + 0.0008 * Math.sin(w * 1.7 * t + fase(semilla, 5));
  let dpitch = 0.0012 * Math.sin(w * 0.8 * t + fase(semilla, 6)) + 0.0008 * Math.sin(w * 2.1 * t + fase(semilla, 7));
  // bamboleo al caminar, proporcional al paso
  dy += paso * 0.03 * Math.sin(w * f * t + fase(semilla, 8));
  dx += paso * 0.02 * Math.sin(w * f * 0.5 * t + fase(semilla, 9));
  dpitch += paso * 0.006 * Math.sin(w * f * t + fase(semilla, 10));
  dyaw += paso * 0.004 * Math.sin(w * f * 0.5 * t + fase(semilla, 11));
  return { dx: dx * I, dy: dy * I, dz: 0, dyaw: dyaw * I, dpitch: dpitch * I };
}

// Límites teóricos de temblor() con intensidad 1 (para pruebas y documentación).
export const TEMBLOR_MAX = { pos: 0.0035 + 0.05 + 1e-9, dy: 0.0035 + 0.03 + 1e-9, giro: 0.002 + 0.01 + 1e-9 };
