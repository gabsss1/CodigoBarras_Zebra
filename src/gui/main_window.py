"""
Interfaz principal de la aplicación
Ventana tkinter con campos FORMATO, DESDE, HASTA y funciones de impresión
"""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk
import threading
import sys
import os

# Agregar el directorio src al path para importar módulos
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from src.barcode.generator import BarcodeGenerator
from src.printer.zebra_printer import ZebraPrinter
from src.excel.reader import ExcelReader
from src.gui.excel_preview import ExcelPreviewWindow

class MainWindow:
    """Ventana principal de la aplicación"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Generador de Códigos de Barras - Zebra Printer")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        
        # Instanciar clases
        self.barcode_generator = BarcodeGenerator()
        self.zebra_printer = ZebraPrinter()
        self.excel_reader = ExcelReader()
        
        # Variables
        self.current_barcodes = []
        self.preview_images = []
        self.excel_mode = False  # True cuando se usa Excel, False para modo manual
        self.excel_config = None  # Configuración de columnas seleccionadas
        self.excel_selected_data = []  # Datos seleccionados del Excel (persistentes)
        self.selected_rows = set()  # Filas específicas seleccionadas por el usuario
        
        # Variables para el sistema de filtrado con checkboxes
        self.barcode_checkboxes = []  # Lista de variables BooleanVar para cada checkbox
        self.filtered_barcodes = []  # Códigos filtrados según el rango especificado
        self.preview_filter_var = tk.StringVar()  # Campo de filtro para el preview (ej: "1-5", "1,3,5-10")
        

        
        # Configurar interfaz
        self.setup_ui()
        self.load_printers()
        
    def setup_ui(self):
        """Configura la interfaz de usuario"""
        
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configurar grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # === SECCIÓN DE CONFIGURACIÓN ===
        config_frame = ttk.LabelFrame(main_frame, text="Configuración", padding="10")
        config_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        config_frame.columnconfigure(1, weight=1)
        
        # FORMATO DE CÓDIGO DE BARRAS
        ttk.Label(config_frame, text="FORMATO:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.formato_var = tk.StringVar(value="CODE128")
        formato_combo = ttk.Combobox(config_frame, textvariable=self.formato_var, 
                                   values=self.barcode_generator.get_supported_formats(),
                                   state="readonly", width=15)
        formato_combo.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 20))
        
        # FORMATO PERSONALIZADO
        ttk.Label(config_frame, text="FORMATO NÚMERO:").grid(row=0, column=2, sticky=tk.W, padx=(0, 10))
        self.formato_numero_var = tk.StringVar(value="{}.01")
        # Agregar callback para detectar cambios en el formato
        self.formato_numero_var.trace_add('write', self.on_formato_changed)
        formato_numero_entry = ttk.Entry(config_frame, textvariable=self.formato_numero_var, width=15)
        formato_numero_entry.grid(row=0, column=3, sticky=(tk.W, tk.E), padx=(0, 20))
        
        # Etiqueta de ayuda
        help_label = ttk.Label(config_frame, text="Ejemplo: {}.01 = 1.01, 2.01... | {} = 1, 2...", 
                              font=("Arial", 8), foreground="gray")
        help_label.grid(row=1, column=0, columnspan=4, sticky=tk.W, pady=(10, 0))
        
        # === SECCIÓN DE IMPRESORA ===
        printer_frame = ttk.LabelFrame(main_frame, text="Impresora", padding="10")
        printer_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        printer_frame.columnconfigure(1, weight=1)
        
        # Selección de impresora
        ttk.Label(printer_frame, text="Impresora:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.printer_var = tk.StringVar()
        self.printer_combo = ttk.Combobox(printer_frame, textvariable=self.printer_var, 
                                        state="readonly")
        self.printer_combo.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 10))
        
        # Botón refresh impresoras
        refresh_btn = ttk.Button(printer_frame, text="↻", command=self.load_printers, width=3)
        refresh_btn.grid(row=0, column=2, padx=(0, 10))
        
        # Botón test conexión
        test_btn = ttk.Button(printer_frame, text="Probar Conexión", command=self.test_printer_connection)
        test_btn.grid(row=0, column=3, padx=(0, 10))
        
        # === SECCIÓN DE EXCEL ===
        excel_frame = ttk.LabelFrame(main_frame, text="Archivo Excel (Opcional)", padding="10")
        excel_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        excel_frame.columnconfigure(2, weight=1)
        
        # Botón cargar Excel
        load_excel_btn = ttk.Button(excel_frame, text="Cargar Excel", command=self.load_excel_file)
        load_excel_btn.grid(row=0, column=0, padx=(0, 10))
        
        # Label del archivo cargado
        self.excel_file_var = tk.StringVar(value="Ningún archivo cargado")
        excel_file_label = ttk.Label(excel_frame, textvariable=self.excel_file_var, foreground="gray")
        excel_file_label.grid(row=0, column=1, sticky=tk.W, padx=(0, 10))
        

        
        # Checkbox para incluir nombres en etiquetas
        self.include_names_var = tk.BooleanVar(value=True)
        include_names_check = ttk.Checkbutton(excel_frame, text="Incluir nombres en etiquetas", 
                                            variable=self.include_names_var)
        include_names_check.grid(row=0, column=3, padx=(10, 0))
        
        # Segunda fila: Info del Excel
        self.excel_info_var = tk.StringVar(value="")
        excel_info_label = ttk.Label(excel_frame, textvariable=self.excel_info_var, 
                                   font=("Arial", 8), foreground="blue")
        excel_info_label.grid(row=1, column=0, columnspan=4, sticky=tk.W, pady=(5, 0))
        
        # Tercera fila: Controles de selección de filas
        self.excel_selection_frame = ttk.Frame(excel_frame)
        self.excel_selection_frame.grid(row=2, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=(5, 0))
        self.excel_selection_frame.columnconfigure(2, weight=1)
        
        # Botón seleccionar todas las filas
        self.select_all_btn = ttk.Button(self.excel_selection_frame, text="Seleccionar Todas", 
                                        command=self.select_all_rows, state="disabled")
        self.select_all_btn.grid(row=0, column=0, padx=(0, 10))
        
        # Botón deseleccionar todas
        self.deselect_all_btn = ttk.Button(self.excel_selection_frame, text="Deseleccionar Todas", 
                                          command=self.deselect_all_rows, state="disabled")
        self.deselect_all_btn.grid(row=0, column=1, padx=(0, 10))
        
        # Entry para filas específicas
        ttk.Label(self.excel_selection_frame, text="Filas específicas:").grid(row=0, column=2, sticky=tk.W, padx=(10, 5))
        self.specific_rows_var = tk.StringVar()
        self.specific_rows_var.trace_add('write', self.on_specific_rows_changed)
        specific_rows_entry = ttk.Entry(self.excel_selection_frame, textvariable=self.specific_rows_var, width=20)
        specific_rows_entry.grid(row=0, column=3, sticky=(tk.W, tk.E), padx=(0, 10))
        
        # Label de ayuda para filas específicas
        help_rows_label = ttk.Label(self.excel_selection_frame, text="Ej: 1,3,5-10,15", 
                                   font=("Arial", 8), foreground="gray")
        help_rows_label.grid(row=0, column=4, sticky=tk.W)
        
        # Inicialmente ocultar los controles
        self.excel_selection_frame.grid_remove()
        
        # === BOTONES DE ACCIÓN ===
        action_frame = ttk.Frame(main_frame)
        action_frame.grid(row=3, column=0, columnspan=2, pady=(0, 10))
        
        # Botón generar preview
        preview_btn = ttk.Button(action_frame, text="Generar Preview", command=self.generate_preview)
        preview_btn.grid(row=0, column=0, padx=(0, 10))
        
        # Botón imprimir
        print_btn = ttk.Button(action_frame, text="Imprimir Códigos", command=self.print_barcodes)
        print_btn.grid(row=0, column=1, padx=(0, 10))
        
        # Botón exportar
        export_btn = ttk.Button(action_frame, text="Exportar Imágenes", command=self.export_images)
        export_btn.grid(row=0, column=3)
        
        # === CONTROLES DE FILTRADO PARA PREVIEW ===
        filter_frame = ttk.LabelFrame(main_frame, text="Filtrar Preview", padding="5")
        filter_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 5))
        
        # Campo de filtro por rango
        ttk.Label(filter_frame, text="Mostrar códigos:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        filter_entry = ttk.Entry(filter_frame, textvariable=self.preview_filter_var, width=20)
        filter_entry.grid(row=0, column=1, sticky=tk.W, padx=(0, 10))
        
        # Label de ayuda para el filtro
        ttk.Label(filter_frame, text="Ej: 1-5, 1,3,7-10", font=("Arial", 8), foreground="gray").grid(row=1, column=1, sticky=tk.W, pady=(2, 0))
        
        # Botón aplicar filtro
        filter_btn = ttk.Button(filter_frame, text="Aplicar Filtro", command=self.apply_preview_filter)
        filter_btn.grid(row=0, column=2, padx=(0, 10))
        
        # Botón seleccionar/deseleccionar todos
        select_all_btn = ttk.Button(filter_frame, text="Seleccionar Todos", command=self.select_all_preview)
        select_all_btn.grid(row=0, column=3, padx=(0, 5))
        
        deselect_all_btn = ttk.Button(filter_frame, text="Deseleccionar Todos", command=self.deselect_all_preview)
        deselect_all_btn.grid(row=0, column=4, padx=(0, 10))
        
        # Label de información
        self.preview_info_var = tk.StringVar(value="")
        info_label = ttk.Label(filter_frame, textvariable=self.preview_info_var, font=("Arial", 8), foreground="blue")
        info_label.grid(row=0, column=5, sticky=tk.W, padx=(10, 0))
        
        # === ÁREA DE PREVIEW ===
        preview_frame = ttk.LabelFrame(main_frame, text="Preview con Selección", padding="10")
        preview_frame.grid(row=5, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        preview_frame.columnconfigure(0, weight=1)
        preview_frame.rowconfigure(0, weight=1)
        
        # Canvas con scrollbar para preview
        canvas_frame = ttk.Frame(preview_frame)
        canvas_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        canvas_frame.columnconfigure(0, weight=1)
        canvas_frame.rowconfigure(0, weight=1)
        
        self.preview_canvas = tk.Canvas(canvas_frame, bg='white', height=200)
        scrollbar_y = ttk.Scrollbar(canvas_frame, orient="vertical", command=self.preview_canvas.yview)
        scrollbar_x = ttk.Scrollbar(canvas_frame, orient="horizontal", command=self.preview_canvas.xview)
        
        self.preview_canvas.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        self.preview_canvas.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar_y.grid(row=0, column=1, sticky=(tk.N, tk.S))
        scrollbar_x.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        # === BARRA DE ESTADO ===
        self.status_var = tk.StringVar(value="Listo")
        status_frame = ttk.Frame(main_frame)
        status_frame.grid(row=6, column=0, columnspan=2, sticky=(tk.W, tk.E))
        status_frame.columnconfigure(0, weight=1)
        
        ttk.Label(status_frame, text="Estado:").grid(row=0, column=0, sticky=tk.W)
        self.status_label = ttk.Label(status_frame, textvariable=self.status_var, foreground="blue")
        self.status_label.grid(row=0, column=1, sticky=tk.W, padx=(10, 0))
        
        # Cambiar configuración de la barra de progreso
        self.progress = ttk.Progressbar(status_frame, mode='determinate', maximum=100)
        self.progress.grid(row=0, column=2, sticky=tk.E, padx=(10, 0))
        
        # Configurar grid weights para responsive
        main_frame.rowconfigure(5, weight=1)
    
    def load_printers(self):
        """Carga la lista de impresoras disponibles"""
        try:
            printers = self.zebra_printer.get_available_printers()
            self.printer_combo['values'] = printers
            if printers:
                self.printer_var.set(printers[0])
                self.zebra_printer.set_printer(printers[0])
            self.update_status("Impresoras cargadas")
        except Exception as e:
            messagebox.showerror("Error", f"Error cargando impresoras: {str(e)}")
    
    def test_printer_connection(self):
        """Prueba la conexión con la impresora seleccionada"""
        if not self.printer_var.get():
            messagebox.showwarning("Advertencia", "Seleccione una impresora")
            return
        
        try:
            self.zebra_printer.set_printer(self.printer_var.get())
            success, message = self.zebra_printer.test_connection()
            
            if success:
                messagebox.showinfo("Conexión", f"✓ {message}")
            else:
                messagebox.showerror("Error", f"✗ {message}")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error probando conexión: {str(e)}")
    
    def validate_inputs(self):
        """Valida los campos de entrada"""
        try:
            # Validar formato personalizado
            formato_numero = self.formato_numero_var.get().strip()
            if formato_numero and '{}' not in formato_numero:
                messagebox.showerror("Error", "El formato personalizado debe contener '{}' donde irá el número\nEjemplo: {}.01")
                return False
            
            # Si está en modo Excel, validar que haya datos cargados
            if self.excel_mode and not self.excel_reader.is_loaded():
                messagebox.showerror("Error", "Debe cargar un archivo Excel primero")
                return False
            
            return True
            
        except Exception as e:
            messagebox.showerror("Error", f"Error validando entrada: {str(e)}")
            return False
    
    def generate_preview(self):
        """Genera preview de los códigos de barras"""
        if not self.validate_inputs():
            return
        
        def generate_async():
            try:
                self.progress['value'] = 0  # Inicializar progreso
                self.update_status("Generando preview...")
                
                formato = self.formato_var.get()
                
                if self.excel_mode and self.excel_reader.is_loaded():
                    # Modo Excel: usar las filas seleccionadas
                    if not self.excel_selected_data:
                        self.root.after(0, lambda: self.update_status("Error: No hay datos del Excel cargados"))
                        return
                    
                    # Obtener las filas seleccionadas para generar
                    selected_rows = self.get_selected_rows_for_preview()
                    if not selected_rows:
                        self.root.after(0, lambda: self.update_status("Error: No hay filas seleccionadas"))
                        return
                    
                    self.current_barcodes = []
                    total_steps = len(selected_rows)
                    
                    for i, row_data in enumerate(selected_rows):
                        try:
                            # Generar código de barras individual
                            barcode_image = self.barcode_generator.generate_barcode(
                                formato, row_data['codigo']
                            )
                            
                            self.current_barcodes.append({
                                'value': row_data['codigo'],
                                'image': barcode_image,
                                'nombre': row_data['nombre_completo'],
                                'row_number': row_data['row_number'],
                                'solicitud': row_data.get('solicitud', '')
                            })
                            
                            # Actualizar progreso
                            self.progress['value'] = ((i + 1) / total_steps) * 100
                            self.root.update_idletasks()
                            
                        except Exception as e:
                            print(f"Error generando código {row_data['codigo']}: {e}")
                
                else:
                    # Si no hay Excel cargado, mostrar error
                    self.root.after(0, lambda: messagebox.showerror("Error", "Debe cargar un archivo Excel para generar códigos"))
                    return
                
                # Actualizar preview en el hilo principal
                self.root.after(0, self.update_preview)
                
            except Exception as e:
                error_msg = f"Error generando preview: {str(e)}"
                self.root.after(0, lambda msg=error_msg: messagebox.showerror("Error", msg))
            finally:
                # Reiniciar barra de progreso a 0 después de un breve retraso
                self.root.after(1500, lambda: self.progress.configure(value=0))
        
        # Ejecutar en hilo separado
        threading.Thread(target=generate_async, daemon=True).start()
    
    def update_preview(self):
        """Actualiza el canvas de preview con códigos numerados y checkboxes individuales"""
        try:
            # Limpiar canvas y widgets previos
            self.preview_canvas.delete("all")
            for widget in self.preview_canvas.winfo_children():
                widget.destroy()
            
            self.preview_images = []
            self.barcode_checkboxes = []
            
            if not self.current_barcodes:
                self.update_preview_info()
                return
            
            # Usar filtered_barcodes si hay filtro aplicado, sino usar todos
            barcodes_to_show = self.filtered_barcodes if self.filtered_barcodes else self.current_barcodes
            
            if not barcodes_to_show:
                self.update_preview_info()
                return
            
            # Configuración del layout mejorado
            margin = 15
            checkbox_height = 25
            header_height = 30
            cols = 2  # Menos columnas para mejor visualización con checkboxes
            x_offset = margin
            y_offset = margin
            max_width = 0
            
            for i, barcode_data in enumerate(barcodes_to_show):
                # Obtener el número original del código (posición en la lista completa)
                original_index = self.current_barcodes.index(barcode_data) + 1
                
                # Crear checkbox para este código
                checkbox_var = tk.BooleanVar(value=True)  # Por defecto seleccionado
                self.barcode_checkboxes.append(checkbox_var)
                
                # Calcular posición
                col = i % cols
                row = i // cols
                
                if col == 0:
                    x_offset = margin
                    if row > 0:
                        y_offset += 280 + margin  # Altura fija por fila incluyendo checkbox y texto
                
                # Header con número y checkbox
                header_frame = tk.Frame(self.preview_canvas, bg='lightgray', relief='solid', bd=1)
                header_window = self.preview_canvas.create_window(x_offset, y_offset, anchor="nw", window=header_frame)
                
                # Checkbox y número
                checkbox = tk.Checkbutton(header_frame, variable=checkbox_var, text=f"#{original_index}", 
                                        font=("Arial", 9, "bold"), bg='lightgray', 
                                        command=lambda: self.update_preview_info())
                checkbox.pack(side=tk.LEFT, padx=5, pady=2)
                
                # Código y nombre en el header
                info_text = f"{barcode_data['value']}"
                if barcode_data.get('nombre'):
                    nombre = barcode_data['nombre']
                    if len(nombre) > 20:
                        nombre = nombre[:20] + "..."
                    info_text += f" | {nombre}"
                
                info_label = tk.Label(header_frame, text=info_text, font=("Arial", 8), 
                                    bg='lightgray', fg='blue')
                info_label.pack(side=tk.LEFT, padx=5, pady=2)
                
                # Ajustar tamaño del header
                header_frame.update_idletasks()
                header_width = max(250, header_frame.winfo_reqwidth())
                self.preview_canvas.itemconfig(header_window, width=header_width)
                
                # Imagen del código de barras debajo del header
                image = barcode_data['image']
                preview_width = 200
                aspect_ratio = image.height / image.width
                preview_height = int(preview_width * aspect_ratio)
                
                preview_image = image.resize((preview_width, preview_height), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(preview_image)
                self.preview_images.append(photo)
                
                # Posición de la imagen (debajo del header)
                image_y = y_offset + header_height + 5
                self.preview_canvas.create_image(x_offset + 25, image_y, anchor="nw", image=photo)
                
                # Actualizar offsets para la siguiente columna
                x_offset += max(header_width, preview_width + 50) + margin
                max_width = max(max_width, x_offset)
            
            # Configurar scroll region
            final_height = y_offset + 280 + margin
            self.preview_canvas.configure(scrollregion=(0, 0, max_width, final_height))
            
            # Actualizar información
            self.update_preview_info()
            self.update_status(f"Preview generado: {len(barcodes_to_show)} de {len(self.current_barcodes)} códigos mostrados")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error actualizando preview: {str(e)}")
    
    def update_preview_info(self):
        """Actualiza la información de códigos seleccionados"""
        if not self.barcode_checkboxes:
            self.preview_info_var.set("")
            return
        
        total = len(self.barcode_checkboxes)
        selected = sum(1 for var in self.barcode_checkboxes if var.get())
        
        self.preview_info_var.set(f"Seleccionados: {selected}/{total}")
    
    def apply_preview_filter(self):
        """Aplica el filtro de rango al preview"""
        try:
            filter_text = self.preview_filter_var.get().strip()
            
            if not filter_text:
                # Sin filtro, mostrar todos
                self.filtered_barcodes = []
                self.update_preview()
                return
            
            # Parse del filtro (ej: "1-5", "1,3,5-10", etc.)
            selected_indices = self.parse_selected_rows(filter_text)
            
            # Filtrar los códigos según los índices seleccionados
            self.filtered_barcodes = []
            for index in selected_indices:
                if 1 <= index <= len(self.current_barcodes):
                    self.filtered_barcodes.append(self.current_barcodes[index - 1])
            
            # Actualizar preview
            self.update_preview()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error aplicando filtro: {str(e)}\nFormato válido: 1-5, 1,3,7-10")
    
    def select_all_preview(self):
        """Selecciona todos los checkboxes del preview"""
        for checkbox_var in self.barcode_checkboxes:
            checkbox_var.set(True)
        self.update_preview_info()
    
    def deselect_all_preview(self):
        """Deselecciona todos los checkboxes del preview"""
        for checkbox_var in self.barcode_checkboxes:
            checkbox_var.set(False)
        self.update_preview_info()
    
    def get_selected_barcodes_for_printing(self):
        """Obtiene solo los códigos que están seleccionados con checkbox para imprimir"""
        if not self.barcode_checkboxes:
            return self.current_barcodes  # Si no hay checkboxes, imprimir todos
        
        selected_barcodes = []
        barcodes_to_check = self.filtered_barcodes if self.filtered_barcodes else self.current_barcodes
        
        for i, checkbox_var in enumerate(self.barcode_checkboxes):
            if checkbox_var.get() and i < len(barcodes_to_check):
                selected_barcodes.append(barcodes_to_check[i])
        
        return selected_barcodes
    
    def parse_selected_rows(self, rows_text):
        """
        Parse del texto de filas seleccionadas (ej: "1,3,5-10,15")
        
        Returns:
            set: Conjunto de números de fila (1-indexed)
        """
        if not rows_text:
            return set()
        
        selected_rows = set()
        parts = rows_text.split(',')
        
        for part in parts:
            part = part.strip()
            if '-' in part:
                # Rango (ej: "5-10")
                try:
                    start, end = part.split('-', 1)
                    start = int(start.strip())
                    end = int(end.strip())
                    selected_rows.update(range(start, end + 1))
                except ValueError:
                    continue  # Ignorar formato inválido
            else:
                # Número individual (ej: "1", "3", "15")
                try:
                    selected_rows.add(int(part))
                except ValueError:
                    continue  # Ignorar formato inválido
        
        return selected_rows
    
    def print_barcodes(self):
        """Imprime solo los códigos de barras seleccionados con checkboxes"""
        try:
            # Obtener códigos seleccionados con checkboxes
            selected_barcodes = self.get_selected_barcodes_for_printing()
            
            if not selected_barcodes:
                messagebox.showwarning("Advertencia", "No hay códigos seleccionados para imprimir")
                return
            
            # Confirmar impresión
            count = len(selected_barcodes)
            total_labels = count * 2  # Cada código se imprime 2 veces
            result = messagebox.askyesno("Confirmar Impresión", 
                                       f"¿Imprimir {count} códigos seleccionados?\n"
                                       f"(Total: {total_labels} etiquetas - 2 copias de cada código)")
            if not result:
                return
            
            # Usar la función de impresión existente con los códigos seleccionados
            self.print_selected_barcodes_list(selected_barcodes)
            return
            
        except Exception as e:
            messagebox.showerror("Error", f"Error en impresión: {str(e)}")
        
        # Modo manual - usar preview generado (código legacy, no debería llegar aquí)
        if not self.current_barcodes:
            messagebox.showwarning("Advertencia", "Primero genere el preview")
            return
        
        if not self.printer_var.get():
            messagebox.showwarning("Advertencia", "Seleccione una impresora")
            return
        
        def print_async():
            try:
                self.progress.start()
                self.update_status("Imprimiendo...")
                
                # Configurar impresora
                self.zebra_printer.set_printer(self.printer_var.get())
                
                # Imprimir cada código
                success_count = 0
                total_codes = len(self.current_barcodes)
                
                print(f"DEBUG: Iniciando impresión de {total_codes} códigos")
                
                for i, barcode_data in enumerate(self.current_barcodes):
                    print(f"DEBUG: Imprimiendo código {i+1}/{total_codes}: {barcode_data['value']}")
                    
                    # Incluir nombre si está disponible y habilitado
                    nombre = None
                    if (barcode_data.get('nombre') and 
                        self.include_names_var.get() and 
                        self.excel_mode):
                        nombre = barcode_data['nombre']
                        print(f"DEBUG: Incluyendo nombre: {nombre}")
                    
                    success = self.zebra_printer.print_barcode(
                        barcode_data['value'], 
                        self.formato_var.get(),
                        copies=1,
                        use_image_fallback=True,
                        nombre=nombre
                    )
                    
                    if success:
                        success_count += 1
                        print(f"DEBUG: Código {barcode_data['value']} impreso exitosamente")
                    else:
                        print(f"DEBUG: Error imprimiendo código {barcode_data['value']}")
                    
                    # Actualizar progreso
                    current_count = i + 1
                    status_msg = f"Imprimiendo: {current_count}/{total_codes} (exitosos: {success_count})"
                    self.root.after(0, lambda msg=status_msg: self.update_status(msg))
                
                # Mostrar resultado
                if success_count == len(self.current_barcodes):
                    self.root.after(0, lambda: messagebox.showinfo("Éxito", 
                                                                  f"Se imprimieron {success_count} códigos correctamente"))
                else:
                    self.root.after(0, lambda: messagebox.showwarning("Advertencia", 
                                                                    f"Se imprimieron {success_count} de {len(self.current_barcodes)} códigos"))
                
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", 
                                                               f"Error en impresión: {str(e)}"))
            finally:
                self.root.after(0, self.progress.stop)
                self.root.after(0, lambda: self.update_status("Impresión completada"))
        
        # Ejecutar en hilo separado
        threading.Thread(target=print_async, daemon=True).start()
    
    def export_images(self):
        """Exporta las imágenes de códigos de barras"""
        if not self.current_barcodes:
            messagebox.showwarning("Advertencia", "Primero genere el preview")
            return
        
        # Seleccionar directorio
        directory = filedialog.askdirectory(title="Seleccionar directorio para exportar")
        if not directory:
            return
        
        def export_async():
            try:
                self.progress.start()
                self.update_status("Exportando imágenes...")
                
                success_count = 0
                for i, barcode_data in enumerate(self.current_barcodes):
                    # Crear nombre de archivo seguro
                    safe_value = str(barcode_data['value']).replace('.', '_').replace('/', '_').replace('\\', '_')
                    filename = os.path.join(directory, f"barcode_{safe_value}.png")
                    
                    # Si hay nombre, generar imagen con texto adicional
                    if barcode_data.get('nombre'):
                        enhanced_image = self.barcode_generator.generate_barcode_with_text(
                            self.formato_var.get(),
                            barcode_data['value'],
                            barcode_data['nombre']
                        )
                        success = self.barcode_generator.save_barcode(enhanced_image, filename)
                    else:
                        success = self.barcode_generator.save_barcode(barcode_data['image'], filename)
                    
                    if success:
                        success_count += 1
                    
                    # Actualizar progreso
                    progress = ((i + 1) / len(self.current_barcodes)) * 100
                    status_msg = f"Exportando: {i + 1}/{len(self.current_barcodes)}"
                    self.root.after(0, lambda msg=status_msg: self.update_status(msg))
                
                self.root.after(0, lambda: messagebox.showinfo("Éxito", 
                                                              f"Se exportaron {success_count} imágenes a {directory}"))
                
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", 
                                                               f"Error exportando: {str(e)}"))
            finally:
                self.root.after(0, self.progress.stop)
                self.root.after(0, lambda: self.update_status("Exportación completada"))
        
        # Ejecutar en hilo separado
        threading.Thread(target=export_async, daemon=True).start()
    
    def update_status(self, message):
        """Actualiza el mensaje de estado"""
        self.status_var.set(message)
        self.root.update_idletasks()
    
    def on_formato_changed(self, *args):
        """Callback cuando cambia el formato personalizado - regenera preview si hay Excel cargado"""
        if self.excel_mode and self.excel_selected_data:
            # Pequeño delay para evitar actualizaciones excesivas mientras se escribe
            self.root.after(500, self.regenerate_excel_preview)
    
    def regenerate_excel_preview(self):
        """Regenera el preview con el nuevo formato cuando hay Excel cargado"""
        if not self.excel_mode or not self.excel_selected_data:
            return
        
        # Obtener filas seleccionadas
        selected_data = self.get_selected_excel_rows()
        if selected_data:
            self.generate_preview_from_selected_data(selected_data)
    
    def select_all_rows(self):
        """Selecciona todas las filas disponibles del Excel"""
        if not self.excel_selected_data:
            return
        
        self.selected_rows = set(range(1, len(self.excel_selected_data) + 1))
        self.update_excel_selection_display()
        self.regenerate_excel_preview()
    
    def deselect_all_rows(self):
        """Deselecciona todas las filas del Excel"""
        self.selected_rows.clear()
        self.specific_rows_var.set("")
        self.update_excel_selection_display()
    
    def on_specific_rows_changed(self, *args):
        """Callback cuando cambia la selección de filas específicas"""
        try:
            rows_text = self.specific_rows_var.get().strip()
            if not rows_text:
                self.selected_rows.clear()
                return
            
            # Parsear la entrada: "1,3,5-10,15"
            self.selected_rows.clear()
            parts = rows_text.split(',')
            
            for part in parts:
                part = part.strip()
                if '-' in part:
                    # Rango: "5-10"
                    try:
                        start, end = part.split('-')
                        start_num = int(start.strip())
                        end_num = int(end.strip())
                        self.selected_rows.update(range(start_num, end_num + 1))
                    except ValueError:
                        continue
                else:
                    # Número individual: "1"
                    try:
                        self.selected_rows.add(int(part))
                    except ValueError:
                        continue
            
            # Filtrar solo filas válidas
            if self.excel_selected_data:
                max_rows = len(self.excel_selected_data)
                self.selected_rows = {r for r in self.selected_rows if 1 <= r <= max_rows}
            
            self.update_excel_selection_display()
            
        except Exception as e:
            print(f"Error parseando filas específicas: {e}")
    
    def update_excel_selection_display(self):
        """Actualiza la información mostrada sobre la selección de filas"""
        if not self.excel_selected_data:
            return
        
        total_rows = len(self.excel_selected_data)
        selected_count = len(self.selected_rows)
        
        if selected_count == 0:
            selection_text = f"Total: {total_rows} filas | Seleccionadas: Ninguna"
        elif selected_count == total_rows:
            selection_text = f"Total: {total_rows} filas | Seleccionadas: Todas"
        else:
            selection_text = f"Total: {total_rows} filas | Seleccionadas: {selected_count}"
        
        # Actualizar el texto de información
        file_info = self.excel_reader.get_file_info()
        self.excel_info_var.set(f"✓ {file_info['file_name']} | {selection_text}")
    
    def get_selected_excel_rows(self):
        """Obtiene las filas seleccionadas del Excel"""
        if not self.excel_selected_data or not self.selected_rows:
            return []
        
        # Filtrar solo las filas seleccionadas (ajustar índice base-0)
        selected_data = []
        for i, row_data in enumerate(self.excel_selected_data):
            row_number = i + 1  # Las filas se muestran base-1 al usuario
            if row_number in self.selected_rows:
                selected_data.append(row_data)
        
        return selected_data
    
    # === MÉTODOS PARA EXCEL ===
    
    def load_excel_file(self):
        """Carga un archivo Excel y abre la ventana de preview con selector de hojas"""
        try:
            file_path = filedialog.askopenfilename(
                title="Seleccionar archivo Excel",
                filetypes=[
                    ("Archivos Excel", "*.xlsx *.xls"),
                    ("Todos los archivos", "*.*")
                ]
            )
            
            if not file_path:
                return
            
            self.update_status("Abriendo archivo Excel...")
            
            # Verificar que el archivo sea válido
            try:
                sheets = self.excel_reader.get_sheets(file_path)
                if not sheets:
                    messagebox.showerror("Error", "No se pudo leer el archivo Excel.\n"
                                       "Verifique que el archivo sea válido.")
                    return
            except Exception as e:
                messagebox.showerror("Error", f"Error leyendo archivo Excel: {str(e)}")
                return
            
            # Actualizar información del archivo
            filename = os.path.basename(file_path)
            self.excel_file_var.set(f"Archivo: {filename}")
            

            
            # Abrir ventana de preview con selector de hojas integrado
            ExcelPreviewWindow(self.root, self.excel_reader, self.on_excel_data_selected, file_path)
            
            self.update_status(f"Excel '{filename}' abierto. Selecciona la hoja y columnas en la ventana de preview.")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error cargando archivo Excel: {str(e)}")
            self.update_status("Error cargando Excel")
    

    
    def on_excel_configured(self, config: dict):
        """Callback cuando se configura el Excel en la ventana de preview"""
        try:
            self.excel_config = config
            self.excel_mode = True
            
            # Actualizar UI
            file_info = self.excel_reader.get_file_info()
            self.excel_file_var.set(f"✓ {file_info['file_name']}")
            self.excel_info_var.set(
                f"Filas: {config['total_rows']} | "
                f"Códigos: {config['codigo_column']} | "
                f"Nombres: {config['nombre_column'] or 'Ninguno'}"
            )
            
            # Sincronizar checkbox de nombres
            self.include_names_var.set(config['include_names'])
            
            # Generar preview automático
            self.generate_preview()
            
            self.update_status(f"Excel configurado: {config['total_rows']} filas disponibles")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error configurando Excel: {str(e)}")
            self.update_status("Error configurando Excel")
    
    def parse_selected_rows(self, selection_text):
        """
        Parse de texto de selección de filas (ej: '1,3,5-10,15')
        Retorna lista de números de fila
        """
        try:
            if not selection_text:
                return []
            
            selected = set()
            parts = selection_text.replace(' ', '').split(',')
            
            for part in parts:
                if '-' in part:
                    # Rango (ej: "5-10")
                    start, end = map(int, part.split('-'))
                    selected.update(range(start, end + 1))
                else:
                    # Número individual (ej: "3")
                    selected.add(int(part))
            
            return sorted(list(selected))
            
        except ValueError:
            raise ValueError("Formato inválido. Use: 1,3,5-10,15")
    
    def get_selected_rows_for_preview(self):
        """Obtiene las filas seleccionadas del Excel para generar preview"""
        if not self.excel_selected_data:
            return []
        
        # Si hay filas específicamente seleccionadas, usarlas
        if hasattr(self, 'selected_rows') and self.selected_rows:
            try:
                # Parse de las filas seleccionadas (ej: "1,3,5-10")
                selected_indices = self.parse_selected_rows(self.selected_rows)
                # Filtrar los datos del Excel según los índices seleccionados
                return [row for i, row in enumerate(self.excel_selected_data) if (i + 1) in selected_indices]
            except:
                # Si hay error parseando, usar todos los datos
                return self.excel_selected_data
        
        # Si no hay selección específica, usar todos los datos cargados
        return self.excel_selected_data
    
    def get_excel_data_for_range(self, start, end):
        """Obtiene datos del Excel para el rango especificado"""
        if not self.excel_reader.is_loaded() or not self.excel_config:
            return []
        
        # Validar rango
        valid, error_msg = self.excel_reader.validate_range(start, end)
        if not valid:
            messagebox.showerror("Error de rango", error_msg)
            return []
        
        return self.excel_reader.get_data_range(
            start, end, 
            self.excel_config['codigo_column'], 
            self.excel_config['nombre_column']
        )
    
    def on_excel_data_selected(self, selected_data):
        """Callback cuando se seleccionan datos desde la ventana de preview para imprimir"""
        try:
            if not selected_data:
                messagebox.showwarning("Advertencia", "No hay datos seleccionados")
                return
            
            # Activar modo Excel y almacenar datos permanentemente
            self.excel_mode = True
            self.excel_selected_data = selected_data.copy()  # Almacenar datos persistentes
            
            # Inicializar con todas las filas seleccionadas por defecto
            self.selected_rows = set(range(1, len(selected_data) + 1))
            
            # Mostrar controles de selección de filas
            self.excel_selection_frame.grid()
            self.select_all_btn.config(state="normal")
            self.deselect_all_btn.config(state="normal")
            
            # Actualizar UI
            file_info = self.excel_reader.get_file_info()
            self.excel_file_var.set(f"✓ {file_info['file_name']}")
            self.update_excel_selection_display()
            
            # Mostrar mensaje informativo
            messagebox.showinfo(
                "Excel Cargado", 
                f"✅ Excel cargado exitosamente\n\n"
                f"📋 Datos disponibles: {len(selected_data)} filas\n"
                f"🎯 Todas las filas están seleccionadas por defecto\n\n"
                f"💡 Puedes:\n"
                f"• Cambiar el formato personalizado dinámicamente\n"
                f"• Seleccionar filas específicas usando los controles\n"
                f"• Generar preview o imprimir cuando estés listo"
            )
            
            # Generar preview inicial automáticamente
            self.regenerate_excel_preview()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error procesando datos seleccionados: {str(e)}")
    
    def print_selected_excel_data(self, selected_data):
        """Imprime directamente los datos seleccionados del Excel"""
        try:
            if not self.printer_var.get():
                messagebox.showwarning("Advertencia", "Seleccione una impresora")
                return
            
            def print_async():
                try:
                    self.progress.start()
                    self.update_status("Imprimiendo datos del Excel...")
                    
                    # Configurar impresora
                    self.zebra_printer.set_printer(self.printer_var.get())
                    
                    success_count = 0
                    total_codes = len(selected_data)
                    
                    for i, row_data in enumerate(selected_data):
                        codigo_original = row_data.get('codigo', '')
                        nombre = row_data.get('nombre', '') if self.include_names_var.get() else None
                        
                        if not codigo_original:
                            print(f"DEBUG: Saltando fila {row_data.get('row_number', i+1)} - código vacío")
                            continue
                        
                        # Aplicar formato personalizado al código
                        formato_numero = self.formato_numero_var.get().strip()
                        if formato_numero and '{}' in formato_numero:
                            codigo_limpio = str(codigo_original).replace('.0', '')
                            codigo_formateado = formato_numero.format(codigo_limpio)
                        else:
                            codigo_formateado = str(codigo_original)
                        
                        print(f"DEBUG: Imprimiendo {i+1}/{total_codes}: {codigo_formateado}")
                        if nombre:
                            print(f"DEBUG: Con nombre: {nombre}")
                        
                        success = self.zebra_printer.print_barcode(
                            codigo_formateado,
                            self.formato_var.get(),
                            copies=1,
                            use_image_fallback=True,
                            nombre=nombre
                        )
                        
                        if success:
                            success_count += 1
                        
                        # Actualizar progreso
                        status_msg = f"Imprimiendo: {i+1}/{total_codes} (exitosos: {success_count})"
                        self.root.after(0, lambda msg=status_msg: self.update_status(msg))
                    
                    # Mostrar resultado
                    if success_count == len(selected_data):
                        self.root.after(0, lambda: messagebox.showinfo("Éxito", 
                                                                      f"Se imprimieron {success_count} códigos correctamente"))
                    else:
                        self.root.after(0, lambda: messagebox.showwarning("Advertencia", 
                                                                        f"Se imprimieron {success_count} de {len(selected_data)} códigos"))
                    
                except Exception as e:
                    self.root.after(0, lambda: messagebox.showerror("Error", f"Error imprimiendo: {str(e)}"))
                finally:
                    self.root.after(0, self.progress.stop)
                    self.root.after(0, lambda: self.update_status("Impresión completada"))
            
            # Ejecutar en hilo separado
            threading.Thread(target=print_async, daemon=True).start()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error iniciando impresión: {str(e)}")
    
    def print_selected_barcodes_list(self, selected_barcodes):
        """Imprime una lista de códigos de barras seleccionados"""
        try:
            if not self.printer_var.get():
                messagebox.showwarning("Advertencia", "Seleccione una impresora")
                return
            
            def print_async():
                try:
                    self.progress.start()
                    self.update_status("Imprimiendo códigos seleccionados...")
                    
                    # Configurar impresora
                    self.zebra_printer.set_printer(self.printer_var.get())
                    
                    success_count = 0
                    total_codes = len(selected_barcodes) * 2  # Cada código se imprime 2 veces
                    
                    for i, barcode_data in enumerate(selected_barcodes):
                        codigo = barcode_data['value']
                        nombre = barcode_data.get('nombre') if self.include_names_var.get() else None
                        
                        print(f"DEBUG: Imprimiendo código {i+1}/{len(selected_barcodes)}: {codigo} (2 copias)")
                        if nombre:
                            print(f"DEBUG: Con nombre: {nombre}")
                        
                        # Imprimir el código 2 veces seguidas
                        for copy_num in range(2):
                            print(f"DEBUG: Imprimiendo copia {copy_num + 1}/2 del código {codigo}")
                            
                            success = self.zebra_printer.print_barcode(
                                codigo,
                                self.formato_var.get(),
                                copies=1,
                                use_image_fallback=True,
                                nombre=nombre
                            )
                            
                            if success:
                                success_count += 1
                            
                            # Actualizar progreso
                            current_print = (i * 2) + copy_num + 1
                            status_msg = f"Imprimiendo: {current_print}/{total_codes} - Código {codigo} (copia {copy_num + 1})"
                            self.root.after(0, lambda msg=status_msg: self.update_status(msg))
                    
                    # Mostrar resultado
                    expected_total = len(selected_barcodes) * 2
                    if success_count == expected_total:
                        self.root.after(0, lambda: messagebox.showinfo("Éxito", 
                                                                      f"Se imprimieron {success_count} etiquetas correctamente\n"
                                                                      f"({len(selected_barcodes)} códigos × 2 copias cada uno)"))
                    else:
                        self.root.after(0, lambda: messagebox.showwarning("Advertencia", 
                                                                        f"Se imprimieron {success_count} de {expected_total} etiquetas\n"
                                                                        f"({len(selected_barcodes)} códigos × 2 copias cada uno)"))
                    
                except Exception as e:
                    self.root.after(0, lambda: messagebox.showerror("Error", f"Error imprimiendo: {str(e)}"))
                finally:
                    self.root.after(0, self.progress.stop)
                    self.root.after(0, lambda: self.update_status("Impresión completada"))
            
            # Ejecutar en hilo separado
            threading.Thread(target=print_async, daemon=True).start()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error iniciando impresión: {str(e)}")
    
    def generate_preview_from_selected_data(self, selected_data):
        """Genera preview a partir de los datos seleccionados del Excel"""
        try:
            def generate_async():
                try:
                    self.progress['value'] = 0
                    self.update_status("Generando preview de datos seleccionados...")
                    
                    formato = self.formato_var.get()
                    self.current_barcodes = []
                    
                    total_steps = len(selected_data)
                    
                    for i, row_data in enumerate(selected_data):
                        codigo_original = row_data.get('codigo', '')
                        nombre = row_data.get('nombre', '')
                        
                        if not codigo_original:
                            continue
                        
                        try:
                            # Aplicar formato personalizado al código si está definido
                            formato_numero = self.formato_numero_var.get().strip()
                            if formato_numero and '{}' in formato_numero:
                                # Limpiar el código original (remover decimales si los hay)
                                codigo_limpio = str(codigo_original).replace('.0', '')
                                codigo_formateado = formato_numero.format(codigo_limpio)
                            else:
                                codigo_formateado = str(codigo_original)
                            
                            # Generar código de barras individual
                            barcode_image = self.barcode_generator.generate_barcode(formato, codigo_formateado)
                            
                            self.current_barcodes.append({
                                'value': codigo_formateado,
                                'image': barcode_image,
                                'nombre': nombre,
                                'row_number': row_data.get('row_number'),
                                'solicitud': None
                            })
                            
                            # Actualizar progreso
                            self.progress['value'] = ((i + 1) / total_steps) * 100
                            self.root.update_idletasks()
                            
                        except Exception as e:
                            print(f"Error generando código {codigo}: {e}")
                    
                    # Actualizar preview en el hilo principal
                    self.root.after(0, self.update_preview)
                    
                except Exception as e:
                    error_msg = f"Error generando preview: {str(e)}"
                    self.root.after(0, lambda msg=error_msg: messagebox.showerror("Error", msg))
                finally:
                    self.root.after(1500, lambda: self.progress.configure(value=0))
            
            # Ejecutar en hilo separado
            threading.Thread(target=generate_async, daemon=True).start()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error generando preview: {str(e)}")
    
    def run(self):
        """Inicia la aplicación"""
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            self.root.quit()

if __name__ == "__main__":
    app = MainWindow()
    app.run()