import { estado } from '../state/formulario.js';
import { $, el, entrada } from '../utils/dom.js';

export function iniciarPersonalizados() {
  const lista = estado.personalizados;
  const boton = (texto, className, onclick) => el('button', { textContent: texto, className, onclick });
  const mover = (i, paso) => {
    const j = i + paso;
    if (j < 0 || j >= lista.length) return;
    [lista[i], lista[j]] = [lista[j], lista[i]];
    pintar();
  };
  const pintar = () => $('personalizados').replaceChildren(...lista.map((c, i) =>
    el('div', { className: 'personalizado' },
      el('span', { className: 'orden' }, boton('↑', 'gris', () => mover(i, -1)), boton('↓', 'gris', () => mover(i, 1))),
      entrada(c, 'nombre', 'Nombre Campo'), entrada(c, 'valor', 'Valor'),
      boton('X', 'rojo', () => { lista.splice(i, 1); pintar(); }))));
  $('agregarCampo').onclick = () => { lista.push({ nombre: '', valor: '' }); pintar(); };
}
