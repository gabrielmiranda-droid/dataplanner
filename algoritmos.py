"""Estruturas de dados e cenários aplicados às reservas. Executável sem dependências externas."""
from pathlib import Path
import sqlite3, json, bisect, timeit
from collections import deque, defaultdict
ROOT=Path(__file__).resolve().parent
DB=ROOT/'dados'/'dataplanner.sqlite'

def sequencial(registros, chave):
    for r in registros:
        if r[0]==chave:return r
    return None

def binaria(registros, chave):
    ini,fim=0,len(registros)-1
    while ini<=fim:
        meio=(ini+fim)//2;atual=registros[meio]
        if atual[0]==chave:return atual
        if atual[0]<chave:ini=meio+1
        else:fim=meio-1
    return None

def merge_sort(items,key=lambda x:x):
    if len(items)<=1:return list(items)
    mid=len(items)//2;a,b=merge_sort(items[:mid],key),merge_sort(items[mid:],key);i=j=0;out=[]
    while i<len(a) and j<len(b):
        if key(a[i])<=key(b[j]):out.append(a[i]);i+=1
        else:out.append(b[j]);j+=1
    return out+a[i:]+b[j:]

def arvore_decisao(n,taxa,referencia,limite=30):
    # Regras explícitas para priorizar revisão, não modelo preditivo ou inferência causal.
    if n<limite:return 'Amostra pequena: ampliar observação'
    if taxa>referencia:return 'Investigar cancelamentos e políticas do canal'
    return 'Monitorar desempenho e manter avaliação comercial'

def grafo_comparacao(hoteis):
    # Arestas conectam unidades da mesma categoria OU UF. Não representam rotas físicas.
    g={h[0]:set() for h in hoteis}
    for i,(a,uf,cat) in enumerate(hoteis):
        for b,u,c in hoteis[i+1:]:
            if uf==u or cat==c:g[a].add(b);g[b].add(a)
    return g

def bfs(g,origem):
    if origem not in g:return {}
    dist={origem:0};q=deque([origem])
    while q:
        a=q.popleft()
        for b in sorted(g[a]):
            if b not in dist:dist[b]=dist[a]+1;q.append(b)
    return dist

def cenario(n,canceladas,alvo_pct):
    if not (0<=alvo_pct<=100 and 0<=canceladas<=n):raise ValueError('Parâmetro inválido')
    esperadas=n*alvo_pct/100
    return {'observadas':canceladas,'estimadas':esperadas,'diferenca':canceladas-esperadas,'volume':n,'alvo_pct':alvo_pct}

def demonstrar():
    con=sqlite3.connect(DB);con.execute('PRAGMA foreign_keys=ON')
    rows=con.execute('SELECT reserva_id, hotel, receita_total_rs FROM vw_reservas ORDER BY reserva_id').fetchall(); chave=rows[-1][0];h=dict((r[0],r) for r in rows)
    assert sequencial(rows,chave)==binaria(rows,chave)==h[chave];assert sequencial(rows,'NAO_EXISTE') is None and binaria(rows,'NAO_EXISTE') is None and h.get('NAO_EXISTE') is None
    ranks=con.execute("SELECT hotel, SUM(receita_total_rs) receita FROM vw_reservas WHERE status_reserva='Concluída' GROUP BY hotel").fetchall();sorted_r=merge_sort(ranks,key=lambda r:-r[1]);assert sorted_r==sorted(ranks,key=lambda r:-r[1])
    # Lista de prioridades; fila FIFO; pilha LIFO de histórico.
    fila=deque([r[0] for r in rows[:3]]); assert fila.popleft()==rows[0][0];pilha=[r[0] for r in rows[:3]];assert pilha.pop()==rows[2][0]
    hs=con.execute('SELECT hotel,uf,categoria_hotel FROM hoteis ORDER BY hotel').fetchall();g=grafo_comparacao(hs);dist=bfs(g,hs[0][0]);assert dist[hs[0][0]]==0 and all(a in g[b] for a in g for b in g[a]);
    # CRUD em transação isolada: demonstra alteração sem contaminar a base original.
    con.execute('SAVEPOINT demo');con.execute("INSERT INTO canais(canal_reserva) VALUES ('DEMO_TEMP')");assert con.execute("SELECT COUNT(*) FROM canais WHERE canal_reserva='DEMO_TEMP'").fetchone()[0]==1;con.execute("UPDATE canais SET canal_reserva='DEMO_EDIT' WHERE canal_reserva='DEMO_TEMP'");assert con.execute("SELECT COUNT(*) FROM canais WHERE canal_reserva='DEMO_EDIT'").fetchone()[0]==1;con.execute("DELETE FROM canais WHERE canal_reserva='DEMO_EDIT'");con.execute('ROLLBACK TO demo');con.execute('RELEASE demo');assert con.execute("SELECT COUNT(*) FROM canais WHERE canal_reserva LIKE 'DEMO_%'").fetchone()[0]==0
    n,c=con.execute("SELECT COUNT(*),SUM(cancelamento) FROM vw_reservas WHERE canal_reserva='Booking'").fetchone();total,canc=con.execute('SELECT COUNT(*),SUM(cancelamento) FROM reservas').fetchone();ref=100*canc/total;sim=cenario(n,c,ref)
    tempos=[]
    for size in [100,1000,len(rows)]:
        x=rows[:size]; k=x[-1][0]; mp={r[0]:r for r in x}; funcs={'sequencial':lambda:sequencial(x,k),'binaria':lambda:binaria(x,k),'hash':lambda:mp.get(k)}
        tempos.append({'n':size,**{nome:round(min(timeit.repeat(fn,number=500,repeat=3))*1e6/500,3) for nome,fn in funcs.items()}})
    plano=con.execute("EXPLAIN QUERY PLAN SELECT * FROM reservas WHERE data_reserva BETWEEN '2026-01-01' AND '2026-01-31'").fetchall();con.close()
    result={'ranking_receita':sorted_r,'grafo':{k:sorted(v) for k,v in g.items()},'bfs_origem':hs[0][0],'bfs_distancias':dist,'cenario_booking':sim,'recomendacao':arvore_decisao(n,100*c/n,ref),'tempos_microssegundos':tempos,'plano_sql':plano,'validacao':'Busca, ordenação, lista/fila/pilha, grafo, árvore de regras, CRUD e cenário testados.'};(ROOT/'resultados'/'algoritmos.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False,indent=2));return result
if __name__=='__main__':demonstrar()
