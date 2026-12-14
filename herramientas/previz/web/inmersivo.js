// Modo inmersivo en primera persona: la cámara se mueve con W/A/S/D y se mira con el ratón (Pointer Lock API nativa).
// La lógica numérica pura está en inmersivo_logica.js; aquí solo hay entrada, cámara y suelo.
import * as THREE from 'three';
import * as L from './inmersivo_logica.js';


export const AJUSTES_POR_DEFECTO = {
  altura_ojos: 1.6, vel_caminar: 1.4, vel_volar: 4, sensibilidad: 1, invertir_y: false,
  suavizado: 0.5, balanceo: true, balanceo_intensidad: 0.5, mano: false, mano_intensidad: 0.5, cruz: true,
};
const SENS_BASE = 0.0022; // rad por píxel con sensibilidad 1
const FOCAL_MIN = 8, FOCAL_MAX = 600;
const CODIGOS_MOV = new Set(['KeyW', 'ArrowUp', 'KeyS', 'ArrowDown', 'KeyA', 'ArrowLeft', 'KeyD', 'ArrowRight', 'KeyE', 'KeyQ',
  'ShiftLeft', 'ShiftRight', 'KeyC']);

export class ModoInmersivo {
  // o: {camara, controles, gizmo, raiz, visor, lienzo, ajustes, pedirRender, getFocal, setFocal, alEntrar, alSalir, alTick, getRec, hud}
  constructor(o) {
    Object.assign(this, o);
    this.codes = new Set();
    this.dist = L.DIST_OBJETIVO;
    this.activo = false;
    this.bloqueado = false;
    this.arrastrando = false;
    this.idBucle = 0;
    this.rc = new THREE.Raycaster();
    this._registrar();
  }

  _registrar() {
    const enCampo = (e) => ['input', 'select', 'textarea'].includes((e.target.tagName || '').toLowerCase());
    window.addEventListener('keydown', (e) => {
      if (!this.activo || e.ctrlKey || e.metaKey || e.altKey || enCampo(e)) return;
      const c = e.code;
      if (c === 'KeyV') { e.preventDefault(); if (!e.repeat) this.alternarModo(); return; }
      if (CODIGOS_MOV.has(c)) { this.codes.add(c); if (c !== 'ShiftLeft' && c !== 'ShiftRight') e.preventDefault(); return; }
      if (c === 'Space' || c === 'Enter') e.preventDefault(); // sin scroll ni reactivar un botón enfocado
    });
    window.addEventListener('keyup', (e) => { this.codes.delete(e.code); });
    window.addEventListener('blur', () => { this.codes.clear(); });
    this.lienzo.addEventListener('pointerdown', (e) => {
      if (!this.activo || e.button !== 0) return;
      this.arrastrando = true;
      this.ultX = e.clientX; this.ultY = e.clientY;
      try {
        const p = this.lienzo.requestPointerLock();
        if (p && p.catch) p.catch(() => { /* sin bloqueo: se mira arrastrando */ });
      } catch (_) { /* sin bloqueo */ }
    });
    window.addEventListener('pointerup', () => { this.arrastrando = false; });
    document.addEventListener('mousemove', (e) => {
      if (!this.activo) return;
      let dx = 0, dy = 0;
      if (document.pointerLockElement === this.lienzo) { dx = e.movementX || 0; dy = e.movementY || 0; }
      else if (this.arrastrando) { dx = e.clientX - this.ultX; dy = e.clientY - this.ultY; }
      this.ultX = e.clientX; this.ultY = e.clientY;
      if (dx || dy) { this.dx += dx; this.dy += dy; this.modificado = true; }
    });
    document.addEventListener('pointerlockchange', () => {
      if (document.pointerLockElement === this.lienzo) { this.bloqueado = true; return; }
      if (this.bloqueado && this.activo) { this.bloqueado = false; this.salir(); } // Esc libera el puntero
      this.bloqueado = false;
    });
    this.lienzo.addEventListener('wheel', (e) => {
      if (!this.activo) return;
      e.preventDefault();
      const px = L.deltaRuedaPx(e.deltaY, e.deltaMode);
      const f = Math.max(FOCAL_MIN, Math.min(FOCAL_MAX, this.getFocal() * Math.exp(-px * 0.0015)));
      this.setFocal(Math.round(f * 100) / 100);
      this.modificado = true;
      this.pedirRender();
    }, { passive: false });
  }

