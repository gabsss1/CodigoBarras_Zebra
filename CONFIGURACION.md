# Configuración de la Aplicación

## Configuración de Impresora Zebra

### Por USB/Windows
1. Instala los drivers de tu impresora Zebra desde el sitio oficial
2. Conecta la impresora por USB
3. En la aplicación, selecciona la impresora de la lista desplegable
4. Prueba la conexión usando el botón "Probar Conexión"

### Por Red/Ethernet
1. Configura la dirección IP de tu impresora Zebra
2. En la aplicación, ingresa la IP en el campo "IP Red"
3. El puerto por defecto es 9100 (puerto estándar Zebra)
4. Prueba la conexión usando el botón "Probar Conexión"

## Formatos de Código de Barras Soportados

- **CODE128**: Formato versátil, alfanumérico
- **CODE39**: Formato clásico, alfanumérico limitado
- **EAN13**: Código de barras de productos (13 dígitos)
- **EAN8**: Código de barras de productos (8 dígitos)
- **UPC_A**: Código de barras UPC (12 dígitos)
- **ITF**: Interleaved 2 of 5 (solo números)

## Uso de la Aplicación

### Pasos básicos:
1. **Seleccionar FORMATO**: Elige el tipo de código de barras
2. **Configurar DESDE**: Número inicial de la secuencia
3. **Configurar HASTA**: Número final de la secuencia
4. **Generar Preview**: Visualiza los códigos antes de imprimir
5. **Configurar Impresora**: Selecciona o configura la impresora
6. **Imprimir**: Envía los códigos a la impresora

### Funciones adicionales:
- **Exportar Imágenes**: Guarda los códigos como archivos PNG
- **Preview con Scroll**: Visualiza múltiples códigos
- **Barra de Progreso**: Monitorea el progreso de impresión

## Resolución de Problemas

### Error: "Impresora no disponible"
- Verifica que la impresora esté encendida y conectada
- Reinstala los drivers de la impresora
- Para impresoras de red, verifica la conectividad IP

### Error: "No se puede generar código de barras"
- Verifica que el formato sea compatible con los valores ingresados
- Para EAN13/EAN8, asegúrate de usar números válidos
- Para ITF, usa solo números pares

### Error: "No se puede conectar por red"
- Verifica la dirección IP de la impresora
- Asegúrate de que el puerto 9100 esté abierto
- Prueba hacer ping a la dirección IP de la impresora

## Configuración Avanzada

### Personalización de ZPL
Para usuarios avanzados, puedes modificar la generación de códigos ZPL en:
`src/printer/zebra_printer.py` - método `generate_zpl_code()`

### Agregando Nuevos Formatos
Para agregar nuevos formatos de códigos de barras:
`src/barcode/generator.py` - diccionario `supported_formats`

## Especificaciones Técnicas

- **Resolución de Impresión**: Depende de la impresora Zebra
- **Formatos de Imagen**: PNG para exportación
- **Protocolo de Comunicación**: ZPL (Zebra Programming Language)
- **Conectividad**: USB, Ethernet, Serial (próximamente)

## Soporte

Para reportar problemas o solicitar nuevas funcionalidades, contacta al desarrollador.