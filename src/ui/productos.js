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
  const grupoFecha = (texto, obj) => el('span', { className: 'grupo' }, texto, fecha(obj));
  const pintar = () => $('productos').replaceChildren(...lista.map((p, i) =>
    el('div', { className: 'producto' },
      el('div', {}, entrada(p, 'nombre', 'Nombre del Producto', 'ancho')),
      el('div', { className: 'trio' },
        entrada(p, 'sku', 'SKU'), entrada(p, 'lote', 'Lote'), entrada(p, 'cant', 'Cant.')),
      el('div', { className: 'fechas' }, grupoFecha('Elab:', p.elab), grupoFecha('Venc:', p.venc)),
      el('button', { textContent: 'X', className: 'rojo', onclick: () => quitar(i) }))));
  const agregar = (datos) => { lista.push({ ...nuevoProducto(), ...datos }); pintar(); };

  $('agregarProducto').onclick = () => agregar();
  $('repetirProducto').onclick = () => {
    const { nombre, sku } = lista.at(-1);
    agregar({ nombre, sku });
  };
  agregar();
}
