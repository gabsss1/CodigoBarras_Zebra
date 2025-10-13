"""
Ventana de preview interactiva para archivos Excel
Permite al usuario seleccionar columnas y ver preview de datos
"""
import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
from typing import Dict, List, Callable, Optional

class ExcelPreviewWindow:
    """Ventana de preview interactiva para Excel"""
    
    def __init__(self, parent, excel_reader, callback: Callable = None, excel_file_path: str = None):
        self.parent = parent
        self.excel_reader = excel_reader
        self.callback = callback
        self.excel_file_path = excel_file_path
        self.selected_codigo_col = None
        self.selected_nombre_col = None
        
        # Variables para manejo de hojas
        self.available_sheets = []
        self.current_sheet = None
        
        # Variable para fila de encabezados
        self.header_row = 1  # Fila que contiene los nombres de columnas (1-indexed)
        
        # Crear ventana
        self.window = tk.Toplevel(parent)
        self.window.title("Preview Excel - Seleccionar Columnas")
        self.window.geometry("900x700")
        self.window.resizable(True, True)
        
        # Centrar ventana
        self.center_window()
        
        # Configurar UI
        self.setup_ui()
        self.load_preview()
        
        # Hacer modal
        self.window.transient(parent)
        self.window.grab_set()
        
    def center_window(self):
        """Centra la ventana en la pantalla"""
        self.window.update_idletasks()
        x = (self.window.winfo_screenwidth() // 2) - (900 // 2)
        y = (self.window.winfo_screenheight() // 2) - (700 // 2)
        self.window.geometry(f"900x700+{x}+{y}")
    
    def setup_ui(self):
        """Configura la interfaz de usuario"""
        main_frame = ttk.Frame(self.window, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configurar grid weights
        self.window.columnconfigure(0, weight=1)
        self.window.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(4, weight=1)
        
        # === INSTRUCCIONES ===
        instructions_frame = ttk.LabelFrame(main_frame, text="Instrucciones", padding="10")
        instructions_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        instructions_text = "1. Selecciona la hoja de Excel\\n2. Selecciona la columna que contiene los códigos\\n3. Selecciona la columna de nombres (opcional)\\n4. Revisa el preview\\n5. Haz clic en 'Usar Excel'"
        ttk.Label(instructions_frame, text=instructions_text, font=("Arial", 9)).grid(row=0, column=0, sticky=tk.W)
        
        # === SELECTOR DE HOJAS ===
        sheets_frame = ttk.LabelFrame(main_frame, text="Seleccionar Hoja", padding="10")
        sheets_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        sheets_frame.columnconfigure(1, weight=1)
        
        # Selector de hojas
        ttk.Label(sheets_frame, text="Hoja:", font=("Arial", 9, "bold")).grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.sheet_var = tk.StringVar()
        self.sheet_combo = ttk.Combobox(sheets_frame, textvariable=self.sheet_var, 
                                       state="readonly", width=30)
        self.sheet_combo.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 10))
        self.sheet_combo.bind('<<ComboboxSelected>>', self.on_sheet_selected)
        
        # Botón refrescar hojas
        refresh_btn = ttk.Button(sheets_frame, text="🔄 Refrescar", command=self.refresh_sheets)
        refresh_btn.grid(row=0, column=2, padx=(0, 10))
        
        # Info de hojas
        self.sheet_info_var = tk.StringVar()
        ttk.Label(sheets_frame, textvariable=self.sheet_info_var, font=("Arial", 8), 
                 foreground="blue").grid(row=0, column=3, sticky=tk.W)
        
        # === SELECTOR DE FILA DE ENCABEZADOS ===
        header_frame = ttk.LabelFrame(main_frame, text="Fila de Encabezados (Nombres de Columnas)", padding="10")
        header_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        header_frame.columnconfigure(1, weight=1)
        
        # Selector de fila de encabezados
        ttk.Label(header_frame, text="Fila con nombres de columnas:", font=("Arial", 9, "bold")).grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.header_row_var = tk.IntVar(value=1)  # Por defecto fila 1
        header_spinbox = ttk.Spinbox(header_frame, from_=1, to=20, width=5, textvariable=self.header_row_var)
        header_spinbox.grid(row=0, column=1, sticky=tk.W, padx=(0, 10))
        header_spinbox.bind('<Return>', self.on_header_row_changed)
        header_spinbox.bind('<<Increment>>', self.on_header_row_changed)
        header_spinbox.bind('<<Decrement>>', self.on_header_row_changed)
        
        # Botón aplicar cambio de fila
        apply_header_btn = ttk.Button(header_frame, text="Aplicar Fila", command=self.on_header_row_changed)
        apply_header_btn.grid(row=0, column=2, padx=(0, 10))
        
        # Preview de la fila de encabezados seleccionada
        self.header_preview_var = tk.StringVar()
        header_preview_label = ttk.Label(header_frame, textvariable=self.header_preview_var, 
                                        font=("Arial", 8), foreground="green", wraplength=600)
        header_preview_label.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))
        
        # === SELECCION DE COLUMNAS ===
        selection_frame = ttk.LabelFrame(main_frame, text="Seleccion de Columnas", padding="10")
        selection_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        selection_frame.columnconfigure(1, weight=1)
        selection_frame.columnconfigure(3, weight=1)
        
        # Columna de codigos
        ttk.Label(selection_frame, text="Columna CODIGOS:", font=("Arial", 9, "bold")).grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.codigo_col_var = tk.StringVar()
        self.codigo_combo = ttk.Combobox(selection_frame, textvariable=self.codigo_col_var, 
                                       state="readonly", width=20)
        self.codigo_combo.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 20))
        self.codigo_combo.bind('<<ComboboxSelected>>', self.on_column_selected)
        
        # Columna de nombres
        ttk.Label(selection_frame, text="Columna NOMBRES:", font=("Arial", 9, "bold")).grid(row=0, column=2, sticky=tk.W, padx=(0, 10))
        self.nombre_col_var = tk.StringVar()
        self.nombre_combo = ttk.Combobox(selection_frame, textvariable=self.nombre_col_var, 
                                       state="readonly", width=20)
        self.nombre_combo.grid(row=0, column=3, sticky=(tk.W, tk.E))
        self.nombre_combo.bind('<<ComboboxSelected>>', self.on_column_selected)
        
        # Checkbox para incluir nombres en etiquetas
        self.include_names_var = tk.BooleanVar(value=True)
        include_names_check = ttk.Checkbutton(selection_frame, text="Incluir nombres en etiquetas", 
                                            variable=self.include_names_var)
        include_names_check.grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=(10, 0))
        
        # Info de filas seleccionadas
        self.selection_info_var = tk.StringVar(value="")
        selection_info_label = ttk.Label(selection_frame, textvariable=self.selection_info_var, 
                                       font=("Arial", 8), foreground="blue")
        selection_info_label.grid(row=1, column=2, columnspan=2, sticky=tk.W, pady=(10, 0))
        
        # === PREVIEW DE DATOS ===
        preview_frame = ttk.LabelFrame(main_frame, text="Preview de Datos", padding="10")
        preview_frame.grid(row=4, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        preview_frame.columnconfigure(0, weight=1)
        preview_frame.rowconfigure(0, weight=1)
        
        # Treeview para mostrar datos
        tree_frame = ttk.Frame(preview_frame)
        tree_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        tree_frame.columnconfigure(0, weight=1)
        tree_frame.rowconfigure(0, weight=1)
        
        self.tree = ttk.Treeview(tree_frame, show="tree headings", height=15)
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Grid del treeview
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        v_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        h_scrollbar.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        # === BOTONES ===
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=5, column=0, pady=(10, 0))
        
        ttk.Button(button_frame, text="Cancelar", command=self.cancel).grid(row=0, column=0, padx=(0, 10))
        ttk.Button(button_frame, text="Usar Excel", command=self.accept).grid(row=0, column=1)
        
    def load_preview(self):
        """Carga el preview inicial del Excel"""
        # Primero cargar las hojas disponibles si tenemos un archivo
        if self.excel_file_path:
            self.load_sheets()
        
        # Luego cargar el contenido si hay datos cargados
        if self.excel_reader.is_loaded():
            self.load_columns_and_data()
    
    def load_sheets(self):
        """Carga las hojas disponibles del archivo Excel"""
        if not self.excel_file_path:
            return
        
        try:
            self.available_sheets = self.excel_reader.get_sheets(self.excel_file_path)
            
            if self.available_sheets:
                self.sheet_combo['values'] = self.available_sheets
                # Seleccionar la primera hoja por defecto
                self.sheet_var.set(self.available_sheets[0])
                self.current_sheet = self.available_sheets[0]
                
                # Cargar la primera hoja automáticamente
                self.load_selected_sheet()
                
                # Actualizar info
                self.sheet_info_var.set(f"{len(self.available_sheets)} hojas disponibles")
            else:
                self.sheet_info_var.set("No se encontraron hojas")
                
        except Exception as e:
            self.sheet_info_var.set(f"Error: {str(e)}")
            messagebox.showerror("Error", f"Error cargando hojas: {str(e)}")
    
    def load_columns_and_data(self):
        """Carga las columnas y datos una vez que hay una hoja seleccionada"""
        # Obtener columnas disponibles
        columns = self.excel_reader.get_columns()
        
        # Configurar comboboxes
        self.codigo_combo['values'] = columns
        self.nombre_combo['values'] = ['(Ninguno)'] + columns
        
        # Auto-seleccionar columnas si tienen nombres conocidos
        self.auto_select_columns(columns)
        
        # Cargar datos en treeview
        self.update_treeview()
    
    def auto_select_columns(self, columns: List[str]):
        """Auto-selecciona columnas basándose en heurísticas inteligentes pero flexibles"""
        # Buscar columna de códigos - más palabras clave y flexible
        codigo_keywords = [
            'codigo', 'code', 'grau', 'barcode', 'cod', 'id', 'identificador',
            'numero', 'num', 'key', 'clave', 'serie', 'serial', 'ref', 'referencia'
        ]
        
        # Priorizar columnas que contengan estas palabras (cualquier orden)
        codigo_candidates = []
        for col in columns:
            col_lower = col.lower().strip().replace('  ', ' ')
            for keyword in codigo_keywords:
                if keyword in col_lower:
                    codigo_candidates.append((col, keyword))
                    break
        
        # Si encontró candidatos, tomar el primero
        if codigo_candidates:
            self.codigo_col_var.set(codigo_candidates[0][0])
            self.selected_codigo_col = codigo_candidates[0][0]
        else:
            # Si no encuentra nada específico, sugerir la primera columna que no sea "Nº" o similar
            for col in columns:
                if not col.lower().strip() in ['nº', 'no', 'num', 'numero', '#']:
                    self.codigo_col_var.set(col)
                    self.selected_codigo_col = col
                    break
        
        # Buscar columna de nombres - más flexible
        nombre_keywords = [
            'nombre', 'apellido', 'name', 'persona', 'estudiante', 'student',
            'full', 'completo', 'cliente', 'usuario', 'user', 'participante'
        ]
        
        nombre_candidates = []
        for col in columns:
            col_lower = col.lower().strip().replace('  ', ' ')
            for keyword in nombre_keywords:
                if keyword in col_lower:
                    nombre_candidates.append((col, keyword))
                    break
        
        # Si encontró candidatos de nombres, tomar el primero
        if nombre_candidates:
            self.nombre_col_var.set(nombre_candidates[0][0])
            self.selected_nombre_col = nombre_candidates[0][0]
        else:
            # Si no encuentra nombres, dejar en "Ninguno" para que el usuario elija
            self.nombre_col_var.set('(Ninguno)')
            self.selected_nombre_col = None
    
    def on_column_selected(self, event=None):
        """Maneja la seleccion de columnas"""
        self.selected_codigo_col = self.codigo_col_var.get() if self.codigo_col_var.get() else None
        self.selected_nombre_col = self.nombre_col_var.get() if self.nombre_col_var.get() != '(Ninguno)' else None
        
        # Actualizar preview
        self.update_treeview()
        
        # Actualizar info de seleccion
        self.update_selection_info()
    
    def update_selection_info(self):
        """Actualiza la informacion de la seleccion"""
        total_rows = self.excel_reader.get_total_rows()
        
        if self.selected_codigo_col:
            # Contar codigos validos
            preview_data = self.excel_reader.get_data_range(1, total_rows, 
                                                          self.selected_codigo_col, 
                                                          self.selected_nombre_col)
            valid_codes = len([row for row in preview_data if row.get('codigo', '').strip()])
            self.selection_info_var.set(f"Codigos validos encontrados: {valid_codes} de {total_rows}")
        else:
            self.selection_info_var.set("Selecciona una columna de codigos")
    
    def update_treeview(self):
        """Actualiza el treeview mostrando todas las columnas del Excel para facilitar la selección"""
        # Limpiar treeview
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        if not self.excel_reader.is_loaded():
            return
        
        # Obtener todas las columnas del Excel
        excel_columns = self.excel_reader.get_columns()
        data = self.excel_reader.data
        
        if data.empty:
            return
        
        # Configurar columnas del treeview - mostrar todas las columnas del Excel
        display_columns = ['Fila'] + excel_columns
        self.tree['columns'] = display_columns
        
        # Configurar encabezados y anchos
        self.tree.heading('#0', text='', anchor='w')
        self.tree.column('#0', width=0, stretch=False)
        
        for i, col in enumerate(display_columns):
            if col == 'Fila':
                self.tree.heading(col, text='#', anchor='center')
                self.tree.column(col, width=40, stretch=False)
            else:
                # Destacar columnas seleccionadas con color
                if col == self.selected_codigo_col:
                    col_header = f"📊 {col} (CÓDIGOS)"
                elif col == self.selected_nombre_col:
                    col_header = f"👤 {col} (NOMBRES)"
                else:
                    col_header = col
                
                self.tree.heading(col, text=col_header, anchor='w')
                self.tree.column(col, width=150, stretch=True)
        
        # Insertar datos (primeras 20 filas para preview)
        preview_rows = min(20, len(data))
        
        for i in range(preview_rows):
            row = data.iloc[i]
            values = [str(i + 1)]  # Número de fila
            
            # Agregar valores de todas las columnas del Excel
            for col in excel_columns:
                cell_value = row[col]
                # Formatear el valor de la celda
                if pd.isna(cell_value):
                    values.append('')
                else:
                    values.append(str(cell_value).strip())
            
            # Insertar fila en el treeview
            item_id = self.tree.insert('', 'end', values=values)
            
            # Destacar visualmente las filas con códigos numéricos válidos
            if self.selected_codigo_col:
                codigo_value = str(row[self.selected_codigo_col]).strip() if not pd.isna(row[self.selected_codigo_col]) else ''
                if codigo_value:
                    # Validar que el código sea numérico antes de resaltarlo
                    if self.is_valid_numeric_code(codigo_value):
                        self.tree.item(item_id, tags=('valid_code',))
                    else:
                        # Marcar códigos inválidos con color diferente
                        self.tree.item(item_id, tags=('invalid_code',))
        
        # Configurar tags para resaltado visual
        self.tree.tag_configure('valid_code', background='#e8f5e8', foreground='#006400')
        self.tree.tag_configure('invalid_code', background='#ffe6e6', foreground='#cc0000')
    
    def accept(self):
        """Acepta la selección y envía los datos reales al callback"""
        if not self.selected_codigo_col:
            messagebox.showerror("Error", "Debes seleccionar una columna de codigos")
            return
        
        try:
            # Obtener todos los datos del Excel con las columnas seleccionadas
            total_rows = self.excel_reader.get_total_rows()
            
            # Validar que la columna de códigos tenga datos
            test_data = self.excel_reader.get_data_range(1, min(5, total_rows), 
                                                       self.selected_codigo_col, 
                                                       self.selected_nombre_col)
            
            valid_codes = [row for row in test_data if row.get('codigo', '').strip()]
            
            if not valid_codes:
                messagebox.showerror("Error", "La columna seleccionada no contiene códigos válidos")
                return
            
            # Obtener TODOS los datos reales con las columnas seleccionadas
            all_data = self.excel_reader.get_data_range(1, total_rows, 
                                                       self.selected_codigo_col, 
                                                       self.selected_nombre_col)
            
            # Filtrar solo las filas que tienen códigos válidos (solo números)
            valid_data = []
            invalid_codes = []
            
            for row_data in all_data:
                codigo = str(row_data.get('codigo', '')).strip()
                if codigo:  # Solo incluir filas con códigos no vacíos
                    # Validar que el código sea numérico
                    if self.is_valid_numeric_code(codigo):
                        # Asegurarnos de que el formato sea consistente
                        processed_row = {
                            'codigo': codigo,
                            'nombre': row_data.get('nombre_completo', '').strip() if self.selected_nombre_col else '',
                            'row_number': row_data.get('row_number', 0)
                        }
                        valid_data.append(processed_row)
                    else:
                        # Registrar códigos inválidos para mostrar información
                        invalid_codes.append(codigo)
            
            if not valid_data:
                messagebox.showerror("Error", "No se encontraron códigos válidos en el archivo")
                return
            
            # Mostrar información al usuario
            info_message = f"Se encontraron {len(valid_data)} códigos numéricos válidos de {total_rows} filas totales.\n\n"
            info_message += f"Columna de códigos: {self.selected_codigo_col}\n"
            info_message += f"Columna de nombres: {self.selected_nombre_col or 'Ninguna'}"
            
            if invalid_codes:
                # Mostrar algunos ejemplos de códigos inválidos (máximo 5)
                examples = invalid_codes[:5]
                info_message += f"\n\n⚠️  Se excluyeron {len(invalid_codes)} códigos no numéricos"
                info_message += f"\nEjemplos: {', '.join(examples)}"
                if len(invalid_codes) > 5:
                    info_message += f" y {len(invalid_codes) - 5} más..."
            
            messagebox.showinfo("Datos Procesados", info_message)
            
            # Enviar los datos reales al callback
            if self.callback:
                self.callback(valid_data)
            
            self.window.destroy()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error procesando datos: {str(e)}")
            print(f"DEBUG Error en accept(): {e}")  # Para debug
    
    def cancel(self):
        """Cancela la seleccion y cierra la ventana"""
        self.window.destroy()
    
    # === MÉTODOS PARA MANEJO DE HOJAS ===
    
    def on_sheet_selected(self, event=None):
        """Callback cuando se selecciona una hoja diferente"""
        selected_sheet = self.sheet_var.get()
        if selected_sheet and selected_sheet != self.current_sheet:
            self.current_sheet = selected_sheet
            self.load_selected_sheet()
    
    def refresh_sheets(self):
        """Refresca la lista de hojas disponibles"""
        if self.excel_file_path:
            self.load_sheets()
    
    def load_selected_sheet(self):
        """Carga la hoja seleccionada en el ExcelReader"""
        if not self.excel_file_path or not self.current_sheet:
            return
        
        try:
            # Mostrar que está cargando
            self.sheet_info_var.set("Cargando...")
            self.window.update_idletasks()
            
            # Cargar la hoja específica
            success = self.excel_reader.load_excel_flexible(self.excel_file_path, self.current_sheet)
            
            if success:
                # Actualizar la interfaz con los nuevos datos
                self.load_columns_and_data()
                
                # Actualizar info
                total_rows = len(self.excel_reader.data) if self.excel_reader.data is not None else 0
                self.sheet_info_var.set(f"Hoja: {self.current_sheet} ({total_rows} filas)")
                
            else:
                self.sheet_info_var.set(f"Error cargando hoja: {self.current_sheet}")
                messagebox.showerror("Error", f"No se pudo cargar la hoja '{self.current_sheet}'")
                
        except Exception as e:
            self.sheet_info_var.set(f"Error: {str(e)}")
            messagebox.showerror("Error", f"Error cargando hoja: {str(e)}")
            print(f"DEBUG Error cargando hoja: {e}")
    
    def on_header_row_changed(self, event=None):
        """Callback cuando se cambia la fila de encabezados"""
        try:
            new_header_row = self.header_row_var.get()
            
            if new_header_row != self.header_row:
                self.header_row = new_header_row
                
                # Recargar los datos con la nueva fila de encabezados
                if self.excel_reader.is_loaded():
                    self.reload_with_header_row()
                    
        except Exception as e:
            messagebox.showerror("Error", f"Error cambiando fila de encabezados: {str(e)}")
    
    def reload_with_header_row(self):
        """Recarga los datos del Excel usando la fila de encabezados especificada"""
        try:
            if not self.excel_file_path or not self.current_sheet:
                return
            
            # Cargar Excel con la fila de encabezados específica
            success = self.excel_reader.load_excel_with_header_row(
                self.excel_file_path, 
                self.current_sheet, 
                self.header_row - 1  # Convertir a 0-indexed para pandas
            )
            
            if success:
                self.load_columns_and_data()
                self.show_header_preview()
            else:
                messagebox.showerror("Error", f"No se pudo cargar con la fila de encabezados {self.header_row}")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error recargando datos: {str(e)}")
    
    def show_header_preview(self):
        """Muestra un preview de la fila de encabezados seleccionada"""
        try:
            if self.excel_reader.is_loaded():
                columns = self.excel_reader.get_columns()
                preview_text = f"Fila {self.header_row}: " + " | ".join(columns[:8])
                if len(columns) > 8:
                    preview_text += f" | ... (+{len(columns) - 8} más)"
                self.header_preview_var.set(preview_text)
            else:
                self.header_preview_var.set("No hay datos cargados")
        except Exception as e:
            self.header_preview_var.set(f"Error: {str(e)}")
    
    def is_valid_numeric_code(self, code: str) -> bool:
        """
        Valida que un código sea numérico válido para código de barras
        
        Args:
            code (str): El código a validar
            
        Returns:
            bool: True si es un código numérico válido
        """
        if not code or not code.strip():
            return False
        
        code = code.strip()
        
        # Permitir solo números enteros (positivos)
        try:
            # Verificar que sea un número entero
            num = int(float(code))
            # Verificar que el número sea positivo
            if num > 0:
                # Verificar que no tenga caracteres extraños (solo dígitos)
                return code.replace('.', '').replace(',', '').isdigit()
            return False
        except (ValueError, OverflowError):
            return False