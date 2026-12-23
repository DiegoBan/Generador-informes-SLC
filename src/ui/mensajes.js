import { $ } from '../utils/dom.js';
export function avisar(titulo, texto) {
  $('dialogoTitulo').textContent = titulo;
  $('dialogoTexto').textContent = texto;
  $('dialogo').showModal();
}
