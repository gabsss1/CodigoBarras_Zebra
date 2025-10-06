"""
Generador de PDFs con códigos de barras
Usa ReportLab para crear documentos PDF con códigos de barras organizados
"""
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.units import inch, mm
from reportlab.lib import colors
from PIL import Image
import io
import os
import tempfile

class PDFBarcodeGenerator:
    """Clase para generar PDFs con códigos de barras"""
    
    def __init__(self):
        self.page_size = A4  # Tamaño de página por defecto
        self.margin = 20 * mm  # Margen de 20mm
        self.codes_per_row = 3  # Códigos por fila
        self.codes_per_column = 8  # Códigos por columna
        
    def create_pdf(self, barcodes, filename, title="Códigos de Barras"):
        """
        Crea un PDF con los códigos de barras
        
        Args:
            barcodes (list): Lista de diccionarios con 'value' e 'image'
            filename (str): Nombre del archivo PDF
            title (str): Título del documento
            
        Returns:
            bool: True si se creó exitosamente
        """
        try:
            print(f"DEBUG: Creando PDF con {len(barcodes)} códigos")
            
            # Crear canvas PDF
            c = canvas.Canvas(filename, pagesize=self.page_size)
            page_width, page_height = self.page_size
            
            # Configurar título
            c.setTitle(title)
            
            # Calcular dimensiones
            usable_width = page_width - (2 * self.margin)
            usable_height = page_height - (2 * self.margin)
            
            code_width = usable_width / self.codes_per_row
            code_height = usable_height / self.codes_per_column
            
            # Variables de posición
            current_row = 0
            current_col = 0
            page_number = 1
            
            for i, barcode_data in enumerate(barcodes):
                # Nueva página si es necesario
                if current_row >= self.codes_per_column:
                    c.showPage()
                    current_row = 0
                    current_col = 0
                    page_number += 1
                    print(f"DEBUG: Nueva página {page_number}")
                
                # Calcular posición
                x = self.margin + (current_col * code_width)
                y = page_height - self.margin - ((current_row + 1) * code_height)
                
                # Dibujar código de barras
                self._draw_barcode(c, barcode_data, x, y, code_width, code_height)
                
                # Avanzar posición
                current_col += 1
                if current_col >= self.codes_per_row:
                    current_col = 0
                    current_row += 1
            
            # Agregar información de pie de página
            self._add_footer(c, page_width, page_height, len(barcodes))
            
            # Guardar PDF
            c.save()
            print(f"DEBUG: PDF guardado: {filename}")
            return True
            
        except Exception as e:
            print(f"ERROR creando PDF: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
    
    def _draw_barcode(self, canvas, barcode_data, x, y, width, height):
        """Dibuja un código de barras en el PDF"""
        try:
            # Obtener imagen del código de barras
            barcode_image = barcode_data['image']
            value = barcode_data['value']
            
            # Crear archivo temporal para la imagen
            temp_file = tempfile.NamedTemporaryFile(suffix='.png', delete=False)
            barcode_image.save(temp_file.name, 'PNG')
            temp_file.close()
            
            # Calcular dimensiones de la imagen
            img_width = width * 0.8  # 80% del ancho disponible
            img_height = height * 0.6  # 60% del alto disponible
            
            # Centrar imagen
            img_x = x + (width - img_width) / 2
            img_y = y + (height * 0.3)  # Dejar espacio para el texto abajo
            
            # Dibujar imagen
            canvas.drawImage(temp_file.name, img_x, img_y, 
                           width=img_width, height=img_height,
                           preserveAspectRatio=True)
            
            # Dibujar texto del valor
            text_x = x + (width / 2)
            text_y = y + (height * 0.1)
            
            canvas.setFont("Helvetica", 10)
            canvas.drawCentredText(text_x, text_y, str(value))
            
            # Limpiar archivo temporal
            os.unlink(temp_file.name)
            
        except Exception as e:
            print(f"ERROR dibujando código {barcode_data.get('value', 'Unknown')}: {str(e)}")
            # Dibujar rectángulo de error
            canvas.setStrokeColor(colors.red)
            canvas.rect(x, y, width, height)
            canvas.drawCentredText(x + width/2, y + height/2, "ERROR")
    
    def _add_footer(self, canvas, page_width, page_height, total_codes):
        """Agrega pie de página con información"""
        try:
            canvas.setFont("Helvetica", 8)
            canvas.setFillColor(colors.grey)
            
            # Información izquierda
            footer_text = f"Total de códigos: {total_codes}"
            canvas.drawString(self.margin, self.margin / 2, footer_text)
            
            # Información derecha
            import datetime
            date_text = f"Generado: {datetime.datetime.now().strftime('%d/%m/%Y %H:%M')}"
            text_width = canvas.stringWidth(date_text, "Helvetica", 8)
            canvas.drawString(page_width - self.margin - text_width, self.margin / 2, date_text)
            
        except Exception as e:
            print(f"ERROR agregando pie de página: {str(e)}")
    
    def create_labels_pdf(self, barcodes, filename, label_format="30x20mm"):
        """
        Crea PDF optimizado para etiquetas
        
        Args:
            barcodes (list): Lista de códigos de barras
            filename (str): Nombre del archivo
            label_format (str): Formato de etiqueta
        """
        try:
            print(f"DEBUG: Creando PDF de etiquetas formato {label_format}")
            
            # Configurar según formato de etiqueta
            if label_format == "30x20mm":
                self.codes_per_row = 6
                self.codes_per_column = 13
            elif label_format == "50x30mm":
                self.codes_per_row = 4
                self.codes_per_column = 9
            else:
                # Formato estándar
                self.codes_per_row = 3
                self.codes_per_column = 8
            
            return self.create_pdf(barcodes, filename, f"Etiquetas {label_format}")
            
        except Exception as e:
            print(f"ERROR creando PDF de etiquetas: {str(e)}")
            return False