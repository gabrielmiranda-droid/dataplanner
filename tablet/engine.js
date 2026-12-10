/* Consultas locais sobre a mesma visão exportada do SQLite. Sem rede. */
function createDataPlanner(data) {
  const rows = data.rows.map(values => Object.fromEntries(data.columns.map((c,i)=>[c,values[i]])));
  const fields = {hotel:'hotel',canal:'canal_reserva',quarto:'tipo_quarto',status:'status_reserva'};
  const sum = (rs,k) => rs.reduce((s,r)=>s+Number(r[k]||0),0);
  const avg = (rs,k) => {const v=rs.filter(r=>r[k]!=null);return v.length?sum(v,k)/v.length:null};
  function filtered(p) {return rows.filter(r=>Object.entries(fields).every(([k,c])=>!p.get(k)||(p.get(k)==='__NULL__'?r[c]==null:r[c]===p.get(k)))&&(!p.get('inicio')||r.data_reserva>=p.get('inicio'))&&(!p.get('fim')||r.data_reserva<=p.get('fim')));}
  function stats(rs) {const done=rs.filter(r=>r.status_reserva==='Concluída');return {reservas:rs.length,canceladas:rs.length?sum(rs,'cancelamento'):null,concluidas:rs.length?done.length:null,receita:sum(done,'receita_total_rs'),ticket:avg(done,'receita_total_rs'),servicos:sum(done,'receita_servicos_rs'),noites:sum(done,'qtd_noites'),margem:avg(done,'margem_estadia_pct'),ocupacao:avg(done,'taxa_ocupacao_hotel_pct'),taxa:rs.length?100*sum(rs,'cancelamento')/rs.length:null};}
  function group(rs,key,order) {const groups=new Map();for(const r of rs){const v=key==='mes'?r.data_reserva.slice(0,7):r[key];if(!groups.has(v))groups.set(v,[]);groups.get(v).push(r);}return [...groups].map(([v,g])=>({nome:v??'Não informado',...stats(g)})).sort((a,b)=>order==='nome'?(a.nome<b.nome?-1:a.nome>b.nome?1:0):b[order]-a[order]);}
  function csv(p) {const cell=v=>'"'+String(v??'').replaceAll('"','""')+'"';return '\ufeff'+[data.columns,...filtered(p).map(r=>data.columns.map(c=>r[c]))].map(r=>r.map(cell).join(',')).join('\r\n');}
  function get(url) {
    const u=new URL(url,'https://dataplanner.local'),p=u.searchParams;
    switch(u.pathname) {
      case '/api/opcoes': return Object.fromEntries(Object.entries(fields).map(([k,c])=>[k,[...new Set(rows.map(r=>r[c]))].sort((a,b)=>a==null?-1:b==null?1:a<b?-1:a>b?1:0).map(valor=>({valor}))]));
      case '/api/painel': {const rs=filtered(p);return {kpis:stats(rs),hoteis:group(rs,'hotel','receita'),canais:group(rs,'canal_reserva','concluidas'),quartos:group(rs,'tipo_quarto','concluidas'),cidades:group(rs,'cidade','reservas'),meses:group(rs,'mes','nome'),status:group(rs,'status_reserva','reservas')};}
      case '/api/modelos': return data.models;
      case '/api/reservas': {const q=(p.get('busca')||'').trim().replace(/[.*+?^${}()|[\]\\]/g,'\\$&').replaceAll('%','.*').replaceAll('_','.');const rs=filtered(p).filter(r=>new RegExp(q,'i').test(r.reserva_id));const page=Math.max(1,Number(p.get('pagina'))||1);return {total:rs.length,linhas:rs.slice((page-1)*20,page*20)};}
      case '/api/reserva': return rows.filter(r=>r.reserva_id===p.get('id'));
      case '/api/cenario': {const alvo=Number(p.get('alvo')??7.8274111675);if(!Number.isFinite(alvo)||alvo<0||alvo>100)throw Error('Parâmetros inválidos');const rs=rows.filter(r=>r.canal_reserva===(p.get('canal')||'Booking')),n=rs.length,c=sum(rs,'cancelamento');return {observadas:c,estimadas:n*alvo/100,diferenca:c-n*alvo/100,volume:n,alvo_pct:alvo,acao:n<30?'Amostra pequena: ampliar observação':100*c/n>7.8274111675?'Investigar cancelamentos e políticas do canal':'Monitorar desempenho e manter avaliação comercial'};}
      default: throw Error('Consulta não encontrada');
    }
  }
  return {get,csv};
}
if(typeof module!=='undefined')module.exports={createDataPlanner};
