// Previz 3D: arranque, estado, deshacer/rehacer, interfaz y comunicación con el servidor.
import * as THREE from 'three';
import { TransformControls } from 'three/addons/controls/TransformControls.js';
import * as Esc from './escena.js';
import * as Cam from './camara.js';
import * as Man from './maniquies.js';
import * as Grab from './grabacion.js';
import * as Imp from './importar.js';
import * as Anim from './animacion.js';
import { ModoInmersivo, AJUSTES_POR_DEFECTO } from './inmersivo.js';
import { normalizarAjustes } from './inmersivo_logica.js';

const $ = (id) => document.getElementById(id);
const visor = $('visor'), lienzo = $('lienzo'), imgRef = $('ref-img');

// ------------------------------------------------------------------ estado
let escena = Esc.escenaVacia();
let mapa = new Map();
let seleccionId = null;
let generacionEscena = 0; // se incrementa al recargar o deshacer/rehacer: invalida importaciones en curso
let grabando = null;      // Grabadora activa
let reproduccion = null;  // {id, t0, previa}
let exportacion = null;   // {cancelar, i, total, id}
let fpsSalida = 30;
let ultimoResultado = '';
let ultimaGrabacion = '';
let artSel = null; // articulación seleccionada del maniquí seleccionado
let infoServidor = { proyecto: '', toma: '', previz: '', referencia: null, escena_existe: false };
let sucio = false;
let gridVisible = true;
let edicionN = 0;       // contador de ediciones (detecta cambios durante un guardado o una carga)
let guardando = false;  // PUT de escena en vuelo
let cargando = false;
let bloqueoGuardado = null; // texto del motivo si la última lectura falló: no se guarda para no pisar el archivo
let orbitando = false;
let animT = null;       // instante de animación mostrado; null = escena base
let animPlay = null;    // reproducción de la línea de tiempo {t0, desde}
let animPrevia = null;  // instante mostrado antes de grabar (para restaurarlo)
let versionEscena;      // versión de escena.json conocida (undefined hasta la primera carga)
let avisoVersion = null;
const hist = { pila: [], idx: -1 };
const lectura = { alt: null, dist: null };

// ------------------------------------------------------------------ three.js
const renderer = new THREE.WebGLRenderer({ canvas: lienzo, antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5));
const scene = new THREE.Scene();
scene.add(new THREE.HemisphereLight(0xffffff, 0x888888, 1.6));
const sol = new THREE.DirectionalLight(0xffffff, 1.4);
sol.position.set(5, 10, 7);
scene.add(sol);
const grid = new THREE.GridHelper(40, 40, 0x444444, 0x999999);
grid.position.y = 0.002;
scene.add(grid);
const raiz = new THREE.Group();
scene.add(raiz);
const { camara, controles } = Cam.crearCamara(lienzo);
const gizmo = new TransformControls(camara, lienzo);
const gizmoHelper = gizmo.getHelper();
scene.add(gizmoHelper);
let helperSel = null;
let inm = null; // modo inmersivo (se crea al final del módulo)

// ------------------------------------------------------------------ render bajo demanda
let renderPend = false;
const marcasFrames = [];
let temporizadorFps = null;
function pedirRender() {
  if (!renderPend) { renderPend = true; requestAnimationFrame(dibujar); }
}
function dibujar(t) {
  renderPend = false;
  if (helperSel) helperSel.update();
  renderer.render(scene, camara);
  marcasFrames.push(t);
  while (marcasFrames.length > 30) marcasFrames.shift();
  const dt = t - marcasFrames[0];
  $('fps').textContent = marcasFrames.length > 2 && dt > 0 ? `${Math.round(((marcasFrames.length - 1) * 1000) / dt)} fps` : '-- fps';
  clearTimeout(temporizadorFps);
  temporizadorFps = setTimeout(() => { marcasFrames.length = 0; $('fps').textContent = '-- fps'; }, 1200);
}

function estado(msg, esError = false) {
  const e = $('estado');
  e.textContent = msg;
  e.className = esError ? 'error' : '';
  if (esError) console.error(msg);
}
function actualizarEstadoSucio() {
  if (sucio) estado('Cambios sin guardar');
}

// Redondea a 3 decimales salvo las trayectorias (ya vienen a 4 decimales).
function redondearEscena(e) {
  const tr = e.trayectorias;
  const r = Esc.redondear(e);
  if (tr) r.trayectorias = tr;
  return r;
}
// Toda edición desde un panel o el árbol vuelve antes a la escena base: los datos nunca reciben valores animados.
for (const id of ['izq', 'p-objeto', 'p-referencia', 'p-escena']) {
  for (const ev of ['input', 'change', 'click']) $(id).addEventListener(ev, () => { if (animT !== null) volverABase(); }, true);
}
function marcarSucio() { sucio = true; edicionN++; }
const ocupado = () => !!(grabando || reproduccion || exportacion);

// ------------------------------------------------------------------ historial
function sincronizarCamara() {
  if (inm && inm.activo) return; // en primera persona la cámara de la escena no se toca
  Cam.leerCamara(camara, controles, escena.camara);
}
function instantanea() {
  sincronizarCamara();
  return JSON.stringify(escena);
}
function iniciarHistorial() {
  hist.pila = [instantanea()];
  hist.idx = 0;
  botonesHistorial();
}
function botonesHistorial() {
  const b = !!(reproduccion || exportacion || (inm && inm.activo));
  $('b-deshacer').disabled = b || hist.idx <= 0;
  $('b-rehacer').disabled = b || hist.idx >= hist.pila.length - 1;
}
// Editar siempre edita la escena BASE: salvo que se pida lo contrario, la vista vuelve a la base.
function confirmar(mantenerAnim = false) {
  if (!mantenerAnim) { animT = null; animPlay = null; }
  escena = redondearEscena(escena);
  const s = instantanea();
  if (s !== hist.pila[hist.idx]) {
    hist.pila = hist.pila.slice(0, hist.idx + 1);
    hist.pila.push(s);
    if (hist.pila.length > 100) hist.pila.shift();
    hist.idx = hist.pila.length - 1;
    marcarSucio();
    actualizarEstadoSucio();
  }
  botonesHistorial();
  reconstruir();
}
function restaurar(delta) {
  if (ocupado()) return estado('Termine la grabación, reproducción o exportación antes de deshacer', true);
  const nuevo = hist.idx + delta;
  if (nuevo < 0 || nuevo >= hist.pila.length) return;
  animT = null; animPlay = null;
  generacionEscena++;
  hist.idx = nuevo;
  const restaurada = JSON.parse(hist.pila[nuevo]);
  // La vista de cámara actual se conserva; el resto de la cámara viene de la instantánea.
  sincronizarCamara();
  restaurada.camara.posicion = escena.camara.posicion;
  restaurada.camara.objetivo = escena.camara.objetivo;
  escena = restaurada;
  marcarSucio();
  actualizarEstadoSucio();
  botonesHistorial();
  Cam.aplicarCamara(camara, controles, escena.camara);
  reconstruir();
}

// ------------------------------------------------------------------ escena 3D
function reconstruir() {
  gizmo.detach();
  if (helperSel) { scene.remove(helperSel); helperSel.dispose(); helperSel = null; }
  scene.background = new THREE.Color(escena.fondo || '#d9d9d9');
  mapa = Esc.construirEscena(escena, raiz);
  if (seleccionId && !mapa.has(seleccionId)) seleccionId = null;
  if (seleccionId) engancharSeleccion();
  grid.visible = gridVisible;
  ajustarVistaActual();
  pintarArbol();
  pintarPanelObjeto();
  pintarPanelCamara();
  pintarPanelReferencia();
  pintarPanelEscena();
  pintarPanelGrabacion();
  if (animT !== null && escena.animacion) Anim.aplicar(Anim.evaluar(escena, animT), mapa); else animT = null;
  pintarLinea();
  pedirRender();
}
function engancharSeleccion() {
  const g = mapa.get(seleccionId);
  if (!g) return;
  const tipo = g.userData.datos.tipo;
  if (artSel && !(g.userData.articulaciones && g.userData.articulaciones.has(artSel)) && !Man.esTraslacion(tipo, artSel)) artSel = null;
  const art = artSel && g.userData.articulaciones ? g.userData.articulaciones.get(artSel) : null;
  if (artSel && Man.esTraslacion(tipo, artSel)) {
    gizmo.detach(); // desplazamiento_raiz solo se edita con los deslizadores del panel
  } else if (art) {
    gizmo.attach(art);
    gizmo.setSpace('local');
    gizmo.setMode('rotate');
    Man.resaltar(g.userData.maniqui, artSel);
  } else {
    gizmo.attach(g);
    gizmo.setSpace('world');
    if (tipo === 'grupo' && gizmo.mode === 'scale') gizmo.setMode('translate');
  }
  helperSel = new THREE.BoxHelper(g, 0xffd400);
  scene.add(helperSel);
}
function seleccionarArticulacion(nombre) {
  artSel = nombre;
  const g = seleccionId ? mapa.get(seleccionId) : null;
  if (g && g.userData.maniqui) Man.resaltar(g.userData.maniqui, null);
  seleccionar(seleccionId);
  if (nombre && g && Man.esTraslacion(g.userData.datos.tipo, nombre)) estado('Desplazamiento de la raíz: use los deslizadores del panel (no tiene gizmo). Esc vuelve al objeto completo.');
  else if (nombre) estado(`Articulación: ${Man.etiqueta(g.userData.datos.tipo, nombre)} (E rota; Esc vuelve al objeto completo)`);
}
function seleccionar(id) {
  if (id !== seleccionId) artSel = null;
  seleccionId = id;
  gizmo.detach();
  if (helperSel) { scene.remove(helperSel); helperSel.dispose(); helperSel = null; }
  if (id) engancharSeleccion();
  pintarArbol();
  pintarPanelObjeto();
  pedirRender();
}
function ajustarVistaActual() {
  if (exportacion) return; // durante la exportación el renderer mantiene el tamaño de salida
  Cam.ajustarVista(visor, lienzo, renderer, camara, imgRef, escena.camara);
  pedirRender();
}
function datosSel() {
  const r = seleccionId ? Esc.buscar(escena.objetos, seleccionId) : null;
  return r ? r.obj : null;
}

