export const $ = (id) => document.getElementById(id);
export function el(tag, props = {}, ...hijos) {
  const nodo = Object.assign(document.createElement(tag), props);
  nodo.append(...hijos);
  return nodo;
}
export const entrada = (obj, clave, placeholder, className = '') =>
  el('input', { value: obj[clave] ?? '', placeholder, className,
    oninput: (e) => (obj[clave] = e.target.value) });
export const fecha = (obj) => el('span', { className: 'fecha' },
  entrada(obj, 'd', 'DD', 'corto'), entrada(obj, 'm', 'MM', 'corto'), entrada(obj, 'a', 'AAAA', 'anio'));
