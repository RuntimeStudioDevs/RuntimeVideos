// Locomoción procedural (sin three ni DOM): ruta, perfil de velocidad, suelo y ciclo de paso.
// Todo es función pura del tiempo: el mismo t da siempre la misma pose (la vista, la exportación y Node coinciden).
// Convenciones del maniquí: frente +Z, izquierda +X, rotación de cadera/hombro negativa en X = hacia delante,
// guiñada (rotacion_grados[1]) = atan2(dx, dz) de la dirección de marcha.

export const VEL_CAMINAR = 1.4;
export const VEL_CORRER = 3.5;
export const RAMPA_S = 0.3;       // arranque y frenado suaves
export const ESCALON_MAX = 0.5;   // igual criterio que el modo inmersivo
const RAD = Math.PI / 180;
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const suave = (u) => { u = clamp(u, 0, 1); return u * u * (3 - 2 * u); };
const lerp = (a, b, u) => a + (b - a) * u;

// ---------------------------------------------------------------- suelo (superficies de la escena base)
// Superficies horizontales (caja, cilindro, plano) con posición y giro en Y de grupos y objetos. Se ignoran los
// objetos ocultos (visible:false, con sus hijos), los girados en X o Z y los hijos de un objeto girado en X o Z
// (su transformación completa queda inclinada), los maniquíes y los modelos. Se usa la escena BASE: los vehículos
// que se mueven por animación no cuentan como suelo. Misma regla de piso que el modo inmersivo:
// la superficie más alta que no supere los pies + ESCALON_MAX; sin ninguna, 0.
export function superficies(escena, excluir = new Set()) {
  const lista = [];
  const rec = (objetos, px, py, pz, yaw, inclinado) => {
    const c = Math.cos(yaw), s = Math.sin(yaw);
    for (const o of objetos || []) {
      if (o.visible === false) continue;
      const p = o.posicion || [0, 0, 0];
      const rot = o.rotacion_grados || [0, 0, 0];
      const wx = px + c * p[0] + s * p[2], wz = pz - s * p[0] + c * p[2], wy = py + p[1];
      const oyaw = yaw + (rot[1] || 0) * RAD;
      const inclinadoO = inclinado || Math.abs(rot[0]) > 1e-6 || Math.abs(rot[2]) > 1e-6;
      if (!excluir.has(o.id) && !inclinadoO) {
        const d = o.dimensiones || [1, 1, 1];
        if (o.tipo === 'caja') lista.push({ k: 'caja', x: wx, z: wz, yaw: oyaw, hx: d[0] / 2, hz: d[2] / 2, top: wy + d[1] });
        else if (o.tipo === 'cilindro') lista.push({ k: 'cil', x: wx, z: wz, r: d[0] / 2, top: wy + d[1] });
        else if (o.tipo === 'plano') lista.push({ k: 'caja', x: wx, z: wz, yaw: oyaw, hx: d[0] / 2, hz: d[2] / 2, top: wy });
      }
      if (o.hijos && !excluir.has(o.id)) rec(o.hijos, wx, wy, wz, oyaw, inclinadoO);
    }
  };
  rec(escena.objetos, 0, 0, 0, 0, false);
  return lista;
}
export function alturasEn(sup, x, z) {
  const out = [];
  for (const s of sup) {
    if (s.k === 'cil') { if (Math.hypot(x - s.x, z - s.z) <= s.r) out.push(s.top); continue; }
    const dx = x - s.x, dz = z - s.z, c = Math.cos(s.yaw), sn = Math.sin(s.yaw);
    const lx = c * dx - sn * dz, lz = sn * dx + c * dz; // al sistema local de la caja
    if (Math.abs(lx) <= s.hx && Math.abs(lz) <= s.hz) out.push(s.top);
  }
  return out;
}
export function alturaPiso(alturas, yPies, escalonMax = ESCALON_MAX) {
  let mejor = null;
  for (const h of alturas) if (h <= yPies + escalonMax + 1e-9 && (mejor === null || h > mejor)) mejor = h;
  return mejor === null ? 0 : mejor;
}

