// JSON de escena <-> objetos three.js. El JSON es la fuente de verdad.
// Convención: Y arriba, metros; la posición de un objeto es el centro de su base.
import * as THREE from 'three';
import * as Man from './maniquies.js';
import * as Imp from './importar.js';

export const infoModelo = Imp.infoModelo;

// true si algún modelo de la escena todavía se está cargando (no debe capturarse el marcador de carga).
export function hayModelosCargando(objetos) {
  let pendiente = false;
  recorrer(objetos, (o) => {
    if (o.tipo === 'modelo' && o.archivo) {
      const inf = Imp.infoModelo(o.archivo);
      if (!inf || inf.estado === 'cargando') pendiente = true;
    }
  });
  return pendiente;
}
let alCambiarModelo = null; // función(archivo) que llama la app cuando un modelo termina de cargar o falla
export function ponerAlCambiarModelo(f) { alCambiarModelo = f; }

export const TIPOS_PRIMITIVA = ['caja', 'cilindro', 'esfera', 'cono', 'plano'];
export const TIPOS_MARCADOR = ['maniqui_humano', 'maniqui_cuadrupedo', 'modelo'];
export const ALTURA_MARCADOR = 1.7;

const NOMBRES = { caja: 'Caja', cilindro: 'Cilindro', esfera: 'Esfera', cono: 'Cono', plano: 'Plano', grupo: 'Grupo',
  maniqui_humano: 'Maniquí humano', maniqui_cuadrupedo: 'Maniquí cuadrúpedo', modelo: 'Modelo' };
export const nombreTipo = (t) => NOMBRES[t] || t;

export function escenaVacia() {
  return {
    version: '1.0', unidades: 'm', fondo: '#d9d9d9',
    camara: { posicion: [0, 1.6, 6], objetivo: [0, 1.2, 0], focal_mm: 35, sensor_mm: 36, aspecto: '16:9', resolucion: [1920, 1080] },
    objetos: [{ id: 'suelo', nombre: 'Suelo', tipo: 'plano', posicion: [0, 0, 0], dimensiones: [20, 0, 20], color: '#808080' }],
  };
}

export function dimensionesPorDefecto(tipo) {
  switch (tipo) {
    case 'caja': return [1, 1, 1];
    case 'cilindro': return [0.6, 1, 0.6];
    case 'esfera': return [1, 1, 1];
    case 'cono': return [0.8, 1, 0.8];
    case 'plano': return [4, 0, 4];
    default: return null;
  }
}

export function colorPorDefecto(tipo) {
  return { plano: '#808080', cilindro: '#555555', esfera: '#b0b0b0', cono: '#e08030' }[tipo] || '#a0a0a0';
}

export function redondear(valor) {
  if (typeof valor === 'number') return Math.round(valor * 1000) / 1000;
  if (Array.isArray(valor)) return valor.map(redondear);
  if (valor && typeof valor === 'object') {
    const o = {};
    for (const k of Object.keys(valor)) o[k] = redondear(valor[k]);
    return o;
  }
  return valor;
}

