// Importación de modelos 3D (.glb, .gltf con datos incrustados y .obj): subida al servidor, carga con caché,
// normalización (origen en el centro de la base) e instanciado con escala uniforme por altura.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { OBJLoader } from 'three/addons/loaders/OBJLoader.js';

export const MAX_TRIANGULOS = 200000;
export const COLOR_MODELO = '#9a9a9a';
export const MAX_BYTES = 48 * 1024 * 1024; // cabe en el límite de 64 MiB del servidor una vez en base64
const plantillas = new Map(); // archivo -> Promise<Group plantilla>
const listas = new Map();     // archivo -> Group plantilla ya cargada
const info = new Map();       // archivo -> {estado, error, altura, triangulos}

export const infoModelo = (archivo) => info.get(archivo) || null;
export const plantilla = (archivo) => listas.get(archivo) || null;
export const nombreArchivo = (archivo) => archivo.split('/').pop();
export const urlModelo = (archivo) => '/api/modelos/' + encodeURIComponent(nombreArchivo(archivo));

export function contarTriangulos(raiz) {
  let n = 0;
  raiz.traverse((o) => {
    if (o.isMesh && o.geometry) {
      const g = o.geometry;
      n += (g.index ? g.index.count : (g.attributes.position ? g.attributes.position.count : 0)) / 3;
    }
  });
  return Math.round(n);
}

// Envuelve el modelo para que su origen sea el centro de la base de su caja envolvente.
export function normalizar(raiz, esObj) {
  raiz.updateMatrixWorld(true);
  const caja = new THREE.Box3().setFromObject(raiz);
  if (caja.isEmpty()) throw new Error('El modelo no tiene geometría');
  const centro = caja.getCenter(new THREE.Vector3());
  const tam = caja.getSize(new THREE.Vector3());
  const interno = new THREE.Group();
  interno.add(raiz);
  interno.position.set(-centro.x, -caja.min.y, -centro.z);
  const envoltorio = new THREE.Group();
  envoltorio.add(interno);
  envoltorio.traverse((o) => {
    if (!o.isMesh) return;
    if (!o.geometry.attributes.normal) o.geometry.computeVertexNormals();
    o.geometry.userData.cache = true;
    for (const m of Array.isArray(o.material) ? o.material : [o.material]) if (m) m.userData.cache = true;
  });
  envoltorio.userData = { altura: tam.y, ancho: tam.x, fondo: tam.z, triangulos: contarTriangulos(envoltorio), esObj };
  return envoltorio;
}

// Rechaza buffers/imágenes que no sean data: (solo se copia un archivo, no hay recursos externos).
export function validarUris(doc) {
  for (const clave of ['buffers', 'images']) {
    for (const it of (doc && doc[clave]) || []) {
      if (it && typeof it.uri === 'string' && !it.uri.startsWith('data:')) {
        throw new Error(`El modelo referencia un archivo externo (${clave}: ${it.uri.slice(0, 60)}); use un .glb o un .gltf con datos incrustados`);
      }
    }
  }
}
function jsonDeGlb(buffer) {
  const v = new DataView(buffer);
  if (buffer.byteLength < 20 || v.getUint32(0, true) !== 0x46546c67) return null;
  const largo = v.getUint32(12, true);
  if (v.getUint32(16, true) !== 0x4e4f534a || 20 + largo > buffer.byteLength) return null;
  return JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 20, largo)));
}

export function parsearModelo(extension, datos) {
  return new Promise((resolver, rechazar) => {
    try {
      if (extension === 'gltf') validarUris(JSON.parse(datos));
      else if (extension === 'glb') validarUris(jsonDeGlb(datos));
      if (extension === 'obj') return resolver(normalizar(new OBJLoader().parse(datos), true));
      new GLTFLoader().parse(datos, '', (g) => {
        try { resolver(normalizar(g.scene, false)); } catch (e) { rechazar(e); }
      }, (e) => rechazar(new Error('No se pudo leer el modelo: ' + (e && e.message ? e.message : e))));
    } catch (e) { rechazar(e); }
  });
}

export function cargarModelo(archivo) {
  if (plantillas.has(archivo)) return plantillas.get(archivo);
  info.set(archivo, { estado: 'cargando' });
  const p = (async () => {
    const ext = nombreArchivo(archivo).split('.').pop().toLowerCase();
    const r = await fetch(urlModelo(archivo));
    if (!r.ok) throw new Error(`No se pudo descargar ${archivo} (HTTP ${r.status})`);
    const datos = ext === 'obj' || ext === 'gltf' ? await r.text() : await r.arrayBuffer();
    const t = await parsearModelo(ext, datos);
    listas.set(archivo, t);
    info.set(archivo, { estado: 'ok', altura: Math.round(t.userData.altura * 1000) / 1000, triangulos: t.userData.triangulos });
    return t;
  })().catch((e) => {
    info.set(archivo, { estado: 'error', error: e.message });
    plantillas.delete(archivo);
    throw e;
  });
  plantillas.set(archivo, p);
  return p;
}

// Crea una instancia: escala uniforme para que la altura sea altura_m; OBJ (o color_plano) con material plano.
export function instanciar(plant, d) {
  const inst = plant.clone(true);
  const h = plant.userData.altura;
  if (d.altura_m && h > 1e-6) inst.scale.setScalar(d.altura_m / h);
  if (plant.userData.esObj || d.color_plano) {
    inst.traverse((o) => {
      if (o.isMesh) o.material = new THREE.MeshLambertMaterial({ color: d.color || COLOR_MODELO, side: THREE.DoubleSide });
    });
  }
  return inst;
}

function aBase64(buffer) {
  const bytes = new Uint8Array(buffer);
  let s = '';
  for (let i = 0; i < bytes.length; i += 0x8000) s += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
  return btoa(s);
}

// Sube el archivo al servidor; devuelve {archivo} o lanza Error con el mensaje del servidor.
export async function subirModelo(file) {
  if (file.size > MAX_BYTES) {
    throw new Error(`El archivo pesa ${(file.size / 1048576).toFixed(1)} MiB; el máximo es ${MAX_BYTES / 1048576} MiB`);
  }
  const base64 = aBase64(await file.arrayBuffer());
  const r = await fetch('/api/modelo', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ nombre: file.name, base64 }) });
  let cuerpo = null;
  try { cuerpo = await r.json(); } catch (_) { /* sin JSON */ }
  if (!r.ok) throw new Error((cuerpo && cuerpo.error) || `HTTP ${r.status}`);
  return cuerpo;
}
