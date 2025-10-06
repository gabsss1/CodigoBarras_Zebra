"""
Generador de códigos de barras
Soporta múltiples formatos y genera imágenes para preview
"""
import barcode
from barcode.writer import ImageWriter
from io import BytesIO
from PIL import Image
import os

class BarcodeGenerator:
    """Clase para generar códigos de barras en diferentes formatos"""
    
    def __init__(self):
        self.supported_formats = {
            'CODE128': barcode.Code128,
            'CODE39': barcode.Code39,
            'EAN13': barcode.EAN13,
            'EAN8': barcode.EAN8,
            'UPC_A': barcode.UPCA,
            'ITF': barcode.ITF
        }
    
    def get_supported_formats(self):
        """Retorna lista de formatos soportados"""
        return list(self.supported_formats.keys())
    
    def generate_barcode(self, format_type, code_value, width=2, height=15):
        """
        Genera un código de barras
        
        Args:
            format_type (str): Tipo de código de barras
            code_value (str): Valor a codificar
            width (int): Ancho de las barras
            height (int): Alto de las barras en mm
            
        Returns:
            PIL.Image: Imagen del código de barras
        """
        try:
            if format_type not in self.supported_formats:
                raise ValueError(f"Formato no soportado: {format_type}")
            
            # Configurar el generador de códigos de barras
            barcode_class = self.supported_formats[format_type]
            
            # Configurar las opciones del writer
            writer = ImageWriter()
            writer.set_options({
                'module_width': width,
                'module_height': height,
                'quiet_zone': 6.5,
                'font_size': 10,
                'text_distance': 5.0,
                'background': 'white',
                'foreground': 'black',
            })
            
            # Generar el código de barras
            code = barcode_class(str(code_value), writer=writer)
            
            # Convertir a imagen PIL
            buffer = BytesIO()
            code.write(buffer)
            buffer.seek(0)
            
            image = Image.open(buffer)
            return image
            
        except Exception as e:
            raise Exception(f"Error generando código de barras: {str(e)}")
    
    def generate_range(self, format_type, start_value, end_value, number_format=None):
        """
        Genera una serie de códigos de barras en un rango
        
        Args:
            format_type (str): Tipo de código de barras
            start_value (int): Valor inicial
            end_value (int): Valor final
            number_format (str): Formato personalizado para números (ej: "{}.01")
            
        Returns:
            list: Lista de imágenes PIL
        """
        barcodes = []
        
        for i in range(int(start_value), int(end_value) + 1):
            try:
                # Aplicar formato personalizado si se proporciona
                if number_format and '{}' in number_format:
                    formatted_value = number_format.format(i)
                else:
                    formatted_value = str(i)
                
                barcode_image = self.generate_barcode(format_type, formatted_value)
                barcodes.append({
                    'value': formatted_value,
                    'original_number': i,
                    'image': barcode_image
                })
            except Exception as e:
                print(f"Error generando código {i}: {str(e)}")
                continue
        
        return barcodes
    
    def save_barcode(self, image, filename, format='PNG'):
        """
        Guarda un código de barras en archivo
        
        Args:
            image (PIL.Image): Imagen del código de barras
            filename (str): Nombre del archivo
            format (str): Formato de imagen
        """
        try:
            image.save(filename, format=format)
            return True
        except Exception as e:
            print(f"Error guardando archivo {filename}: {str(e)}")
            return False