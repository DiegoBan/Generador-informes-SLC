import { CAMPOS } from '../config/campos.js';
import { core } from '../bridge/core.js';
import { estado } from '../state/formulario.js';
import { $, el, entrada, fecha } from '../utils/dom.js';

export function iniciarDatos() {
  for (const boton of $('tipo').children) boton.onclick = () => {
    estado.tipo = boton.textContent;
    for (const b of $('tipo').children) b.classList.toggle('activo', b === boton);
  };
  $('empresa').oninput = (e) => (estado.empresa = e.target.value);
  $('habilitacion').onchange = (e) => (estado.habilitacion = e.target.checked);
  $('observaciones').oninput = (e) => (estado.observaciones = e.target.value);

  const manual = fecha(estado.fecha);
  const alternar = () => {
    estado.usaHoy = $('hoy').checked;
    for (const i of manual.children) i.disabled = estado.usaHoy;
  };
  $('fecha').append(manual);
  $('hoy').onchange = alternar;
  alternar();

  for (const [id, etiqueta, ejemplo] of CAMPOS) {
    const input = entrada(estado.campos, id, ejemplo);
    if (id === 'rut') input.onblur = () => {
      if (input.value) estado.campos.rut = input.value = core.formatearRut(input.value);
    };
    $('campos').append(el('label', { className: 'fila' }, el('span', {}, `${etiqueta}:`), input));
  }
}
