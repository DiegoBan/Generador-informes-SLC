import { pagina, estilos } from './estilos.js';
import { CAMPOS } from '../config/campos.js';

const linea = () => ({ canvas: [{ type: 'line', x1: 0, y1: 0, x2: 512, y2: 0 }], margin: [0, 8, 0, 14] });
const limpio = (v) => (v ?? '').trim();

export function crearDocumento(e, fechas) {
  const datos = [
    ['Fecha', fechas.general],
    ...CAMPOS.map(([id, etiqueta]) => [etiqueta, limpio(e.campos[id])]),
    ...e.personalizados.map((c) => [limpio(c.nombre), limpio(c.valor)]),
  ].filter(([k, v]) => k && v);

  const productos = e.productos.flatMap((p, i) => {
    const pares = [['Producto', limpio(p.nombre)], ['SKU', limpio(p.sku)], ['Lote', limpio(p.lote)],
      ['Cant', limpio(p.cant)], ['Elab', fechas.productos[i].elab], ['Venc', fechas.productos[i].venc]]
      .filter(([, v]) => v);
    if (!pares.length) return [];
    return [{ style: 'parrafo', unbreakable: true, text: [{ text: `${i + 1}. `, bold: true },
      ...pares.flatMap(([k, v], j) => [j ? '  |  ' : '', { text: `${k}: `, bold: true }, v])] }];
  });

  const obs = limpio(e.observaciones);
  const fotos = e.fotos.flatMap(({ url, w, h }) => {
    const k = Math.min(512 / w, 692 / h);
    return [{ text: '', pageBreak: 'before' }, { image: url, width: w * k, height: h * k,
      absolutePosition: { x: 50 + (512 - w * k) / 2, y: 50 + (692 - h * k) / 2 } }];
  });

  return {
    ...pagina,
    styles: estilos,
    defaultStyle: { font: 'Helvetica', fontSize: 10 },
    content: [
      { style: 'titulo', text: `${e.habilitacion ? 'Habilitación - ' : ''}${e.tipo} - ${e.empresa.trim()}` },
      ...datos.map(([k, v]) => ({ style: 'dato', text: `${k}: ${v}` })),
      linea(),
      { style: 'seccion', text: 'DETALLE DE PRODUCTOS:' },
      ...productos,
      ...(obs ? [linea(), { style: 'seccion', text: 'OBSERVACIONES:' },
        { style: 'parrafo', text: obs, margin: [25, 0, 0, 0] }] : []),
      ...fotos,
    ],
  };
}
