import pdfMake from './fuentes.js';
import { crearDocumento } from './documento.js';
let url;

export async function generarPdf(estado, fechas, nombre) {
  const blob = await pdfMake.createPdf(crearDocumento(estado, fechas)).getBlob();
  if (url) URL.revokeObjectURL(url);
  url = URL.createObjectURL(blob);
  Object.assign(document.createElement('a'), { href: url, download: nombre }).click();
  return url;
}
