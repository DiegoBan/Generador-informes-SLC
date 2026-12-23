import { estado } from '../state/formulario.js';
import { aJpeg } from '../utils/imagenes.js';
import { $, el } from '../utils/dom.js';

let cola = Promise.resolve();
const claves = new Set();
const actualizarAviso = () => ($('sinFotos').hidden = estado.fotos.length > 0);

// El orden en pantalla es el orden en el PDF
function sincronizar() {
  estado.fotos = [...$('miniaturas').children].map((f) => f.foto);
}

function arrastrable(figura) {
  figura.onpointerdown = (e) => {
    if (e.button !== 0 || e.target.closest('button')) return;
    e.preventDefault();
    figura.classList.add('moviendo');
    const mover = (ev) => {
      const otra = document.elementFromPoint(ev.clientX, ev.clientY)?.closest('#miniaturas figure');
      if (!otra || otra === figura) return;
      const esPosterior = figura.compareDocumentPosition(otra) & Node.DOCUMENT_POSITION_FOLLOWING;
      $('miniaturas').insertBefore(figura, esPosterior ? otra.nextSibling : otra);
    };
    const soltar = () => {
      figura.classList.remove('moviendo');
      window.removeEventListener('pointermove', mover);
      window.removeEventListener('pointerup', soltar);
      window.removeEventListener('pointercancel', soltar);
      sincronizar();
    };
    window.addEventListener('pointermove', mover);
    window.addEventListener('pointerup', soltar);
    window.addEventListener('pointercancel', soltar);
  };
}

function miniatura(foto, nombre, clave) {
  const corto = nombre.length > 10 ? `${nombre.slice(0, 8)}..` : nombre;
  const borrar = el('button', { textContent: '✕', className: 'borrar', title: 'Eliminar foto' });
  const figura = el('figure', { foto },
    el('img', { src: foto.url, draggable: false }), el('figcaption', {}, corto), borrar);
  borrar.onclick = () => {
    figura.remove();
    claves.delete(clave);
    sincronizar();
    actualizarAviso();
  };
  arrastrable(figura);
  return figura;
}

async function agregar(archivo) {
  const clave = `${archivo.name}|${archivo.size}|${archivo.lastModified}`;
  if (!/\.(png|jpe?g)$/i.test(archivo.name) || claves.has(clave)) return;
  claves.add(clave);
  try {
    const foto = await aJpeg(archivo);
    estado.fotos.push(foto);
    $('miniaturas').append(miniatura(foto, archivo.name, clave));
    actualizarAviso();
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
  actualizarAviso();
}
