# Generador de Códigos de Barras para Impresoras Zebra# 📊 Generador de Códigos de Barras - Zebra# Generador de Códigos de Barras para Impresoras Zebra# Generador de Códigos de Barras - Zebra Printer



Aplicación simple para generar códigos de barras y enviarlos a impresoras Zebra.



## Crear Ejecutable**Aplicación Python con interfaz gráfica para generar e imprimir códigos de barras en impresoras Zebra.**



**Requisitos:**

```bash

pip install pyinstaller pillow python-barcode pywin32![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)Aplicación Python con interfaz gráfica tkinter para generar y imprimir códigos de barras en impresoras Zebra.Aplicación Python con interfaz gráfica para generar códigos de barras y enviarlos a impresoras Zebra.

```

![License](https://img.shields.io/badge/License-MIT-green.svg)

**Comando:**

```bash![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey.svg)

python -m PyInstaller CodigoBarras_Zebra.spec

```



El ejecutable se crea en `dist/CodigoBarras_Zebra.exe`---## 🚀 Crear Ejecutable## Características



## Instalación



```bash## 🚀 Crear Ejecutable

git clone https://github.com/gabsss1/CodigoBarras_Zebra.git

cd CodigoBarras_Zebra

pip install -r requirements.txt

python main.py### 📋 RequisitosPara crear el archivo ejecutable (.exe) que funciona sin Python instalado:- Interfaz gráfica intuitiva con tkinter

```

```bash

## Uso

pip install pyinstaller pillow python-barcode pywin32- Campos configurables: FORMATO, DESDE, HASTA

1. **FORMATO**: Ingresa el prefijo (ejemplo: "ABC-")

2. **DESDE**: Número inicial (ejemplo: 1)```

3. **HASTA**: Número final (ejemplo: 100)

4. **Generar**: Crear los códigos### Requisitos- **Formato personalizado de números** (ej: {}.01 para 1.01, 2.01...)

5. **Imprimir**: Enviar a impresora Zebra

### ⚡ Comando para generar el .exe

## Características

```bash```bash- Conexión directa con impresoras de etiquetas Zebra

- Interfaz gráfica simple

- Códigos de barras Code128python -m PyInstaller CodigoBarras_Zebra.spec

- Compatible con impresoras Zebra (GK, GX, ZT, QLn, RW, ZQ)

- Generación por rangos```pip install pyinstaller pillow python-barcode pywin32- Generación automática de códigos de barras

- Detección automática de impresoras



## Estructura

> 📁 **El ejecutable se creará en `dist/CodigoBarras_Zebra.exe`** (listo para distribuir)```- Preview de etiquetas antes de imprimir

```

CodigoBarras_Zebra/

├── main.py

├── requirements.txt---

├── CodigoBarras_Zebra.spec

├── src/

│   ├── gui/main_window.py

│   ├── barcode/generator.py## ✨ Características### Comando para crear el ejecutable## Requisitos

│   └── printer/zebra_printer.py

└── dist/CodigoBarras_Zebra.exe

```

- 🖥️ **Interfaz gráfica intuitiva** con tkinter```bash

## Licencia

- 📊 **Códigos de barras Code128** de alta calidad

MIT License
- 🖨️ **Soporte universal** para todas las impresoras Zebrapython -m PyInstaller CodigoBarras_Zebra.spec- Python 3.8 o superior

- ⚙️ **Formato personalizable** (prefijos/sufijos)

- 📈 **Generación por rangos** (DESDE - HASTA)```- tkinter (incluido en Python)

- 🔄 **Barra de progreso** en tiempo real

- 🔍 **Detección automática** de impresoras Zebra- python-barcode



---**El ejecutable se creará en `dist/CodigoBarras_Zebra.exe` y estará listo para distribuir.**- pillow



## 🛠️ Instalación para Desarrollo- zebra (para conexión con impresoras Zebra)



### 1. Clonar repositorio## Características

```bash

git clone https://github.com/gabsss1/CodigoBarras_Zebra.git## Instalación

cd CodigoBarras_Zebra

```- Interfaz gráfica intuitiva con tkinter



### 2. Instalar dependencias- Generación de códigos de barras Code128```bash

```bash

pip install -r requirements.txt- Soporte universal para impresoras Zebra (todos los modelos)pip install -r requirements.txt

```

- Configuración de formato personalizado```

### 3. Ejecutar aplicación

```bash- Rango de códigos (DESDE - HASTA)

python main.py

```- Barra de progreso durante la generación## Uso



---- Detección automática de impresoras Zebra



## 📱 Uso de la Aplicación```bash



### Interfaz Principal## Instalación para Desarrollopython main.py

1. **📝 FORMATO**: Ingresa el formato del código (ej: `"ABC-"`, `"PROD-"`)

2. **📊 DESDE**: Número inicial del rango (ej: `1`)```

3. **📊 HASTA**: Número final del rango (ej: `100`)

4. **⚡ Generar**: Crea todos los códigos de barras1. Clona el repositorio:

5. **🖨️ Imprimir**: Envía directamente a la impresora Zebra

```bash## Funcionalidades

### Ejemplo de uso:

- **Formato**: `PROD-`git clone https://github.com/gabsss1/CodigoBarras_Zebra.git

- **Desde**: `1`

- **Hasta**: `50`cd CodigoBarras_Zebra1. **Configuración de Formato**: Selecciona el tipo de código de barras

- **Resultado**: `PROD-1`, `PROD-2`, ..., `PROD-50`

```2. **Rango de Códigos**: Define desde qué número hasta qué número generar

---

3. **Formato Personalizado**: Agrega sufijos/prefijos (ej: 1.01, 2.01, PROD1, etc.)

## 📁 Estructura del Proyecto

2. Instala las dependencias:4. **Preview**: Visualiza las etiquetas antes de imprimir

```

CodigoBarras_Zebra/```bash5. **Impresión**: Envía directamente a la impresora Zebra conectada

├── 📄 main.py                    # 🚀 Punto de entrada

├── 📄 requirements.txt           # 📦 Dependenciaspip install -r requirements.txt

├── 📄 CodigoBarras_Zebra.spec   # ⚙️ Config para ejecutable

├── 📄 README.md                 # 📖 Documentación```## Estructura del Proyecto

├── 📂 src/

│   ├── 📂 gui/

│   │   └── 📄 main_window.py    # 🖥️ Interfaz gráfica

│   ├── 📂 barcode/3. Ejecuta la aplicación:```

│   │   └── 📄 generator.py      # 📊 Generación de códigos

│   └── 📂 printer/```bashBardCode/

│       └── 📄 zebra_printer.py  # 🖨️ Comunicación con impresora

└── 📂 dist/python main.py├── main.py                 # Aplicación principal

    └── 🚀 CodigoBarras_Zebra.exe # ✅ Ejecutable final

``````├── src/



---│   ├── __init__.py



## 🖨️ Impresoras Compatibles## Uso│   ├── gui/



| Serie | Modelos |│   │   ├── __init__.py

|-------|---------|

| **GK** | GK420d, GK420t, GK430t |### Interfaz de Usuario│   │   └── main_window.py  # Interfaz principal

| **GX** | GX420d, GX420t, GX430t |

| **ZT** | ZT210, ZT230, ZT410, ZT420 |│   ├── barcode/

| **QLn** | QLn220, QLn320, QLn420 |

| **RW** | RW220, RW420 |1. **FORMATO**: Ingresa el formato del código (ej: "ABC-")│   │   ├── __init__.py

| **ZQ** | ZQ510, ZQ520, ZQ610, ZQ620 |

2. **DESDE**: Número inicial del rango│   │   └── generator.py    # Generador de códigos

---

3. **HASTA**: Número final del rango│   └── printer/

## 🔧 Solución de Problemas

4. **Generar**: Crea los códigos de barras│       ├── __init__.py

¿Tienes problemas? Consulta [TROUBLESHOOTING.md](TROUBLESHOOTING.md) para soluciones comunes.

5. **Imprimir**: Envía a la impresora Zebra seleccionada│       └── zebra_printer.py # Conexión Zebra

---

├── requirements.txt

## 📄 Licencia

## Estructura del Proyecto└── README.md

MIT License - Úsalo libremente para tus proyectos.

```

---```

CodigoBarras_Zebra/

<div align="center">├── main.py                    # Punto de entrada

├── requirements.txt           # Dependencias

**⭐ ¡Dale una estrella si te gusta el proyecto! ⭐**├── CodigoBarras_Zebra.spec   # Configuración para ejecutable

├── README.md                 # Documentación

</div>├── src/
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