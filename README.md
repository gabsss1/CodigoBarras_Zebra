# Generador de Códigos de Barras - Zebra Printer

Aplicación Python con interfaz gráfica para generar códigos de barras y enviarlos a impresoras Zebra.

## Características

- Interfaz gráfica intuitiva con tkinter
- Campos configurables: FORMATO, DESDE, HASTA
- **Formato personalizado de números** (ej: {}.01 para 1.01, 2.01...)
- Conexión directa con impresoras de etiquetas Zebra
- Generación automática de códigos de barras
- Preview de etiquetas antes de imprimir

## Requisitos

- Python 3.8 o superior
- tkinter (incluido en Python)
- python-barcode
- pillow
- zebra (para conexión con impresoras Zebra)

## Instalación

```bash
pip install -r requirements.txt
```

## Uso

```bash
python main.py
```

## Funcionalidades

1. **Configuración de Formato**: Selecciona el tipo de código de barras
2. **Rango de Códigos**: Define desde qué número hasta qué número generar
3. **Formato Personalizado**: Agrega sufijos/prefijos (ej: 1.01, 2.01, PROD1, etc.)
4. **Preview**: Visualiza las etiquetas antes de imprimir
5. **Impresión**: Envía directamente a la impresora Zebra conectada

## Estructura del Proyecto

```
BardCode/
├── main.py                 # Aplicación principal
├── src/
│   ├── __init__.py
│   ├── gui/
│   │   ├── __init__.py
│   │   └── main_window.py  # Interfaz principal
│   ├── barcode/
│   │   ├── __init__.py
│   │   └── generator.py    # Generador de códigos
│   └── printer/
│       ├── __init__.py
│       └── zebra_printer.py # Conexión Zebra
├── requirements.txt
└── README.md
```