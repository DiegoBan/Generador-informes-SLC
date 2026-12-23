# Generador-informes-recep

Autor: Diego Banda.

Generador automático de informes en PDF para recepción y despachos SLC. Es una aplicación web que funciona completamente en el navegador y se publica en GitHub Pages.

Los datos y las fotos se procesan en el equipo del usuario: la aplicación no tiene servidor ni base de datos.

## Estado del proyecto

Funciones de la aplicación de escritorio migradas a la web (pendiente de pruebas).

- [x] Campos Empresa, Guía y Rut, con validación del RUT
- [x] Agregar y quitar productos con todos sus datos
- [x] Selección de fotos, con reducción de tamaño
- [x] Generación y descarga del PDF
- [x] Selector Recepción/Despacho y opción Habilitación
- [x] Fecha de hoy o manual
- [x] Campos Ref, Cantidad Total, Contenedor, Chofer, Patente y Rampla
- [x] Campos personalizados (agregar, eliminar y reordenar)
- [x] SKU, lote, cantidad, elaboración y vencimiento por producto
- [x] Observaciones
- [x] Arrastrar, previsualizar y quitar fotos
- [x] Nombre del PDF según tipo, empresa y guía

## Tecnologías

| Tecnología | Uso |
|---|---|
| C++17 | Reglas de negocio |
| Emscripten (Embind) | Compila C++ a WebAssembly y lo conecta con JavaScript |
| CMake | Compilación y pruebas de C++ |
| JavaScript, HTML y CSS | Interfaz |
| pdfmake | Generación del PDF |
| Vite | Servidor de desarrollo y empaquetado |
| GitHub Actions y Pages | Compilación, pruebas y publicación |

## Arquitectura

```mermaid
flowchart TD
    U([Usuario]) --> UI["index.html + ui/"]
    UI --> S["state/formulario.js"]
    M["main.js"] --> UI
    M --> S
    M --> B["bridge/core.js"]
    B --> W["WebAssembly (core/, C++)"]
    M --> I["utils/imagenes.js"]
    M --> G["pdf/generar.js"]
    G --> D["pdf/documento.js"]
    G --> P["pdf/fuentes.js (pdfmake)"]
    G --> R([Descarga del PDF])
```

Criterios para mantener el orden:

- Las reglas de negocio van en C++ y no dependen del navegador.
- Solo `bindings.cpp` conoce Emscripten y solo `bridge/core.js` llama al WebAssembly.
- `ui/` modifica el estado y `pdf/` solo lo lee.
- `main.js` conecta las partes.

## Estructura

```
├── .github/workflows/deploy.yml   # Publicación automática
├── core/                          # C++
│   ├── include/                   # rut, validacion, formato
│   ├── src/                       # rut, validacion, formato, bindings
│   ├── tests/test_core.cpp
│   └── CMakeLists.txt
├── src/
│   ├── main.js                    # Punto de entrada
│   ├── bridge/core.js             # Acceso al WebAssembly
│   ├── config/campos.js           # Definición de campos
│   ├── state/formulario.js        # Datos ingresados
│   ├── ui/                        # Componentes de la interfaz
│   ├── pdf/                       # documento, estilos, fuentes, generar
│   ├── utils/                     # dom, imagenes
│   ├── styles/base.css
│   └── wasm/                      # Generado, no se sube
├── public/                        # Archivos estáticos (icono)
├── index.html
├── vite.config.js
└── package.json
```

## Requisitos

- Node.js 22
- CMake 3.16 o superior
- Un compilador con C++17
- Emscripten SDK
- Linux, macOS o WSL (los comandos asumen este entorno)

Para instalar Emscripten, fuera de la carpeta del proyecto:

```bash
git clone https://github.com/emscripten-core/emsdk.git
cd emsdk
./emsdk install latest
./emsdk activate latest
source ./emsdk_env.sh
```

El último comando se debe repetir en cada terminal nueva.

## Ejecución local

```bash
npm install          # Dependencias de JavaScript
npm run build:wasm   # Compila C++ a src/wasm/
npm run dev          # Servidor de desarrollo
```

Abre la dirección que muestra Vite. Si cambias código C++, vuelve a ejecutar `npm run build:wasm`.

## Pruebas

```bash
npm test
```

Compila las reglas de C++ de forma nativa y ejecuta las pruebas con CTest.

## Despliegue

1. En GitHub, ir a **Settings → Pages → Source** y elegir **GitHub Actions**.
2. Confirmar que `package-lock.json` esté en el repositorio.
3. Subir los cambios a `main`:

```bash
git push origin main
```

El workflow ejecuta las pruebas, compila el WebAssembly, genera `dist/` y lo publica. El avance se ve en la pestaña **Actions**, y la dirección del sitio queda en el resumen de la ejecución.

## Cómo agregar una regla en C++

1. Declararla en `core/include/` e implementarla en `core/src/`.
2. Agregar el `.cpp` a `add_library` en `CMakeLists.txt`.
3. Exponerla en `bindings.cpp`.
4. Envolverla en `src/bridge/core.js`.
5. Agregar su prueba en `core/tests/`.

## Problemas frecuentes

| Problema | Solución |
|---|---|
| `emcmake: command not found` | Ejecutar `source ./emsdk_env.sh` en la carpeta de emsdk |
| No se encuentra `../wasm/core.js` | Ejecutar `npm run build:wasm` |
| `npm ci` falla en Actions | Subir un `package-lock.json` actualizado |
| La página publicada aparece sin estilos o en blanco | Revisar `base` en `vite.config.js` y que Pages use GitHub Actions |
