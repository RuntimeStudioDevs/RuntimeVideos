// Hook de resolución de módulos de Node: 'three' y 'three/addons/' apuntan a la copia local de web/vendor/three/.
import { pathToFileURL, fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const VENDOR = join(dirname(fileURLToPath(import.meta.url)), 'web', 'vendor', 'three');

export async function resolve(specifier, context, nextResolve) {
  if (specifier === 'three') {
    return { url: pathToFileURL(join(VENDOR, 'three.module.js')).href, shortCircuit: true };
  }
  if (specifier.startsWith('three/addons/')) {
    return { url: pathToFileURL(join(VENDOR, 'addons', specifier.slice('three/addons/'.length))).href, shortCircuit: true };
  }
  return nextResolve(specifier, context);
}
