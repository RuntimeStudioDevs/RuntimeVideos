// Cámara con focal en mm, aspecto fijo, marco, referencia superpuesta y controles de órbita.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

export const ASPECTOS = { '16:9': 16 / 9, '9:16': 9 / 16, '1:1': 1, '4:3': 4 / 3, '3:4': 3 / 4 };
export const RESOLUCIONES = { '16:9': [1920, 1080], '9:16': [1080, 1920], '1:1': [1080, 1080], '4:3': [1440, 1080], '3:4': [1080, 1440] };
export const VISTA_POR_DEFECTO = { posicion: [0, 1.6, 6], objetivo: [0, 1.2, 0], focal_mm: 35 };

export function crearCamara(canvas) {
  const camara = new THREE.PerspectiveCamera(40, 16 / 9, 0.05, 2000);
  const controles = new OrbitControls(camara, canvas);
  controles.enableDamping = false;
  controles.mouseButtons = { LEFT: THREE.MOUSE.ROTATE, MIDDLE: THREE.MOUSE.DOLLY, RIGHT: THREE.MOUSE.PAN };
  return { camara, controles };
}

// focal_mm del estado es la fuente de verdad: se reaplica tras cualquier cambio de aspect.
export function fijarFocal(camara, datos) {
  camara.filmGauge = datos.sensor_mm || 36;
  camara.setFocalLength(datos.focal_mm);
  camara.updateProjectionMatrix();
}

export function aplicarCamara(camara, controles, datos) {
  camara.aspect = ASPECTOS[datos.aspecto] || 16 / 9;
  fijarFocal(camara, datos);
  camara.position.fromArray(datos.posicion);
  controles.target.fromArray(datos.objetivo);
  camara.lookAt(controles.target);
  controles.update();
}

export function leerCamara(camara, controles, datos) {
  datos.posicion = camara.position.toArray().map((v) => Math.round(v * 1000) / 1000);
  datos.objetivo = controles.target.toArray().map((v) => Math.round(v * 1000) / 1000);
  return datos;
}

// Resolución coherente con el aspecto (tolerancia 1 %) y con ancho y alto pares. Devuelve {res, cambiada}.
export function ajustarResolucion(res, aspecto) {
  const r = ASPECTOS[aspecto] || 16 / 9;
  const par = (v) => Math.max(64, Math.round(v / 2) * 2);
  let [w, h] = res;
  const coherente = h > 0 && Math.abs(w / h - r) / r <= 0.01 && w % 2 === 0 && h % 2 === 0;
  if (coherente) return { res: [w, h], cambiada: false };
  w = par(w);
  h = par(w / r);
  return { res: [w, h], cambiada: true };
}

// Mayor rectángulo con la proporción del aspecto que cabe en el visor, centrado.
export function rectanguloEncuadre(anchoVisor, altoVisor, aspecto) {
  const r = ASPECTOS[aspecto] || 16 / 9;
  let w = anchoVisor, h = w / r;
  if (h > altoVisor) { h = altoVisor; w = h * r; }
  w = Math.max(1, Math.floor(w)); h = Math.max(1, Math.floor(h));
  return { w, h, x: Math.floor((anchoVisor - w) / 2), y: Math.floor((altoVisor - h) / 2) };
}

// Dimensiona canvas e imagen de referencia exactamente igual y actualiza la proyección.
export function ajustarVista(visor, canvas, renderer, camara, imgRef, datosCamara) {
  const rc = rectanguloEncuadre(visor.clientWidth, visor.clientHeight, datosCamara.aspecto);
  renderer.setSize(rc.w, rc.h, false);
  for (const el of [canvas, imgRef]) {
    el.style.left = rc.x + 'px'; el.style.top = rc.y + 'px';
    el.style.width = rc.w + 'px'; el.style.height = rc.h + 'px';
  }
  camara.aspect = rc.w / rc.h;
  fijarFocal(camara, datosCamara);
  return rc;
}
