# Generador de Códigos de Barras para Impresoras Zebra# Generador de Códigos de Barras - Zebra Printer



Aplicación Python con interfaz gráfica tkinter para generar y imprimir códigos de barras en impresoras Zebra.Aplicación Python con interfaz gráfica para generar códigos de barras y enviarlos a impresoras Zebra.



## 🚀 Crear Ejecutable## Características



Para crear el archivo ejecutable (.exe) que funciona sin Python instalado:- Interfaz gráfica intuitiva con tkinter

- Campos configurables: FORMATO, DESDE, HASTA

### Requisitos- **Formato personalizado de números** (ej: {}.01 para 1.01, 2.01...)

```bash- Conexión directa con impresoras de etiquetas Zebra

pip install pyinstaller pillow python-barcode pywin32- Generación automática de códigos de barras

```- Preview de etiquetas antes de imprimir



### Comando para crear el ejecutable## Requisitos

```bash

python -m PyInstaller CodigoBarras_Zebra.spec- Python 3.8 o superior

```- tkinter (incluido en Python)

- python-barcode

**El ejecutable se creará en `dist/CodigoBarras_Zebra.exe` y estará listo para distribuir.**- pillow

- zebra (para conexión con impresoras Zebra)

## Características

## Instalación

- Interfaz gráfica intuitiva con tkinter

- Generación de códigos de barras Code128```bash

- Soporte universal para impresoras Zebra (todos los modelos)pip install -r requirements.txt

- Configuración de formato personalizado```

- Rango de códigos (DESDE - HASTA)

- Barra de progreso durante la generación## Uso

- Detección automática de impresoras Zebra

```bash

## Instalación para Desarrollopython main.py

```

1. Clona el repositorio:

```bash## Funcionalidades

git clone https://github.com/gabsss1/CodigoBarras_Zebra.git

cd CodigoBarras_Zebra1. **Configuración de Formato**: Selecciona el tipo de código de barras

```2. **Rango de Códigos**: Define desde qué número hasta qué número generar

3. **Formato Personalizado**: Agrega sufijos/prefijos (ej: 1.01, 2.01, PROD1, etc.)

2. Instala las dependencias:4. **Preview**: Visualiza las etiquetas antes de imprimir

```bash5. **Impresión**: Envía directamente a la impresora Zebra conectada

pip install -r requirements.txt

```## Estructura del Proyecto



3. Ejecuta la aplicación:```

```bashBardCode/

python main.py├── main.py                 # Aplicación principal

```├── src/

│   ├── __init__.py

## Uso│   ├── gui/

│   │   ├── __init__.py

### Interfaz de Usuario│   │   └── main_window.py  # Interfaz principal

│   ├── barcode/

1. **FORMATO**: Ingresa el formato del código (ej: "ABC-")│   │   ├── __init__.py

2. **DESDE**: Número inicial del rango│   │   └── generator.py    # Generador de códigos

3. **HASTA**: Número final del rango│   └── printer/

4. **Generar**: Crea los códigos de barras│       ├── __init__.py

5. **Imprimir**: Envía a la impresora Zebra seleccionada│       └── zebra_printer.py # Conexión Zebra

├── requirements.txt

## Estructura del Proyecto└── README.md

```
```
CodigoBarras_Zebra/
├── main.py                    # Punto de entrada
├── requirements.txt           # Dependencias
├── CodigoBarras_Zebra.spec   # Configuración para ejecutable
├── README.md                 # Documentación
├── src/
│   ├── gui/
│   │   └── main_window.py    # Interfaz gráfica
│   ├── barcode/
│   │   └── generator.py      # Generación de códigos
│   └── printer/
│       └── zebra_printer.py  # Comunicación con impresora
└── dist/
    └── CodigoBarras_Zebra.exe # Ejecutable final
```

## Impresoras Compatibles

- Serie GK (GK420d, GK420t, etc.)
- Serie GX (GX420d, GX420t, etc.)
- Serie ZT (ZT210, ZT230, ZT410, ZT420, etc.)
- Serie QLn (QLn220, QLn320, QLn420, etc.)
- Serie RW (RW220, RW420, etc.)
- Serie ZQ (ZQ510, ZQ520, etc.)

## Troubleshooting

Ver [TROUBLESHOOTING.md](TROUBLESHOOTING.md) para solución de problemas comunes.

## Licencia

MIT License