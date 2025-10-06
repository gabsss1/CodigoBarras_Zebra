#!/usr/bin/env python3
"""
Aplicación principal - Generador de Códigos de Barras para Impresoras Zebra
Punto de entrada de la aplicación
"""
import sys
import os

# Agregar directorio src al path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.gui.main_window import MainWindow

def main():
    """Función principal de la aplicación"""
    try:
        # Crear y ejecutar la aplicación
        app = MainWindow()
        app.run()
    
    except ImportError as e:
        print(f"Error de importación: {e}")
        print("Asegúrese de que todas las dependencias estén instaladas:")
        print("pip install -r requirements.txt")
        sys.exit(1)
    
    except Exception as e:
        print(f"Error al iniciar la aplicación: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()