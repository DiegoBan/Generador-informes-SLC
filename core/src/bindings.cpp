#include <emscripten/bind.h>
#include "rut.hpp"
#include "validacion.hpp"
#include "formato.hpp"

EMSCRIPTEN_BINDINGS(core) {
    using emscripten::function;
    function("validarRut", &validarRut);
    function("formatearRut", &formatearRut);
    function("validar", &validar);
    function("formatearFecha", &formatearFecha);
    function("nombreArchivo", &nombreArchivo);
}
