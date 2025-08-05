import pandas as pd

data = {
    'ID': [1,2,3,4],
    'Producto': ['Laptop', 'Raton', 'Teclado', 'Monitor'],
    'Cantidad': [10,50,30,15],
    'PrecioUnitario': [1200.50, 25.00, 75.20, 300.0]
}
df_inventario = pd.DataFrame(data)

# Guardar DataFrame a un csv
df_inventario.to_csv('inventarioPds.csv', index=False)
print("Archivo pandas creado exitosamente")