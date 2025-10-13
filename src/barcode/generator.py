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
    
    def generate_barcode_with_text(self, barcode_format, barcode_value, additional_text=None):
        """
        Genera un código de barras con texto adicional debajo
        
        Args:
            barcode_format (str): Formato del código de barras
            barcode_value (str): Valor del código de barras  
            additional_text (str): Texto adicional para mostrar debajo del código
        
        Returns:
            PIL.Image: Imagen del código de barras con texto adicional
        """
        try:
            # Primero generar el código de barras normal
            barcode_image = self.generate_barcode(barcode_format, barcode_value)
            
            # Si no hay texto adicional, retornar la imagen original
            if not additional_text:
                return barcode_image
            
            # Importar PIL para manipulación de texto
            from PIL import Image, ImageDraw, ImageFont
            
            # Crear una imagen más grande para acomodar el código y el nombre
            original_width, original_height = barcode_image.size
            new_height = original_height + 80  # Espacio para código y nombre
            
            # Crear nueva imagen con fondo blanco
            new_image = Image.new('RGB', (original_width, new_height), 'white')
            
            # Pegar la imagen del código de barras en la parte superior
            new_image.paste(barcode_image, (0, 0))
            
            # Configurar el dibujo para el texto
            draw = ImageDraw.Draw(new_image)
            
            try:
                # Fuente más grande para el código
                font_codigo = ImageFont.truetype("arial.ttf", 16)
                # Fuente más pequeña para el nombre
                font_nombre = ImageFont.truetype("arial.ttf", 12)
            except:
                try:
                    font_codigo = ImageFont.load_default()
                    font_nombre = ImageFont.load_default()
                except:
                    font_codigo = None
                    font_nombre = None
            
            # 1. Dibujar el código debajo del código de barras
            if font_codigo:
                code_bbox = draw.textbbox((0, 0), barcode_value, font=font_codigo)
                code_width = code_bbox[2] - code_bbox[0]
            else:
                code_width = len(barcode_value) * 10
            
            code_x = (original_width - code_width) // 2
            code_y = original_height + 5
            
            draw.text((code_x, code_y), barcode_value, fill='black', font=font_codigo)
            
            # 2. Dibujar el nombre debajo del código (si hay espacio)
            if additional_text:
                # Truncar nombre si es muy largo
                if len(additional_text) > 35:
                    additional_text = additional_text[:35] + "..."
                
                if font_nombre:
                    name_bbox = draw.textbbox((0, 0), additional_text, font=font_nombre)
                    name_width = name_bbox[2] - name_bbox[0]
                else:
                    name_width = len(additional_text) * 8
                
                name_x = (original_width - name_width) // 2
                name_y = code_y + 25  # Debajo del código
                
                draw.text((name_x, name_y), additional_text, fill='blue', font=font_nombre)
            
            return new_image
            
        except Exception as e:
            print(f"Error generando código de barras con texto: {str(e)}")
            # En caso de error, retornar la imagen original del código
            return self.generate_barcode(barcode_format, barcode_value)