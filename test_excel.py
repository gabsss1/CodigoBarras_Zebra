"""
Script para crear un archivo Excel de prueba
"""
import pandas as pd

# Crear datos de prueba con diferentes estructuras de columnas
data = {
    'ID': [1, 2, 3, 4, 5],
    'CODIGO_EMPLEADO': ['EMP001', 'EMP002', 'EMP003', 'EMP004', 'EMP005'],
    'APELLIDOS Y NOMBRES': [
        'García López, Juan Carlos',
        'Martínez Silva, María Fernanda', 
        'Rodríguez Torres, Carlos Alberto',
        'González Pérez, Ana Lucía',
        'Hernández Vásquez, Roberto'
    ],
    'DEPARTAMENTO': ['Ventas', 'Marketing', 'IT', 'Recursos Humanos', 'Finanzas'],
    'CARGO': ['Vendedor', 'Analista', 'Desarrollador', 'Especialista', 'Contador'],
    'TELEFONO': ['987654321', '987654322', '987654323', '987654324', '987654325'],
    'EMAIL': [
        'juan.garcia@empresa.com',
        'maria.martinez@empresa.com', 
        'carlos.rodriguez@empresa.com',
        'ana.gonzalez@empresa.com',
        'roberto.hernandez@empresa.com'
    ]
}

# Crear DataFrame
df = pd.DataFrame(data)

# Guardar en Excel
excel_file = 'test_data.xlsx'
df.to_excel(excel_file, index=False)

print(f"Archivo Excel de prueba creado: {excel_file}")
print("Columnas disponibles:")
for i, col in enumerate(df.columns, 1):
    print(f"  {i}. {col}")

print(f"\nTotal de filas: {len(df)}")