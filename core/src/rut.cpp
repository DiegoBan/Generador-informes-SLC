#include "rut.hpp"
#include <cctype>

static std::string limpiar(const std::string& t) {
    std::string r;
    for (unsigned char c : t)
        if (std::isdigit(c) || std::toupper(c) == 'K') r += std::toupper(c);
    return r;
}

bool validarRut(const std::string& texto) {
    std::string r = limpiar(texto);
    if (r.size() < 2) return false;
    int suma = 0, f = 2;
    for (int i = static_cast<int>(r.size()) - 2; i >= 0; --i) {
        if (r[i] == 'K') return false;
        suma += (r[i] - '0') * f;
        f = f == 7 ? 2 : f + 1;
    }
    int res = (11 - suma % 11) % 11;
    return r.back() == (res == 10 ? 'K' : static_cast<char>('0' + res));
}

std::string formatearRut(const std::string& texto) {
    std::string r = limpiar(texto);
    if (r.size() < 2) return r;
    std::string cuerpo = r.substr(0, r.size() - 1);
    if (cuerpo.find('K') != std::string::npos) return texto;
    while (cuerpo.size() > 1 && cuerpo[0] == '0') cuerpo.erase(0, 1);
    for (int i = static_cast<int>(cuerpo.size()) - 3; i > 0; i -= 3) cuerpo.insert(i, ".");
    return cuerpo + "-" + r.back();
}
