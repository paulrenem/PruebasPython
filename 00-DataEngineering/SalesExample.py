import csv

# Ejemplo con listas
data_to_write = [
    ["Fecha", "Producto", "cantidad", "PrecioUnitario"],
    ["01-01-2024", "Pastillas", 5, 1500],
    ["01-02-2025", "Chocolates", 10, 300],
    ["01-03-2025", "Aguas", 30, 100],
    ["05-05-2006", "Boletos", 2, 5500],
]

# Escritura
with open('sales.csv', 'w', newline='') as csvfile:
    writer = csv.writer(csvfile)
    writer.writerows(data_to_write)
print("Archivo sales.csv creado exitosamente")

# Lectura
print("\n--- Lectura de 'sales.csv' (reader) ---")
with open('sales.csv', 'r', encoding='utf-8') as csvfile:
    reader = csv.reader(csvfile)
    for row in reader:
        print(row)

# Ejemplo con diccionarios

data_to_write_dict = [
    {"Fecha": "01-01-2024", "Producto": "Pastillas", "Cantidad": 5, "PrecioUnitario": 1500 },
    {"Fecha": "01-02-2025", "Producto": "Chocolates", "Cantidad": 10, "PrecioUnitario": 300 },
    {"Fecha": "01-03-2025", "Producto": "Aguas", "Cantidad": 30, "PrecioUnitario": 100 },
    {"Fecha": "05-05-2006", "Producto": "Boletos", "Cantidad": 2, "PrecioUnitario": 5 },
]
fieldsnames = ["Fecha", "Producto", "Cantidad", "PrecioUnitario"]

# Escritura
with open('salesdict.csv', 'w', newline='', encoding='utf-8') as csvfiledict:
    writer = csv.DictWriter(csvfiledict, fieldnames=fieldsnames)
    writer.writeheader()
    writer.writerows(data_to_write_dict)
print("Archivo salesdict creado exitosamente")

# Lectura
print("\n--- Lectura de 'salesdict.csv' (reader) ---")
with open('salesdict.csv', 'r', encoding='utf-8') as csvfiledict:
    reader = csv.DictReader(csvfiledict)
    for row in reader:
        print(row)