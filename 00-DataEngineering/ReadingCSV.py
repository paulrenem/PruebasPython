import pandas as pd
from pathlib import Path

script_dir = Path(__file__).resolve().parent
project_root = script_dir.parent
csv_file_path = project_root / 'cartera_exportada_202506_2.csv'

df=pd.read_csv(csv_file_path)
print(df.head(10))