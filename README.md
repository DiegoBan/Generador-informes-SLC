# Generador-informes-recep

Autor: Diego Banda.

Generador automatico de informes para recepción y despachos SLC.

## Entorno

Con el objetivo de no corromper la instalación de python3 y otras librerías, se ejecutará todo en un entorno virtual.

1. Para crear el entorno se debe ejecutar:
```
python3 -m venv venv
```

2. Para entrar a tal entorno:
```
source venv/bin/activate
```

3. Finalmente si se quiere salir del entorno, se ejecuta:
```
deactivate
```

### Librerías

Las librerías a utilizar y que son necesarias tener instaladas en el sistema son:

- customtkinter: Para la interfaz gráfica.
+ reportlab: Para generar un PDF.
* tkinterdnd2: Para función de arrastre de imágenes.
```
pip install customtkinter reportlab Pillow tkinterdnd2
```

## Creación ejecutables

# Windows

Para crear el ejecutable de windows (exe) se utiliza la librería pyinstaller (este proceso debe realizarse en un computador Windows).
```
pip install pyinstaller
```
Una vez se tiene la librería y el código en la misma carpeta, en una consola se ejecuta:
```
pyinstaller --noconfirm --onefile --windowed --icon="icono.ico" --add-data "icono.ico;." --collect-all tkinterdnd2 --collect-all customtkinter “code.py"
```

# MacOS

Para crear el ejecutable de MacOS (app) se utiliza la librería pyinstaller (este proceso debe realizarse en un computador MacOS).
```
pip3 install pyinstaller
```
Una vez se tiene la librería y el código en la misma carpeta, en una consola se ejecuta:
```
pyinstaller --noconsole --windowed --icon=icono.icns --add-data "icono.ico:." --collect-all tkinterdnd2 --collect-all customtkinter code.py
```