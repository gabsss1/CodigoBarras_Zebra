"""
Módulo para conexión e impresión en impresoras Zebra
Maneja la comunicación ZPL y envío de etiquetas
"""
import socket
import win32print
import win32ui
import win32con
from PIL import Image, ImageWin
import io

class ZebraPrinter:
    """Clase para manejar impresoras Zebra"""
    
    def __init__(self):
        self.printer_name = None
        self.connection_type = 'USB'  # USB, Network, Serial
        self.ip_address = None
        self.port = 9100  # Puerto estándar para impresoras Zebra
        
    def get_available_printers(self):
        """Obtiene lista de impresoras disponibles en el sistema"""
        printers = []
        try:
            # Obtener impresoras del sistema Windows
            printer_info = win32print.EnumPrinters(win32print.PRINTER_ENUM_LOCAL)
            for printer in printer_info:
                printers.append(printer[2])  # Nombre de la impresora
        except Exception as e:
            print(f"Error obteniendo impresoras: {str(e)}")
        
        return printers
    
    def set_printer(self, printer_name):
        """Establece la impresora a utilizar"""
        self.printer_name = printer_name
        
    def set_network_printer(self, ip_address, port=9100):
        """Configura impresora de red"""
        self.connection_type = 'Network'
        self.ip_address = ip_address
        self.port = port
        
    def generate_zpl_code(self, barcode_value, barcode_type='CODE128', 
                         x_pos=50, y_pos=50, width=2, height=50):
        """
        Genera código ZPL optimizado para impresora Zebra GK420t
        
        Args:
            barcode_value (str): Valor del código de barras
            barcode_type (str): Tipo de código de barras
            x_pos (int): Posición X en dots
            y_pos (int): Posición Y en dots
            width (int): Ancho de las barras
            height (int): Alto de las barras
            
        Returns:
            str: Código ZPL
        """
        
        # Mapeo de formatos a códigos ZPL
        zpl_formats = {
            'CODE128': '^BC',
            'CODE39': '^B3',
            'EAN13': '^BE',
            'EAN8': '^B8',
            'UPC_A': '^BU',
            'ITF': '^BI'
        }
        
        zpl_barcode = zpl_formats.get(barcode_type, '^BC')
        
        # ZPL optimizado para GK420t - incluye comandos de configuración
        zpl_code = f"""^XA
^MMT
^PW812
^LL0203
^LS0
^FO{x_pos},{y_pos}
{zpl_barcode}N,{height},Y,N,N
^FD{barcode_value}^FS
^PQ1,0,1,Y
^XZ"""
        
        return zpl_code
    
    def print_via_network(self, zpl_code):
        """Envía código ZPL a impresora por red"""
        try:
            if not self.ip_address:
                raise Exception("Dirección IP no configurada")
                
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(10)
            sock.connect((self.ip_address, self.port))
            sock.send(zpl_code.encode('utf-8'))
            sock.close()
            return True
            
        except Exception as e:
            print(f"Error imprimiendo por red: {str(e)}")
            return False
    
    def print_via_windows(self, zpl_code):
        """Envía código ZPL a impresora Windows con manejo mejorado de errores"""
        try:
            if not self.printer_name:
                raise Exception("Impresora no seleccionada")
            
            print(f"DEBUG: Intentando imprimir en: {self.printer_name}")
            print(f"DEBUG: ZPL Code: {zpl_code[:100]}...")  # Mostrar primeros 100 caracteres
            
            # Verificar que la impresora esté disponible
            printers = [printer[2] for printer in win32print.EnumPrinters(win32print.PRINTER_ENUM_LOCAL)]
            if self.printer_name not in printers:
                raise Exception(f"Impresora '{self.printer_name}' no encontrada en el sistema")
            
            # Abrir impresora con manejo de errores mejorado
            try:
                hprinter = win32print.OpenPrinter(self.printer_name)
                print("DEBUG: Impresora abierta exitosamente")
            except Exception as e:
                raise Exception(f"No se pudo abrir la impresora: {str(e)}")
            
            try:
                # Verificar estado de la impresora
                printer_info = win32print.GetPrinter(hprinter, 2)
                status = printer_info['Status']
                if status != 0:
                    print(f"WARNING: Estado de impresora no óptimo: {status}")
                
                # Crear trabajo de impresión con mejor configuración
                job_info = ("Python Barcode Job", None, "RAW")
                
                try:
                    job_id = win32print.StartDocPrinter(hprinter, 1, job_info)
                    print(f"DEBUG: Trabajo de impresión creado con ID: {job_id}")
                except Exception as e:
                    raise Exception(f"No se pudo crear trabajo de impresión: {str(e)}")
                
                try:
                    # Enviar datos
                    win32print.StartPagePrinter(hprinter)
                    
                    # Convertir ZPL a bytes correctamente
                    zpl_bytes = zpl_code.encode('utf-8')
                    bytes_written = win32print.WritePrinter(hprinter, zpl_bytes)
                    print(f"DEBUG: Bytes escritos: {bytes_written} de {len(zpl_bytes)}")
                    
                    if bytes_written != len(zpl_bytes):
                        print(f"WARNING: No todos los bytes fueron escritos ({bytes_written}/{len(zpl_bytes)})")
                    
                    win32print.EndPagePrinter(hprinter)
                    win32print.EndDocPrinter(hprinter)
                    
                    print("DEBUG: Impresión ZPL completada exitosamente")
                    return True
                    
                except Exception as e:
                    # Limpiar trabajo de impresión si hay error
                    try:
                        win32print.EndDocPrinter(hprinter)
                    except:
                        pass
                    raise Exception(f"Error enviando datos a impresora: {str(e)}")
                    
            finally:
                # Siempre cerrar la impresora
                try:
                    win32print.ClosePrinter(hprinter)
                    print("DEBUG: Impresora cerrada")
                except:
                    pass
            
        except Exception as e:
            error_msg = f"ERROR imprimiendo por Windows: {str(e)}"
            print(error_msg)
            
            # Imprimir stack trace solo en modo debug
            if "DEBUG" in str(e) or len(str(e)) < 50:
                import traceback
                traceback.print_exc()
            
            return False
    
    def print_image(self, image, copies=1):
        """
        Imprime imagen PIL directamente usando método mejorado de Windows
        
        Args:
            image (PIL.Image): Imagen a imprimir
            copies (int): Número de copias
            
        Returns:
            bool: True si la impresión fue exitosa
        """
        try:
            if not self.printer_name:
                raise Exception("Impresora no seleccionada")
            
            print(f"DEBUG: Imprimiendo imagen en {self.printer_name}")
            
            # Convertir imagen a formato compatible
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Método mejorado de impresión para Windows
            for copy in range(copies):
                try:
                    # Crear contexto de dispositivo de impresión
                    hdc = win32ui.CreateDC()
                    hdc.CreatePrinterDC(self.printer_name)
                    
                    # Obtener información de la impresora
                    printer_width = hdc.GetDeviceCaps(win32con.HORZRES)
                    printer_height = hdc.GetDeviceCaps(win32con.VERTRES)
                    
                    print(f"DEBUG: Resolución impresora: {printer_width}x{printer_height}")
                    
                    # Calcular escala para ajustar imagen
                    img_width, img_height = image.size
                    scale_x = min(printer_width / img_width, 1.0)
                    scale_y = min(printer_height / img_height, 1.0)
                    scale = min(scale_x, scale_y)
                    
                    new_width = int(img_width * scale)
                    new_height = int(img_height * scale)
                    
                    print(f"DEBUG: Escalando imagen de {img_width}x{img_height} a {new_width}x{new_height}")
                    
                    # Iniciar documento
                    doc_info = (f"Barcode {copy+1}/{copies}", None)
                    hdc.StartDoc(doc_info)
                    hdc.StartPage()
                    
                    # Convertir imagen PIL a DIB y dibujar
                    dib = ImageWin.Dib(image)
                    
                    # Centrar imagen en la página
                    x_pos = (printer_width - new_width) // 2
                    y_pos = (printer_height - new_height) // 2
                    
                    dib.draw(hdc.GetHandleOutput(), (x_pos, y_pos, x_pos + new_width, y_pos + new_height))
                    
                    # Finalizar página y documento
                    hdc.EndPage()
                    hdc.EndDoc()
                    hdc.DeleteDC()
                    
                    print(f"DEBUG: Copia {copy+1} enviada exitosamente")
                    
                except Exception as e:
                    print(f"ERROR en copia {copy+1}: {str(e)}")
                    # Limpiar recursos en caso de error
                    try:
                        hdc.DeleteDC()
                    except:
                        pass
                    return False
            
            print("DEBUG: Todas las copias enviadas exitosamente")
            return True
            
        except Exception as e:
            print(f"ERROR imprimiendo imagen: {str(e)}")
            import traceback
            traceback.print_exc()
            
            # Intentar método alternativo de impresión
            return self.print_image_alternative(image, copies)

    def print_image_alternative(self, image, copies=1):
        """
        Método alternativo de impresión para impresoras problemáticas
        Guarda la imagen temporalmente y usa la impresora del sistema
        """
        try:
            import tempfile
            import os
            import subprocess
            
            print("DEBUG: Usando método alternativo de impresión...")
            
            # Crear archivo temporal
            with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as temp_file:
                temp_path = temp_file.name
                
            # Guardar imagen en archivo temporal
            image.save(temp_path, 'PNG')
            print(f"DEBUG: Imagen guardada en: {temp_path}")
            
            # Imprimir usando el comando del sistema Windows
            for copy in range(copies):
                try:
                    # Usar comando mspaint para imprimir (disponible en Windows)
                    cmd = f'mspaint /pt "{temp_path}" "{self.printer_name}"'
                    print(f"DEBUG: Ejecutando comando: {cmd}")
                    
                    result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
                    
                    if result.returncode == 0:
                        print(f"DEBUG: Copia {copy+1} enviada via comando sistema")
                    else:
                        print(f"WARNING: Comando retornó código {result.returncode}")
                        print(f"DEBUG: stderr: {result.stderr}")
                        
                except subprocess.TimeoutExpired:
                    print(f"WARNING: Timeout en copia {copy+1}")
                except Exception as e:
                    print(f"ERROR en copia {copy+1}: {str(e)}")
            
            # Limpiar archivo temporal
            try:
                os.unlink(temp_path)
                print("DEBUG: Archivo temporal eliminado")
            except:
                pass
                
            return True
            
        except Exception as e:
            print(f"ERROR en método alternativo: {str(e)}")
            return False

    def is_pdf_printer(self):
        """Detecta si la impresora seleccionada es una impresora PDF"""
        if not self.printer_name:
            return False
        
        pdf_keywords = ['pdf', 'xps', 'onenote', 'fax']
        printer_lower = self.printer_name.lower()
        return any(keyword in printer_lower for keyword in pdf_keywords)
    
    def is_zebra_printer(self):
        """Detecta si la impresora es una Zebra que soporta ZPL"""
        if not self.printer_name:
            return False
        
        zebra_keywords = ['zebra', 'zdesigner', 'gk420', 'gx420', 'zt230', 'zt410', 'zp450']
        printer_lower = self.printer_name.lower()
        return any(keyword in printer_lower for keyword in zebra_keywords)
    
    def get_printer_capabilities(self):
        """Obtiene información sobre las capacidades de la impresora"""
        if not self.printer_name:
            return {}
        
        try:
            hprinter = win32print.OpenPrinter(self.printer_name)
            printer_info = win32print.GetPrinter(hprinter, 2)
            win32print.ClosePrinter(hprinter)
            
            # Decodificar estado de la impresora
            status = printer_info.get('Status', 0)
            status_msg = self.decode_printer_status(status)
            
            return {
                'name': printer_info.get('pPrinterName', ''),
                'status': status,
                'status_message': status_msg,
                'driver': printer_info.get('pDriverName', ''),
                'port': printer_info.get('pPortName', ''),
                'is_zebra': self.is_zebra_printer(),
                'is_pdf': self.is_pdf_printer()
            }
        except Exception as e:
            print(f"Error obteniendo capacidades de impresora: {str(e)}")
            return {}
    
    def decode_printer_status(self, status):
        """Decodifica el estado de la impresora"""
        status_codes = {
            0: "Lista (OK)",
            1: "Pausada",
            2: "Error - Verificar impresora",
            3: "Eliminando trabajo",
            4: "Imprimiendo",
            8: "Sin papel",
            16: "No disponible",
            32: "Esperando",
            64: "Procesando",
            128: "Inicializando",
            256: "Calentando",
            512: "Toner/Tinta bajo",
            1024: "Sin toner/tinta",
            2048: "Atasco de papel",
            4096: "Problema con papel",
            8192: "Fuera de línea",
            16384: "Memoria insuficiente",
            32768: "Tapa abierta",
            65536: "Error del servidor",
            131072: "Error de energía",
            262144: "No hay respuesta"
        }
        
        if status == 0:
            return status_codes[0]
        
        # Puede haber múltiples flags activos
        active_statuses = []
        for code, message in status_codes.items():
            if code > 0 and (status & code):
                active_statuses.append(message)
        
        return " | ".join(active_statuses) if active_statuses else f"Estado desconocido ({status})"
    
    def print_barcode(self, barcode_value, barcode_type='CODE128', copies=1, use_image_fallback=True):
        """
        Imprime código de barras usando la mejor estrategia según el tipo de impresora
        
        Args:
            barcode_value (str): Valor del código
            barcode_type (str): Tipo de código
            copies (int): Número de copias
            use_image_fallback (bool): Usar impresión como imagen si ZPL falla
            
        Returns:
            bool: True si la impresión fue exitosa
        """
        try:
            print(f"DEBUG: Imprimiendo código '{barcode_value}' tipo '{barcode_type}' en {self.printer_name}")
            
            # Obtener información de la impresora
            capabilities = self.get_printer_capabilities()
            print(f"DEBUG: Capacidades de impresora: {capabilities}")
            
            # Estrategia de impresión basada en el tipo de impresora
            if capabilities.get('is_pdf', False):
                print("DEBUG: Impresora PDF/Virtual detectada, usando impresión como imagen...")
                return self.print_barcode_as_image(barcode_value, barcode_type, copies)
            
            elif capabilities.get('is_zebra', False):
                print("DEBUG: Impresora Zebra detectada, intentando ZPL primero...")
                
                # Generar código ZPL optimizado
                zpl_code = self.generate_zpl_code(barcode_value, barcode_type)
                
                # Agregar número de copias al código ZPL
                if copies > 1:
                    zpl_code = zpl_code.replace('^XZ', f'^PQ{copies}\n^XZ')
                
                # Intentar impresión ZPL
                success = False
                if self.connection_type == 'Network':
                    success = self.print_via_network(zpl_code)
                else:
                    success = self.print_via_windows(zpl_code)
                
                # Si ZPL falla, usar fallback
                if not success and use_image_fallback:
                    print("DEBUG: ZPL falló, usando fallback de imagen...")
                    return self.print_barcode_as_image(barcode_value, barcode_type, copies)
                
                return success
            
            else:
                print("DEBUG: Impresora estándar detectada, usando impresión como imagen...")
                return self.print_barcode_as_image(barcode_value, barcode_type, copies)
                
        except Exception as e:
            print(f"ERROR en impresión: {str(e)}")
            import traceback
            traceback.print_exc()
            
            # Último recurso: intentar impresión como imagen si está habilitado
            if use_image_fallback:
                print("DEBUG: Usando impresión como imagen como último recurso...")
                try:
                    return self.print_barcode_as_image(barcode_value, barcode_type, copies)
                except Exception as fallback_error:
                    print(f"ERROR en fallback: {str(fallback_error)}")
            
            return False
    
    def print_barcode_as_image(self, barcode_value, barcode_type, copies=1):
        """
        Imprime código de barras como imagen (método de respaldo)
        """
        try:
            print("DEBUG: Generando código de barras como imagen...")
            
            # Importar el generador de códigos
            import sys
            import os
            sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
            from src.barcode.generator import BarcodeGenerator
            
            generator = BarcodeGenerator()
            barcode_image = generator.generate_barcode(barcode_type, barcode_value)
            
            for i in range(copies):
                success = self.print_image(barcode_image)
                if not success:
                    print(f"ERROR: Falló impresión como imagen, copia {i+1}")
                    return False
            
            print("DEBUG: Impresión como imagen completada")
            return True
            
        except Exception as e:
            print(f"ERROR imprimiendo como imagen: {str(e)}")
            return False
    
    def test_connection(self):
        """Prueba la conexión con la impresora"""
        try:
            if self.connection_type == 'Network':
                if not self.ip_address:
                    return False, "Dirección IP no configurada"
                    
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(5)
                result = sock.connect_ex((self.ip_address, self.port))
                sock.close()
                
                if result == 0:
                    return True, "Conexión exitosa"
                else:
                    return False, "No se puede conectar a la impresora"
            else:
                if not self.printer_name:
                    return False, "Impresora no seleccionada"
                
                try:
                    hprinter = win32print.OpenPrinter(self.printer_name)
                    print(f"DEBUG: Impresora '{self.printer_name}' abierta exitosamente")
                    win32print.ClosePrinter(hprinter)
                    return True, "Impresora disponible"
                except Exception as e:
                    print(f"DEBUG: Error abriendo impresora: {str(e)}")
                    return False, f"Impresora no disponible: {str(e)}"
                    
        except Exception as e:
            return False, f"Error en prueba de conexión: {str(e)}"
    
    def test_print(self):
        """Prueba de impresión con código simple y diagnósticos para GK420t"""
        try:
            print("DEBUG: Iniciando prueba de impresión...")
            
            # Verificar si es una impresora Zebra
            if self.printer_name and 'zebra' in self.printer_name.lower():
                print("DEBUG: Impresora Zebra detectada, enviando comandos de diagnóstico...")
                self.send_zebra_diagnostic_commands()
            
            test_code = "TEST123"
            return self.print_barcode(test_code, 'CODE128', 1, use_image_fallback=True)
        except Exception as e:
            print(f"ERROR en prueba de impresión: {str(e)}")
            return False
    
    def send_zebra_diagnostic_commands(self):
        """Envía comandos de diagnóstico específicos para impresoras Zebra"""
        try:
            print("DEBUG: Enviando comandos de diagnóstico Zebra...")
            
            # Comando para verificar estado de la impresora
            status_command = "~HS"
            
            # Comando para resetear configuración
            reset_command = "^XA^JUS^XZ"
            
            # Comando de calibración automática
            calibrate_command = "~JC"
            
            # Enviar comandos
            commands = [status_command, reset_command, calibrate_command]
            
            for cmd in commands:
                print(f"DEBUG: Enviando comando: {cmd}")
                self.send_raw_command(cmd)
                
        except Exception as e:
            print(f"ERROR enviando comandos diagnóstico: {str(e)}")
    
    def send_raw_command(self, command):
        """Envía comando raw a la impresora"""
        try:
            if not self.printer_name:
                return False
                
            hprinter = win32print.OpenPrinter(self.printer_name)
            job_info = ("Zebra Diagnostic", None, "RAW")
            job_id = win32print.StartDocPrinter(hprinter, 1, job_info)
            win32print.StartPagePrinter(hprinter)
            win32print.WritePrinter(hprinter, command.encode('utf-8'))
            win32print.EndPagePrinter(hprinter)
            win32print.EndDocPrinter(hprinter)
            win32print.ClosePrinter(hprinter)
            print(f"DEBUG: Comando '{command}' enviado exitosamente")
            return True
            
        except Exception as e:
            print(f"ERROR enviando comando raw: {str(e)}")
            return False
    
    def gk420t_troubleshoot(self):
        """Diagnóstico específico para Zebra GK420t"""
        try:
            print("=== DIAGNÓSTICO ZEBRA GK420t ===")
            
            # 1. Verificar conexión
            print("1. Verificando conexión...")
            success, message = self.test_connection()
            print(f"   Resultado: {message}")
            
            if not success:
                return False
            
            # 2. Verificar configuración ZPL
            print("2. Enviando comando de configuración...")
            config_commands = [
                "^XA^JUS^XZ",  # Reset a configuración de fábrica
                "^XA^MNN^XZ",  # Modo de impresión continua
                "^XA^MMT^XZ",  # Modo de transferencia térmica
                "^XA^MTT^XZ",  # Tipo de papel - térmico directo
            ]
            
            for cmd in config_commands:
                self.send_raw_command(cmd)
                print(f"   Comando enviado: {cmd}")
            
            # 3. Calibración automática
            print("3. Iniciando calibración...")
            self.send_raw_command("~JC")
            print("   Calibración iniciada (puede tomar unos segundos)")
            
            # 4. Test de impresión simple
            print("4. Enviando test de configuración...")
            test_zpl = """^XA
^FO50,50
^A0N,50,50
^FDTEST GK420t^FS
^XZ"""
            self.send_raw_command(test_zpl)
            print("   Test de texto enviado")
            
            # 5. Información adicional
            print("\n=== INFORMACIÓN ADICIONAL ===")
            print("- Asegúrate de que el papel esté correctamente cargado")
            print("- Verifica que la tapa esté cerrada")
            print("- Comprueba que no haya atascos de papel")
            print("- La luz debe estar verde (no roja o amarilla)")
            
            return True
            
        except Exception as e:
            print(f"ERROR en diagnóstico GK420t: {str(e)}")
            return False
    
    def diagnose_printer_issues(self):
        """
        Ejecuta un diagnóstico completo de problemas de impresión
        """
        print("\n" + "="*50)
        print("DIAGNÓSTICO DE IMPRESORA")
        print("="*50)
        
        try:
            if not self.printer_name:
                print("❌ ERROR: No hay impresora seleccionada")
                return False
            
            print(f"🖨️  Impresora seleccionada: {self.printer_name}")
            
            # 1. Verificar disponibilidad de la impresora
            print("\n1. Verificando disponibilidad...")
            try:
                hprinter = win32print.OpenPrinter(self.printer_name)
                printer_info = win32print.GetPrinter(hprinter, 2)
                win32print.ClosePrinter(hprinter)
                print("   ✅ Impresora disponible")
                print(f"   📍 Puerto: {printer_info.get('pPortName', 'N/A')}")
                print(f"   🔧 Driver: {printer_info.get('pDriverName', 'N/A')}")
                print(f"   📊 Estado: {printer_info.get('Status', 0)}")
            except Exception as e:
                print(f"   ❌ Error accediendo a la impresora: {str(e)}")
                return False
            
            # 2. Detectar tipo de impresora
            print("\n2. Detectando tipo de impresora...")
            capabilities = self.get_printer_capabilities()
            if capabilities.get('is_zebra'):
                print("   🦓 Impresora Zebra detectada (soporta ZPL)")
            elif capabilities.get('is_pdf'):
                print("   📄 Impresora PDF/Virtual detectada")
            else:
                print("   🖨️  Impresora estándar de Windows")
            
            # Mostrar estado detallado
            status_msg = capabilities.get('status_message', 'Desconocido')
            status_code = capabilities.get('status', 0)
            if status_code == 0:
                print(f"   ✅ Estado: {status_msg}")
            else:
                print(f"   ⚠️  Estado: {status_msg} (Código: {status_code})")
                if status_code == 2:
                    print("   ❗ PROBLEMA DETECTADO: La impresora reporta un error")
                    print("      • Verifica que esté encendida correctamente")
                    print("      • Revisa si hay papel cargado")
                    print("      • Asegúrate de que la tapa esté cerrada")
                    print("      • Comprueba que no haya atascos")
            
            # 3. Probar conectividad
            print("\n3. Probando conectividad...")
            success, message = self.test_connection()
            if success:
                print(f"   ✅ {message}")
            else:
                print(f"   ❌ {message}")
                return False
            
            # 4. Test de impresión simple
            print("\n4. Ejecutando test de impresión...")
            try:
                test_result = self.print_barcode("TEST123", "CODE128", 1, True)
                if test_result:
                    print("   ✅ Test de impresión exitoso")
                else:
                    print("   ❌ Test de impresión falló")
            except Exception as e:
                print(f"   ❌ Error en test: {str(e)}")
            
            # 5. Comandos de reparación automática (solo para Zebra)
            if capabilities.get('is_zebra') and status_code != 0:
                print("\n5. Ejecutando comandos de reparación...")
                try:
                    print("   🔄 Enviando reset de impresora...")
                    self.send_raw_command("^XA^JUF^XZ")  # Reset de formato
                    
                    print("   📏 Enviando calibración automática...")
                    self.send_raw_command("~JC")  # Calibración
                    
                    print("   ⚙️  Configurando modo térmico...")
                    self.send_raw_command("^XA^MMT^XZ")  # Modo térmico directo
                    
                    print("   ✅ Comandos de reparación enviados")
                    print("   ⏳ Espera 10-15 segundos para que se complete la calibración")
                    
                except Exception as e:
                    print(f"   ❌ Error enviando comandos de reparación: {str(e)}")
            
            # 6. Recomendaciones
            print(f"\n6. Recomendaciones:")
            if capabilities.get('is_zebra'):
                print("   • Para impresoras Zebra, asegúrate de que el papel esté correctamente cargado")
                print("   • Verifica que la tapa esté completamente cerrada")
                print("   • Si el estado es 'Error', prueba:")
                print("     - Apagar y encender la impresora")
                print("     - Verificar el papel (debe estar en el sensor)")
                print("     - Limpiar el cabezal térmico suavemente")
                if 'gk420' in self.printer_name.lower():
                    print("   • ESPECÍFICO GK420t:")
                    print("     - Usar etiquetas de 1.5\" a 4\" de ancho")
                    print("     - Verificar que el papel pase por el sensor")
                    print("     - Presionar el botón de la impresora para test")
            else:
                print("   • Verifica que la impresora esté encendida y conectada")
                print("   • Asegúrate de que tenga papel y tinta/toner")
                print("   • Comprueba que no haya trabajos atorados en la cola")
            
            print("\n" + "="*50)
            print("DIAGNÓSTICO COMPLETADO")
            print("="*50)
            
            return True
            
        except Exception as e:
            print(f"❌ ERROR en diagnóstico: {str(e)}")
            return False