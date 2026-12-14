// Edición de la cámara por el agente: crea una trayectoria NUEVA (rec_001_v2, ...) a partir de una grabada, sin tocar
// la original ni el resto de la escena. Uso:
//   node herramientas/previz/camara_ops.mjs --escena <toma>/previz/escena.json --trayectoria rec_001 <operación> [opciones] [--simular]
// Operaciones (todas limitadas a --desde/--hasta, por defecto toda la toma; mezcla suave de --transicion s, 0,3 por defecto,
// mínimo 2/30 s en las que mezclan):
//   suavizar    --intensidad 0..1 (mayor que 0)
//   enfocar     --objeto <id> [--articulacion cabeza] [--encuadre centro|tercio_izq|tercio_der] [--altura_frac 0.3]
//   reencuadrar [--focal mm | --focal_mult x] [--desplazar dx,dy,dz] [--girar dyaw,dpitch]
//   recortar                     (deja solo el tramo y reinicia t a 0: deja de sincronizar con la animación)
//   desplazar_tiempo --delta s   (mueve las muestras del tramo dentro de la trayectoria)
//   revisar [--objetos a,b] [--top 5]   (solo lectura: nunca escribe)
// Antes de escribir se valida con esquema.py (sin Python no se escribe); si no valida, no se escribe nada.
// --simular imprime sin escribir. Se hace copia de escena.json en <toma>/previz/_iteraciones/ y se reemplaza de forma
// atómica (temporal con nombre único + fsync + replace), abortando si escena.json cambió mientras se calculaba.
// Todos los errores controlados salen con código 2.
import { readFileSync, writeFileSync, existsSync, mkdirSync, copyFileSync, renameSync, mkdtempSync, rmSync, statSync, openSync, fsyncSync, closeSync, unlinkSync } from 'node:fs';
import { resolve, dirname, join, basename } from 'node:path';
import { tmpdir } from 'node:os';
import { fileURLToPath } from 'node:url';
import { ejecutarEsquema } from './medicion.mjs';
import { crearContexto, nuevaVersion, revisar, ErrorOperacion, comprobarOpciones } from './camara_lib.mjs';

const fallo = (msg, codigo = 2) => { console.error('Error: ' + msg); process.exit(codigo); };

const NUMERICAS = ['desde', 'hasta', 'transicion', 'intensidad', 'altura_frac', 'focal', 'focal_mult', 'delta', 'top'];
const TEXTO = ['escena', 'trayectoria', 'objeto', 'articulacion', 'encuadre', 'desplazar', 'girar', 'objetos'];

// Devuelve las opciones y, en `dadas`, los nombres de las que se escribieron (para rechazar las que no aplican).
export function leerArgs(argv) {
  const a = { simular: false, operacion: null, dadas: [] };
  for (let i = 0; i < argv.length; i++) {
    const k = argv[i];
    if (k === '--simular') { a.simular = true; continue; }
    if (!k.startsWith('--')) {
      if (a.operacion) throw new ErrorOperacion(`argumento no reconocido: ${k}`);
      a.operacion = k; continue;
    }
    const n = k.slice(2);
    if (![...NUMERICAS, ...TEXTO].includes(n)) throw new ErrorOperacion(`opción desconocida: ${k}`);
    if (i + 1 >= argv.length || String(argv[i + 1]).startsWith('--')) throw new ErrorOperacion(`falta el valor de ${k}`);
    const v = String(argv[++i]);
    if (v.trim() === '') throw new ErrorOperacion(`el valor de ${k} está vacío`);
    a[n] = v;
    if (!['escena', 'trayectoria'].includes(n)) a.dadas.push(n);
  }
  for (const n of NUMERICAS) if (a[n] !== undefined) { a[n] = Number(a[n]); if (!Number.isFinite(a[n])) throw new ErrorOperacion(`--${n} debe ser un número`); }
  const lista = (n, len) => {
    if (a[n] === undefined) return;
    const v = String(a[n]).split(',').map((x) => (x.trim() === '' ? NaN : Number(x)));
    if (v.length !== len || !v.every(Number.isFinite)) throw new ErrorOperacion(`--${n} necesita ${len} números separados por comas`);
    a[n] = v;
  };
  lista('desplazar', 3); lista('girar', 2);
  if (a.objetos !== undefined) { a.objetos = String(a.objetos).split(',').map((x) => x.trim()).filter(Boolean); if (!a.objetos.length) throw new ErrorOperacion('--objetos necesita al menos un id'); }
  if (a.top !== undefined && !(Number.isInteger(a.top) && a.top >= 1)) throw new ErrorOperacion('--top debe ser un entero mayor o igual que 1');
  return a;
}

// La escena tiene que ser <toma>/previz/escena.json (ahí buscan la previz y el servidor).
export function comprobarRutaEscena(ruta) {
  if (basename(ruta) !== 'escena.json' || basename(dirname(ruta)) !== 'previz') {
    throw new ErrorOperacion(`--escena debe ser el archivo escena.json dentro de una carpeta previz/ (recibido: ${ruta})`);
  }
}

// Nombre de la copia de seguridad con el mismo criterio que el servidor: escena_AAAAMMDD_HHMMSS[_n].json
export function nombreCopia(carpeta, ahora = new Date()) {
  const p = (n) => String(n).padStart(2, '0');
  const marca = `${ahora.getFullYear()}${p(ahora.getMonth() + 1)}${p(ahora.getDate())}_${p(ahora.getHours())}${p(ahora.getMinutes())}${p(ahora.getSeconds())}`;
  let nombre = `escena_${marca}.json`, n = 2;
  while (existsSync(join(carpeta, nombre))) nombre = `escena_${marca}_${n++}.json`;
  return nombre;
}

