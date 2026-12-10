"""Gera uma apresentação autônoma usando o banco e resultados do projeto."""
from pathlib import Path
import json, hashlib
from app import query, get_models

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'docs'
OUT.mkdir(exist_ok=True)
rows=query('SELECT * FROM vw_reservas ORDER BY reserva_id')
columns=list(rows[0])
payload=json.dumps({'columns':columns,'rows':[[r[c] for c in columns] for r in rows],'models':get_models()},ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('<','\\u003c')
html=(ROOT/'index.html').read_text(encoding='utf-8')
engine=(ROOT/'tablet/engine.js').read_text(encoding='utf-8')
html=html.replace('<script>',f'<script id="dataset" type="application/json">{payload}</script><script>{engine}\nconst localDB=createDataPlanner(JSON.parse(document.getElementById("dataset").textContent));\n',1)
html=html.replace("async function get(url){let r=await fetch(url);if(!r.ok)throw Error((await r.json()).erro||'Falha na consulta');return r.json()}","async function get(url){return localDB.get(url)}")
html=html.replace("$('export').href='/api/exportar?'+p;","if($('export').href.startsWith('blob:'))URL.revokeObjectURL($('export').href);$('export').href=URL.createObjectURL(new Blob([localDB.csv(p)],{type:'text/csv;charset=utf-8'}));$('export').download='reservas_filtradas.csv';")
html=html.replace('</style>','button,a.btn,input,select{min-height:44px}select{max-width:100%}.offline-status{padding:12px 28px;background:#e4f2ec;color:#154e39;font-size:14px}.offline-status a{color:inherit} @media(max-width:600px){.filters label{width:100%}.filters input,.filters select{width:100%;min-width:0}.barrow{grid-template-columns:minmax(95px,1fr) minmax(35px,1fr) auto}nav{position:static}.cards{grid-template-columns:repeat(2,minmax(0,1fr))}} </style>')
html=html.replace('</head>','<meta name="theme-color" content="#0a536d"><link rel="manifest" href="manifest.webmanifest"></head>')
html=html.replace('<nav id="nav">','<div class="offline-status"><span id="offlineState" role="status">Preparando acesso sem internet…</span> · <a href="DataPlanner_Tablet.html" download>Baixar cópia HTML</a></div><nav id="nav">')
html=html.replace('esta interface preserva o banco histórico em modo somente leitura.','a versão tablet consulta uma cópia dos dados exportados do SQLite, no navegador, sem modificar o banco. Os modelos são resultados previamente calculados; não são treinados no tablet.')
extra='''<script>
const offlineState=document.getElementById('offlineState');
if(location.protocol==='file:')offlineState.textContent='Cópia local: dados incluídos, sem internet.';
else if('serviceWorker' in navigator){
 navigator.serviceWorker.register('./sw.js').then(()=>navigator.serviceWorker.ready).then(async()=>{
  const keys=await caches.keys();const key=keys.find(k=>k.startsWith('dataplanner-tablet-'));const cache=key&&await caches.open(key);
  const saved=cache&&await cache.match(new URL('./index.html',location.href).href);
  offlineState.textContent=saved?'Pronto para uso sem internet neste navegador.':'Mantenha esta página aberta; salvamento offline não confirmado.';
 }).catch(()=>offlineState.textContent='Não foi possível salvar offline. Mantenha a página aberta ou use internet.');
}else offlineState.textContent='Dados carregados. Mantenha a página aberta para usar sem internet.';
</script>'''
html=html.replace('</body>',extra+'</body>')
(OUT/'index.html').write_text(html,encoding='utf-8')
(OUT/'DataPlanner_Tablet.html').write_text(html,encoding='utf-8')
version=hashlib.sha256(html.encode()).hexdigest()[:12]
(OUT/'sw.js').write_text('''const CACHE='dataplanner-tablet-VERSION';
const FILES=['./','./index.html','./DataPlanner_Tablet.html','./manifest.webmanifest','./icon.svg'];
self.addEventListener('install',e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('dataplanner-tablet-')&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{if(e.request.method!=='GET'||new URL(e.request.url).origin!==self.location.origin)return;e.respondWith(caches.open(CACHE).then(async c=>{const cached=await c.match(e.request);if(cached)return cached;try{return await fetch(e.request)}catch(err){if(e.request.mode==='navigate')return c.match('./index.html');throw err}}));});
'''.replace('VERSION',version),encoding='utf-8')
(OUT/'manifest.webmanifest').write_text(json.dumps({'name':'DataPlanner — Apresentação','short_name':'DataPlanner','start_url':'./','scope':'./','display':'standalone','background_color':'#f4f7f9','theme_color':'#0a536d','icons':[{'src':'icon.svg','sizes':'any','type':'image/svg+xml','purpose':'any'}]},ensure_ascii=False),encoding='utf-8')
(OUT/'icon.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 192 192"><rect width="192" height="192" rx="36" fill="#0a536d"/><path d="M42 140V90h24v50zm42 0V52h24v88zm42 0V72h24v68z" fill="white"/></svg>',encoding='utf-8')
(OUT/'.nojekyll').touch()
print(f'Tablet: {len(rows)} reservas, {len(html.encode())/1024/1024:.1f} MB, versão {version}')
