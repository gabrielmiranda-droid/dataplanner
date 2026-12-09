from pathlib import Path
import json,numpy as np,pandas as pd
from sklearn.model_selection import train_test_split,StratifiedKFold,cross_val_score
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler,OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.dummy import DummyClassifier
from sklearn.metrics import roc_auc_score,average_precision_score,precision_score,recall_score,f1_score,confusion_matrix,accuracy_score
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from threadpoolctl import threadpool_limits
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'resultados';DATA=ROOT/'dados'
NUM=['qtd_hospedes','qtd_noites','tarifa_diaria_rs','desconto_pct','antecedencia_reserva_dias'];CAT=['hotel','tipo_quarto','canal_reserva','tipo_hospede','motivo_viagem']
def supervisionado(d):
 X=d[NUM+CAT];y=d.cancelamento.astype(int);a,b,c,e=train_test_split(X,y,test_size=.2,random_state=42,stratify=y)
 pre=ColumnTransformer([('num',make_pipeline(SimpleImputer(strategy='median'),StandardScaler()),NUM),('cat',make_pipeline(SimpleImputer(strategy='most_frequent'),OneHotEncoder(handle_unknown='ignore')),CAT)])
 models={'Referência majoritária':DummyClassifier(strategy='most_frequent'),'Regressão logística':LogisticRegression(class_weight='balanced',random_state=42,max_iter=1000),'Random Forest':RandomForestClassifier(n_estimators=100,min_samples_leaf=10,class_weight='balanced',random_state=42,n_jobs=2)}
 rows=[];cv=StratifiedKFold(5,shuffle=True,random_state=42)
 for nome,m in models.items():
  pipe=make_pipeline(pre,m);scores=cross_val_score(pipe,a,c,cv=cv,scoring='roc_auc');pipe.fit(a,c);p=pipe.predict_proba(b)[:,1];pred=pipe.predict(b);tn,fp,fn,tp=confusion_matrix(e,pred,labels=[0,1]).ravel();rows.append(dict(modelo=nome,auc_cv=float(scores.mean()),auc_teste=roc_auc_score(e,p),ap=average_precision_score(e,p),acuracia=accuracy_score(e,pred),precisao=precision_score(e,pred,zero_division=0),recall=recall_score(e,pred),f1=f1_score(e,pred),tn=int(tn),fp=int(fp),fn=int(fn),tp=int(tp)))
 result=pd.DataFrame(rows);result.to_csv(OUT/'classificacao.csv',index=False);print(result.round(4).to_string(index=False));return result

def historico(d):
 co=d[d.status_reserva.eq('Concluída')].copy();co['servicos_por_noite']=co.receita_servicos_rs/co.qtd_noites;attrs=['qtd_hospedes','qtd_noites','tarifa_diaria_rs','desconto_pct','antecedencia_reserva_dias','servicos_por_noite'];v=pd.DataFrame(SimpleImputer(strategy='median').fit_transform(co[attrs]),columns=attrs);cols=[c for c in attrs if c!='desconto_pct'];v[cols]=np.log1p(v[cols]);z=StandardScaler().fit_transform(v);pca=PCA(random_state=42).fit(z);idx=np.random.default_rng(42).choice(len(z),size=1500,replace=False)
 with threadpool_limits(limits=2):
  ms=[KMeans(n_clusters=k,n_init=10,random_state=42).fit(z) for k in range(2,7)];sil=[silhouette_score(z[idx],m.labels_[idx]) for m in ms];best=ms[int(np.argmax(sil))];co['grupo']=best.labels_+1
 profiles=co.groupby('grupo')[attrs].median();profiles.insert(0,'reservas',co.groupby('grupo').size());profiles.to_csv(OUT/'perfis.csv');co[['reserva_id','grupo']].to_csv(OUT/'grupos.csv',index=False)
 s=d.groupby(pd.to_datetime(d.data_reserva)).size().asfreq('D',fill_value=0).astype(float);train=s.iloc[:-112];val=s.iloc[-112:-28];test=s.iloc[-28:]
 def forecast(name,h,n):
  if name=='Persistência':p=np.repeat(h.iloc[-1],n)
  elif name=='Média 28 dias':p=np.repeat(h.iloc[-28:].mean(),n)
  elif name=='Sazonal semanal':p=np.resize(h.iloc[-7:].to_numpy(),n)
  else:p=ExponentialSmoothing(h,trend='add',damped_trend=True,seasonal='add',seasonal_periods=7,initialization_method='estimated').fit(optimized=True).forecast(n).to_numpy()
  return np.maximum(p,0)
 def metrics(y,p):return {'MAE':float(np.abs(y-p).mean()),'RMSE':float(np.sqrt(np.mean((y-p)**2)))}
 names=['Persistência','Média 28 dias','Sazonal semanal','Holt-Winters semanal'];rows=[]
 for start in range(0,84,28):
  h=pd.concat([train,val.iloc[:start]]);f=val.iloc[start:start+28]
  for name in names:rows.append({'modelo':name,'janela':start//28+1,**metrics(f,forecast(name,h,28))})
 vr=pd.DataFrame(rows);vr.to_csv(OUT/'validacao_temporal.csv',index=False);win=vr.groupby('modelo').MAE.mean().idxmin();h=pd.concat([train,val]);p=forecast(win,h,28);ref=forecast('Sazonal semanal',h,28);pd.DataFrame({'data':test.index.strftime('%Y-%m-%d'),'real':test.values,'previsto':p,'referencia':ref}).to_csv(OUT/'previsao_teste.csv',index=False)
 future=pd.date_range(s.index[-1]+pd.Timedelta(days=1),periods=28);pd.DataFrame({'data':future.strftime('%Y-%m-%d'),'previsto':forecast(win,s,28)}).to_csv(OUT/'projecao_historica.csv',index=False)
 meta={'agrupamento':{'k':best.n_clusters,'silhueta':float(max(sil)),'pca_2d':float(pca.explained_variance_ratio_[:2].sum())},'temporal':{'modelo':win,'dias':len(s),'treino':len(train),'validacao':len(val),'teste':len(test),'fim_base':str(s.index[-1].date()),'modelo_teste':metrics(test,p),'referencia':metrics(test,ref)}};(OUT/'modelos.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8');print(meta)
if __name__=='__main__':
 d=pd.read_csv(DATA/'hoteis_dados_limpos_sql.csv');supervisionado(d);historico(d)
