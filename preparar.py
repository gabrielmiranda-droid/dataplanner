from pathlib import Path
import pandas as pd, sqlite3
ROOT=Path(__file__).resolve().parent; DATA=ROOT/'dados'
def build():
 d=pd.read_excel(DATA/'resultado_limpeza_hoteis_35_campos.xlsx',sheet_name='Dados_limpos'); assert d.shape==(9850,35) and d.reserva_id.is_unique
 for c in ['data_reserva','data_checkin','data_checkout']: d[c]=pd.to_datetime(d[c],format='%d/%m/%Y').dt.strftime('%Y-%m-%d')
 assert (pd.to_datetime(d.data_checkout)-pd.to_datetime(d.data_checkin)).dt.days.eq(d.qtd_noites).all()
 d.to_csv(DATA/'hoteis_dados_limpos_sql.csv',index=False,encoding='utf-8-sig')
 path=DATA/'dataplanner.sqlite'; tmp=path.with_suffix('.tmp');tmp.unlink(missing_ok=True);con=sqlite3.connect(tmp);con.execute('PRAGMA foreign_keys=ON')
 dims={'hoteis':('hotel_id','hotel',['hotel','cidade','uf','categoria_hotel']),'quartos':('quarto_id','tipo_quarto',['tipo_quarto']),'canais':('canal_id','canal_reserva',['canal_reserva']),'tipos_hospede':('hospede_tipo_id','tipo_hospede',['tipo_hospede']),'motivos_viagem':('motivo_id','motivo_viagem',['motivo_viagem'])}
 schema=[];mapping={};joins=[];r=d.copy()
 for table,(key,natural,cols) in dims.items():
  vals=d[cols].dropna().drop_duplicates().sort_values(natural).reset_index(drop=True);assert vals[natural].is_unique;vals.insert(0,key,range(1,len(vals)+1));ddl=f'CREATE TABLE {table} ({key} INTEGER PRIMARY KEY, '+', '.join(c+' TEXT NOT NULL'+(' UNIQUE' if c==natural else '') for c in cols)+');';schema.append(ddl);con.execute(ddl);vals.to_sql(table,con,if_exists='append',index=False);r[key]=r[natural].map(vals.set_index(natural)[key]);r=r.drop(columns=cols);joins.append(f'LEFT JOIN {table} ON r.{key}={table}.{key}');mapping.update({c:f'{table}.{c}' for c in cols})
 types=[]
 for c in r.columns:
  if c=='reserva_id':t='TEXT PRIMARY KEY NOT NULL'
  elif c in [v[0] for v in dims.values()]:t='INTEGER REFERENCES '+next(k for k,v in dims.items() if v[0]==c)+'('+c+')'+(' NOT NULL' if r[c].notna().all() else '')
  elif c in ['cancelamento','no_show','upgrade_quarto']:t=f'INTEGER NOT NULL CHECK ({c} IN (0,1))'
  elif c in ['qtd_hospedes','qtd_noites']:t=f'INTEGER NOT NULL CHECK ({c}>0)'
  else:t=('TEXT' if r[c].dtype=='object' else 'INTEGER' if pd.api.types.is_integer_dtype(r[c]) else 'REAL')+(' NOT NULL' if r[c].notna().all() else '')
  types.append(c+' '+t)
 ddl='CREATE TABLE reservas ('+',\n '.join(types)+", CHECK(data_reserva<=data_checkin AND data_checkin<data_checkout), CHECK(cancelamento=(status_reserva='Cancelada')), CHECK(no_show=(status_reserva='No-show')));";schema.append(ddl);con.execute(ddl);r.to_sql('reservas',con,if_exists='append',index=False)
 for c in ['hotel_id','canal_id','data_reserva','status_reserva']:
  ddl=f'CREATE INDEX idx_reservas_{c} ON reservas({c});';con.execute(ddl);schema.append(ddl)
 ddl='CREATE VIEW vw_reservas AS SELECT '+', '.join(mapping.get(c,'r.'+c)+' AS '+c for c in d.columns)+' FROM reservas r '+' '.join(joins)+';';con.execute(ddl);schema.append(ddl)
 assert con.execute('PRAGMA integrity_check').fetchone()[0]=='ok';assert not con.execute('PRAGMA foreign_key_check').fetchall(); reconstructed=pd.read_sql_query('SELECT * FROM vw_reservas ORDER BY reserva_id',con);pd.testing.assert_frame_equal(d.sort_values('reserva_id').reset_index(drop=True),reconstructed,check_dtype=False,check_exact=False,rtol=1e-10);con.close();tmp.replace(path);(ROOT/'schema.sql').write_text('\n\n'.join(schema),encoding='utf-8');print('Banco validado: 9.850 reservas, 35 campos reconstruídos, 5 dimensões.')
 return d
if __name__=='__main__':build()
