# Formato Personalizado de Números

## 📋 **Nueva Funcionalidad: Campo "FORMATO NÚMERO"**

El nuevo campo "FORMATO NÚMERO" te permite personalizar cómo se muestran los números en los códigos de barras, agregando sufijos, prefijos o formatos específicos.

### 🎯 **Cómo Usar:**

#### **Ejemplos de Formato:**

1. **Formato con sufijo decimal:**
   - Campo: `{}.01`
   - Resultado: 1.01, 2.01, 3.01, etc.

2. **Formato con sufijo texto:**
   - Campo: `{}-AB`
   - Resultado: 1-AB, 2-AB, 3-AB, etc.

3. **Formato con prefijo:**
   - Campo: `PRD{}`
   - Resultado: PRD1, PRD2, PRD3, etc.

4. **Formato con prefijo y sufijo:**
   - Campo: `ITEM{}.v1`
   - Resultado: ITEM1.v1, ITEM2.v1, ITEM3.v1, etc.

5. **Formato con ceros:**
   - Campo: `{:04d}`
   - Resultado: 0001, 0002, 0003, etc.

### ⚡ **Instrucciones Paso a Paso:**

1. **Configura los campos básicos:**
   - FORMATO: Selecciona el tipo de código (CODE128, etc.)
   - DESDE: Número inicial (ej: 1)
   - HASTA: Número final (ej: 10)

2. **Configura el formato personalizado:**
   - FORMATO NÚMERO: Ingresa tu patrón usando `{}`
   - Ejemplo: `{}.01` para números con sufijo .01

3. **Genera el preview:**
   - Click "Generar Preview" para ver cómo quedarán

4. **Imprime:**
   - Configura tu impresora Zebra
   - Click "Imprimir Códigos"

### 📝 **Reglas del Formato:**

- **Obligatorio:** El formato debe contener `{}` donde irá el número
- **Válido:** `{}.01`, `PROD{}`, `{}-2024`, etc.
- **Inválido:** `1.01`, `PROD`, `ABC` (sin `{}`)

### 🔄 **Casos de Uso Comunes:**

| Necesidad | Formato | Resultado (1-3) |
|-----------|---------|-----------------|
| Versión de producto | `{}.01` | 1.01, 2.01, 3.01 |
| Código de lote | `LOTE{}` | LOTE1, LOTE2, LOTE3 |
| Año actual | `{}-2024` | 1-2024, 2-2024, 3-2024 |
| Departamento | `DEP{}.AB` | DEP1.AB, DEP2.AB, DEP3.AB |
| Con ceros | `{:03d}` | 001, 002, 003 |

### 🛠️ **Solución de Problemas:**

- **Error "debe contener '{}'"**: Asegúrate de incluir `{}` en tu formato
- **Códigos muy largos**: Los códigos muy largos pueden no caber en la etiqueta
- **Caracteres especiales**: Algunos caracteres pueden no ser compatibles con ciertos tipos de códigos

### 📖 **Ejemplo Práctico:**

Si necesitas etiquetas para productos versión 1.01:
1. DESDE: 1
2. HASTA: 100
3. FORMATO NÚMERO: `{}.01`
4. Resultado: 1.01, 2.01, 3.01... 100.01

¡Ahora puedes crear códigos de barras con el formato exacto que necesitas!