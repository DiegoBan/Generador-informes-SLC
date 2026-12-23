import pdfMake from './fuentes.js';
import { crearDocumento } from './documento.js';
export const generarPdf = (estado, fechas, nombre) =>
  pdfMake.createPdf(crearDocumento(estado, fechas)).download(nombre);
