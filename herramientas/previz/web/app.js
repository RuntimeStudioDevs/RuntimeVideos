// Previz 3D: arranque, estado, deshacer/rehacer, interfaz y comunicación con el servidor.
import * as THREE from 'three';
import { TransformControls } from 'three/addons/controls/TransformControls.js';
import * as Esc from './escena.js';
import * as Cam from './camara.js';
import * as Man from './maniquies.js';

const $ = (id) => document.getElementById(id);
const visor = $('visor'), lienzo = $('lienzo'), imgRef = $('ref-img');

// ------------------------------------------------------------------ estado
let escena = Esc.escenaVacia();
let mapa = new Map();
let seleccionId = null;
let artSel = null; // articulación seleccionada del maniquí seleccionado
let infoServidor = { proyecto: '', toma: '', previz: '', referencia: null, escena_existe: false };
let sucio = false;
let gridVisible = true;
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

// ------------------------------------------------------------------ historial
function sincronizarCamara() {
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
  $('b-deshacer').disabled = hist.idx <= 0;
  $('b-rehacer').disabled = hist.idx >= hist.pila.length - 1;
}
function confirmar() {
  escena = Esc.redondear(escena);
  const s = instantanea();
  if (s !== hist.pila[hist.idx]) {
    hist.pila = hist.pila.slice(0, hist.idx + 1);
    hist.pila.push(s);
    if (hist.pila.length > 100) hist.pila.shift();
    hist.idx = hist.pila.length - 1;
    sucio = true;
    actualizarEstadoSucio();
  }
  botonesHistorial();
  reconstruir();
}
function restaurar(delta) {
  const nuevo = hist.idx + delta;
  if (nuevo < 0 || nuevo >= hist.pila.length) return;
  hist.idx = nuevo;
  const restaurada = JSON.parse(hist.pila[nuevo]);
  // La vista de cámara actual se conserva; el resto de la cámara viene de la instantánea.
  sincronizarCamara();
  restaurada.camara.posicion = escena.camara.posicion;
  restaurada.camara.objetivo = escena.camara.objetivo;
  escena = restaurada;
  sucio = true;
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
function finArrastre() {
  const g = seleccionId ? mapa.get(seleccionId) : null;
  if (!g) return;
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
controles.addEventListener('end', () => { sucio = true; actualizarEstadoSucio(); });

let apretado = null;
lienzo.addEventListener('pointerdown', (e) => { apretado = { x: e.clientX, y: e.clientY, boton: e.button }; });
lienzo.addEventListener('pointerup', (e) => {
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
  const r = seleccionId ? Esc.buscar(escena.objetos, seleccionId) : null;
  if (!r) return;
  r.lista.splice(r.indice, 1);
  seleccionId = null;
  confirmar();
}
function duplicar() {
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
  sucio = true;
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
    cont.append(fila('Altura (m)', inputNum(d.altura_m || Man.alturaPorDefecto(d.tipo) || Esc.ALTURA_MARCADOR, 0.05, (v) => edit((o) => { o.altura_m = Math.max(0.01, v); }), 0.01)));
    if (Man.esManiqui(d.tipo) && Man.hayDefiniciones()) pintarControlesManiqui(cont, d);
    else cont.append(el('p', { className: 'nota', textContent: 'Marcador provisional: los modelos importados estarán disponibles en una etapa posterior. Los datos (pose, altura, archivo) se conservan al guardar.' }));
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
  cont.append(fila('Resolución', vec2(res, (v) => { c.resolucion = v.map((x) => Math.round(x)); confirmar(); })));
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
  rango.addEventListener('change', () => { sucio = true; confirmarSinReconstruir(); });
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
    sucio = true;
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
function normalizar(e) {
  e.camara.sensor_mm = e.camara.sensor_mm || 36;
  e.camara.resolucion = e.camara.resolucion || [...Cam.RESOLUCIONES[e.camara.aspecto]];
  e.fondo = e.fondo || '#d9d9d9';
  return e;
}
async function cargar() {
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
    const r = await api('/api/escena');
    escena = r.ok ? normalizar(r.cuerpo) : Esc.escenaVacia();
    imgRef.removeAttribute('src');
    seleccionId = null;
    Cam.aplicarCamara(camara, controles, escena.camara);
    iniciarHistorial();
    reconstruir();
    sucio = false;
    const hayMarcadores = (() => { let h = false; Esc.recorrer(escena.objetos, (o) => { if (o.tipo === 'modelo' || (Man.esManiqui(o.tipo) && !Man.hayDefiniciones())) h = true; }); return h; })();
    estado(r.ok ? 'Escena cargada' + (hayMarcadores ? ' (modelos como marcadores: disponibles en etapa posterior)' : '')
      : 'Sin escena guardada: escena vacía');
    if (errorDef) estado(errorDef + '. Los maniquíes se muestran como marcadores.', true);
    if (errorDef) $('info-toma').textContent += ' | ERROR: maniquíes no cargados';
  } catch (e) {
    estado('No se pudo cargar: ' + e.message, true);
  }
}
async function guardar() {
  sincronizarCamara();
  const datos = Esc.redondear(JSON.parse(JSON.stringify(escena)));
  if (infoServidor.referencia) {
    datos.referencia = { archivo: infoServidor.referencia, opacidad: (escena.referencia || {}).opacidad ?? 0.5, visible: (escena.referencia || {}).visible ?? true };
  } else {
    delete datos.referencia;
  }
  try {
    const r = await api('/api/escena', { method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(datos) });
    if (!r.ok) {
      const errs = (r.cuerpo && r.cuerpo.errores) || [];
      estado('Error al guardar: ' + ((r.cuerpo && r.cuerpo.error) || r.status) + (errs.length ? ' | ' + errs.slice(0, 3).join(' ; ') : ''), true);
      return;
    }
    sucio = false;
    infoServidor.escena_existe = true;
    estado('Guardado' + (r.cuerpo.respaldo ? ` (respaldo: ${r.cuerpo.respaldo})` : ''));
  } catch (e) {
    estado('Error al guardar: ' + e.message, true);
  }
}
async function capturar() {
  const [w, h] = escena.camara.resolucion || Cam.RESOLUCIONES[escena.camara.aspecto];
  const vis = { grid: grid.visible, gizmo: gizmoHelper.visible, sel: helperSel ? helperSel.visible : false };
  const pr = renderer.getPixelRatio();
  let url;
  try {
    grid.visible = false; gizmoHelper.visible = false;
    if (helperSel) helperSel.visible = false;
    renderer.setPixelRatio(1);
    renderer.setSize(w, h, false);
    camara.aspect = w / h;
    Cam.fijarFocal(camara, escena.camara);
    renderer.render(scene, camara);
    url = lienzo.toDataURL('image/png');
  } finally {
    grid.visible = vis.grid; gizmoHelper.visible = vis.gizmo;
    if (helperSel) helperSel.visible = vis.sel;
    renderer.setPixelRatio(pr);
    ajustarVistaActual();
  }
  try {
    const r = await api('/api/captura', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ png_base64: url }) });
    if (!r.ok) return estado('Error al capturar: ' + ((r.cuerpo && r.cuerpo.error) || r.status), true);
    estado(`Captura guardada: ${r.cuerpo.ruta} (${r.cuerpo.ancho}x${r.cuerpo.alto})`);
  } catch (e) {
    estado('Error al capturar: ' + e.message, true);
  }
}

// ------------------------------------------------------------------ eventos globales
$('b-guardar').addEventListener('click', guardar);
$('b-recargar').addEventListener('click', () => {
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
  if (enCampo) return;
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
window.addEventListener('beforeunload', (e) => { if (sucio) { e.preventDefault(); e.returnValue = ''; } });
new ResizeObserver(() => ajustarVistaActual()).observe(visor);

cargar();
