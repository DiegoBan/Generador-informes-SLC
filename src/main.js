import './styles/base.css';
import './styles/componentes.css';
import { core, iniciarCore } from './bridge/core.js';
import { estado } from './state/formulario.js';
import { iniciarDatos } from './ui/datosGenerales.js';
import { iniciarPersonalizados } from './ui/camposPersonalizados.js';
import { iniciarProductos } from './ui/productos.js';
import { iniciarFotos, esperarFotos, limpiarFotos } from './ui/fotos.js';
import { avisar } from './ui/mensajes.js';
import { generarPdf } from './pdf/generar.js';
import { $ } from './utils/dom.js';

await iniciarCore();
iniciarDatos();
iniciarPersonalizados();
iniciarProductos();
iniciarFotos();

const texto = ({ d, m, a }) => core.formatearFecha(d.trim(), m.trim(), a.trim());
const hoy = () => {
  const f = new Date();
  const dos = (n) => String(n).padStart(2, '0');
  return core.formatearFecha(dos(f.getDate()), dos(f.getMonth() + 1), String(f.getFullYear()));
};

$('generar').onclick = async () => {
  const empresa = estado.empresa.trim();
  const guia = (estado.campos.guia ?? '').trim();
  const errores = core.validar(empresa, guia, (estado.campos.rut ?? '').trim(), estado.productos.length);
  if (errores) return avisar('Faltan Datos', `No se puede generar el PDF:\n\n${errores}`);

  $('generar').disabled = true;
  try {
    await esperarFotos();
    const fechas = {
      general: estado.usaHoy ? hoy() : texto(estado.fecha),
      productos: estado.productos.map((p) => ({ elab: texto(p.elab), venc: texto(p.venc) })),
    };
    const nombre = core.nombreArchivo(estado.tipo, empresa, guia, estado.habilitacion);
    await generarPdf(estado, fechas, nombre);
    limpiarFotos();
    avisar('Éxito', `PDF descargado:\n${nombre}`);
  } catch (error) {
    avisar('Error', `Error inesperado: ${error.message ?? error}`);
  } finally {
    $('generar').disabled = false;
  }
};
