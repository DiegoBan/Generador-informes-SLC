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
