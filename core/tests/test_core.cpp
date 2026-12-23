#include <cassert>
#include "rut.hpp"
#include "validacion.hpp"
#include "formato.hpp"

int main() {
    assert(validarRut("11.111.111-1"));
    assert(!validarRut("11.111.111-2"));
    assert(formatearRut("111111111") == "11.111.111-1");
    assert(validar("A", "1", "", 1).empty());
    assert(!validar("", "1", "", 1).empty());
    assert(formatearFecha("", "", "").empty());
    assert(nombreArchivo("Despacho", "A/B", "1", false) == "Despacho A_B - 1.pdf");
}
