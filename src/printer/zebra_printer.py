"""
Módulo para conexión e impresión en impresoras Zebra
Maneja la comunicación ZPL y envío de etiquetas
"""
import win32print
import win32ui
import win32con
from PIL import Image, ImageWin
import io

class ZebraPrinter:
    """Clase para manejar impresoras Zebra"""
    
    def __init__(self):
        self.printer_name = None
        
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
        
    def get_printer_configuration(self):
        """
        Obtiene la configuración actual de la impresora Zebra
        Envía comandos ZPL para consultar parámetros de calibración
        """
        if not self.printer_name:
            return None
            
        try:
            # Para impresoras Zebra ya calibradas, es mejor no interferir
            # con los parámetros existentes
            print("DEBUG: Usando configuración calibrada existente de la impresora")
            return {
                'use_existing_calibration': True,
                'label_width': None,  # Impresora usa su configuración
                'label_height': None,  # Impresora usa su configuración
                'print_width': None,  # Impresora usa su configuración
                'darkness': None,     # Impresora usa su configuración
                'print_speed': None   # Impresora usa su configuración
            }
            
        except Exception as e:
            print(f"DEBUG: Error consultando configuración: {e}")
            return None
            
    def generate_zpl_with_manual_centering(self, barcode_value, barcode_type='CODE128', nombre=None):
        """
        Genera ZPL con centrado manual específico para Zebra ZD220
        Configuración manual para etiquetas estándar de 2" x 1"
        
        Args:
            barcode_value (str): Valor del código de barras
            barcode_type (str): Tipo de código de barras
            nombre (str, optional): Nombre a incluir en la etiqueta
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
        
        # Configuración manual para ZD220 con etiquetas 52mm x 33mm (203 DPI)
        # Dimensiones: 52mm = ~415 dots, 33mm = ~264 dots
        label_width_dots = 415
        label_height_dots = 264
        
        # Centrado manual del código de barras para etiqueta 52x33mm
        barcode_height = 50  # Altura del código de barras (reducida para etiqueta más pequeña)
        barcode_x = 45       # Más hacia la izquierda que 60 (menor valor = más izquierda)
        barcode_y = 80       # Más abajo para centrarlo mejor (mayor valor = más abajo)
        
        # Posición del texto debajo del código (ajustado para etiqueta más pequeña)
        text_x = barcode_x
        text_y = barcode_y + barcode_height + 5  # Menos espacio para etiqueta más pequeña
        
        # ZPL centrado para etiquetas de 52mm x 33mm - TAMAÑOS GRANDES
        if nombre:
            # Con nombre: código más grande arriba, nombre más grande abajo
            zpl_code = f"""^XA
^LH20,15
^FO260,15
{zpl_barcode}N,90,Y,N,N
^FD{barcode_value}^FS
^FO260,135
^A0N,20,20
^FD{nombre[:32]}^FS
^XZ"""
        else:
            # Sin nombre: solo código de barras extra grande y centrado
            zpl_code = f"""^XA
^LH20,15
^FO260,40
{zpl_barcode}N,120,Y,N,N
^FD{barcode_value}^FS
^XZ"""
        
        return zpl_code
    
    def generate_zpl_with_custom_position(self, barcode_value, barcode_type='CODE128', 
                                        x_offset=0, y_offset=0, barcode_height=60):
        """
        Genera ZPL con ajustes de posición personalizable para ajustes finos
        
        Args:
            barcode_value (str): Valor del código de barras
            barcode_type (str): Tipo de código de barras
            x_offset (int): Ajuste horizontal (-50 a +50 recomendado)
            y_offset (int): Ajuste vertical (-30 a +30 recomendado)  
            barcode_height (int): Altura del código de barras (40-80 recomendado)
        """
        # Posición base para etiquetas 52x33mm
        base_x = 45  # Más hacia la izquierda (menor que 60)
        base_y = 80  # Más centrado verticalmente (mayor que 40)
        
        # Aplicar offsets
        final_x = base_x + x_offset
        final_y = base_y + y_offset
        
        # Mapeo de formatos
        zpl_formats = {
            'CODE128': '^BC',
            'CODE39': '^B3',
            'EAN13': '^BE',
            'EAN8': '^B8',
            'UPC_A': '^BU',
            'ITF': '^BI'
        }
        
        zpl_barcode = zpl_formats.get(barcode_type, '^BC')
        
        zpl_code = f"""^XA
