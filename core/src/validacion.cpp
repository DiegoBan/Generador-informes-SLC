#include "validacion.hpp"
#include "rut.hpp"

std::string validar(const std::string& empresa, const std::string& guia,
                    const std::string& rut, int productos) {
    std::string e;
    if (empresa.empty()) e += "- El campo 'Empresa' es obligatorio.\n";
    if (guia.empty()) e += "- El campo 'Guía' es obligatorio.\n";
    if (!rut.empty() && !validarRut(rut)) e += "- El Rut '" + rut + "' no es válido.\n";
    if (productos < 1) e += "- Debe agregar al menos un producto.\n";
    return e;
}
