import json
from pathlib import Path
import numpy as np
import pandas as pd
from docx import Document
from scipy.cluster.hierarchy import linkage,cut_tree
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score,silhouette_score,calinski_harabasz_score,davies_bouldin_score
from sklearn.preprocessing import StandardScaler
from reconstruir_finbra_local import fiscal,population,POP,RAW,OUT,EX,FUN,ROOT
from reconstruir_acervo_TCC import USE

DEST=ROOT/'validacao_cientifica'
DEST.mkdir(exist_ok=True)
F=[0,5000,10000,20000,50000,100000,500000,np.inf]

def fit(x):
    z=StandardScaler().fit_transform(np.log1p(x))
    return z,linkage(z,method='ward')

def stats(x):
    return [x.count(),x.mean(),x.median(),x.std(),x.quantile(.25),x.quantile(.75),x.min(),x.max()]

def compare():
    original=Document('TCC_Joao_Marcus_revisao_parcial.docx')
    old=Document('TCC_Joao_Marcus_Junqueira.docx')
    archive={fiscal(p)[0]:p for p in RAW.glob('finbra_*.zip')}
    comparisons=[]
    diagnostics=[]
    reinclude=[]
    sensitivities=[]
    for year in POP:
        df=pd.read_csv(OUT/f'matriz_{year}.csv',dtype={'codigo_ibge':str}).set_index('codigo_ibge')
        history=original.tables[7+year-2023]
        for j,key in enumerate(FUN,1):
            for cell,val in zip(history.rows[j].cells[1:],stats(df[key])):
                txt=cell.text.strip().replace('.','').replace(',','.').replace('−','-')
                try: previous=float(txt)
                except ValueError: previous=np.nan
                comparisons.append([year,key,cell.text,val,previous,abs(val-previous) if pd.notna(previous) else np.nan])
        porte=pd.cut(df.populacao,F)
        df.groupby(porte,observed=True)[['total_pc',*FUN]].agg(['count','mean','median','std','min','max',lambda x:x.quantile(.25),lambda x:x.quantile(.75)]).to_csv(DEST/f'funcoes_por_porte_{year}.csv')
        sub=pd.read_csv(OUT/f'subfuncoes_{year}.csv',dtype={'codigo_ibge':str})
        sub['subfuncao']=sub.conta.str.extract(r'^\d{2}\.(\d{3}) - ')
        sub=sub.dropna(subset=['subfuncao'])
        sub=sub.pivot_table(index='codigo_ibge',columns='subfuncao',values='valor_pc',aggfunc='sum',fill_value=0).reindex(df.index,fill_value=0)
        sub.to_csv(DEST/f'matriz_subfuncional_{year}.csv')
        sub.groupby(porte,observed=True).agg(['count','mean','median','std',lambda x:x.quantile(.25),lambda x:x.quantile(.75),lambda x:x.gt(0).mean()]).to_csv(DEST/f'subfuncoes_por_porte_{year}.csv')
        x=df[USE].to_numpy()
        z,tree=fit(x)
        ref=cut_tree(tree,n_clusters=range(2,9))
        groups=ref[:,0]
        group=pd.read_csv(OUT/f'grupos_{year}.csv',dtype={'codigo_ibge':str}).set_index('codigo_ibge').grupo
        assert set(consistent:=group.unique())=={'A','B'} and len(USE)==26
        summar=sub.groupby(group).agg(['mean','median','std'])
        summar.to_csv(DEST/f'subfuncoes_grupos_{year}.csv')
        gradient=(sub[group=='A'].mean()-sub[group=='B'].mean())/sub.std()
        gradient.rename('diferenca_padronizada').to_csv(DEST/f'contraste_subfuncional_{year}.csv')
        generator=np.random.default_rng(42)
        draws=[]
        for _ in range(100):
            ids=generator.choice(len(df),size=int(.8*len(df)),replace=False)
            _,sample_tree=fit(x[ids])
            samples=cut_tree(sample_tree,n_clusters=range(2,9))
            draws.append([adjusted_rand_score(ref[ids,j],samples[:,j]) for j in range(7)])
        draws=np.array(draws)
        np.savetxt(DEST/f'ari_subamostras_{year}.csv',draws,delimiter=',',header='2,3,4,5,6,7,8',comments='')
        for j,k in enumerate(range(2,9)):
            lab=ref[:,j]
            diagnostics.append([year,k,silhouette_score(z,lab),calinski_harabasz_score(z,lab),davies_bouldin_score(z,lab),tree[-k+1,2]-tree[-k,2],draws[:,j].mean(),np.quantile(draws[:,j],.1)])
        km=KMeans(n_clusters=2,init=np.stack([z[groups==i].mean(0) for i in range(2)]),n_init=1,random_state=42).fit_predict(z)
        z27,t27=fit(df[[f for f in FUN if f!='01']].to_numpy())
        g27=cut_tree(t27,n_clusters=2).ravel()
        sensitivities.append([year,adjusted_rand_score(groups,km),adjusted_rand_score(groups,g27),silhouette_score(z27,g27),calinski_harabasz_score(z27,g27),davies_bouldin_score(z27,g27)])
        _,m=fiscal(archive[year]); pop=population(RAW/POP[year]); extra={}
        for code in EX[year].split():
            rows=m.get(code,[])
            func={name[:2]:float(v)/pop[code][1] for name,v in rows if name[:2].isdigit() and name[2:5]==' - '}
            total=[float(v)/pop[code][1] for name,v in rows if name=="Despesas Exceto Intraorçamentárias"]
            if func and len(total)==1 and min(func.values())>=0:
                extra[code]={**{f:func.get(f,0) for f in USE},'total_pc':total[0]}
        codes=EX[year].split()
        for key,selection in [('conjunta',codes),*((code,[code]) for code in codes)]:
            if any(code not in extra for code in selection):
                reinclude.append([year,key,'declaração insuficiente',len(df),None,None,None,None,None])
                continue
            full=pd.concat([df[USE+['total_pc']],pd.DataFrame.from_dict({c:extra[c] for c in selection},orient='index')]).sort_index()
            zz,tt=fit(full[USE].to_numpy())
            labels=cut_tree(tt,n_clusters=2).ravel()
            common=pd.Series(labels,index=full.index).loc[df.index].to_numpy()
            reinclude.append([year,key,'calculado',len(df),len(full),adjusted_rand_score(groups,common), min(sum(groups!=common),sum(groups==common)),full.total_pc.median(),silhouette_score(zz,labels)])
    cmp=pd.DataFrame(comparisons,columns='exercicio funcao historico-texto reexecucao historico diferenca_absoluta'.split())
    cmp['indicador']=np.tile(['n','media','mediana','dp','q1','q3','minimo','maximo'],len(cmp)//8)
    cmp.to_csv(DEST/'comparacao_descritivas_672_celulas.csv',index=False)
    pd.DataFrame(diagnostics,columns='ano k silhueta ch db salto ari_medio ari_p10'.split()).to_csv(DEST/'diagnosticos_ward.csv',index=False)
    pd.DataFrame(sensitivities,columns='ano ari_kmeans ari_27 silhueta_27 ch_27 db_27'.split()).to_csv(DEST/'sensibilidade_algoritmo_variaveis.csv',index=False)
    pd.DataFrame(reinclude,columns='ano cenario status n_principal n_cenario ari reclassificados mediana_cenario silhueta'.split()).to_csv(DEST/'sensibilidade_reinclusao.csv',index=False)
    print(cmp.groupby('exercicio').diferenca_absoluta.agg(['count','max']))
    print(pd.DataFrame(sensitivities))
    print(pd.DataFrame(reinclude))

if __name__=='__main__':
    compare()
