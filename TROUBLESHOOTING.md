# 🛠️ Guía de Solución de Problemas - Impresión

## ❌ **Problema: "No imprime"**

### 🔍 **Pasos de Diagnóstico:**

#### 1. **Verificar Conexión de Impresora**
- ✅ **Impresora encendida** y con papel
- ✅ **Cable USB conectado** o **red configurada**
- ✅ **Impresora visible** en "Dispositivos e Impresoras" de Windows

#### 2. **Usar Herramientas de Diagnóstico en la App**
1. **Abrir la aplicación**: `python main.py`
2. **Seleccionar impresora** en el desplegable
3. **Click "Probar Conexión"** - debe mostrar "✓ Impresora disponible"
4. **Click "Prueba Impresión"** - imprime código "TEST123"

#### 3. **Revisar Mensajes de Debug**
La aplicación ahora muestra mensajes detallados en la consola:
- `DEBUG: Impresora 'NombreImpresora' abierta exitosamente`
- `DEBUG: ZPL Code: ^XA^FO50,50...`
- `DEBUG: Bytes escritos: 123`

### 🔧 **Soluciones Comunes:**

#### **Problema 1: "Impresora no seleccionada"**
- **Causa**: No hay impresora en el desplegable
- **Solución**: 
  1. Click botón "↻" para refrescar
  2. Instalar drivers de la impresora Zebra
  3. Verificar que la impresora esté en "Dispositivos e Impresoras" de Windows

#### **Problema 2: "ZPL no compatible"**
- **Causa**: La impresora no entiende comandos ZPL
- **Solución**: La app automáticamente intentará impresión como imagen
- **Ver en consola**: `DEBUG: ZPL falló, intentando impresión como imagen...`

#### **Problema 3: "Error de conexión de red"**
- **Causa**: IP incorrecta o puerto bloqueado
- **Solución**:
  1. Verificar IP de la impresora (menú de la impresora)
  2. Hacer ping: `ping IP_IMPRESORA`
  3. Verificar puerto 9100 abierto

#### **Problema 4: "Impresora ocupada"**
- **Causa**: Otro proceso usando la impresora
- **Solución**:
  1. Cerrar otros programas de impresión
  2. Reiniciar el spooler: `net stop spooler && net start spooler`
  3. Reiniciar la impresora

### 🖨️ **Tipos de Impresora y Soluciones:**

#### **Impresoras Zebra ZPL (Recomendado)**
- ✅ **Compatibles**: ZT410, ZT420, GK420d, LP2844, etc.
- ✅ **Protocolo**: ZPL nativo
- ✅ **Conexión**: USB o Ethernet

#### **Impresoras Térmicas Genéricas**
- ⚠️ **Limitadas**: Pueden no entender ZPL
- ✅ **Solución**: Impresión como imagen (automática)
- ⚠️ **Calidad**: Puede ser menor

#### **Impresoras de Oficina (Inkjet/Laser)**
- ❌ **No recomendadas**: Para códigos de barras
- ⚠️ **Solo emergencia**: Funciona como imagen
- ❌ **Calidad**: Puede no escanear bien

### 📋 **Checklist de Solución:**

```
□ 1. Impresora encendida y con papel
□ 2. Drivers instalados
□ 3. Impresora visible en Windows
□ 4. Aplicación muestra impresora en lista
□ 5. "Probar Conexión" = ✓ exitoso
□ 6. "Prueba Impresión" = ✓ imprime TEST123
□ 7. Generar preview funciona
□ 8. Mensajes debug visibles en consola
```

### 🚨 **Errores Específicos y Soluciones:**

#### **Error: "Access denied"**
```bash
# Ejecutar como administrador
runas /user:Administrator "python main.py"
```

#### **Error: "Printer not found"**
```bash
# Listar impresoras disponibles
wmic printer list brief
```

#### **Error: "Network timeout"**
- Verificar firewall de Windows
- Probar puerto: `telnet IP_IMPRESORA 9100`

### 📞 **Si Nada Funciona:**

1. **Generar log detallado**:
   ```bash
   python main.py > debug.log 2>&1
   ```

2. **Información a recopilar**:
   - Modelo exacto de impresora
   - Versión de Windows
   - Mensajes de error completos
   - Contenido de `debug.log`

3. **Alternativas**:
   - Usar "Exportar Imágenes" y imprimir manualmente
   - Configurar impresora como "Generic/Text Only"
   - Usar software oficial del fabricante

### ✅ **Verificación Final:**

Si la "Prueba Impresión" funciona pero la impresión normal no:
- El problema está en el formato de los códigos
- Verificar campo "FORMATO NÚMERO"
- Probar con valores simples (1, 2, 3)

¡Con estos pasos deberías poder identificar y resolver el problema de impresión!