// Altura de los pies a lo largo de una ruta recorrida con `perfil`, simulada por pasos de DT_SUELO s: sube a lo
// sumo SUBIDA_MS m/s y, si el suelo baja, cae en CAIDA_S s (no rampa). Parte de la altura y0.
export const CAIDA_S = 0.15, SUBIDA_MS = 0.4, DT_SUELO = 1 / 20;
export function alturaRuta(sup, rt, perfil, tau, y0) {
  tau = clamp(tau, 0, perfil.T);
  let y = y0, caida = null;
  const paso = (k, yk) => { // y en (k+1)·DT a partir de y en k·DT
    const t0 = k * DT_SUELO;
    const p = puntoEn(rt, perfil.dist(t0));
    const objetivo = alturaPiso(alturasEn(sup, p[0], p[1]), yk);
    if (caida) {
      const u = clamp((t0 + DT_SUELO - caida.t0) / CAIDA_S, 0, 1);
      const r = caida.y0 + (caida.y1 - caida.y0) * u;
      if (u >= 1) caida = null;
      return r;
    }
    if (objetivo < yk - 1e-4) {
      caida = { t0, y0: yk, y1: objetivo };
      return yk + (objetivo - yk) * clamp(DT_SUELO / CAIDA_S, 0, 1);
    }
    if (objetivo > yk + 1e-4) return Math.min(objetivo, yk + SUBIDA_MS * DT_SUELO);
    return yk;
  };
  const n = Math.floor(tau / DT_SUELO + 1e-9);
  for (let k = 0; k < n; k++) y = paso(k, y);
  const resto = tau - n * DT_SUELO;
  if (resto > 1e-9) { const y1 = paso(n, y); y += (y1 - y) * (resto / DT_SUELO); }
  return y;
}

// ---------------------------------------------------------------- ruta
export function prepararRuta(ruta) {
  const cum = [0];
  for (let i = 1; i < ruta.length; i++) cum.push(cum[i - 1] + Math.hypot(ruta[i][0] - ruta[i - 1][0], ruta[i][1] - ruta[i - 1][1]));
  return { ruta, cum, largo: cum[cum.length - 1] };
}
export function puntoEn(rt, s) {
  const { ruta, cum } = rt;
  s = clamp(s, 0, rt.largo);
  let i = 1;
  while (i < ruta.length - 1 && cum[i] < s) i++;
  const seg = cum[i] - cum[i - 1] || 1;
  const u = (s - cum[i - 1]) / seg;
  return [lerp(ruta[i - 1][0], ruta[i][0], u), lerp(ruta[i - 1][1], ruta[i][1], u)];
}
const rumbo = (a, b) => Math.atan2(b[0] - a[0], b[1] - a[1]); // guiñada (rad) de a hacia b
function difAng(a, b) { let d = b - a; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return d; }
// Rumbo en la distancia s, con giro suavizado alrededor de cada vértice.
export function rumboEn(rt, s, ventana = 1.0) {
  const { ruta, cum } = rt;
  s = clamp(s, 0, rt.largo);
  for (let k = 1; k < ruta.length - 1; k++) {
    const w = Math.min(ventana, (cum[k] - cum[k - 1]) / 2, (cum[k + 1] - cum[k]) / 2);
    if (w > 0 && Math.abs(s - cum[k]) < w) {
      const h0 = rumbo(ruta[k - 1], ruta[k]), h1 = rumbo(ruta[k], ruta[k + 1]);
      return h0 + difAng(h0, h1) * suave((s - (cum[k] - w)) / (2 * w));
    }
  }
  let i = 1;
  while (i < ruta.length - 1 && cum[i] <= s) i++;
  return rumbo(ruta[i - 1], ruta[i]);
}

