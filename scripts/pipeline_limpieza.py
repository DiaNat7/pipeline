import pandas as pd
from datetime import datetime

print("Iniciando el pipeline de limpieza y transformación de datos...")

# Cargar los archivos CSV
try:
    df_productos = pd.read_csv('data/raw/productos (1).csv')
    df_clientes = pd.read_csv('data/raw/clientes (1).csv')
    df_empleados = pd.read_csv('data/raw/empleados (1).csv')
    df_proveedores = pd.read_csv('data/raw/proveedores.csv')
    df_ventas = pd.read_csv('data/raw/ventas (2).csv')
    df_sucursales = pd.read_csv('data/raw/sucursales (1).csv')
    print("Archivos cargados correctamente.")
except FileNotFoundError as e:
    print(f"Error al cargar los archivos: {e}")
    exit()

# Eliminar registros duplicados
df_productos = df_productos.drop_duplicates()
df_clientes = df_clientes.drop_duplicates()
df_empleados = df_empleados.drop_duplicates()
df_proveedores = df_proveedores.drop_duplicates()
df_ventas = df_ventas.drop_duplicates()
df_sucursales = df_sucursales.drop_duplicates()

# Normalizar texto en las mayúsculas/minúsculas y corregir espacios
if 'ciudad' in df_clientes.columns:
    df_clientes['ciudad'] = df_clientes['ciudad'].astype(str).str.strip().str.upper()
if 'ciudad' in df_sucursales.columns:
    df_sucursales['ciudad'] = df_sucursales['ciudad'].astype(str).str.strip().str.upper()
if 'categoria' in df_productos.columns:
    df_productos['categoria'] = df_productos['categoria'].astype(str).str.strip().str.upper()

# Unificar formatos de fecha
if 'fecha' in df_ventas.columns:
    df_ventas['fecha'] = pd.to_datetime(df_ventas['fecha'], errors='coerce')
if 'fechaIngreso' in df_empleados.columns:
    df_empleados['fechaIngreso'] = pd.to_datetime(df_empleados['fechaIngreso'], errors='coerce')

# Detectar y tratar valores nulos
df_ventas = df_ventas.dropna(subset=['idCliente', 'idProducto'])

# Columnas Calculadas 
print("Generando columnas calculadas...")

# Métrica 1: Antigüedad del empleado en días
if 'fechaIngreso' in df_empleados.columns:
    hoy = pd.to_datetime(datetime.now())
    df_empleados['antiguedad_dias'] = (hoy - df_empleados['fechaIngreso']).dt.days

# Extraer el precio y costo de los productos y los unimos a las ventas
if 'idProducto' in df_ventas.columns and 'idProducto' in df_productos.columns:
    df_ventas = pd.merge(df_ventas, df_productos[['idProducto', 'precio', 'costo']], on='idProducto', how='left')
    
    # Calcular métricas considerando la cantidad de productos vendidos
    if 'precio' in df_ventas.columns and 'costo' in df_ventas.columns and 'cantidad' in df_ventas.columns:
        df_ventas['total_venta'] = df_ventas['precio'] * df_ventas['cantidad']
        df_ventas['utilidad'] = (df_ventas['precio'] - df_ventas['costo']) * df_ventas['cantidad']

# Exportar los datos limpios a la carpeta 'clean'
print("Exportando archivos limpios a data/clean/ ...")
df_productos.to_csv('data/clean/productos_clean.csv', index=False)
df_clientes.to_csv('data/clean/clientes_clean.csv', index=False)
df_empleados.to_csv('data/clean/empleados_clean.csv', index=False)
df_proveedores.to_csv('data/clean/proveedores_clean.csv', index=False)
df_ventas.to_csv('data/clean/ventas_clean.csv', index=False)
df_sucursales.to_csv('data/clean/sucursales_clean.csv', index=False)

print("Pipeline finalizado con éxito.")