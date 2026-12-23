#include "formato.hpp"

std::string formatearFecha(const std::string& d, const std::string& m, const std::string& a) {
    return d.empty() && m.empty() && a.empty() ? "" : d + "-" + m + "-" + a;
}

std::string nombreArchivo(const std::string& tipo, const std::string& empresa,
                          const std::string& guia, bool habilitacion) {
    std::string n = (habilitacion ? "Habilitación - " : "") + tipo + " " + empresa + " - " + guia;
    for (char& c : n)
        if (std::string("/\\:*?\"<>|").find(c) != std::string::npos) c = '_';
    return n + ".pdf";
}