// ------------------------------------------------------------------ gizmo y selección
gizmo.addEventListener('change', pedirRender);
gizmo.addEventListener('objectChange', () => {
  const g = gizmo.object;
  if (gizmo.mode === 'scale' && g && g.userData.datos && Esc.TIPOS_MARCADOR.includes(g.userData.datos.tipo)) {
    g.scale.setScalar(Esc.factorUniforme(g.scale)); // maniquíes y modelos escalan de forma uniforme (altura_m)
  }
});
gizmo.addEventListener('dragging-changed', (e) => {
  controles.enabled = !e.value;
  if (!e.value) setTimeout(finArrastre, 0);
});
// Si hay un instante de animación a la vista y se agarra el gizmo, se vuelve antes a la escena base: se edita
// siempre la base (así el arrastre parte de la posición real, no de la animada).
window.addEventListener('pointerdown', (e) => {
  if (e.target === lienzo && animT !== null && gizmo.object && gizmo.axis) volverABase();
}, true);
function finArrastre() {
  const g = seleccionId ? mapa.get(seleccionId) : null;
  if (!g) return;
  if (animT !== null || grabando) { // nunca se vuelca a la base un Object3D en estado animado
    volverABase();
    return estado('Edición descartada: había un instante de animación a la vista. Pulse Base y edite de nuevo', true);
  }
  if (artSel && g.userData.maniqui) {
    const d = datosSel();
    if (!d || !g.userData.articulaciones.has(artSel)) return;
    Man.escribirPose(d, artSel, Man.leerArticulacion(g.userData.maniqui, artSel));
    return confirmar();
  }
  Esc.volcarTransformacion(g);
  confirmar();
}
controles.addEventListener('change', () => { actualizarLecturaCamara(); pedirRender(); });
controles.addEventListener('start', () => { orbitando = true; });
controles.addEventListener('end', () => { orbitando = false; marcarSucio(); actualizarEstadoSucio(); });

