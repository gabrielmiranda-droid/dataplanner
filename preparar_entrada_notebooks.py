"""Cria entradas de trabalho para os dois notebooks preservados, sem alterar os dados do projeto."""
from pathlib import Path
import shutil,pandas as pd
root=Path(__file__).resolve().parent;n=root/'notebooks';work=n/'dados_tratados';work.mkdir(exist_ok=True)
raw=pd.read_excel(root/'dados/resultado_limpeza_hoteis_35_campos.xlsx',sheet_name='Dados_brutos');raw.to_excel(n/'dados em excel hoteis.xlsx',sheet_name='base_13_rede_hoteis',index=False)
shutil.copy2(root/'dados/hoteis_dados_limpos_sql.csv',work/'hoteis_dados_limpos_sql.csv');print('Entradas preparadas para os notebooks originais.')