// ---------------------------------------------------------------- perfil de velocidad
// Recorre `largo` en `T` segundos con rampas de `r` s al arrancar y al frenar. v(τ) y d(τ).
export function perfil(largo, T, r = RAMPA_S) {
  r = Math.min(r, T / 2);
  const vc = largo / Math.max(1e-9, T - r);
  return {
    T, r, vc,
    vel(tau) {
      if (tau <= 0 || tau >= T) return 0;
      if (tau < r) return vc * tau / r;
      if (tau > T - r) return vc * (T - tau) / r;
      return vc;
    },
    dist(tau) {
      if (tau <= 0) return 0;
      if (tau >= T) return largo;
      if (tau < r) return vc * tau * tau / (2 * r);
      if (tau <= T - r) return vc * r / 2 + vc * (tau - r);
      const q = T - tau;
      return largo - vc * q * q / (2 * r);
    },
  };
}

// Tiempo total de una locomoción: hasta - desde si hay hasta; si no, largo / velocidad + rampa.
export function duracionLocomocion(largo, velocidad, hastaMenosDesde) {
  if (hastaMenosDesde > 0) return hastaMenosDesde;
  return largo / velocidad + RAMPA_S;
}

// ---------------------------------------------------------------- ciclo de paso humano
// Longitud de un ciclo completo (dos pasos) según la velocidad y la altura: más veloz, zancada más larga.
export function longitudCiclo(v, H, humano = true) {
  return humano ? (0.88 + 0.414 * v) * (H / 1.75) : (0.45 + 0.3 * v) * (H / 0.6);
}
// Fase (ciclos) acumulada en forma cerrada. La longitud de ciclo es k·(a + b·v); con el perfil trapezoidal
// la velocidad es lineal en cada rampa y la integral de v / Lc tiene primitiva analítica (sin recorrer el tiempo).
const COEF_CICLO = (H, humano) => (humano ? { a: 0.88, b: 0.414, k: H / 1.75 } : { a: 0.45, b: 0.3, k: H / 0.6 });
export function faseEn(perfilLoc, tau, H, humano) {
  const { a, b, k } = COEF_CICLO(H, humano);
  const { T, r, vc } = perfilLoc;
  const G = (v) => (v / b - (a / (b * b)) * Math.log(1 + (b * v) / a)) / k; // ∫ v / Lc dv
  const Fr = (r / vc) * G(vc);
  const Fc = (vc / (k * (a + b * vc)));
  tau = clamp(tau, 0, T);
  if (tau < r) return (r / vc) * G((vc * tau) / r);
  if (tau <= T - r) return Fr + Fc * (tau - r);
  const q = T - tau;
  return 2 * Fr + Fc * (T - 2 * r) - (r / vc) * G((vc * q) / r);
}