  entrar() {
    if (this.activo) return;
    const dir = this.camara.getWorldDirection(new THREE.Vector3());
    const yp = L.yawPitchDesdeDireccion(dir.toArray());
    this.yawObj = this.yaw = yp.yaw;
    this.pitchObj = this.pitch = yp.pitch;
    this.pos = this.camara.position.toArray();
    this.dist = L.distanciaObjetivo(this.camara.position.distanceTo(this.controles.target));
    this.vel = [0, 0, 0];
    this.modo = 'caminar';
    this.inicial = { pos: this.camara.position.clone(), tgt: this.controles.target.clone() };
    this.modificado = false;
    this.ajustaAltura = false; // la altura de ojos se aplica al empezar a moverse (sin salto al entrar)
    this.pisoY = this._medirPiso();
    this.ultimoCast = [this.pos[0], this.pos[2]];
    this.dx = this.dy = 0;
    this.t = 0;
    this.fasePaso = 0;
    this.ampBal = 0;
    this.final = null;
    this.codes.clear();
    this.activo = true;
    this.controles.enabled = false;
    this.gizmo.enabled = false;
    if (document.activeElement && document.activeElement.blur) document.activeElement.blur();
    if (this.alEntrar) this.alEntrar();
    const id = ++this.idBucle;
    let ultimo = null;
    const bucle = (ahora) => {
      if (!this.activo || id !== this.idBucle) return;
      const dt = ultimo === null ? 0 : Math.min(0.1, (ahora - ultimo) / 1000);
      ultimo = ahora;
      this.tick(dt);
      this.pedirRender();
      requestAnimationFrame(bucle);
    };
    requestAnimationFrame(bucle);
  }

  salir() {
    if (!this.activo) return;
    this.activo = false;
    this.idBucle++;
    if (document.pointerLockElement === this.lienzo) document.exitPointerLock();
    this.bloqueado = false;
    this.arrastrando = false;
    this.codes.clear();
    if (this.modificado) {
      this.camara.position.fromArray(this.pos);
      this.controles.target.fromArray(L.objetivoDesdeMirada(this.pos, this.yaw, this.pitch, this.dist));
    } else { // solo entrar y salir: la cámara queda exactamente como estaba
      this.camara.position.copy(this.inicial.pos);
      this.controles.target.copy(this.inicial.tgt);
    }
    this.camara.lookAt(this.controles.target);
    this.controles.enabled = true;
    this.gizmo.enabled = true;
    this.controles.update();
    if (this.alSalir) this.alSalir({ modificado: this.modificado });
    this.pedirRender();
  }

  alternar() { if (this.activo) this.salir(); else this.entrar(); }

  alternarModo() {
    this.modo = this.modo === 'caminar' ? 'volar' : 'caminar';
    if (this.modo === 'caminar') {
      this.ajustaAltura = true;
      this.pisoY = this._medirPiso();
      this.ultimoCast = [this.pos[0], this.pos[2]];
    }
    this.modificado = true;
  }

  // Alturas de las superficies bajo (x, z) por debajo de yOrigen, ignorando objetos ocultos.
  _alturasBajo(x, z, yOrigen) {
    this.raiz.updateMatrixWorld(true); // la escena puede estar animada: usar las matrices actuales
    this.rc.set(new THREE.Vector3(x, yOrigen, z), new THREE.Vector3(0, -1, 0));
    this.rc.far = 500;
    const visible = (o) => { for (let p = o; p && p !== this.raiz; p = p.parent) if (!p.visible) return false; return true; };
    return this.rc.intersectObjects(this.raiz.children, true).filter((h) => visible(h.object)).map((h) => h.point.y);
  }

  // Superficie más alta por debajo de la cámara (sin límite de escalón); 0 si no hay ninguna.
  _medirPiso() {
    const hs = this._alturasBajo(this.pos[0], this.pos[2], this.pos[1]);
    return hs.length ? Math.max(0, ...hs) : 0;
  }