// mtime y tamaño del archivo: si cambian entre leerlo y reemplazarlo, la previz (u otro proceso) lo escribió.
export function leerFirma(ruta) {
  const s = statSync(ruta, { bigint: true });
  return `${s.mtimeNs}-${s.size}`;
}

// Añade la trayectoria a la escena con el formato exacto del servidor (esquema.serializar), valida antes y reemplaza de
// forma atómica. Devuelve {escrito, validado, copia}. `firma` es leerFirma(ruta) tomada al leer la escena.
export function escribirVersion(rutaEscena, nueva, { simular = false, firma = null } = {}) {
  const tmpDir = mkdtempSync(join(tmpdir(), 'previz_cam_'));
  try {
    const rutaTray = join(tmpDir, 'trayectoria.json'), salida = join(tmpDir, 'escena.json');
    writeFileSync(rutaTray, JSON.stringify(nueva), 'utf-8');
    const r = ejecutarEsquema(['--anadir-trayectoria', rutaEscena, rutaTray, simular ? '-' : salida]);
    if (r.sinPython) {
      if (simular) return { escrito: false, validado: false, copia: null };
      throw new ErrorOperacion('no se encontró Python (.venv) para validar con esquema.py; sin validar no se escribe nada. Use --simular para ver el resultado.');
    }
    if (!r.ok) throw new ErrorOperacion(`la escena resultante no es válida según esquema.py; no se escribe nada:\n${r.salida}`);
    if (simular) return { escrito: false, validado: true, copia: null };
    const cambio = () => new ErrorOperacion('escena.json cambió mientras se calculaba la versión (la previz u otro proceso lo guardó); no se escribe nada. Vuelva a ejecutar el comando.');
    if (firma && leerFirma(rutaEscena) !== firma) throw cambio();
    const iter = join(dirname(rutaEscena), '_iteraciones');
    mkdirSync(iter, { recursive: true });
    const copia = join(iter, nombreCopia(iter));
    copyFileSync(rutaEscena, copia);
    const tmp = `${rutaEscena}.${process.pid}.tmp`; // nombre propio: no choca con el .tmp del servidor
    try {
      copyFileSync(salida, tmp);
      const fd = openSync(tmp, 'r+'); try { fsyncSync(fd); } finally { closeSync(fd); }
      if (firma && leerFirma(rutaEscena) !== firma) throw cambio();
      renameSync(tmp, rutaEscena);
    } catch (e) {
      for (const f of [tmp, copia]) { try { unlinkSync(f); } catch { /* ya no existe */ } }
      throw e;
    }
    return { escrito: true, validado: true, copia };
  } finally { rmSync(tmpDir, { recursive: true, force: true }); }
}

function leerEscena(ruta) {
  let texto;
  try { texto = readFileSync(ruta, 'utf-8'); } catch (e) { throw new ErrorOperacion(`no se pudo leer ${ruta}: ${e.code || e.message}`); }
  try { return JSON.parse(texto); } catch (e) { throw new ErrorOperacion(`${ruta} no es JSON válido: ${e.message}`); }
}

function principal() {
  try {
    const a = leerArgs(process.argv.slice(2));
    if (!a.escena) throw new ErrorOperacion('falta --escena <toma>/previz/escena.json');
    if (!a.trayectoria) throw new ErrorOperacion('falta --trayectoria <id>');
    if (!a.operacion) throw new ErrorOperacion('falta la operación (suavizar, enfocar, reencuadrar, recortar, desplazar_tiempo, revisar)');
    comprobarOpciones(a.operacion, a.dadas);
    const ruta = resolve(a.escena);
    comprobarRutaEscena(ruta);
    if (!existsSync(ruta)) throw new ErrorOperacion(`la escena no existe: ${ruta}`);
    const firma = leerFirma(ruta);
    const escena = leerEscena(ruta);
    const v = ejecutarEsquema([ruta]);
    if (!v.sinPython && !v.ok) throw new ErrorOperacion(`escena no válida según esquema.py:\n${v.salida}`);
    const avisosGlobales = v.sinPython ? ['no se encontró Python: la escena de partida no se validó con esquema.py'] : [];
    const ctx = crearContexto(escena);
    if (a.operacion === 'revisar') {
      const tray = (escena.trayectorias || []).find((x) => x.id === a.trayectoria);
      if (!tray) throw new ErrorOperacion(`trayectoria desconocida: ${a.trayectoria}`);
      console.log(JSON.stringify({ trayectoria: tray.id, ...revisar(ctx, tray, a) }, null, 2));
      return;
    }
    const { avisos, ...nueva } = nuevaVersion(ctx, escena, a.trayectoria, a.operacion, a);
    const r = escribirVersion(ruta, nueva, { simular: a.simular, firma });
    const todos = [...avisosGlobales, ...avisos];
    if (a.simular && !r.validado) todos.push('--simular: la escena resultante NO se validó con esquema.py (no hay Python)');
    const salida = { escrito: r.escrito, simulado: a.simular, validado: r.validado, id: nueva.id, origen: nueva.origen, operacion: nueva.operacion, muestras: nueva.muestras.length };
    if (todos.length) salida.avisos = todos;
    if (r.copia) salida.copia = r.copia;
    if (a.simular) salida.trayectoria = nueva;
    console.log(JSON.stringify(salida, null, 2));
  } catch (e) {
    if (e instanceof ErrorOperacion) return fallo(e.message);
    return fallo(`error inesperado: ${e && e.message ? e.message : e}`);
  }
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) principal();