// Pose (articulación -> [x,y,z] en grados) del ciclo humano en fase `fase` (ciclos) y velocidad v.
// Longitud de la pierna (cadera a suela) del maniquí humano, en metros, para la altura H.
export const largoPierna = (H) => 0.49 * H;
// `H` es la altura del maniquí: la amplitud de cadera sale de la longitud de ciclo para que la zancada
// (2·L·sen(Ah) por paso) sea la distancia que avanza el cuerpo por paso (sin patinaje, sin cinemática inversa).
export function amplitudCadera(v, H, correr) {
  const Ah = Math.asin(clamp(longitudCiclo(Math.max(v, 0.3), H, true) / (4 * largoPierna(H)), 0.05, 0.95)) / RAD;
  return Math.min(correr ? 60 : 40, 0.9 * Ah); // 0,9: zancada algo corta (dentro de la tolerancia) para no superar 15° por fotograma a 30 fps
}
export function marchaHumana(fase, v, correr, H = 1.75) {
  const th = 2 * Math.PI * fase;
  const Ah = amplitudCadera(v, H, correr);
  const Ka = correr ? Math.min(60, 30 + 9 * v) : 30 + 7 * v, Kb = correr ? 12 : 5;
  const Aa = (correr ? 0.9 : 0.75) * Ah;
  const pierna = (ph) => {
    const t = th + ph;
    const cadera = -Ah * Math.sin(t);
    const rodilla = Kb + Ka * Math.pow(0.5 + 0.5 * Math.cos(t - 0.35), 1.5);
    const tobillo = clamp(-0.5 * (cadera + rodilla), -35, 30);
    return [cadera, rodilla, tobillo];
  };
  const [cI, rI, tI] = pierna(0), [cD, rD, tD] = pierna(Math.PI);
  const sI = Math.sin(th), Cb = correr ? 60 : 12, Ca = correr ? 15 : 12;
  // Torsión: la cadera que avanza gira hacia delante. Con guiñada positiva = izquierda, la cadera izquierda (+X)
  // avanza (+Z) con guiñada NEGATIVA; el torso contrarresta (los hombros giran al revés que las caderas).
  const twist = -(correr ? 9 : 4) * Math.sin(th);
  const lean = correr ? 12 : 3;
  const pose = {
    cadera_izq: [cI, 0, 0], rodilla_izq: [rI, 0, 0], tobillo_izq: [tI, 0, 0],
    cadera_der: [cD, 0, 0], rodilla_der: [rD, 0, 0], tobillo_der: [tD, 0, 0],
    hombro_izq: [Aa * sI, 0, correr ? 5 : 3], hombro_der: [-Aa * sI, 0, correr ? -5 : -3],
    codo_izq: [-(Cb + Ca * (0.5 - 0.5 * sI)), 0, 0], codo_der: [-(Cb + Ca * (0.5 + 0.5 * sI)), 0, 0],
    pelvis: [0, twist, 0], columna: [lean, -1.8 * twist, 1.5 * Math.sin(th)],
  };
  // raíz: rebote vertical (el más bajo en el apoyo doble) y balanceo lateral, en fracción de la altura
  const raiz = [0.008 * Math.sin(th), (correr ? 0.028 : 0.012) * Math.cos(2 * th), 0];
  return { pose, raiz, amplitud: Ah };
}

// Cuadrúpedo: marcha en diagonales (delantera izquierda con trasera derecha).
export function marchaCuadrupedo(fase, v) {
  const th = 2 * Math.PI * fase;
  const A = clamp(14 + 9 * v, 8, 40);
  const pata = (ph, delantera) => {
    const t = th + ph;
    const sw = Math.max(0, Math.cos(t - 0.35));
    return { cad: -A * Math.sin(t), flex: delantera ? 6 + 20 * sw : 15 + 30 * sw };
  };
  const di = pata(0, true), dd = pata(Math.PI, true), ti = pata(Math.PI, false), td = pata(0, false);
  const pose = {
    hombro_del_izq: [di.cad, 0, 0], codo_del_izq: [di.flex, 0, 0],
    hombro_del_der: [dd.cad, 0, 0], codo_del_der: [dd.flex, 0, 0],
    cadera_tras_izq: [ti.cad, 0, 0], rodilla_tras_izq: [ti.flex, 0, 0],
    cadera_tras_der: [td.cad, 0, 0], rodilla_tras_der: [td.flex, 0, 0],
    cola_1: [10, 10 * Math.sin(th), 0], cola_2: [0, -6 * Math.sin(th), 0],
    cuello: [3 * Math.sin(2 * th), 0, 0],
  };
  return { pose, raiz: [0, 0.01 * Math.cos(2 * th), 0], amplitud: A };
}

export const ARTICULACIONES_HUMANO = ['cadera_izq', 'rodilla_izq', 'tobillo_izq', 'cadera_der', 'rodilla_der', 'tobillo_der',
  'hombro_izq', 'hombro_der', 'codo_izq', 'codo_der', 'pelvis', 'columna'];
export const ARTICULACIONES_CUADRUPEDO = ['hombro_del_izq', 'codo_del_izq', 'hombro_del_der', 'codo_del_der',
  'cadera_tras_izq', 'rodilla_tras_izq', 'cadera_tras_der', 'rodilla_tras_der', 'cola_1', 'cola_2', 'cuello'];

export { clamp, suave, lerp, difAng, RAD };