  tick(dt) {
    const a = this.ajustes;
    this.t += dt;
    const sens = SENS_BASE * a.sensibilidad;
    this.yawObj -= this.dx * sens;
    this.pitchObj = L.limitarPitch(this.pitchObj - this.dy * sens * (a.invertir_y ? -1 : 1));
    this.dx = this.dy = 0;
    this.yaw = L.suavizar(this.yaw, this.yawObj, a.suavizado, dt);
    this.pitch = L.suavizar(this.pitch, this.pitchObj, a.suavizado, dt);

    const ac = L.accionesDesdeCodigos(this.codes);
    this.teclas = ac.teclas;
    const mult = (ac.rapido ? 2.5 : 1) * (ac.lento ? 0.35 : 1);
    const vmax = this.modo === 'caminar' ? a.vel_caminar : a.vel_volar;
    const objetivoVel = L.pasoMovimiento(this.teclas, this.yaw, this.modo, vmax, mult, 1);
    if (objetivoVel[0] || objetivoVel[1] || objetivoVel[2]) {
      this.modificado = true;
      if (this.modo === 'caminar') this.ajustaAltura = true;
    }
    this.vel = L.suavizarV(this.vel, objetivoVel, a.suavizado, dt);
    this.pos[0] += this.vel[0] * dt; this.pos[1] += this.vel[1] * dt; this.pos[2] += this.vel[2] * dt;

    if (this.modo === 'caminar' && this.ajustaAltura) {
      const c = this.ultimoCast;
      if (!c || Math.hypot(this.pos[0] - c[0], this.pos[2] - c[1]) > 0.01) {
        this.ultimoCast = [this.pos[0], this.pos[2]];
        this.pisoY = L.alturaPiso(this._alturasBajo(this.pos[0], this.pos[2], this.pisoY + 0.5), this.pisoY);
      }
      this.pos[1] = L.suavizar(this.pos[1], this.pisoY + a.altura_ojos, Math.max(a.suavizado, 0.25), dt);
    }

    const velH = Math.hypot(this.vel[0], this.vel[1], this.vel[2]);
    let yaw = this.yaw, pitch = this.pitch, P = [...this.pos];
    // Balanceo al caminar: se aplica tras el suavizado de posición y mirada, para que no lo amortigüe.
    const velXZ = Math.hypot(this.vel[0], this.vel[2]);
    const objAmp = this.modo === 'caminar' && a.balanceo ? L.amplitudBalanceo(velXZ) : 0;
    this.ampBal = L.suavizar(this.ampBal, objAmp, 0.4, dt);
    if (this.ampBal < 1e-4) this.ampBal = 0;
    this.fasePaso += dt * L.cadencia(velXZ);
    if (this.ampBal > 0) {
      const b = L.balanceoPaso(this.fasePaso, this.ampBal, a.balanceo_intensidad);
      const rx = Math.cos(this.yaw), rz = -Math.sin(this.yaw);
      P = [P[0] + rx * b.dlat, P[1] + b.dy, P[2] + rz * b.dlat];
      yaw += b.dyaw; pitch = L.limitarPitch(pitch + b.dpitch);
    }
    if (a.mano) {
      const s = L.temblor(this.t, a.mano_intensidad, 1);
      const rx = Math.cos(this.yaw), rz = -Math.sin(this.yaw);
      P = [P[0] + rx * s.dx, P[1] + s.dy, P[2] + rz * s.dx];
      yaw += s.dyaw; pitch = L.limitarPitch(pitch + s.dpitch);
    }
    const T = L.objetivoDesdeMirada(P, yaw, pitch, this.dist);
    this.camara.position.fromArray(P);
    this.camara.lookAt(T[0], T[1], T[2]);
    this.final = { posicion: P, objetivo: T };
    if (this.alTick) this.alTick();
    this._hud(velH, P[1]);
  }

  _hud(vel, y) {
    if (!this.hud) return;
    const rec = this.getRec ? this.getRec() : '';
    this.hud.info.textContent = `${this.modo === 'caminar' ? 'CAMINAR' : 'VOLAR'} · ${vel.toFixed(1)} m/s · altura ${y.toFixed(2)} m${rec ? ' · ' + rec : ''}`;
    this.hud.cruz.hidden = !this.ajustes.cruz;
  }

  // Cámara actual (con el temblor aplicado) para la Grabadora: objetivo = posición + 5 m en la mirada.
  camaraActual() {
    const f = this.final || { posicion: this.camara.position.toArray(), objetivo: this.controles.target.toArray() };
    return { posicion: [...f.posicion], objetivo: [...f.objetivo], focal_mm: this.getFocal() };
  }
}
