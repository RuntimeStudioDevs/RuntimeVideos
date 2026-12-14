// Importar este módulo (antes de cargar los de web/) hace que 'three' y 'three/addons/' resuelvan a la copia
// local de web/vendor/three/, sin npm. Usa module.registerHooks si existe (Node reciente) y, si no,
// module.register con resolver_three_hook.mjs.
import * as modulo from 'node:module';
import { pathToFileURL, fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

if (typeof modulo.registerHooks === 'function') {
  const VENDOR = join(dirname(fileURLToPath(import.meta.url)), 'web', 'vendor', 'three');
  modulo.registerHooks({
    resolve(specifier, context, nextResolve) {
      if (specifier === 'three') return { url: pathToFileURL(join(VENDOR, 'three.module.js')).href, shortCircuit: true };
      if (specifier.startsWith('three/addons/')) {
        return { url: pathToFileURL(join(VENDOR, 'addons', specifier.slice('three/addons/'.length))).href, shortCircuit: true };
      }
      return nextResolve(specifier, context);
    },
  });
} else {
  modulo.register('./resolver_three_hook.mjs', import.meta.url);
}
