#!/usr/bin/env python3
"""
Script de Solución Rápida para Problemas de Impresión
Ejecuta este script cuando tengas problemas con tu impresora Zebra
"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

from src.printer.zebra_printer import ZebraPrinter
import win32print

def main():
    print("=" * 60)
    print("🔧 SOLUCIONADOR RÁPIDO DE PROBLEMAS DE IMPRESIÓN")
    print("=" * 60)
    
    # Listar impresoras disponibles
    print("\n📝 Impresoras disponibles:")
    zebra = ZebraPrinter()
    printers = zebra.get_available_printers()
    
    if not printers:
        print("❌ No se encontraron impresoras")
        return
    
    for i, printer in enumerate(printers, 1):
        print(f"   {i}. {printer}")
    
    # Seleccionar impresora
    while True:
        try:
            selection = input(f"\n🖨️  Selecciona tu impresora (1-{len(printers)}) o 0 para salir: ")
            if selection == '0':
                print("👋 Saliendo...")
                return
            
            idx = int(selection) - 1
            if 0 <= idx < len(printers):
                selected_printer = printers[idx]
                break
            else:
                print("❌ Selección inválida")
        except ValueError:
            print("❌ Por favor ingresa un número")
    
    print(f"\n🎯 Impresora seleccionada: {selected_printer}")
    zebra.set_printer(selected_printer)
    
    # Ejecutar diagnóstico
    print("\n🔍 Ejecutando diagnóstico completo...")
    zebra.diagnose_printer_issues()
    
    # Ofrecer opciones de reparación
    if 'zebra' in selected_printer.lower() or 'zdesigner' in selected_printer.lower():
        print("\n" + "=" * 40)
        print("🛠️  OPCIONES DE REPARACIÓN")
        print("=" * 40)
        print("1. 🔄 Ejecutar reparación automática")
        print("2. 📏 Solo calibración")
        print("3. 🧪 Test de impresión")
        print("4. ❌ Salir")
        
        while True:
            try:
                option = input("\n🔧 Selecciona una opción (1-4): ")
                
                if option == '1':
                    print("\n🔄 Ejecutando reparación automática...")
                    # Reset
                    print("   • Enviando reset...")
                    zebra.send_raw_command("^XA^JUF^XZ")
                    
                    # Calibración
                    print("   • Enviando calibración...")
                    zebra.send_raw_command("~JC")
                    
                    # Modo térmico
                    print("   • Configurando modo térmico...")
                    zebra.send_raw_command("^XA^MMT^XZ")
                    
                    # Test
                    print("   • Enviando test...")
                    test_zpl = """^XA
^FO50,50
^A0N,30,30
^FDREPARADA OK^FS
^FO50,100
^BCN,40,Y,N,N
^FDTEST123^FS
^XZ"""
                    zebra.send_raw_command(test_zpl)
                    print("✅ Reparación completada. Espera 15-30 segundos.")
                    break
                    
                elif option == '2':
                    print("\n📏 Enviando calibración...")
                    zebra.send_raw_command("~JC")
                    print("✅ Calibración enviada. Espera 15-30 segundos.")
                    break
                    
                elif option == '3':
                    print("\n🧪 Ejecutando test de impresión...")
                    success = zebra.print_barcode("TEST123", "CODE128", 1)
                    if success:
                        print("✅ Test exitoso")
                    else:
                        print("❌ Test falló")
                    break
                    
                elif option == '4':
                    print("👋 Saliendo...")
                    break
                    
                else:
                    print("❌ Opción inválida")
                    
            except KeyboardInterrupt:
                print("\n👋 Saliendo...")
                break
            except Exception as e:
                print(f"❌ Error: {str(e)}")
                break
    
    print("\n" + "=" * 60)
    print("🏁 PROCESO COMPLETADO")
    print("=" * 60)
    print("\n💡 CONSEJOS ADICIONALES:")
    print("   • Si no imprime, verifica el papel y la tapa")
    print("   • Presiona el botón de la impresora para test manual")
    print("   • Reinicia la impresora si sigue sin funcionar")
    print("   • Contacta soporte si persisten los problemas")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 Proceso interrumpido por el usuario")
    except Exception as e:
        print(f"\n❌ Error inesperado: {str(e)}")
        import traceback
        traceback.print_exc()
    
    input("\n⏎ Presiona Enter para cerrar...")