let apretado = null;
lienzo.addEventListener('pointerdown', (e) => { apretado = { x: e.clientX, y: e.clientY, boton: e.button }; });
lienzo.addEventListener('pointerup', (e) => {
  if (reproduccion || exportacion || (inm && inm.activo)) { apretado = null; return; } // en primera persona el clic solo mira
  if (!apretado || apretado.boton !== 0 || e.button !== 0) return;
  const mov = Math.hypot(e.clientX - apretado.x, e.clientY - apretado.y);
  apretado = null;
  if (mov > 4 || gizmo.dragging || gizmo.axis !== null) return;
  const r = lienzo.getBoundingClientRect();
  const ndc = new THREE.Vector2(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
  const rc = new THREE.Raycaster();
  rc.setFromCamera(ndc, camara);
  const hit = rc.intersectObjects(raiz.children, true).find((h) => h.object.visible);
  if (!hit) return seleccionar(null);
  let o = hit.object;
  while (o.parent && o.parent !== raiz) o = o.parent;
  if (o.userData.id === seleccionId && o.userData.maniqui && hit.object.userData.articulacion) {
    return seleccionarArticulacion(hit.object.userData.articulacion);
  }
  seleccionar(o.userData.id || null);
});

// ------------------------------------------------------------------ acciones sobre objetos
function anadir(tipo) {
  if (ocupado()) return estado('No se puede añadir mientras se graba, reproduce o exporta', true);
  const usados = Esc.todosLosIds(escena.objetos);
  const nuevo = Esc.nuevoObjeto(tipo, usados);
  const sel = datosSel();
  if (sel && sel.tipo === 'grupo') sel.hijos ??= [];
  const lista = sel && sel.tipo === 'grupo' ? sel.hijos : escena.objetos;
  lista.push(nuevo);
  seleccionId = nuevo.id;
  confirmar();
}
function borrar() {
  if (ocupado()) return estado('No se puede borrar mientras se graba, reproduce o exporta', true);
  const r = seleccionId ? Esc.buscar(escena.objetos, seleccionId) : null;
  if (!r) return;
  // Pistas de animación del objeto y de sus descendientes: se borran con él (deshacer las recupera).
  const ids = Esc.todosLosIds([r.obj]);
  const pistas = escena.animacion ? escena.animacion.pistas.filter((p) => ids.has(p.objeto)) : [];
  // Acciones del objeto, o que lo usan como vehículo u objetivo de la mirada (quedarían apuntando a la nada).
  const usaObjeto = (a) => ids.has(a.objeto) || ids.has(a.vehiculo) || (typeof a.objetivo === 'string' && ids.has(a.objetivo));
  const acciones = escena.animacion ? (escena.animacion.acciones || []).filter(usaObjeto) : [];
  const total = pistas.length + acciones.length;
  if (total && !confirm(`El objeto tiene ${pistas.length} pista(s) y ${acciones.length} acción(es) de animación (${[...pistas, ...acciones].map((p) => p.id).join(', ')}). Se borrarán junto con él${acciones.some((a) => ids.has(a.vehiculo)) ? '; quien se subía a ese vehículo volverá a su posición base' : ''}; Deshacer las recupera. ¿Continuar?`)) return;
  if (pistas.length) escena.animacion.pistas = escena.animacion.pistas.filter((p) => !ids.has(p.objeto));
  if (acciones.length) escena.animacion.acciones = escena.animacion.acciones.filter((a) => !usaObjeto(a));
  r.lista.splice(r.indice, 1);
  seleccionId = null;
  confirmar();
}
function duplicar() {
  if (ocupado()) return estado('No se puede duplicar mientras se graba, reproduce o exporta', true);
  const r = seleccionId ? Esc.buscar(escena.objetos, seleccionId) : null;
  if (!r) return;
  const copia = Esc.clonarConIds(r.obj, Esc.todosLosIds(escena.objetos));
  copia.posicion = [copia.posicion[0] + 0.5, copia.posicion[1], copia.posicion[2]];
  r.lista.splice(r.indice + 1, 0, copia);
  seleccionId = copia.id;
  confirmar();
}
function enfocar() {
  const g = seleccionId ? mapa.get(seleccionId) : null;
  if (!g) return;
  const caja = new THREE.Box3().setFromObject(g);
  if (caja.isEmpty()) return;
  const esfera = caja.getBoundingSphere(new THREE.Sphere());
  const centro = esfera.center;
  const dir = camara.position.clone().sub(controles.target).normalize();
  const fov = THREE.MathUtils.degToRad(camara.fov) / 2;
  const dist = Math.max(esfera.radius, 0.1) * 1.3 / Math.tan(fov * Math.min(1, camara.aspect));
  controles.target.copy(centro);
  camara.position.copy(centro).addScaledVector(dir, dist);
  controles.update();
  marcarSucio();
  pedirRender();
}
function mover(id, nuevoPadreId) {
  const r = Esc.buscar(escena.objetos, id);
  if (!r) return;
  const g = mapa.get(id);
  const mundo = g.getWorldPosition(new THREE.Vector3());
  const qMundo = g.getWorldQuaternion(new THREE.Quaternion());
  let qLocal = qMundo.clone();
  let destino = escena.objetos;
  if (nuevoPadreId) {
    const p = Esc.buscar(escena.objetos, nuevoPadreId);
    if (!p || p.obj.id === id || Esc.esDescendiente(r.obj, nuevoPadreId)) return estado('Movimiento no válido (ciclo)', true);
    const gp = mapa.get(nuevoPadreId);
    gp.worldToLocal(mundo);
    qLocal = gp.getWorldQuaternion(new THREE.Quaternion()).invert().multiply(qMundo);
    if (!p.obj.hijos) p.obj.hijos = [];
    destino = p.obj.hijos;
  }
  r.lista.splice(r.indice, 1);
  r.obj.posicion = Esc.redondear(mundo.toArray());
  const eu = new THREE.Euler().setFromQuaternion(qLocal, 'XYZ');
  r.obj.rotacion_grados = Esc.redondear([eu.x, eu.y, eu.z].map((v) => THREE.MathUtils.radToDeg(v)));
  destino.push(r.obj);
  confirmar();
}

// ------------------------------------------------------------------ construcción de UI
function el(tag, props = {}, ...hijos) {
  const e = document.createElement(tag);
  Object.assign(e, props);
  e.append(...hijos);
  return e;
}
function fila(etiqueta, ...ctrls) {
  return el('div', { className: 'fila' }, el('label', { textContent: etiqueta }), ...ctrls);
}
function inputNum(valor, paso, alCambiar, min, max, deshab = false) {
  const i = el('input', { type: 'number', value: String(Math.round(valor * 1000) / 1000), step: String(paso), disabled: deshab });
  if (min !== undefined) i.min = String(min);
  if (max !== undefined) i.max = String(max);
  i.addEventListener('change', () => {
    let v = parseFloat(i.value);
    if (!Number.isFinite(v)) return pintarTodoPanel();
    if (min !== undefined) v = Math.max(min, v);
    if (max !== undefined) v = Math.min(max, v);
    alCambiar(v);
  });
  return i;
}
function vec3(valores, paso, alCambiar, deshabilitados = []) {
  const caja = el('div', { className: 'vec' });
  valores.forEach((v, k) => {
    caja.append(inputNum(v, paso, (nv) => { const c = [...valores]; c[k] = nv; alCambiar(c); }, undefined, undefined, deshabilitados.includes(k)));
  });
  return caja;
}
function pintarTodoPanel() { pintarPanelObjeto(); pintarPanelCamara(); }

function pintarArbol() {
  const cont = $('arbol');
  cont.replaceChildren();
  const construir = (lista) => {
    const ul = el('ul');
    for (const o of lista) {
      const etiqueta = `${o.nombre || o.id} [${Esc.nombreTipo(o.tipo)}]`;
      const d = el('div', { textContent: etiqueta, title: o.id });
      if (o.visible === false) d.classList.add('oculto');
      if (o.id === seleccionId) d.classList.add('sel');
      d.addEventListener('click', () => seleccionar(o.id));
      const li = el('li', {}, d);
      if (o.hijos && o.hijos.length) li.append(construir(o.hijos));
      ul.append(li);
    }
    return ul;
  };
  cont.append(construir(escena.objetos));
}

function pintarPanelObjeto() {
  const cont = $('p-objeto');
  cont.replaceChildren();
  const d = datosSel();
  if (!d) { cont.append(el('p', { className: 'ayuda', textContent: 'Sin selección. Haz clic en un objeto del visor o del árbol.' })); return; }
  const edit = (fn) => { fn(d); confirmar(); };
  cont.append(fila('Nombre', Object.assign(el('input', { type: 'text', value: d.nombre || '' }), {})));
  cont.lastChild.querySelector('input').addEventListener('change', (e) => edit((o) => { o.nombre = e.target.value; }));
  const idIn = el('input', { type: 'text', value: d.id });
  idIn.addEventListener('change', () => {
    const nuevo = idIn.value.trim();
    const usados = Esc.todosLosIds(escena.objetos);
    if (!/^[a-z0-9_]+$/.test(nuevo)) { estado('Id no válido: use a-z, 0-9 y _', true); idIn.value = d.id; return; }
    if (nuevo !== d.id && usados.has(nuevo)) { estado('Id ya usado por otro objeto', true); idIn.value = d.id; return; }
    if (nuevo !== d.id && escena.animacion) { // las pistas y las acciones siguen al objeto
      for (const p of escena.animacion.pistas) if (p.objeto === d.id) p.objeto = nuevo;
      for (const a of escena.animacion.acciones || []) {
        if (a.objeto === d.id) a.objeto = nuevo;
        if (a.vehiculo === d.id) a.vehiculo = nuevo;
        if (a.objetivo === d.id) a.objetivo = nuevo;
      }
    }
    d.id = nuevo; seleccionId = nuevo; confirmar();
  });
  cont.append(fila('Id', idIn));
  cont.append(fila('Tipo', el('span', { textContent: Esc.nombreTipo(d.tipo) })));
  const sel = el('select');
  sel.append(el('option', { value: '', textContent: '(raíz)' }));
  const actual = Esc.buscar(escena.objetos, d.id).padre;
  Esc.recorrer(escena.objetos, (o) => {
    if (o.tipo === 'grupo' && o.id !== d.id && !Esc.esDescendiente(d, o.id)) sel.append(el('option', { value: o.id, textContent: o.nombre || o.id }));
  });
  sel.value = actual ? actual.id : '';
  sel.addEventListener('change', () => mover(d.id, sel.value || null));
  cont.append(fila('Padre', sel));
  cont.append(fila('Posición', vec3(d.posicion, 0.05, (v) => edit((o) => { o.posicion = v; }))));
  cont.append(fila('Rotación °', vec3(d.rotacion_grados || [0, 0, 0], 1, (v) => edit((o) => { o.rotacion_grados = v; }))));
  if (Esc.TIPOS_PRIMITIVA.includes(d.tipo)) {
    const dim = d.dimensiones || Esc.dimensionesPorDefecto(d.tipo);
    cont.append(fila('Dimens. (m)', vec3(dim, 0.05, (v) => edit((o) => { o.dimensiones = v; }), d.tipo === 'plano' ? [1] : [])));
  }
  if (Esc.TIPOS_MARCADOR.includes(d.tipo)) {
    cont.append(fila('Altura (m)', inputNum(d.altura_m || Man.alturaPorDefecto(d.tipo) || (Esc.infoModelo(d.archivo || '') || {}).altura || Esc.ALTURA_MARCADOR, 0.05, (v) => edit((o) => { o.altura_m = Math.max(0.01, v); }), 0.01)));
    if (Man.esManiqui(d.tipo) && Man.hayDefiniciones()) pintarControlesManiqui(cont, d);
    else if (d.tipo === 'modelo') pintarControlesModelo(cont, d);
    else cont.append(el('p', { className: 'nota', textContent: 'Marcador provisional. Los datos (pose, altura, archivo) se conservan al guardar.' }));
  }
  if (d.tipo !== 'grupo') {
    const col = el('input', { type: 'color', value: d.color || (Man.esManiqui(d.tipo) ? Man.colorPorDefecto(d.tipo) : Esc.colorPorDefecto(d.tipo)) });
    col.addEventListener('change', () => edit((o) => { o.color = col.value; }));
    cont.append(fila('Color', col));
  }
  const vis = el('input', { type: 'checkbox', checked: d.visible !== false });
  vis.addEventListener('change', () => edit((o) => { o.visible = vis.checked; }));
  cont.append(fila('Visible', vis));
}

function pintarControlesModelo(cont, d) {
  const inf = d.archivo ? Esc.infoModelo(d.archivo) : null;
  cont.append(fila('Archivo', el('span', { textContent: d.archivo || '(sin archivo)', title: d.archivo || '' })));
  if (!d.archivo) { cont.append(el('p', { className: 'nota', textContent: 'Este objeto no tiene archivo de modelo.' })); return; }
  if (!inf || inf.estado === 'cargando') cont.append(el('p', { className: 'ayuda', textContent: 'Cargando modelo…' }));
  else if (inf.estado === 'error') cont.append(el('p', { className: 'nota', style: 'color:#f88', textContent: 'Error al cargar el modelo: ' + inf.error }));
  else {
    cont.append(el('p', { className: 'ayuda', textContent: `Altura medida del modelo: ${inf.altura} m (unidades nativas, se asume metros); ${inf.triangulos} triángulos. Indique "Altura (m)" para escalarlo de forma uniforme.` }));
    if (inf.triangulos > Imp.MAX_TRIANGULOS) cont.append(el('p', { className: 'nota', textContent: `Aviso: más de ${Imp.MAX_TRIANGULOS} triángulos; puede ir lento en gráfica integrada.` }));
  }
  const plano = el('input', { type: 'checkbox', checked: !!d.color_plano });
  plano.addEventListener('change', () => { if (plano.checked) d.color_plano = true; else delete d.color_plano; confirmar(); });
  cont.append(fila('Color plano', plano));
  if (/\.obj$/i.test(d.archivo)) cont.append(el('p', { className: 'ayuda', textContent: 'Los .obj siempre usan color plano (se cargan sin su .mtl).' }));
}

function pintarControlesManiqui(cont, d) {
  const g = mapa.get(d.id);
  const raizM = g && g.userData.maniqui;
  if (!raizM) return;
  const def = Man.definicion(d.tipo);
  const desc = Man.articulacionesDesconocidas(d.tipo, d.pose);
  if (desc.length) cont.append(el('p', { className: 'nota', textContent: `Articulaciones desconocidas (se conservan al guardar): ${desc.join(', ')}` }));
  const sel = el('select');
  sel.append(el('option', { value: '', textContent: '(objeto completo)' }));
  for (const n of Man.listaArticulaciones(d.tipo)) sel.append(el('option', { value: n, textContent: Man.etiqueta(d.tipo, n) }));
  sel.value = artSel || '';
  sel.addEventListener('change', () => seleccionarArticulacion(sel.value || null));
  cont.append(fila('Articulación', sel));
  if (artSel) {
    const trasl = Man.esTraslacion(d.tipo, artSel);
    const lim = Man.limites(d.tipo, artSel);
    const actual = [...((d.pose || {})[artSel] || [0, 0, 0])];
    ['x', 'y', 'z'].forEach((ej, k) => {
      const min = trasl ? -1 : (lim[ej] ? lim[ej][0] : -180);
      const max = trasl ? 1 : (lim[ej] ? lim[ej][1] : 180);
      const paso = trasl ? 0.01 : 1;
      const num = inputNum(actual[k], paso, (v) => { actual[k] = v; Man.aplicarArticulacion(raizM, artSel, actual); Man.escribirPose(d, artSel, actual); confirmar(); }, min, max);
      const rango = el('input', { type: 'range', min: String(min), max: String(max), step: String(paso), value: String(Math.min(max, Math.max(min, actual[k]))) });
      rango.addEventListener('input', () => { actual[k] = parseFloat(rango.value); num.value = rango.value; Man.aplicarArticulacion(raizM, artSel, actual); pedirRender(); });
      rango.addEventListener('change', () => { Man.escribirPose(d, artSel, actual); confirmar(); });
      cont.append(fila(ej.toUpperCase() + (trasl ? ' (x altura)' : ' °'), rango, num));
    });
    const b1 = el('button', { textContent: 'Restablecer articulación' });
    b1.addEventListener('click', () => { Man.escribirPose(d, artSel, [0, 0, 0]); confirmar(); });
    cont.append(b1);
  }
  const b2 = el('button', { textContent: 'Restablecer pose' });
  b2.title = 'Pone a cero todas las articulaciones conocidas (incluidas las manos); conserva las claves desconocidas';
  b2.addEventListener('click', () => { Man.restablecerPose(d); confirmar(); });
  cont.append(b2);
  const presetSel = (etiq, grupo, nombres, alElegir) => {
    const s = el('select');
    s.append(el('option', { value: '', textContent: '(elegir)' }));
    for (const n of nombres) s.append(el('option', { value: n, textContent: Man.etiquetaPreset(d.tipo, grupo, n) }));
    s.addEventListener('change', () => { if (s.value) alElegir(s.value); });
    cont.append(fila(etiq, s));
  };
  presetSel('Pose', 'cuerpo', Object.keys(def.presets_cuerpo), (n) => { Man.aplicarPresetCuerpo(d, n); confirmar(); });
  if (def.presets_mano) {
    presetSel('Mano izq.', 'mano', Object.keys(def.presets_mano), (n) => { Man.aplicarPresetMano(d, n, 'izq'); confirmar(); });
    presetSel('Mano der.', 'mano', Object.keys(def.presets_mano), (n) => { Man.aplicarPresetMano(d, n, 'der'); confirmar(); });
  }
}

function actualizarLecturaCamara() {
  if (!lectura.alt) return;
  lectura.alt.textContent = `${camara.position.y.toFixed(2)} m`;
  lectura.dist.textContent = `${camara.position.distanceTo(controles.target).toFixed(2)} m`;
}
function pintarPanelCamara() {
  const cont = $('p-camara');
  cont.replaceChildren();
  const c = escena.camara;
  const aplicar = () => { Cam.aplicarCamara(camara, controles, { ...c, posicion: camara.position.toArray(), objetivo: controles.target.toArray() }); };
  const num = inputNum(c.focal_mm, 1, (v) => { c.focal_mm = v; aplicar(); confirmar(); }, 8, 600);
  const rango = el('input', { type: 'range', min: '12', max: '300', step: '1', value: String(Math.min(300, Math.max(12, c.focal_mm))) });
  rango.addEventListener('input', () => { c.focal_mm = parseFloat(rango.value); num.value = rango.value; aplicar(); pedirRender(); });
  rango.addEventListener('change', () => confirmar());
  cont.append(fila('Focal (mm)', num), fila('', rango));
  const asp = el('select');
  for (const a of Object.keys(Cam.ASPECTOS)) asp.append(el('option', { value: a, textContent: a }));
  asp.value = c.aspecto;
  asp.addEventListener('change', () => { c.aspecto = asp.value; c.resolucion = [...Cam.RESOLUCIONES[asp.value]]; confirmar(); });
  cont.append(fila('Aspecto', asp));
  const res = c.resolucion || Cam.RESOLUCIONES[c.aspecto];
  cont.append(fila('Resolución', vec2(res, (v) => {
    const aj = Cam.ajustarResolucion(v.map((x) => Math.round(x)), c.aspecto);
    c.resolucion = aj.res;
    confirmar();
    if (aj.cambiada) estado(`Resolución ajustada al aspecto ${c.aspecto}: ${aj.res[0]}x${aj.res[1]} (ancho y alto pares)`);
  })));
  lectura.alt = el('span');
  lectura.dist = el('span');
  cont.append(fila('Altura cám.', lectura.alt), fila('Dist. objetivo', lectura.dist));
  const b = el('button', { textContent: 'Vista por defecto' });
  b.addEventListener('click', () => {
    Object.assign(c, { posicion: [...Cam.VISTA_POR_DEFECTO.posicion], objetivo: [...Cam.VISTA_POR_DEFECTO.objetivo], focal_mm: Cam.VISTA_POR_DEFECTO.focal_mm });
    Cam.aplicarCamara(camara, controles, c);
    confirmar();
  });
  cont.append(b);
  actualizarLecturaCamara();
}
function vec2(valores, alCambiar) {
  const caja = el('div', { className: 'vec' });
  valores.forEach((v, k) => {
    caja.append(inputNum(v, 1, (nv) => { const r = [...valores]; r[k] = nv; alCambiar(r); }, 64, 7680));
  });
  return caja;
}

function pintarPanelReferencia() {
  const cont = $('p-referencia');
  cont.replaceChildren();
  if (!infoServidor.referencia) {
    imgRef.hidden = true;
    cont.classList.add('deshab');
    cont.append(el('p', { className: 'ayuda', textContent: 'No hay referencia. Copia una imagen como previz/referencia.png (o .jpg/.webp) en la toma y pulsa Recargar.' }));
    return;
  }
  cont.classList.remove('deshab');
  if (!escena.referencia) escena.referencia = {};
  const r = escena.referencia;
  if (r.opacidad === undefined) r.opacidad = 0.5;
  if (r.visible === undefined) r.visible = true;
  const aplicarRef = () => { imgRef.hidden = !r.visible; imgRef.style.opacity = String(r.opacidad); pedirRender(); };
  if (!imgRef.src.includes('/api/referencia')) imgRef.src = '/api/referencia?' + Date.now();
  const rango = el('input', { type: 'range', min: '0', max: '100', step: '1', value: String(Math.round(r.opacidad * 100)) });
  rango.addEventListener('input', () => { r.opacidad = parseInt(rango.value, 10) / 100; aplicarRef(); });
  rango.addEventListener('change', () => { marcarSucio(); confirmarSinReconstruir(); });
  const vis = el('input', { type: 'checkbox', checked: r.visible });
  vis.addEventListener('change', () => { r.visible = vis.checked; aplicarRef(); confirmarSinReconstruir(); });
  cont.append(el('p', { className: 'ayuda', textContent: infoServidor.referencia }));
  const aviso = el('p', { className: 'nota', hidden: true });
  const revisarProporcion = () => {
    if (!imgRef.naturalWidth) return;
    const rf = imgRef.naturalWidth / imgRef.naturalHeight, re = Cam.ASPECTOS[escena.camara.aspecto];
    aviso.hidden = Math.abs(rf / re - 1) <= 0.02;
    aviso.textContent = `La foto es ${imgRef.naturalWidth}:${imgRef.naturalHeight} y el encuadre es ${escena.camara.aspecto}; recórtala o cambia el aspecto.`;
  };
  imgRef.onload = revisarProporcion;
  revisarProporcion();
  cont.append(aviso, fila('Opacidad', rango), fila('Visible', vis));
  aplicarRef();
}
function confirmarSinReconstruir() {
  const s = instantanea();
  if (s !== hist.pila[hist.idx]) {
    hist.pila = hist.pila.slice(0, hist.idx + 1);
    hist.pila.push(s);
    if (hist.pila.length > 100) hist.pila.shift();
    hist.idx = hist.pila.length - 1;
    marcarSucio();
    actualizarEstadoSucio();
    botonesHistorial();
  }
}

function pintarPanelEscena() {
  const cont = $('p-escena');
  cont.replaceChildren();
  const col = el('input', { type: 'color', value: escena.fondo || '#d9d9d9' });
  col.addEventListener('change', () => { escena.fondo = col.value; confirmar(); });
  const g = el('input', { type: 'checkbox', checked: gridVisible });
  g.addEventListener('change', () => { gridVisible = g.checked; grid.visible = gridVisible; pedirRender(); });
  let n = 0;
  Esc.recorrer(escena.objetos, () => n++);
  cont.append(fila('Fondo', col), fila('Cuadrícula 1 m', g), el('p', { className: 'ayuda', textContent: `${n} objetos. Unidades: metros, Y arriba.` }));
}

// ------------------------------------------------------------------ servidor
async function api(ruta, opciones = {}) {
  if (opciones.body !== undefined) opciones.headers = { ...(opciones.headers || {}), 'Content-Type': 'application/json' };
  const r = await fetch(ruta, opciones);
  let cuerpo = null;
  try { cuerpo = await r.json(); } catch (_) { /* sin JSON */ }
  return { ok: r.ok, status: r.status, cuerpo };
}
// Envío idempotente (p. ej. un fotograma: el servidor sobrescribe por índice): reintenta solo los fallos de red.
async function apiConReintentos(ruta, opciones, intentos = 3) {
  for (let n = 1; ; n++) {
    try { return await api(ruta, { ...opciones }); } catch (e) {
      if (n >= intentos) throw e;
      await new Promise((ok) => setTimeout(ok, 300 * n));
    }
  }
}
function normalizar(e) {
  e.camara.sensor_mm = e.camara.sensor_mm || 36;
  e.camara.resolucion = e.camara.resolucion || [...Cam.RESOLUCIONES[e.camara.aspecto]];
  e.fondo = e.fondo || '#d9d9d9';
  return e;
}
async function cargar() {
  if (cargando) return;
  cargando = true;
  generacionEscena++;
  const edicionInicial = edicionN;
  let errorDef = null;
  try {
    if (!Man.hayDefiniciones()) {
      try {
        const rd = await fetch('./maniquies_def.json');
        if (!rd.ok) throw new Error(`HTTP ${rd.status}`);
        Man.cargarDefiniciones(await rd.json());
      } catch (e) { errorDef = 'No se pudieron cargar los maniquíes (maniquies_def.json): ' + e.message; }
    }
    const est = await api('/api/estado');
    if (est.ok) infoServidor = est.cuerpo;
    $('info-toma').textContent = `${infoServidor.proyecto} / ${infoServidor.toma}`;
    const rv = await api('/api/escena/version');
    const r = await api('/api/escena');
    if (!r.ok && r.status !== 404) throw new Error(`no se pudo leer escena.json (HTTP ${r.status})`);
    if (edicionN !== edicionInicial) { // se editó durante la carga: no se pisa lo editado
      estado('Carga descartada: se editó mientras cargaba. Pulse Recargar si quiere la versión de disco', true);
      return;
    }
    animT = null; animPlay = null;
    versionEscena = rv.ok ? rv.cuerpo.version : null;
    bloqueoGuardado = null;
    avisoVersion = null;
    ocultarAviso();
    escena = r.ok ? normalizar(r.cuerpo) : Esc.escenaVacia();
    imgRef.removeAttribute('src');
    seleccionId = null;
    Cam.aplicarCamara(camara, controles, escena.camara);
    iniciarHistorial();
    reconstruir();
    sucio = false;
    const dup = Esc.idsDuplicados(escena.objetos);
    estado(r.ok ? 'Escena cargada'
      : 'Sin escena guardada: escena vacía');
    if (dup.length) estado(`Aviso: ids de objeto repetidos (${dup.join(', ')}); solo se usa el primero de cada uno. Corríjalos en escena.json`, true);
    if (errorDef) estado(errorDef + '. Los maniquíes se muestran como marcadores.', true);
    if (errorDef) $('info-toma').textContent += ' | ERROR: maniquíes no cargados';
  } catch (e) {
    // Un fallo de lectura NO es una escena vacía: se avisa y se bloquea el guardado para no sobrescribir el archivo.
    bloqueoGuardado = e.message;
    estado('No se pudo cargar: ' + e.message + '. No se guarda hasta recargar con éxito', true);
  } finally {
    cargando = false;
  }
}
async function guardar() {
  if (ocupado()) return estado('Termine la grabación, reproducción o exportación antes de guardar', true);
  if (guardando) return;
  if (bloqueoGuardado) return estado('No se puede guardar: la última lectura de escena.json falló (' + bloqueoGuardado + '). Pulse Recargar', true);
  if (animT !== null) { animPlay = null; mostrarAnim(null); } // se guarda siempre la base
  sincronizarCamara();
  const datos = redondearEscena(JSON.parse(JSON.stringify(escena)));
  if (infoServidor.referencia) {
    datos.referencia = { archivo: infoServidor.referencia, opacidad: (escena.referencia || {}).opacidad ?? 0.5, visible: (escena.referencia || {}).visible ?? true };
  } else {
    delete datos.referencia;
  }
  const edicionAntes = edicionN;
  guardando = true;
  try {
    const r = await api('/api/escena', { method: 'PUT', body: JSON.stringify(datos) });
    if (!r.ok) {
      const errs = (r.cuerpo && r.cuerpo.errores) || [];
      estado('Error al guardar: ' + ((r.cuerpo && r.cuerpo.error) || r.status) + (errs.length ? ' | ' + errs.slice(0, 5).join(' ; ') : ''), true);
      return;
    }
    if (edicionN === edicionAntes) sucio = false; // si se editó durante el envío, sigue habiendo cambios sin guardar
    if (r.cuerpo.version !== undefined) { versionEscena = r.cuerpo.version; ocultarAviso(); }
    infoServidor.escena_existe = true;
    estado('Guardado' + (r.cuerpo.respaldo ? ` (respaldo: ${r.cuerpo.respaldo})` : ''));
  } catch (e) {
    estado('Error al guardar: ' + e.message, true);
  } finally {
    guardando = false;
  }
}
// Oculta grid, gizmo y selección y dimensiona el renderer a w x h; devuelve la función que lo restaura.
function prepararRenderOculto(w, h) {
  const vis = { grid: grid.visible, gizmo: gizmoHelper.visible, sel: helperSel ? helperSel.visible : false };
  const pr = renderer.getPixelRatio();
  const gm = seleccionId ? mapa.get(seleccionId) : null;
  if (artSel && gm && gm.userData.maniqui) Man.resaltar(gm.userData.maniqui, null);
  grid.visible = false; gizmoHelper.visible = false;
  if (helperSel) helperSel.visible = false;
  renderer.setPixelRatio(1);
  renderer.setSize(w, h, false);
  camara.aspect = w / h;
  Cam.fijarFocal(camara, escena.camara);
  return () => {
    grid.visible = vis.grid; gizmoHelper.visible = vis.gizmo;
    if (helperSel) helperSel.visible = vis.sel;
    if (artSel && gm && gm.userData.maniqui) Man.resaltar(gm.userData.maniqui, artSel);
    renderer.setPixelRatio(pr);
    ajustarVistaActual();
  };
}
function resolucionEfectiva() {
  return Cam.ajustarResolucion(escena.camara.resolucion || Cam.RESOLUCIONES[escena.camara.aspecto], escena.camara.aspecto);
}
async function capturar() {
  // Con solo una grabación en curso se puede capturar: el render fuera de pantalla no mueve la cámara
  // ni lo que registra la Grabadora (restaura aspecto y tamaño al terminar).
  if (reproduccion || exportacion) return estado('Termine la reproducción o exportación antes de capturar', true);
  if (Esc.hayModelosCargando(escena.objetos)) return estado('Espera a que terminen de cargar los modelos', true);
  const { res: [w, h], cambiada } = resolucionEfectiva();
  if (cambiada) estado(`La resolución no coincidía con el aspecto; se captura a ${w}x${h}`, true);
  let url;
  const restaurarVista = prepararRenderOculto(w, h);
  try {
    renderer.render(scene, camara);
    url = lienzo.toDataURL('image/png');
  } finally {
    restaurarVista();
  }
  try {
    const r = await api('/api/captura', { method: 'POST', body: JSON.stringify({ png_base64: url }) });
    if (!r.ok) return estado('Error al capturar: ' + ((r.cuerpo && r.cuerpo.error) || r.status), true);
    estado(`Captura guardada: ${r.cuerpo.ruta} (${r.cuerpo.ancho}x${r.cuerpo.alto})`);
  } catch (e) {
    estado('Error al capturar: ' + e.message, true);
  }
}

// ------------------------------------------------------------------ grabación, reproducción y exportación
function camaraActual() {
  if (inm && inm.activo) return inm.camaraActual();
  return { posicion: camara.position.toArray(), objetivo: controles.target.toArray(), focal_mm: escena.camara.focal_mm };
}
function aplicarMuestra(m, aspecto = null) {
  if (aspecto) camara.aspect = aspecto; // exportación: aspecto del tamaño de salida antes de fijar la focal
  camara.position.fromArray(m.posicion);
  camara.lookAt(new THREE.Vector3().fromArray(m.objetivo));
  Cam.fijarFocal(camara, { ...escena.camara, focal_mm: m.focal_mm });
}
function restaurarCamaraPrevia(previa) {
  Cam.aplicarCamara(camara, controles, previa);
  actualizarLecturaCamara();
}
function copiaCamara() {
  const c = JSON.parse(JSON.stringify(escena.camara));
  Cam.leerCamara(camara, controles, c); // no modifica escena.camara
  return c;
}

function iniciarGrabacion() {
  if (ocupado()) return estado('Hay otra operación en curso', true);
  animPlay = null;
  animPrevia = animT;
  if (Anim.duracion(escena)) mostrarAnim(0); // la animación arranca en 0:00 junto con la grabación
  grabando = new Grab.Grabadora(camaraActual);
  $('rec').hidden = false;
  estado('Grabando: mueva la cámara con el ratón o cambie la focal (G para detener)');
  pintarPanelGrabacion();
  requestAnimationFrame(bucleGrabacion);
}
function bucleGrabacion(t) {
  if (!grabando) return;
  grabando.tick(t);
  if (Anim.duracion(escena)) mostrarAnim(grabando.transcurrido);
  $('rec').textContent = 'REC ' + Grab.formatoTiempo(grabando.transcurrido);
  pedirRender();
  if (grabando.transcurrido >= Grab.LIMITE_GRABACION_S) {
    detenerGrabacion();
    return estado(`Se alcanzó el límite de ${Grab.LIMITE_GRABACION_S} s: grabación detenida`, true);
  }
  requestAnimationFrame(bucleGrabacion);
}
function detenerGrabacion() {
  if (!grabando) return;
  const muestras = grabando.detener();
  grabando = null;
  $('rec').hidden = true;
  animT = animPrevia; // la vista vuelve al estado previo
  if (muestras.length < 2) { restaurarAnimPrevia(); pintarPanelGrabacion(); return estado('Grabación vacía: no se guardó', true); }
  const tray = { id: Grab.siguienteId(escena.trayectorias), fps: fpsSalida, muestras };
  const dur = Grab.duracion(tray);
  if (!escena.trayectorias) escena.trayectorias = [];
  escena.trayectorias.push(tray);
  confirmar(true);
  ultimaGrabacion = '';
  estado(`Trayectoria ${tray.id}: ${dur.toFixed(1)} s, ${muestras.length} muestras (cambios sin guardar)`);
}
function alternarGrabacion() { if (grabando) detenerGrabacion(); else iniciarGrabacion(); }

function reproducir(id) {
  if (inm && inm.activo) inm.salir();
  if (ocupado()) return;
  const tray = (escena.trayectorias || []).find((x) => x.id === id);
  if (!tray) return;
  if (tray.muestras.length < 2) return estado('La trayectoria necesita al menos 2 muestras', true);
  animPlay = null;
  reproduccion = { id, t0: null, previa: copiaCamara(), animPrevia: animT };
  controles.enabled = false;
  gizmo.enabled = false;
  pintarPanelGrabacion();
  requestAnimationFrame(bucleReproduccion);
}
function bucleReproduccion(t) {
  if (!reproduccion) return;
  const tray = (escena.trayectorias || []).find((x) => x.id === reproduccion.id);
  if (!tray || tray.muestras.length < 2) return detenerReproduccion();
  if (reproduccion.t0 === null) reproduccion.t0 = t;
  const seg = (t - reproduccion.t0) / 1000;
  aplicarMuestra(Grab.interpolar(tray, seg));
  if (Anim.duracion(escena)) mostrarAnim(tray.muestras[0].t + seg); // convención: la animación usa el t de las muestras
  pedirRender();
  if (seg >= Grab.duracion(tray)) return detenerReproduccion();
  requestAnimationFrame(bucleReproduccion);
}
function detenerReproduccion() {
  if (!reproduccion) return;
  const previa = reproduccion.previa;
  const animPrev = reproduccion.animPrevia;
  reproduccion = null;
  animT = animPrev;
  restaurarAnimPrevia();
  controles.enabled = true;
  gizmo.enabled = true;
  restaurarCamaraPrevia(previa);
  pintarPanelGrabacion();
  pedirRender();
}

function borrarTrayectoria(id) {
  if (ocupado()) return;
  escena.trayectorias = (escena.trayectorias || []).filter((x) => x.id !== id);
  if (!escena.trayectorias.length) delete escena.trayectorias;
  confirmar(true);
}

// Durante la reproducción y la exportación nada puede cambiar la escena ni la cámara.
function aplicarBloqueo() {
  const b = !!(reproduccion || exportacion);
  const bi = b || !!(inm && inm.activo);
  for (const id of ['izq', 'p-objeto', 'p-camara', 'p-referencia', 'p-escena']) $(id).inert = bi || (!!grabando && id !== 'p-camara');
  gizmo.enabled = !(bi || grabando || reproduccion || exportacion);
  $('p-inmersivo').inert = b;
  for (const id of ['b-guardar', 'b-capturar']) $(id).disabled = b;
  $('b-recargar').disabled = bi;
  $('linea').inert = bi || !!grabando;
  if (bi) animPlay = null;
  botonesHistorial();
}

function actualizarProgreso() {
  const barra = $('prog-export'), txt = $('prog-texto');
  if (!exportacion || !barra) return;
  barra.max = exportacion.total;
  barra.value = exportacion.i;
  txt.textContent = `Exportando ${exportacion.i}/${exportacion.total}`;
  estado(txt.textContent);
}
async function exportar(id) {
  if (inm && inm.activo) inm.salir();
  if (ocupado()) return estado('Hay otra operación en curso', true);
  const tray = (escena.trayectorias || []).find((x) => x.id === id);
  if (!tray) return;
  if (!tray) return;
  if (tray.muestras.length < 2) return estado('La trayectoria necesita al menos 2 muestras', true);
  if (Esc.hayModelosCargando(escena.objetos)) return estado('Espera a que terminen de cargar los modelos', true);
  const { res: [w, h], cambiada } = resolucionEfectiva();
  if (cambiada) estado(`La resolución no coincidía con el aspecto; se exporta a ${w}x${h}`, true);
  const fps = tray.fps;
  const total = Grab.totalFotogramas(tray, fps);
  if (total > 3601) return estado(`La trayectoria necesita ${total} fotogramas; el máximo es 3601`, true);
  const previa = copiaCamara();
  const animPrev = animT;
  animPlay = null;
  exportacion = { cancelar: false, i: 0, total, id };
  ultimoResultado = '';
  controles.enabled = false;
  gizmo.enabled = false;
  pintarPanelGrabacion();
  let sesion = null;
  let restaurarVista = null;
  try {
    const ini = await api('/api/export/iniciar', { method: 'POST', body: JSON.stringify({ trayectoria: id, fps, ancho: w, alto: h, total }) });
    if (!ini.ok) throw new Error((ini.cuerpo && ini.cuerpo.error) || `HTTP ${ini.status}`);
    sesion = ini.cuerpo.sesion;
    restaurarVista = prepararRenderOculto(w, h);
    let envio = null;
    for (let i = 0; i < total && !exportacion.cancelar; i++) {
      aplicarMuestra(Grab.interpolar(tray, i / fps), w / h);
      if (escena.animacion) Anim.aplicar(Anim.evaluar(escena, tray.muestras[0].t + i / fps), mapa); // la escena animada en el mismo instante
      renderer.render(scene, camara);
      const url = lienzo.toDataURL('image/png');
      if (envio) await envio; // como máximo un envío en vuelo mientras se renderiza el siguiente
      if (exportacion.cancelar) break;
      envio = apiConReintentos('/api/export/frame', { method: 'POST', body: JSON.stringify({ sesion, indice: i, png_base64: url }) }).then((r) => {
        if (!r.ok) throw new Error((r.cuerpo && r.cuerpo.error) || `HTTP ${r.status}`);
      });
      exportacion.i = i + 1;
      actualizarProgreso();
    }
    if (envio) await envio;
    if (exportacion.cancelar) {
      await api('/api/export/cancelar', { method: 'POST', body: JSON.stringify({ sesion }) });
      sesion = null;
      estado('Exportación cancelada');
    } else {
      exportacion.codificando = true;
      pintarPanelGrabacion();
      estado('Codificando con FFmpeg…');
      const fin = await api('/api/export/cerrar', { method: 'POST', body: JSON.stringify({ sesion }) });
      if (!fin.ok) throw new Error((fin.cuerpo && fin.cuerpo.error) || `HTTP ${fin.status}`);
      sesion = null;
      const r = fin.cuerpo;
const dif = [];
      if (r.fotogramas !== total) dif.push(`fotogramas medidos ${r.fotogramas}, pedidos ${total}`);
      if (r.fps !== fps) dif.push(`fps medidos ${r.fps}, pedidos ${fps}`);
      if (r.ancho !== w || r.alto !== h) dif.push(`tamaño medido ${r.ancho}x${r.alto}, pedido ${w}x${h}`);
      ultimoResultado = `${r.ruta}\n${r.fotogramas} fotogramas · ${r.fps} fps · ${r.ancho}×${r.alto} · ${r.duracion_s.toFixed(2).replace('.', ',')} s (medido con ffprobe)`
        + (dif.length ? `\nAVISO: ${dif.join('; ')}` : '');
      estado('Exportado: ' + ultimoResultado.replace(/\n/g, ' | '), dif.length > 0);
    }
  } catch (e) {
    estado('Error al exportar: ' + e.message, true);
    if (sesion) { try { await api('/api/export/cancelar', { method: 'POST', body: JSON.stringify({ sesion }) }); } catch (_) { /* nada */ } }
  } finally {
    exportacion = null;
    animT = animPrev;
    restaurarAnimPrevia();
    if (restaurarVista) restaurarVista();
    controles.enabled = true;
    gizmo.enabled = true;
    restaurarCamaraPrevia(previa);
    pintarPanelGrabacion();
    pedirRender();
  }
}

function pintarPanelGrabacion() {
  const cont = $('p-grabacion');
  if (!cont) return;
  aplicarBloqueo();
  cont.replaceChildren();
  const sel = el('select');
  for (const f of Grab.FPS_SALIDA) sel.append(el('option', { value: String(f), textContent: `${f} fps` }));
  sel.value = String(fpsSalida);
  sel.disabled = ocupado();
  sel.addEventListener('change', () => { fpsSalida = parseInt(sel.value, 10); });
  cont.append(fila('FPS de salida', sel));
  const b = el('button', { textContent: grabando ? 'Detener (G)' : 'Grabar (G)', disabled: !!(reproduccion || exportacion) });
  b.addEventListener('click', alternarGrabacion);
  cont.append(b);
  const lista = escena.trayectorias || [];
  if (!lista.length) cont.append(el('p', { className: 'ayuda', textContent: 'Sin trayectorias. Pulse Grabar y mueva la cámara.' }));
  for (const { tray: t, nivel, huerfana } of Grab.agruparVersiones(lista)) {
    const caja = el('div', { className: nivel ? 'tray version' : 'tray' });
    caja.append(el('div', { textContent: t.origen ? `${t.id} · ${Grab.textoOperacion(t.operacion) || 'versión'} · ${Grab.duracion(t).toFixed(1)} s · ${t.fps} fps` : `${t.id} · ${Grab.duracion(t).toFixed(1)} s · ${t.muestras.length} muestras · ${t.fps} fps` }));
    if (t.origen) caja.append(el('div', { className: 'ayuda', textContent: `versión de ${t.origen}${huerfana ? ' (borrada)' : ''}` }));
    const reproduciendo = reproduccion && reproduccion.id === t.id;
    const bR = el('button', { textContent: reproduciendo ? 'Detener' : 'Reproducir', disabled: !!(grabando || exportacion) || !!(reproduccion && !reproduciendo) || t.muestras.length < 2 });
    bR.addEventListener('click', () => (reproduciendo ? detenerReproduccion() : reproducir(t.id)));
    const bE = el('button', { textContent: 'Exportar', disabled: ocupado() || t.muestras.length < 2 });
    bE.addEventListener('click', () => exportar(t.id));
    const bB = el('button', { textContent: 'Borrar', disabled: ocupado() });
    bB.addEventListener('click', () => borrarTrayectoria(t.id));
    caja.append(bR, bE, bB);
    cont.append(caja);
  }
  if (exportacion) {
    cont.append(el('progress', { id: 'prog-export', max: exportacion.total, value: exportacion.i }), el('div', { id: 'prog-texto', textContent: `Exportando ${exportacion.i}/${exportacion.total}` }));
    const c = el('button', { textContent: exportacion.codificando ? 'Codificando con FFmpeg…' : 'Cancelar', disabled: !!exportacion.codificando });
    c.addEventListener('click', () => { exportacion.cancelar = true; });
    cont.append(c);
  }
  if (ultimoResultado) cont.append(el('p', { className: 'ayuda', textContent: ultimoResultado }));
  cont.append(el('p', { className: 'ayuda', textContent: 'La reproducción y la exportación no modifican la cámara guardada.' }));
}

// ------------------------------------------------------------------ eventos globales
$('b-guardar').addEventListener('click', guardar);
$('b-recargar').addEventListener('click', () => {
  if (ocupado()) return estado('Termine la grabación, reproducción o exportación antes de recargar', true);
  if (sucio && !confirm('Hay cambios sin guardar. ¿Recargar y descartarlos?')) return;
  cargar();
});
$('b-capturar').addEventListener('click', capturar);
$('b-deshacer').addEventListener('click', () => restaurar(-1));
$('b-rehacer').addEventListener('click', () => restaurar(1));
document.querySelectorAll('#botones-nuevo button').forEach((b) => b.addEventListener('click', () => anadir(b.dataset.tipo)));

window.addEventListener('keydown', (e) => {
  const tag = (e.target.tagName || '').toLowerCase();
  const enCampo = tag === 'input' || tag === 'select' || tag === 'textarea';
  const ctrl = e.ctrlKey || e.metaKey;
  const k = e.key.toLowerCase();
  if (ctrl && k === 's') { e.preventDefault(); return guardar(); }
  if (exportacion) { if (k === 'escape' && !exportacion.codificando) exportacion.cancelar = true; return; }
  if (enCampo) return;
  if (inm && inm.activo) { // primera persona: solo G, P, I/Esc y el movimiento (lo gestiona el modo)
    if (ctrl || e.altKey) return;
    if (k === 'g') { if (!e.repeat) alternarGrabacion(); }
    else if (k === 'p') { if (!e.repeat) capturar(); }
    else if (k === 'i' || k === 'escape') { e.preventDefault(); inm.salir(); }
    return;
  }
  if (k === 'i' && !ctrl && !e.altKey) { if (!e.repeat) entrarInmersivo(); return; }
  if (k === 'g' && !ctrl) { if (!reproduccion) alternarGrabacion(); return; }
  if (grabando && (k === 'delete' || (ctrl && k === 'd') || (ctrl && (k === 'z' || k === 'y')))) { e.preventDefault(); return estado('No se puede editar la escena mientras se graba', true); }
  if (reproduccion) { if (k === 'escape') detenerReproduccion(); return; }
  if (ctrl && k === 'z') { e.preventDefault(); return restaurar(e.shiftKey ? 1 : -1); }
  if (ctrl && k === 'y') { e.preventDefault(); return restaurar(1); }
  if (ctrl && k === 'd') { e.preventDefault(); return duplicar(); }
  if (ctrl || e.altKey) return;
  if ((k === 'w' || k === 'r') && artSel) return estado('Mover y escalar no aplican a una articulación; Esc vuelve al objeto', true);
  if (k === 'w') gizmo.setMode('translate');
  else if (k === 'e') gizmo.setMode('rotate');
  else if (k === 'r') {
    const d = datosSel();
    if (d && d.tipo === 'grupo') return estado('Escalar no aplica a grupos', true);
    gizmo.setMode('scale');
  }
  else if (k === 'escape') { if (artSel) seleccionarArticulacion(null); else seleccionar(null); }
  else if (k === 'delete') { if (artSel) return estado('Esc para seleccionar el maniquí completo; Supr no borra una articulación', true); borrar(); }
  else if (k === 'f') enfocar();
  else if (k === 'p') capturar();
  pedirRender();
});
window.addEventListener('beforeunload', (e) => { if (sucio || ocupado()) { e.preventDefault(); e.returnValue = ''; } });
new ResizeObserver(() => ajustarVistaActual()).observe(visor);

// ------------------------------------------------------------------ importar modelos
Esc.ponerAlCambiarModelo((archivo) => {
  const inf = Esc.infoModelo(archivo);
  pedirRender();
  const d = datosSel();
  if (d && d.archivo === archivo) pintarPanelObjeto();
  if (inf && inf.estado === 'error') estado(`Error al cargar ${archivo}: ${inf.error}`, true);
  else if (inf && inf.estado === 'ok' && inf.triangulos > Imp.MAX_TRIANGULOS) estado(`Aviso: ${archivo} tiene ${inf.triangulos} triángulos; puede ir lento en gráfica integrada`, true);
});
async function importarArchivo(file) {
  if (inm && inm.activo) return estado('Salga del modo inmersivo antes de importar', true);
  if (ocupado()) return estado('Termine la grabación, reproducción o exportación antes de importar', true);
  if (!/\.(glb|gltf|obj)$/i.test(file.name)) return estado('Formato no admitido: use .glb, .gltf o .obj', true);
  estado(`Subiendo ${file.name}…`);
  const gen = generacionEscena;
  try {
    const { archivo } = await Imp.subirModelo(file);
    if (gen !== generacionEscena || ocupado()) {
      return estado(`Importación descartada: la escena cambió durante la subida (el archivo quedó en ${archivo}; impórtelo de nuevo)`, true);
    }
    const usados = Esc.todosLosIds(escena.objetos);
    const base = archivo.split('/').pop().replace(/\.[^.]+$/, '').replace(/-/g, '_');
    const nuevo = {
      id: Esc.idUnico(base, usados), nombre: file.name, tipo: 'modelo', archivo,
      posicion: [Math.round(controles.target.x * 1000) / 1000, 0, Math.round(controles.target.z * 1000) / 1000], color: Imp.COLOR_MODELO,
    };
    escena.objetos.push(nuevo);
    seleccionId = nuevo.id;
    confirmar();
    estado(`Modelo importado: ${archivo}`);
  } catch (e) {
    estado('Error al importar: ' + e.message, true);
  }
}
$('b-importar').addEventListener('click', () => $('in-modelo').click());
$('in-modelo').addEventListener('change', async (e) => {
  for (const f of [...e.target.files]) await importarArchivo(f);
  e.target.value = '';
});
// En todo el documento: evita que soltar un archivo fuera del visor lo abra en el navegador.
window.addEventListener('dragover', (e) => { e.preventDefault(); });
window.addEventListener('drop', async (e) => {
  e.preventDefault();
  const archivos = e.dataTransfer ? [...e.dataTransfer.files] : [];
  if (!archivos.length) return;
  if (!visor.contains(e.target)) return estado('Suelte los archivos sobre el visor para importarlos', true);
  for (const f of archivos) await importarArchivo(f);
});

cargar();

// ------------------------------------------------------------------ animación: línea de tiempo
const fmtT = (s) => {
  const m = Math.floor(s / 60);
  return `${m}:${(s - m * 60).toFixed(2).replace('.', ',').padStart(5, '0')}`;
};
function mostrarAnim(t) {
  animT = t;
  Anim.aplicar(Anim.evaluar(escena, t), mapa);
  actualizarLinea();
  pedirRender();
}
function restaurarAnimPrevia() {
  if (escena.animacion) Anim.aplicar(Anim.evaluar(escena, animT), mapa); else animT = null;
  actualizarLinea();
  pedirRender();
}
function pausarLinea() { animPlay = null; actualizarLinea(); }
function volverABase() {
  animPlay = null;
  if (animT !== null) mostrarAnim(null); else actualizarLinea();
}
function reproducirLinea() {
  if (!escena.animacion || ocupado() || (inm && inm.activo)) return;
  const dur = Anim.duracion(escena);
  animPlay = { t0: null, desde: animT === null || animT >= dur ? 0 : animT };
  actualizarLinea();
  requestAnimationFrame(bucleLinea);
}
function bucleLinea(ts) {
  if (!animPlay) return;
  if (animPlay.t0 === null) animPlay.t0 = ts;
  const t = animPlay.desde + (ts - animPlay.t0) / 1000;
  const dur = Anim.duracion(escena);
  if (t >= dur) { animPlay = null; mostrarAnim(dur); return; }
  mostrarAnim(t);
  requestAnimationFrame(bucleLinea);
}
function actualizarLinea() {
  const a = escena.animacion;
  if (!a) return;
  const dur = a.duracion_s;
  $('anim-rango').value = String(animT === null ? 0 : Math.min(animT, dur));
  $('anim-tiempo').textContent = animT === null ? `Base (sin animación) · ${fmtT(dur)}` : `${fmtT(Math.min(animT, dur))} / ${fmtT(dur)}`;
  $('b-anim-play').textContent = animPlay ? 'Pausar' : 'Reproducir';
  $('b-anim-base').disabled = animT === null;
}
function pintarLinea() {
  const sec = $('linea');
  const a = escena.animacion;
  sec.hidden = !a;
  if (!a) return;
  $('anim-rango').max = String(a.duracion_s);
  const lista = $('linea-pistas');
  lista.replaceChildren();
  const res = Anim.resumenPistas(escena);
  const acs = Anim.resumenAcciones(escena);
  if (!res.length && !acs.length) lista.append(el('div', { className: 'ayuda', textContent: 'Sin pistas.' }));
  for (const p of res) {
    const d = el('div', { className: 'pista', title: 'Clic: saltar al inicio de la pista', textContent: `${p.objeto} · ${p.propiedad} · ${fmtT(p.desde)} - ${fmtT(p.hasta)}` });
    d.addEventListener('click', () => { pausarLinea(); mostrarAnim(p.desde); });
    lista.append(d);
  }
  for (const ac of acs) {
    const d = el('div', { className: 'pista', title: 'Clic: saltar al inicio de la acción', textContent: `${ac.tipo} · ${ac.objeto}${ac.destino ? ' → ' + ac.destino : ''} · ${fmtT(ac.desde)}${ac.hasta !== ac.desde ? ' - ' + fmtT(ac.hasta) : ''} · ${ac.id}` });
    d.addEventListener('click', () => { pausarLinea(); mostrarAnim(ac.desde); });
    lista.append(d);
  }
  lista.append(el('p', { className: 'ayuda', textContent: 'Editar siempre modifica la escena base: al tocar el gizmo o un panel, la vista vuelve a Base.' }));
  actualizarLinea();
}
$('b-anim-play').addEventListener('click', () => { if (animPlay) pausarLinea(); else reproducirLinea(); });
$('b-anim-base').addEventListener('click', volverABase);
$('anim-rango').addEventListener('input', (e) => { animPlay = null; mostrarAnim(parseFloat(e.target.value)); });

// ------------------------------------------------------------------ recarga segura (cambios hechos fuera)
function ocultarAviso() { $('aviso').hidden = true; }
function mostrarAviso() {
  $('aviso-texto').textContent = 'escena.json cambió fuera de la previz y hay cambios sin guardar.';
  $('aviso').hidden = false;
}
$('b-aviso-recargar').addEventListener('click', () => { ocultarAviso(); cargar(); });
$('b-aviso-conservar').addEventListener('click', () => { versionEscena = avisoVersion; ocultarAviso(); estado('Se conservan los cambios propios; al guardar se hará copia de la versión de disco'); });
let sondeando = false;
async function sondearVersion() {
  if (sondeando || cargando || guardando) return;
  if (ocupado() || (inm && inm.activo) || gizmo.dragging || orbitando) return; // se aplaza hasta que termine
  sondeando = true;
  try {
    if (versionEscena === undefined || (bloqueoGuardado && !sucio)) { await cargar(); return; } // la lectura falló: se reintenta
    const r = await api('/api/escena/version');
    if (!r.ok || guardando) return; // con un PUT en vuelo no se compara (evita un aviso falso)
    const v = r.cuerpo.version;
    if (v === versionEscena) return;
    if (ocupado() || (inm && inm.activo) || guardando) return;
    if (!sucio) {
      await cargar();
      estado('Escena recargada: cambió en disco');
    } else if (avisoVersion !== v) {
      avisoVersion = v;
      mostrarAviso();
    }
  } catch (_) { /* servidor no disponible: se reintenta */ } finally { sondeando = false; }
}
setInterval(sondearVersion, 1500);

// ------------------------------------------------------------------ modo inmersivo (primera persona)
const CLAVE_INM = 'previz_inmersivo';
function cargarAjustesInm() {
  try {
    return normalizarAjustes(JSON.parse(localStorage.getItem(CLAVE_INM) || '{}'), AJUSTES_POR_DEFECTO);
  } catch (_) { return { ...AJUSTES_POR_DEFECTO }; }
}
const ajustesInm = cargarAjustesInm();
function guardarAjustesInm() {
  try { localStorage.setItem(CLAVE_INM, JSON.stringify(ajustesInm)); } catch (_) { /* sin almacenamiento */ }
}
let focalAlEntrar = null;
let ayudasAlEntrar = null;
inm = new ModoInmersivo({
  camara, controles, gizmo, raiz, visor, lienzo, ajustes: ajustesInm, pedirRender,
  hud: { info: $('inm-info'), cruz: $('inm-cruz') },
  getFocal: () => escena.camara.focal_mm,
  setFocal: (f) => { escena.camara.focal_mm = f; Cam.fijarFocal(camara, escena.camara); marcarSucio(); actualizarEstadoSucio(); },
  getRec: () => (grabando ? 'REC ' + Grab.formatoTiempo(grabando.transcurrido) : ''),
  alEntrar: () => {
    focalAlEntrar = escena.camara.focal_mm;
    ayudasAlEntrar = { gizmo: gizmoHelper.visible, sel: helperSel ? helperSel.visible : false };
    gizmoHelper.visible = false; // la selección se conserva, pero sus ayudas no estorban la vista
    if (helperSel) helperSel.visible = false;
    $('inm-hud').hidden = false;
    $('b-inmersivo').textContent = 'Salir del modo inmersivo (I)';
    estado('Modo inmersivo: clic en el visor para mirar; W/A/S/D mover; Esc o I para salir');
    aplicarBloqueo();
  },
  alSalir: () => {
    $('inm-hud').hidden = true;
    if (ayudasAlEntrar) {
      gizmoHelper.visible = ayudasAlEntrar.gizmo;
      if (helperSel) helperSel.visible = ayudasAlEntrar.sel;
      ayudasAlEntrar = null;
    }
    $('b-inmersivo').textContent = 'Modo inmersivo (I)';
    aplicarBloqueo(); // también deja el gizmo desactivado si se está grabando
    pintarPanelCamara();
    if (escena.camara.focal_mm !== focalAlEntrar) confirmar(true); // una sola entrada de historial para la focal
    estado('Modo inmersivo terminado');
  },
});
function entrarInmersivo() {
  if (reproduccion || exportacion) return estado('Termine la reproducción o exportación antes del modo inmersivo', true);
  inm.entrar();
}
function pintarPanelInmersivo() {
  const c = $('p-inmersivo');
  c.replaceChildren();
  const num = (clave, paso, min, max) => {
    const i = inputNum(ajustesInm[clave], paso, (v) => { ajustesInm[clave] = v; guardarAjustesInm(); i.value = String(v); }, min, max);
    return i;
  };
  const rango = (clave, min, max, paso) => {
    const r = el('input', { type: 'range', min: String(min), max: String(max), step: String(paso), value: String(ajustesInm[clave]) });
    r.addEventListener('input', () => { ajustesInm[clave] = parseFloat(r.value); guardarAjustesInm(); });
    return r;
  };
  const casilla = (clave) => {
    const x = el('input', { type: 'checkbox', checked: !!ajustesInm[clave] });
    x.addEventListener('change', () => { ajustesInm[clave] = x.checked; guardarAjustesInm(); if (inm.activo) inm._hud(0, 0); });
    return x;
  };
  const b = el('button', { id: 'b-inmersivo', textContent: inm.activo ? 'Salir del modo inmersivo (I)' : 'Modo inmersivo (I)' });
  b.addEventListener('click', () => { if (inm.activo) inm.salir(); else { b.blur(); entrarInmersivo(); } });
  // Tras tocar un control se quita el foco para que I y W/A/S/D sigan funcionando.
  c.addEventListener('change', () => { if (document.activeElement && document.activeElement.blur) document.activeElement.blur(); });
  c.append(b,
    fila('Altura de ojos (m)', num('altura_ojos', 0.05, 0.2, 3)),
    fila('Velocidad caminar (m/s)', num('vel_caminar', 0.1, 0.1, 50)),
    fila('Velocidad volar (m/s)', num('vel_volar', 0.5, 0.1, 50)),
    fila('Sensibilidad', rango('sensibilidad', 0.2, 3, 0.05)),
    fila('Invertir eje Y', casilla('invertir_y')),
    fila('Suavizado', rango('suavizado', 0, 1, 0.05)),
    fila('Balanceo al caminar', casilla('balanceo')),
    fila('Intensidad del balanceo', rango('balanceo_intensidad', 0, 1, 0.05)),
    fila('Cámara en mano', casilla('mano')),
    fila('Intensidad de la mano', rango('mano_intensidad', 0, 1, 0.05)),
    fila('Mira central', casilla('cruz')),
    el('p', { className: 'ayuda', textContent: 'I entra o sale. Clic en el visor para mirar. W/A/S/D o flechas, Shift más rápido, C más lento, V alterna caminar y volar, Q/E bajar y subir (volar), rueda: zoom, G graba, P captura, Esc sale.' }));
}
pintarPanelInmersivo();
