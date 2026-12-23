import pdfMake from 'pdfmake/build/pdfmake';
import Helvetica from 'pdfmake/build/standard-fonts/Helvetica';
pdfMake.addFontContainer(Helvetica);
export default pdfMake;
