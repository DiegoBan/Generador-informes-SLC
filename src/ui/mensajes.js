import { $ } from '../utils/dom.js';
const iconos = { exito: '✓', error: '✕', aviso: '!' };

export function avisar(titulo, texto, tipo = 'aviso', url) {
  $('dialogo').dataset.tipo = tipo;
  $('dialogoIcono').textContent = iconos[tipo];
  $('dialogoTitulo').textContent = titulo;
  $('dialogoTexto').textContent = texto;
  $('dialogoAbrir').hidden = !url;
  if (url) $('dialogoAbrir').href = url;
  $('dialogo').showModal();
}