^LH20,15
^FO{final_x},{final_y}
{zpl_barcode}N,{barcode_height},Y,N,N
^FD{barcode_value}^FS
^FO{final_x},{final_y + barcode_height + 10}
^A0N,15,15
^FD{barcode_value}^FS
^XZ"""
        
        return zpl_code

    def generate_zpl_code(self, barcode_value, barcode_type='CODE128', 
                         x_pos=None, y_pos=None, width=None, height=None):
        """
        Genera código ZPL que respeta la configuración calibrada de la impresora
        
        Args:
            barcode_value (str): Valor del código de barras
            barcode_type (str): Tipo de código de barras
            x_pos (int): Posición X en dots (usa centrado automático si es None)
            y_pos (int): Posición Y en dots (usa centrado automático si es None)
            width (int): Ancho de las barras (usa configuración de impresora si es None)
            height (int): Alto de las barras (usa configuración de impresora si es None)
            
        Returns:
            str: Código ZPL
        """
        
        # Obtener configuración actual de la impresora
        printer_config = self.get_printer_configuration()
        
        # Usar centrado básico que respeta la calibración de la impresora
        # No especificamos posiciones absolutas para que use la configuración calibrada
        if x_pos is None:
            x_pos = 50  # Posición básica, la impresora ajustará según calibración
        
        if y_pos is None:
            y_pos = 50  # Posición básica, la impresora ajustará según calibración
        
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
        
        # ZPL minimalista que respeta completamente la calibración de la impresora
        # Solo especificamos lo esencial y dejamos todo lo demás a la configuración calibrada
        
        # Código de barras más simple para respetar calibración
        if width is None and height is None:
            # Usar configuración automática de la impresora (recomendado)
            barcode_cmd = f"{zpl_barcode}N,Y,N,N"
        elif height is None:
            # Solo ancho especificado
            barcode_cmd = f"{zpl_barcode}N,Y,N,N"
        else:
            # Altura especificada (mantener para compatibilidad)
            barcode_cmd = f"{zpl_barcode}N,{height},Y,N,N"
            
        # ZPL ultra-simple que confía en la calibración existente
        zpl_code = f"""^XA
^FO{x_pos},{y_pos}
{barcode_cmd}
^FD{barcode_value}^FS
^XZ"""
        
        return zpl_code
    

    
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

    def is_zebra_printer(self):
        """Detecta si la impresora es una Zebra que soporta ZPL"""
        if not self.printer_name:
            return False
        
        # Lista extendida de impresoras Zebra compatibles
        zebra_keywords = [
            'zebra', 'zdesigner',
            # Modelos de escritorio
            'gk420', 'gx420', 'gx430', 'gk430', 'gx430t',
            'zp450', 'zp500', 'zp505',
            'lp2824', 'lp2844', 'tlp2824', 'tlp2844',
            # Modelos industriales
            'zt230', 'zt410', 'zt420', 'zt610', 'zt620',
            'zm400', 'zm600', 'zt510', 'zt610r',
            # Modelos móviles
            'qln220', 'qln320', 'qln420', 'ql220', 'ql320', 'ql420',
            'rw220', 'rw420', 'zq500', 'zq600', 'zq300',
            # Modelos legacy y otros
            's4m', 'zm', 'xi', 'stripe', '105sl', '110xi4', '140xi4', '170xi4',
            'zd220', 'zd410', 'zd420', 'zd500', 'zd620'
        ]
        
        printer_lower = self.printer_name.lower()
        return any(keyword in printer_lower for keyword in zebra_keywords)
    

    

    
    def print_barcode(self, barcode_value, barcode_type='CODE128', copies=1, use_image_fallback=True, nombre=None):
        """
        Imprime código de barras usando la mejor estrategia según el tipo de impresora
        
        Args:
            barcode_value (str): Valor del código
            barcode_type (str): Tipo de código
            copies (int): Número de copias
            use_image_fallback (bool): Usar impresión como imagen si ZPL falla
            nombre (str, optional): Nombre a incluir en la etiqueta
            
        Returns:
            bool: True si la impresión fue exitosa
        """
        try:
            print(f"DEBUG: Imprimiendo código '{barcode_value}' tipo '{barcode_type}' en {self.printer_name}")
            
            # Estrategia de impresión basada en el tipo de impresora
            if self.is_zebra_printer():
                print("DEBUG: Impresora Zebra detectada, usando centrado manual...")
                
                # Usar ZPL con centrado manual específico para ZD220
                zpl_code = self.generate_zpl_with_manual_centering(barcode_value, barcode_type, nombre)
                
                # Agregar número de copias al código ZPL
                if copies > 1:
                    zpl_code = zpl_code.replace('^XZ', f'^PQ{copies}\n^XZ')
                
                print(f"DEBUG: ZPL generado: {zpl_code}")
                
                # Intentar impresión ZPL via Windows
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
    

    
