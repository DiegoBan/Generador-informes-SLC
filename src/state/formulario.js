export const estado = {
  tipo: 'Recepción', habilitacion: false, empresa: '', usaHoy: true,
  fecha: { d: '', m: '', a: '' }, campos: {}, personalizados: [],
  productos: [], observaciones: '', fotos: [],
};
export const nuevoProducto = () => ({
  nombre: '', sku: '', lote: '', cant: '',
  elab: { d: '', m: '', a: '' }, venc: { d: '', m: '', a: '' },
});
