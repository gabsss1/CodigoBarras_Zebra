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
        
        # Variables
        self.current_barcodes = []
        self.preview_images = []
        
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
        
        # DESDE
        ttk.Label(config_frame, text="DESDE:").grid(row=0, column=2, sticky=tk.W, padx=(0, 10))
        self.desde_var = tk.StringVar(value="1")
        desde_entry = ttk.Entry(config_frame, textvariable=self.desde_var, width=10)
        desde_entry.grid(row=0, column=3, sticky=tk.W, padx=(0, 20))
        
        # HASTA
        ttk.Label(config_frame, text="HASTA:").grid(row=0, column=4, sticky=tk.W, padx=(0, 10))
        self.hasta_var = tk.StringVar(value="10")
        hasta_entry = ttk.Entry(config_frame, textvariable=self.hasta_var, width=10)
        hasta_entry.grid(row=0, column=5, sticky=tk.W, padx=(0, 20))
        
        # FORMATO PERSONALIZADO (Nueva fila)
        ttk.Label(config_frame, text="FORMATO NÚMERO:").grid(row=1, column=0, sticky=tk.W, padx=(0, 10), pady=(10, 0))
        self.formato_numero_var = tk.StringVar(value="{}.01")
        formato_numero_entry = ttk.Entry(config_frame, textvariable=self.formato_numero_var, width=15)
        formato_numero_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(0, 20), pady=(10, 0))
        
        # Etiqueta de ayuda
        help_label = ttk.Label(config_frame, text="Ejemplo: {}.01 = 1.01, 2.01... | {} = 1, 2...", 
                              font=("Arial", 8), foreground="gray")
        help_label.grid(row=1, column=2, columnspan=4, sticky=tk.W, pady=(10, 0))
        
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
        
        # === BOTONES DE ACCIÓN ===
        action_frame = ttk.Frame(main_frame)
        action_frame.grid(row=2, column=0, columnspan=2, pady=(0, 10))
        
        # Botón generar preview
        preview_btn = ttk.Button(action_frame, text="Generar Preview", command=self.generate_preview)
        preview_btn.grid(row=0, column=0, padx=(0, 10))
        
        # Botón imprimir
        print_btn = ttk.Button(action_frame, text="Imprimir Códigos", command=self.print_barcodes)
        print_btn.grid(row=0, column=1, padx=(0, 10))
        
        # Botón exportar
        export_btn = ttk.Button(action_frame, text="Exportar Imágenes", command=self.export_images)
        export_btn.grid(row=0, column=3)
        
        # === ÁREA DE PREVIEW ===
        preview_frame = ttk.LabelFrame(main_frame, text="Preview", padding="10")
        preview_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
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
        status_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E))
        status_frame.columnconfigure(0, weight=1)
        
        ttk.Label(status_frame, text="Estado:").grid(row=0, column=0, sticky=tk.W)
        self.status_label = ttk.Label(status_frame, textvariable=self.status_var, foreground="blue")
        self.status_label.grid(row=0, column=1, sticky=tk.W, padx=(10, 0))
        
        # Cambiar configuración de la barra de progreso
        self.progress = ttk.Progressbar(status_frame, mode='determinate', maximum=100)
        self.progress.grid(row=0, column=2, sticky=tk.E, padx=(10, 0))
        
        # Configurar grid weights para responsive
        main_frame.rowconfigure(3, weight=1)
    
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
            desde = int(self.desde_var.get())
            hasta = int(self.hasta_var.get())
            
            if desde > hasta:
                messagebox.showerror("Error", "El valor 'DESDE' no puede ser mayor que 'HASTA'")
                return False
            
            if hasta - desde > 1000:
                result = messagebox.askyesno("Confirmación", 
                                           f"Generará {hasta - desde + 1} códigos. ¿Continuar?")
                if not result:
                    return False
            
            # Validar formato personalizado
            formato_numero = self.formato_numero_var.get().strip()
            if formato_numero and '{}' not in formato_numero:
                messagebox.showerror("Error", "El formato personalizado debe contener '{}' donde irá el número\nEjemplo: {}.01")
                return False
            
            return True
            
        except ValueError:
            messagebox.showerror("Error", "Los campos 'DESDE' y 'HASTA' deben ser números enteros")
            return False
    
    def generate_preview(self):
        """Genera preview de los códigos de barras"""
        if not self.validate_inputs():
            return
        
        def generate_async():
            try:
                self.progress['value'] = 0  # Inicializar progreso
                self.update_status("Generando preview...")
                
                desde = int(self.desde_var.get())
                hasta = int(self.hasta_var.get())
                formato = self.formato_var.get()
                formato_numero = self.formato_numero_var.get().strip()
                
                # Generar códigos de barras con formato personalizado usando el método original
                self.current_barcodes = self.barcode_generator.generate_range(
                    formato, desde, hasta, formato_numero if formato_numero else None
                )
                
                # Simular progreso para el usuario
                total_steps = len(self.current_barcodes)
                for i in range(total_steps):
                    self.progress['value'] = ((i + 1) / total_steps) * 100
                    self.root.update_idletasks()
                
                # Actualizar preview en el hilo principal
                self.root.after(0, self.update_preview)
                
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", 
                                                               f"Error generando preview: {str(e)}"))
            finally:
                # Reiniciar barra de progreso a 0 después de un breve retraso
                self.root.after(1500, lambda: self.progress.configure(value=0))
        
        # Ejecutar en hilo separado
        threading.Thread(target=generate_async, daemon=True).start()
    
    def update_preview(self):
        """Actualiza el canvas de preview con los códigos generados"""
        try:
            # Limpiar canvas
            self.preview_canvas.delete("all")
            self.preview_images = []
            
            if not self.current_barcodes:
                return
            
            # Configuración del layout
            margin = 10
            cols = 3  # Códigos por fila
            x_offset = margin
            y_offset = margin
            max_width = 0
            row_height = 0
            
            for i, barcode_data in enumerate(self.current_barcodes):
                # Redimensionar imagen para preview
                image = barcode_data['image']
                preview_width = 200
                aspect_ratio = image.height / image.width
                preview_height = int(preview_width * aspect_ratio)
                
                preview_image = image.resize((preview_width, preview_height), Image.Resampling.LANCZOS)
                
                # Convertir a PhotoImage para tkinter
                photo = ImageTk.PhotoImage(preview_image)
                self.preview_images.append(photo)  # Mantener referencia
                
                # Calcular posición
                col = i % cols
                row = i // cols
                
                if col == 0:
                    x_offset = margin
                    if row > 0:
                        y_offset += row_height + margin
                    row_height = preview_height + 30  # Espacio para texto
                
                # Dibujar imagen
                self.preview_canvas.create_image(x_offset, y_offset, anchor="nw", image=photo)
                
                # Dibujar texto con el valor
                text_x = x_offset + preview_width // 2
                text_y = y_offset + preview_height + 15
                self.preview_canvas.create_text(text_x, text_y, text=barcode_data['value'], 
                                              font=("Arial", 10), fill="black")
                
                x_offset += preview_width + margin
                max_width = max(max_width, x_offset)
            
            # Configurar scroll region
            final_height = y_offset + row_height + margin
            self.preview_canvas.configure(scrollregion=(0, 0, max_width, final_height))
            
            self.update_status(f"Preview generado: {len(self.current_barcodes)} códigos")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error actualizando preview: {str(e)}")
    
    def print_barcodes(self):
        """Imprime los códigos de barras generados"""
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
                    
                    success = self.zebra_printer.print_barcode(
                        barcode_data['value'], 
                        self.formato_var.get(),
                        copies=1,
                        use_image_fallback=True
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
                    filename = os.path.join(directory, f"barcode_{barcode_data['value']}.png")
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
    
    def run(self):
        """Inicia la aplicación"""
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            self.root.quit()

if __name__ == "__main__":
    app = MainWindow()
    app.run()