// ---- búsqueda en el árbol de datos
export function recorrer(objetos, fn, padre = null) {
  for (const o of objetos) {
    fn(o, padre);
    if (o.hijos) recorrer(o.hijos, fn, o);
  }
}
export function idsDuplicados(objetos) {
  const vistos = new Set(), dup = [];
  recorrer(objetos, (o) => { if (vistos.has(o.id) && !dup.includes(o.id)) dup.push(o.id); vistos.add(o.id); });
  return dup;
}
export function todosLosIds(objetos) {
  const s = new Set();
  recorrer(objetos, (o) => s.add(o.id));
  return s;
}
export function buscar(objetos, id, padre = null) {
  for (let i = 0; i < objetos.length; i++) {
    const o = objetos[i];
    if (o.id === id) return { obj: o, lista: objetos, indice: i, padre };
    if (o.hijos) {
      const r = buscar(o.hijos, id, o);
      if (r) return r;
    }
  }
  return null;
}
export function idUnico(base, usados) {
  base = (base || 'objeto').toLowerCase().replace(/[^a-z0-9_]/g, '_');
  let n = 1;
  let id = `${base}_${String(n).padStart(2, '0')}`;
  while (usados.has(id)) id = `${base}_${String(++n).padStart(2, '0')}`;
  return id;
}
export function esDescendiente(obj, idPosible) {
  let hallado = false;
  recorrer(obj.hijos || [], (o) => { if (o.id === idPosible) hallado = true; });
  return hallado;
}
export function clonarConIds(obj, usados) {
  const c = JSON.parse(JSON.stringify(obj));
  const base = c.id.replace(/_\d+$/, '');
  c.id = idUnico(base, usados);
  usados.add(c.id);
  if (c.nombre) c.nombre += ' (copia)';
  recorrer(c.hijos || [], (h) => {
    const nuevo = idUnico(h.id.replace(/_\d+$/, ''), usados);
    usados.add(nuevo);
    h.id = nuevo;
  });
  return c;
}

// ---- construcción three.js
function geometriaUnidad(tipo) {
  switch (tipo) {
    case 'caja': return new THREE.BoxGeometry(1, 1, 1);
    case 'cilindro': return new THREE.CylinderGeometry(0.5, 0.5, 1, 24);
    case 'esfera': return new THREE.SphereGeometry(0.5, 16, 12);
    case 'cono': return new THREE.ConeGeometry(0.5, 1, 24);
    case 'plano': { const g = new THREE.PlaneGeometry(1, 1); g.rotateX(-Math.PI / 2); return g; }
    default: return null;
  }
}

function crearMalla(d) {
  const t = d.tipo;
  let malla = null;
  if (TIPOS_PRIMITIVA.includes(t)) {
    const dim = d.dimensiones || dimensionesPorDefecto(t);
    const mat = new THREE.MeshLambertMaterial({ color: d.color || colorPorDefecto(t), side: t === 'plano' ? THREE.DoubleSide : THREE.FrontSide });
    malla = new THREE.Mesh(geometriaUnidad(t), mat);
    if (t === 'plano') malla.scale.set(dim[0], 1, dim[2]);
    else { malla.scale.set(dim[0], dim[1], dim[2]); malla.position.y = dim[1] / 2; }
  } else if (Man.esManiqui(t) && Man.hayDefiniciones()) {
    malla = Man.construir(d);
  } else if (TIPOS_MARCADOR.includes(t)) {
    const h = d.altura_m || ALTURA_MARCADOR;
    const inf = t === 'modelo' && d.archivo ? Imp.infoModelo(d.archivo) : null;
    const mat = new THREE.MeshLambertMaterial({ color: inf && inf.estado === 'error' ? '#cc3333' : (d.color || '#999999'), transparent: true, opacity: 0.45 });
    malla = new THREE.Mesh(new THREE.BoxGeometry(0.5 * h / ALTURA_MARCADOR, h, 0.3 * h / ALTURA_MARCADOR), mat);
    malla.position.y = h / 2;
    malla.userData.marcador = true;
  }
  return malla;
}

function montarModelo(g, d, marcador) {
  const plant = Imp.plantilla(d.archivo);
  if (!plant) return;
  if (marcador && marcador.parent === g) {
    g.remove(marcador);
    marcador.geometry.dispose();
    marcador.material.dispose();
  }
  g.add(Imp.instanciar(plant, d));
}

// Muestra el marcador mientras el modelo carga; al terminar lo sustituye (o lo pone en rojo si falla).
function colocarModelo(g, d, marcador) {
  const inf = Imp.infoModelo(d.archivo);
  if (inf && inf.estado === 'ok') return montarModelo(g, d, marcador);
  if (inf && inf.estado === 'error') return;
  Imp.cargarModelo(d.archivo)
    .then(() => { if (g.userData.vivo) montarModelo(g, d, marcador); })
    .catch(() => { if (marcador) marcador.material.color.set('#cc3333'); })
    .finally(() => { if (alCambiarModelo) alCambiarModelo(d.archivo); });
}

