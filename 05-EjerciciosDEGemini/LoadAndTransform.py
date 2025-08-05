import csv
import time
import pandas as pd
import great_expectations as ge
from pathlib import Path


# Establecer la opción para mostrar todas las columnas
# pd.set_option('display.max_columns', None)
# pd.set_option('display.max_rows', None)

# Leer archivo
script_dir = Path(__file__).resolve().parent
project_root = script_dir.parent
txt_cartera = script_dir / 'Cartera_Ene2024_Al_31Ene.csv'

# Inicio programa
inicio = time.time()

selected_columns = ['Perfil', 'DescPerfil', 'CuentaPadre', 'Saldo', 'Vencido', 'XVencer']
dtype_columns = {
    'Perfil': 'category',
    'DescPerfil': 'category',
    'CuentaPadre': 'string',
    'Saldo': 'float64',
    'Vencido': 'float64',
    'XVencer': 'float64'

}

# Crear el dataframe
df_cartera = pd.read_csv(txt_cartera, usecols=selected_columns, dtype=dtype_columns, low_memory=False)


# convertir pandas df a ge df
ge_df = ge.from_pandas(df_cartera)




# print('Estos son los types:')
# print(df_cartera.dtypes)

print('Este es el unique:')
valores_unicos = df_cartera['CuentaPadre'].unique().tolist()
for valor in valores_unicos:
    print(valor)
print('----------------------------------------------')
df_cartera.info()
# print('Este es el describe:')
# print(df_cartera.describe().T)

fin = time.time()
print(f'El tiempo de ejecución fue:{fin-inicio}')

# df_comb = df_prods.merge(df_vtas, left_on='id', right_on='id_producto', how='left')
# df_comb['Total_Venta'] = df_comb['precio'] * df_comb['cantidad']
# df_comb.to_csv('combi.csv', mode='w')


# print('Este es el DataFrameCombinado')
# print(df_comb)
# print('Estos son los dtypes del df:')
# print(df_comb.dtypes)
# print('Este es el info:')
# df_comb.info()
# print('Este es el describe:')
# print(df_comb.describe())

# print(df_prods.head(10))
# print(df_vtas.head(10))