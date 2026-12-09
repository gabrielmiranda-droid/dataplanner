"""Testes reproduzíveis via `python testar.py`, sem dependências externas."""
import json, csv, io, sqlite3, threading, unittest, urllib.request, urllib.parse
from app import Handler,ThreadingHTTPServer,DB,ROOT
from algoritmos import sequencial,binaria,merge_sort,arvore_decisao,grafo_comparacao,bfs,cenario
class Testes(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.s=ThreadingHTTPServer(('127.0.0.1',0),Handler);cls.url='http://127.0.0.1:'+str(cls.s.server_port);threading.Thread(target=cls.s.serve_forever,daemon=True).start()
 @classmethod
 def tearDownClass(cls):cls.s.shutdown();cls.s.server_close()
 def get(self,path,**kwargs):
  return json.loads(urllib.request.urlopen(self.url+path+'?'+urllib.parse.urlencode(kwargs)).read())
 def test_integridade(self):
  with sqlite3.connect(DB) as c:
   self.assertEqual(c.execute('PRAGMA integrity_check').fetchone()[0],'ok');self.assertEqual(c.execute('PRAGMA foreign_key_check').fetchall(),[]);self.assertEqual(len(c.execute('PRAGMA table_info(vw_reservas)').fetchall()),35);self.assertEqual(c.execute('SELECT COUNT(DISTINCT reserva_id) FROM reservas').fetchone()[0],9850)
 def test_indicadores(self):
  r=self.get('/api/painel');k=r['kpis'];self.assertEqual(k['reservas'],9850);self.assertEqual(k['concluidas'],8503);self.assertEqual(k['canceladas'],771);self.assertAlmostEqual(k['receita'],20790837.13,places=2);self.assertAlmostEqual(k['ticket'],2445.117856,places=4);self.assertEqual(r['hoteis'][0]['nome'],'Resort Serra Azul')
 def test_filtros(self):
  k=self.get('/api/painel',hotel='Hotel Curitiba Centro')['kpis'];self.assertEqual(k['reservas'],938);self.assertEqual(self.get('/api/painel',hotel='Inexistente')['kpis']['reservas'],0);self.assertEqual(self.get('/api/painel',quarto='__NULL__')['kpis']['reservas'],126);self.assertEqual(self.get('/api/painel',inicio='2030-01-01')['kpis']['reservas'],0)
 def test_consulta(self):
  r=self.get('/api/reservas',busca='RES-0000001');self.assertEqual(r['total'],1);self.assertEqual(r['linhas'][0]['reserva_id'],'RES-0000001');self.assertEqual(len(self.get('/api/reserva',id='RES-0000001')[0]),35);self.assertEqual(self.get('/api/reservas',pagina=2)['linhas'].__len__(),20)
 def test_exportacao(self):
  u=self.url+'/api/exportar?'+urllib.parse.urlencode({'hotel':'Hotel Curitiba Centro'});b=urllib.request.urlopen(u).read().decode('utf-8-sig');r=list(csv.DictReader(io.StringIO(b)));self.assertEqual(len(r),938);self.assertEqual(len(r[0]),35)
 def test_cenario(self):
  r=self.get('/api/cenario',canal='Booking',alvo=7.8274111675);self.assertEqual(r['volume'],2333);self.assertEqual(r['observadas'],231);self.assertAlmostEqual(r['diferenca'],48.3865,places=3)
  with self.assertRaises(urllib.error.HTTPError) as e:self.get('/api/cenario',canal='Booking',alvo=101)
  self.assertEqual(e.exception.code,400)
 def test_modelos(self):
  r=self.get('/api/modelos');self.assertEqual(r['meta']['agrupamento']['k'],2);self.assertAlmostEqual(float(r['classificacao'][1]['auc_teste']),.513,places=3);self.assertEqual(len(r['teste']),28);self.assertEqual(sum(int(x['reservas']) for x in r['perfis']),8503)
 def test_algoritmos(self):
  x=[('a',1),('b',2),('c',3)];self.assertEqual(sequencial(x,'c'),binaria(x,'c'));self.assertIsNone(binaria(x,'d'));self.assertEqual(merge_sort([3,1,2,1]),[1,1,2,3]);self.assertEqual(bfs({'a':{'b'},'b':{'a','c'},'c':{'b'}},'a')['c'],2);self.assertIn('Investigar',arvore_decisao(100,10,7));self.assertEqual(cenario(100,10,5)['diferenca'],5)
 def test_segurança_sql(self):self.assertEqual(self.get('/api/painel',hotel="' OR 1=1 --")['kpis']['reservas'],0)
 def test_pagina(self):self.assertIn('DataPlanner',urllib.request.urlopen(self.url).read().decode())
if __name__=='__main__':unittest.main(verbosity=2)
