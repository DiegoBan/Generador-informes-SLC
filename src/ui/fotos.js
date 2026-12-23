import { estado } from '../state/formulario.js';
import { aJpeg } from '../utils/imagenes.js';
import { $, el } from '../utils/dom.js';

let cola = Promise.resolve();
const claves = new Set();

async function agregar(archivo) {
  const clave = `${archivo.name}|${archivo.size}|${archivo.lastModified}`;
  if (!/\.(png|jpe?g)$/i.test(archivo.name) || claves.has(clave)) return;
  claves.add(clave);
  try {
    const foto = await aJpeg(archivo);
    estado.fotos.push(foto);
    const n = archivo.name.length > 10 ? `${archivo.name.slice(0, 8)}..` : archivo.name;
    $('miniaturas').append(el('figure', {}, el('img', { src: foto.url }), el('figcaption', {}, n)));
    $('sinFotos').hidden = true;
  } catch { claves.delete(clave); }
}
const recibir = (archivos) => {
  for (const a of [...archivos]) cola = cola.then(() => agregar(a));
};

export function iniciarFotos() {
  window.ondragover = (e) => e.preventDefault();
  window.ondrop = (e) => { e.preventDefault(); recibir(e.dataTransfer.files); };
  $('zona').onclick = () => $('archivos').click();
  $('archivos').onchange = (e) => { recibir(e.target.files); e.target.value = ''; };
}
export const esperarFotos = () => cola;
export function limpiarFotos() {
  estado.fotos = [];
  claves.clear();
  $('miniaturas').replaceChildren();
  $('sinFotos').hidden = false;
}