export function crearObjeto3D(d, mapa) {
  const g = new THREE.Group();
  g.userData.id = d.id;
  g.userData.vivo = true;
  g.userData.datos = d;
  g.position.fromArray(d.posicion || [0, 0, 0]);
  const r = d.rotacion_grados || [0, 0, 0];
  g.rotation.set(THREE.MathUtils.degToRad(r[0]), THREE.MathUtils.degToRad(r[1]), THREE.MathUtils.degToRad(r[2]), 'XYZ');
  g.visible = d.visible !== false;
  const malla = crearMalla(d);
  if (malla) {
    malla.userData.id = d.id;
    g.add(malla);
    if (malla.userData.articulaciones) { g.userData.articulaciones = malla.userData.articulaciones; g.userData.maniqui = malla; }
  }
  if (d.tipo === 'modelo' && d.archivo) colocarModelo(g, d, malla);
  if (!mapa.has(d.id)) mapa.set(d.id, g); // ids repetidos: manda el primero (igual que buscar y la animación)
  for (const h of d.hijos || []) g.add(crearObjeto3D(h, mapa));
  return g;
}

// Reconstruye el contenido de `raiz` a partir del JSON; devuelve Map id -> Group.
export function construirEscena(escena, raiz) {
  for (const c of [...raiz.children]) {
    raiz.remove(c);
    c.traverse((o) => {
      o.userData.vivo = false;
      if (o.geometry && !o.geometry.userData.cache) o.geometry.dispose();
      for (const m of Array.isArray(o.material) ? o.material : [o.material]) if (m && !m.userData.cache) m.dispose();
    });
  }
  const mapa = new Map();
  for (const d of escena.objetos) raiz.add(crearObjeto3D(d, mapa));
  return mapa;
}

// Vuelca posición/rotación de un Group a su dato; si cambió la escala, la absorbe en dimensiones.
export function volcarTransformacion(g) {
  const d = g.userData.datos;
  d.posicion = redondear(g.position.toArray());
  const rot = [g.rotation.x, g.rotation.y, g.rotation.z].map((v) => THREE.MathUtils.radToDeg(v));
  d.rotacion_grados = redondear(rot);
  const s = g.scale;
  if (Math.abs(s.x - 1) > 1e-6 || Math.abs(s.y - 1) > 1e-6 || Math.abs(s.z - 1) > 1e-6) {
    if (TIPOS_PRIMITIVA.includes(d.tipo)) {
      const dim = d.dimensiones || dimensionesPorDefecto(d.tipo);
      d.dimensiones = redondear([dim[0] * s.x, d.tipo === 'plano' ? dim[1] : dim[1] * s.y, dim[2] * s.z]);
    } else if (TIPOS_MARCADOR.includes(d.tipo)) {
      d.altura_m = redondear((d.altura_m || Man.alturaPorDefecto(d.tipo) || (Imp.infoModelo(d.archivo || '') || {}).altura || ALTURA_MARCADOR) * factorUniforme(s));
    }
    g.scale.set(1, 1, 1);
  }
}

// Factor de escala uniforme: el eje que más se alejó de 1 (maniquíes y modelos escalan solo por altura).
export function factorUniforme(s) {
  const dev = [s.x, s.y, s.z];
  return dev.reduce((mejor, v) => (Math.abs(v - 1) > Math.abs(mejor - 1) ? v : mejor), 1);
}

export function nuevoObjeto(tipo, usados) {
  const d = { id: idUnico(tipo, usados), nombre: nombreTipo(tipo), tipo, posicion: [0, 0, 0] };
  const dim = dimensionesPorDefecto(tipo);
  if (dim) d.dimensiones = dim;
  if (Man.esManiqui(tipo)) { d.altura_m = Man.alturaPorDefecto(tipo) || ALTURA_MARCADOR; d.color = Man.colorPorDefecto(tipo); }
  else if (tipo !== 'grupo') d.color = colorPorDefecto(tipo);
  if (tipo === 'grupo') d.hijos = [];
  return d;
}
