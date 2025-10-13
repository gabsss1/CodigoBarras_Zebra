"""
Módulo para leer archivos Excel con datos de personas y códigos de barras
Maneja la lectura de columnas APELLIDOS Y NOMBRES, solicitud, grau
"""
import pandas as pd
import os
from typing import List, Dict, Tuple, Optional

class ExcelReader:
    """Clase para leer y procesar archivos Excel con datos de códigos de barras"""
    
    def __init__(self):
        self.data = None
        self.file_path = None
        self.total_rows = 0
        
    def load_excel_flexible(self, file_path: str, sheet_name: str = None) -> bool:
        """
        Carga un archivo Excel sin validar columnas específicas (más flexible)
        
        Args:
            file_path (str): Ruta al archivo Excel
            sheet_name (str, optional): Nombre de la hoja. Si es None, usa la primera
            
        Returns:
            bool: True si se cargó exitosamente
        """
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"No se encontró el archivo: {file_path}")
            
            # Leer Excel
            if sheet_name:
                self.data = pd.read_excel(file_path, sheet_name=sheet_name)
            else:
                self.data = pd.read_excel(file_path)
            
            # Limpiar datos básicos (remover filas completamente vacías)
            self.data = self.data.dropna(how='all')
            
            # Filtrar columnas Unnamed que estén vacías
            columns_to_keep = []
            for col in self.data.columns:
                if col.startswith('Unnamed:'):
                    # Solo mantener si la columna tiene datos útiles
                    if not self.data[col].isna().all() and (self.data[col] != '').any():
                        columns_to_keep.append(col)
                else:
                    columns_to_keep.append(col)
            
            self.data = self.data[columns_to_keep]
            
            # Convertir todo a string para evitar problemas de tipos
            for col in self.data.columns:
                self.data[col] = self.data[col].astype(str).str.strip()
                self.data[col] = self.data[col].replace('nan', '')
            
            self.file_path = file_path
            self.total_rows = len(self.data)
            
            print(f"DEBUG: Excel cargado exitosamente. {self.total_rows} filas encontradas.")
            print(f"DEBUG: Columnas disponibles: {list(self.data.columns)}")
            
            return True
            
        except Exception as e:
            print(f"ERROR cargando Excel: {str(e)}")
            self.data = None
            self.file_path = None
            self.total_rows = 0
            return False

    def load_excel(self, file_path: str, sheet_name: str = None) -> bool:
        """
        Carga un archivo Excel sin requerir columnas específicas
        
        Args:
            file_path (str): Ruta al archivo Excel
            sheet_name (str, optional): Nombre de la hoja. Si es None, usa la primera
            
        Returns:
            bool: True si se cargó exitosamente
        """
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"No se encontró el archivo: {file_path}")
            
            # Leer Excel
            if sheet_name:
                self.data = pd.read_excel(file_path, sheet_name=sheet_name)
            else:
                self.data = pd.read_excel(file_path)
            
            # Verificar que hay datos
            if self.data.empty:
                raise ValueError("El archivo Excel está vacío")
            
            # Limpiar nombres de columnas (quitar espacios extra)
            self.data.columns = self.data.columns.astype(str).str.strip()
            
            self.file_path = file_path
            self.total_rows = len(self.data)
            
            print(f"DEBUG: Excel cargado exitosamente. {self.total_rows} filas encontradas.")
            print(f"DEBUG: Columnas disponibles: {list(self.data.columns)}")
            
            return True
            
        except Exception as e:
            print(f"ERROR cargando Excel: {str(e)}")
            self.data = None
            self.file_path = None
            self.total_rows = 0
            return False
    
    def load_excel_with_header_row(self, file_path: str, sheet_name: str = None, header_row: int = 0) -> bool:
        """
        Carga un archivo Excel especificando la fila que contiene los encabezados de columna
        
        Args:
            file_path (str): Ruta al archivo Excel
            sheet_name (str, optional): Nombre de la hoja. Si es None, usa la primera
            header_row (int): Fila que contiene los encabezados (0-indexed)
            
        Returns:
            bool: True si se cargó exitosamente
        """
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"No se encontró el archivo: {file_path}")
            
            print(f"DEBUG: Cargando Excel con encabezados en fila {header_row + 1}")
            
            # Leer Excel con fila de encabezados específica
            if sheet_name:
                self.data = pd.read_excel(file_path, sheet_name=sheet_name, header=header_row)
            else:
                self.data = pd.read_excel(file_path, header=header_row)
            
            # Verificar que hay datos después de la fila de encabezados
            if self.data.empty:
                raise ValueError(f"No hay datos después de la fila de encabezados {header_row + 1}")
            
            # Limpiar datos básicos
            self.data = self.data.dropna(how='all')
            
            # Limpiar nombres de columnas
            self.data.columns = self.data.columns.astype(str).str.strip()
            
            # Filtrar columnas Unnamed vacías
            columns_to_keep = []
            for col in self.data.columns:
                if col.startswith('Unnamed:'):
                    if not self.data[col].isna().all() and (self.data[col] != '').any():
                        columns_to_keep.append(col)
                else:
                    columns_to_keep.append(col)
            
            self.data = self.data[columns_to_keep]
            
            # Guardar información
            self.file_path = file_path
            self.total_rows = len(self.data)
            
            print(f"DEBUG: Excel cargado exitosamente con encabezados de fila {header_row + 1}. {self.total_rows} filas encontradas.")
            print(f"DEBUG: Columnas disponibles: {list(self.data.columns)}")
            
            return True
            
        except Exception as e:
            print(f"ERROR cargando Excel con encabezados: {str(e)}")
            self.data = None
            self.file_path = None
            self.total_rows = 0
            return False
    
    def get_sheets(self, file_path: str) -> List[str]:
        """
        Obtiene la lista de hojas disponibles en el archivo Excel
        
        Args:
            file_path (str): Ruta al archivo Excel
            
        Returns:
            List[str]: Lista de nombres de hojas
        """
        try:
            xl_file = pd.ExcelFile(file_path)
            return xl_file.sheet_names
        except Exception as e:
            print(f"ERROR obteniendo hojas: {str(e)}")
            return []
    
    def get_data_range(self, start_row: int, end_row: int, codigo_col: str = None, nombre_col: str = None) -> List[Dict]:
        """
        Obtiene un rango de datos del Excel con columnas específicas
        
        Args:
            start_row (int): Fila inicial (1-indexed)
            end_row (int): Fila final (1-indexed, inclusivo)
            codigo_col (str): Nombre de la columna que contiene los códigos
            nombre_col (str): Nombre de la columna que contiene los nombres
            
        Returns:
            List[Dict]: Lista de diccionarios con los datos
        """
        if self.data is None:
            return []
        
        try:
            # Convertir a 0-indexed
            start_idx = max(0, start_row - 1)
            end_idx = min(len(self.data), end_row)
            
            # Extraer rango
            range_data = self.data.iloc[start_idx:end_idx]
            
            # Convertir a lista de diccionarios
            result = []
            for idx, row in range_data.iterrows():
                row_data = {
                    'row_number': idx + 1,  # 1-indexed para mostrar al usuario
                }
                
                # Usar columnas especificadas o por defecto
                if codigo_col and codigo_col in self.data.columns:
                    row_data['codigo'] = str(row[codigo_col]).strip() if pd.notna(row[codigo_col]) else ''
                else:
                    row_data['codigo'] = ''
                
                if nombre_col and nombre_col in self.data.columns:
                    row_data['nombre_completo'] = str(row[nombre_col]).strip() if pd.notna(row[nombre_col]) else ''
                else:
                    row_data['nombre_completo'] = ''
                
                # Agregar todas las columnas para el preview
                for col in self.data.columns:
                    safe_col_name = col.replace(' ', '_').replace('.', '_')
                    row_data[safe_col_name] = str(row[col]).strip() if pd.notna(row[col]) else ''
                
                result.append(row_data)
            
            return result
            
        except Exception as e:
            print(f"ERROR obteniendo rango: {str(e)}")
            return []
    
    def get_preview_data(self, max_rows: int = 10) -> List[Dict]:
        """
        Obtiene los primeros registros para preview
        
        Args:
            max_rows (int): Máximo número de filas a mostrar
            
        Returns:
            List[Dict]: Lista con datos de preview
        """
        return self.get_data_range(1, min(max_rows, self.total_rows))
    
    def get_total_rows(self) -> int:
        """Retorna el total de filas válidas en el Excel"""
        return self.total_rows
    
    def is_loaded(self) -> bool:
        """Verifica si hay un Excel cargado"""
        return self.data is not None
    
    def get_columns(self) -> List[str]:
        """Obtiene la lista de columnas disponibles"""
        if self.data is None:
            return []
        return list(self.data.columns)
    
    def validate_range(self, start_row: int, end_row: int) -> Tuple[bool, str]:
        """
        Valida si un rango es válido
        
        Args:
            start_row (int): Fila inicial
            end_row (int): Fila final
            
        Returns:
            Tuple[bool, str]: (Es válido, mensaje de error si aplica)
        """
        if not self.is_loaded():
            return False, "No hay un archivo Excel cargado"
        
        if start_row < 1:
            return False, "La fila inicial debe ser mayor a 0"
        
        if end_row < start_row:
            return False, "La fila final debe ser mayor o igual a la inicial"
        
        if start_row > self.total_rows:
            return False, f"La fila inicial ({start_row}) excede el total de filas ({self.total_rows})"
        
        if end_row > self.total_rows:
            return False, f"La fila final ({end_row}) excede el total de filas ({self.total_rows})"
        
        return True, ""
    
    def get_file_info(self) -> Dict:
        """
        Obtiene información del archivo cargado
        
        Returns:
            Dict: Información del archivo
        """
        if not self.is_loaded():
            return {}
        
        return {
            'file_path': self.file_path,
            'total_rows': self.total_rows,
            'columns': self.get_columns(),
            'file_name': os.path.basename(self.file_path) if self.file_path else None
        }
    
    def search_by_name(self, search_term: str) -> List[Dict]:
        """
        Busca registros por nombre
        
        Args:
            search_term (str): Término de búsqueda
            
        Returns:
            List[Dict]: Registros que coinciden
        """
        if not self.is_loaded() or not search_term.strip():
            return []
        
        try:
            # Filtrar por nombre (case insensitive)
            mask = self.data['APELLIDOS Y NOMBRES'].str.contains(
                search_term.strip(), 
                case=False, 
                na=False
            )
            
            filtered_data = self.data[mask]
            
            # Convertir a formato estándar
            result = []
            for idx, row in filtered_data.iterrows():
                row_data = {
                    'row_number': idx + 1,
                    'nombre_completo': str(row['APELLIDOS Y NOMBRES']).strip(),
                    'codigo': str(row['grau']).strip(),
                    'solicitud': str(row.get('solicitud', '')).strip() if 'solicitud' in row else '',
                }
                result.append(row_data)
            
            return result
            
        except Exception as e:
            print(f"ERROR en búsqueda: {str(e)}")
            return []