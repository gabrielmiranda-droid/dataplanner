"""DataPlanner | servidor local, somente leitura. Python 3.10+; sem dependências externas."""
from pathlib import Path
from contextlib import closing
import sqlite3,json,csv,io,webbrowser,threading,sys
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from urllib.parse import urlparse,parse_qs
from algoritmos import cenario,arvore_decisao
ROOT=Path(__file__).resolve().parent;DB=ROOT/'dados'/'dataplanner.sqlite';OUT=ROOT/'resultados'
def query(sql,args=()):
    with closing(sqlite3.connect(DB.as_uri()+'?mode=ro',uri=True)) as con:
        con.row_factory=sqlite3.Row
        return [dict(r) for r in con.execute(sql,args)]
def filters(p):
    cond=[];args=[]
    for k,c in [('hotel','hotel'),('canal','canal_reserva'),('quarto','tipo_quarto'),('status','status_reserva')]:
        v=p.get(k,[''])[0]
        if v=='__NULL__':cond.append(c+' IS NULL')
        elif v:cond.append(c+'=?');args.append(v)
    for k,op in [('inicio','>='),('fim','<=')]:
        v=p.get(k,[''])[0]
        if v:cond.append('data_reserva'+op+'?');args.append(v)
    return (' WHERE '+' AND '.join(cond) if cond else ''),args
BASE="COUNT(*) reservas, SUM(cancelamento) canceladas, SUM(status_reserva='Concluída') concluidas, COALESCE(SUM(CASE WHEN status_reserva='Concluída' THEN receita_total_rs END),0) receita, AVG(CASE WHEN status_reserva='Concluída' THEN receita_total_rs END) ticket, COALESCE(SUM(CASE WHEN status_reserva='Concluída' THEN receita_servicos_rs END),0) servicos, COALESCE(SUM(CASE WHEN status_reserva='Concluída' THEN qtd_noites END),0) noites, AVG(CASE WHEN status_reserva='Concluída' THEN margem_estadia_pct END) margem, AVG(CASE WHEN status_reserva='Concluída' THEN taxa_ocupacao_hotel_pct END) ocupacao, 100.0*AVG(cancelamento) taxa"
def dashboard(p):
    w,a=filters(p);k=query('SELECT '+BASE+' FROM vw_reservas'+w,a)[0];
    def group(c,order):return query('SELECT COALESCE('+c+",'Não informado') nome, "+BASE+' FROM vw_reservas'+w+' GROUP BY '+c+' ORDER BY '+order,a)
    return {'kpis':k,'hoteis':group('hotel','receita DESC'),'canais':group('canal_reserva','concluidas DESC'),'quartos':group('tipo_quarto','concluidas DESC'),'cidades':group('cidade','reservas DESC'),'meses':group('substr(data_reserva,1,7)','nome'),'status':group('status_reserva','reservas DESC')}
def options():
    return {k:query(f'SELECT DISTINCT {c} valor FROM vw_reservas ORDER BY {c}') for k,c in [('hotel','hotel'),('canal','canal_reserva'),('quarto','tipo_quarto'),('status','status_reserva')]}
def get_models():
    def read(n):
        with (OUT/n).open(encoding='utf-8') as f:return list(csv.DictReader(f))
    return {'meta':json.loads((OUT/'modelos.json').read_text(encoding='utf-8')),'classificacao':read('classificacao.csv'),'perfis':read('perfis.csv'),'teste':read('previsao_teste.csv'),'projecao':read('projecao_historica.csv'),'algoritmos':json.loads((OUT/'algoritmos.json').read_text(encoding='utf-8'))}
class Handler(BaseHTTPRequestHandler):
    def send(self,data,ctype='application/json; charset=utf-8',status=200):
        if not isinstance(data,bytes):data=json.dumps(data,ensure_ascii=False,allow_nan=False).encode()
        self.send_response(status);self.send_header('Content-Type',ctype);self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
    def do_GET(self):
        u=urlparse(self.path);p=parse_qs(u.query)
        try:
            if u.path=='/':self.send((ROOT/'index.html').read_bytes(),'text/html; charset=utf-8')
            elif u.path=='/api/opcoes':self.send(options())
            elif u.path=='/api/painel':self.send(dashboard(p))
            elif u.path=='/api/modelos':self.send(get_models())
            elif u.path=='/api/reservas':
                w,a=filters(p);search=p.get('busca',[''])[0].strip();
                if search:w+=(' AND ' if w else ' WHERE ')+'reserva_id LIKE ?';a.append('%'+search+'%')
                page=max(1,int(p.get('pagina',['1'])[0]));n=query('SELECT COUNT(*) n FROM vw_reservas'+w,a)[0]['n'];rows=query('SELECT reserva_id,data_reserva,hotel,canal_reserva,tipo_quarto,status_reserva,receita_total_rs FROM vw_reservas'+w+' ORDER BY reserva_id LIMIT 20 OFFSET ?',a+[20*(page-1)]);self.send({'total':n,'linhas':rows})
            elif u.path=='/api/reserva':self.send(query('SELECT * FROM vw_reservas WHERE reserva_id=?',[p.get('id',[''])[0]]))
            elif u.path=='/api/cenario':
                canal=p.get('canal',['Booking'])[0];alvo=float(p.get('alvo',['7.8274111675'])[0]);n=query('SELECT COUNT(*) n,COALESCE(SUM(cancelamento),0) c FROM vw_reservas WHERE canal_reserva=?',[canal])[0];result=cenario(n['n'],n['c'],alvo);result['acao']=arvore_decisao(n['n'],100*n['c']/n['n'] if n['n'] else 0,7.8274111675);self.send(result)
            elif u.path=='/api/exportar':
                w,a=filters(p);rows=query('SELECT * FROM vw_reservas'+w+' ORDER BY reserva_id',a);f=io.StringIO();cols=list(query('SELECT * FROM vw_reservas LIMIT 1')[0]);writer=csv.DictWriter(f,fieldnames=cols);writer.writeheader();writer.writerows(rows);b=f.getvalue().encode('utf-8-sig');self.send_response(200);self.send_header('Content-Type','text/csv; charset=utf-8');self.send_header('Content-Disposition','attachment; filename="reservas_filtradas.csv"');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
            else:self.send({'erro':'Não encontrado'},status=404)
        except (ValueError,TypeError,OverflowError):self.send({'erro':'Parâmetros inválidos'},status=400)
        except Exception as e:print(type(e).__name__,e,file=sys.stderr);self.send({'erro':'Erro interno'},status=500)
if __name__=='__main__':
    if not DB.exists():raise SystemExit('Banco ausente. Extraia todos os arquivos do ZIP.')
    port=int(sys.argv[1]) if len(sys.argv)>1 else 8000;url=f'http://127.0.0.1:{port}';server=ThreadingHTTPServer(('127.0.0.1',port),Handler);print('DataPlanner em '+url+' — Ctrl+C para encerrar.',flush=True)
    if '--no-browser' not in sys.argv:threading.Timer(.5,lambda:webbrowser.open(url)).start()
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
