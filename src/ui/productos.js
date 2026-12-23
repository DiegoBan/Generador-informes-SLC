import { estado, nuevoProducto } from '../state/formulario.js';
import { $, el, entrada, fecha } from '../utils/dom.js';
import { avisar } from './mensajes.js';

export function iniciarProductos() {
  const lista = estado.productos;
  const quitar = (i) => {
    if (lista.length === 1) return avisar('Aviso', 'Debe haber al menos un producto.');
    lista.splice(i, 1);
    pintar();
  };
  const pintar = () => $('productos').replaceChildren(...lista.map((p, i) =>
    el('div', { className: 'producto' },
      el('div', {}, entrada(p, 'nombre', 'Nombre del Producto', 'ancho'), entrada(p, 'sku', 'SKU', 'sku')),
      el('div', {}, entrada(p, 'lote', 'Lote', 'lote'), entrada(p, 'cant', 'Cant.', 'anio'),
        'Elab:', fecha(p.elab), 'Venc:', fecha(p.venc)),
      el('button', { textContent: 'X', className: 'rojo', onclick: () => quitar(i) }))));
  $('agregarProducto').onclick = () => { lista.push(nuevoProducto()); pintar(); };
  $('agregarProducto').onclick();
}
