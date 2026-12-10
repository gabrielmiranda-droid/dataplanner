"""Compara o motor JavaScript do tablet com as consultas SQLite originais."""
import json, subprocess, math, unittest
from urllib.parse import parse_qs, urlencode
from pathlib import Path
from app import query, dashboard, options, get_models
from algoritmos import cenario
ROOT=Path(__file__).resolve().parent

class TabletParity(unittest.TestCase):
 def test_sqlite_parity(self):
  rows=query('SELECT * FROM vw_reservas ORDER BY reserva_id'); cols=list(rows[0])
  cases=[{}, {'hotel':'Hotel Curitiba Centro'}, {'hotel':'Hotel Atlântico Rio'}, {'quarto':'__NULL__'}, {'canal':'__NULL__'}, {'hotel':'Inexistente'}, {'inicio':'2030-01-01'}, {'inicio':'2026-01-01','fim':'2026-03-31'}, {'status':'Cancelada'}, {'status':'Confirmada'}, {'hotel':'Hotel Curitiba Centro','canal':'Booking','quarto':'Standard'}]
  urls=['/api/painel?'+urlencode(p) for p in cases]+['/api/opcoes','/api/modelos','/api/reservas?pagina=2','/api/reservas?busca=RES-0000001','/api/reserva?id=RES-0000001','/api/cenario?canal=Booking&alvo=7.83']
  data={'columns':cols,'rows':[[r[c] for c in cols] for r in rows],'models':get_models()}
  script="const fs=require('fs'),{createDataPlanner}=require('./tablet/engine.js');const x=JSON.parse(fs.readFileSync(0,'utf8'));const db=createDataPlanner(x.data);console.log(JSON.stringify({results:x.urls.map(u=>db.get(u)),csv:db.csv(new URLSearchParams('hotel=Hotel+Curitiba+Centro'))}));"
  result=json.loads(subprocess.check_output(['node','-e',script],input=json.dumps({'data':data,'urls':urls}).encode(),cwd=ROOT))
  def compare(a,b):
   if isinstance(a,dict):
    self.assertEqual(set(a),set(b))
    for k in a:compare(a[k],b[k])
   elif isinstance(a,list):
    self.assertEqual(len(a),len(b))
    if a and isinstance(a[0],dict) and 'nome' in a[0]:a=sorted(a,key=lambda x:x['nome']);b=sorted(b,key=lambda x:x['nome'])
    for x,y in zip(a,b):compare(x,y)
   elif isinstance(a,(float,int)) and not isinstance(a,bool):self.assertTrue(math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-8),(a,b))
   else:self.assertEqual(a,b)
  for i,p in enumerate(cases):compare(dashboard(parse_qs(urlencode(p))),result['results'][i])
  rest=result['results'][len(cases):];compare(options(),rest[0]);compare(get_models(),rest[1]);self.assertEqual(rest[2]['total'],9850);self.assertEqual(rest[2]['linhas'][0]['reserva_id'],rows[20]['reserva_id']);self.assertEqual(rest[3]['total'],1);compare([rows[0]],rest[4]);self.assertAlmostEqual(rest[5]['diferenca'],48.3261)
  import csv,io
  exported=list(csv.DictReader(io.StringIO(result['csv'].lstrip('\ufeff'))));self.assertEqual(len(exported),938);self.assertEqual(len(exported[0]),35)

if __name__=='__main__':unittest.main(verbosity=2)
