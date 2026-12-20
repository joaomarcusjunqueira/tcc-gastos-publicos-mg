"""Reconstrução atualizada do acervo funcional. Execute com internet.
Não substitui a extração histórica de 05/09/2026. Sem imputação de falhas de rede.
"""
import argparse, datetime as dt, hashlib, json, re, time, unicodedata, shutil
from decimal import Decimal
from pathlib import Path
import numpy as np, pandas as pd, requests
from scipy.cluster.hierarchy import linkage, cut_tree, dendrogram
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score, calinski_harabasz_score, davies_bouldin_score, adjusted_rand_score
import matplotlib, scipy, sklearn
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

API='https://apidatalake.tesouro.gov.br/ords/siconfi/tt/dca'
MUN='https://servicodados.ibge.gov.br/api/v1/localidades/estados/31/municipios'
IBGE='https://ftp.ibge.gov.br/'
DIR23=IBGE+'Informacoes_Gerais_e_Referencia/Relacao_da_Populacao_dos_Municipios_para_publicacao_no_DOU_em_2023/'
POP={2023:[DIR23+'POP_TCU_2023_Municipios_POP2022_Malha2023.ods',DIR23+'POP_DOU_2023_Municipios_POP2022_Malha2023.ods'],2024:[IBGE+'Estimativas_de_Populacao/Estimativas_2024/'+x+'.ods' for x in ('POP2024_20241230','POP2024_20241101','estimativa_dou_2024')],2025:[IBGE+'Estimativas_de_Populacao/Estimativas_2025/'+x+'.ods' for x in ('POP2025_20260828','POP2025_20260113','POP2025_20251031','estimativa_dou_2025')]}
EX={2023:'3170701 3162906',2024:'3119203 3135076 3157807 3112059 3158201 3164001 3126307',2025:'3100609 3112406 3112901 3117405'}
REF={2023:(851,666,185,.110,57.601,3.093,12.660),2024:(846,684,162,.102,59.084,2.842,13.603),2025:(849,690,159,.154,74.378,2.644,19.553)}
FUN=[f'{i:02}' for i in range(1,29)]; USE=[x for x in FUN if x not in ('01','07')]

def norm(x): return ' '.join(unicodedata.normalize('NFKD',str(x)).encode('ascii','ignore').decode().lower().split())
def digits(x):
    s=str(x).strip(); s=re.sub(r'\.0+$','',s)
    return s if s.isdigit() else ''
def integer(x):
    s=str(x).strip().replace(' ','').replace('\u00a0',''); s=re.sub(r'\.0+$','',s); s=s.replace('.','').replace(',','')
    if not s.isdigit(): raise ValueError(f'População inválida: {x}')
    return int(s)
def atomic(p,b):
    p.parent.mkdir(parents=True,exist_ok=True); t=p.with_suffix(p.suffix+'.tmp'); t.write_bytes(b); t.replace(p)
def dump(p,x): atomic(p,json.dumps(x,ensure_ascii=False,indent=2,default=str).encode())
def session():
    s=requests.Session(); s.headers['User-Agent']='TCC-UFLA-reconstrucao/1.0'; s.mount('https://',HTTPAdapter(max_retries=Retry(total=4,backoff_factor=2,status_forcelist=[429,500,502,503,504],respect_retry_after_header=True))); return s
def get(s,u,**kwargs):
    r=s.get(u,timeout=(15,90),**kwargs); r.raise_for_status(); return r

def fetch_dca(s,ano,codigo,p):
    if p.exists(): return json.loads(p.read_text(encoding='utf-8'))['items']
    items=[]; offset=0; pages=[]
    while True:
        r=get(s,API,params={'an_exercicio':ano,'id_ente':codigo,'no_anexo':'DCA-Anexo I-E','offset':offset}); j=r.json(); batch=j['items']; items.extend(batch); pages.append({'url':r.url,'count':len(batch)}); time.sleep(.25)
        if not j.get('hasMore',False): break
        if not batch: raise ValueError('Paginação vazia com hasMore')
        offset+=len(batch)
    if not items: raise ValueError('Declaração vazia')
    dump(p,{'extraido_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'pages':pages,'items':items}); return items

def parse_pop(p,ids):
    sheets=pd.read_excel(p,sheet_name=None,header=None,engine='odf',dtype=object)
    for sheet in sheets.values():
        for i in range(min(30,len(sheet))):
            h=[norm(x) for x in sheet.iloc[i]]
            pops=[j for j,x in enumerate(h) if 'populacao' in x]
            uf=[j for j,x in enumerate(h) if ('cod' in x or 'codigo' in x) and 'uf' in x]
            mun=[j for j,x in enumerate(h) if ('cod' in x or 'codigo' in x) and 'mun' in x]
            if not pops or not mun: continue
            out={}
            for row in sheet.iloc[i+1:].itertuples(index=False,name=None):
                c=digits(row[mun[0]])
                if len(c)==7: code=c
                elif uf and digits(row[uf[0]]) and c: code=digits(row[uf[0]]).zfill(2)+c.zfill(5)
                else: continue
                if code not in ids: continue
                v=integer(row[pops[0]])
                if code in out and out[code]!=v: raise ValueError(f'População duplicada: {code}')
                out[code]=v
            if set(out)==set(ids) and min(out.values())>0: return pd.Series(out,name='populacao',dtype='int64')
    raise ValueError('Layout IBGE não reconhecido ou cobertura diferente de 853 municípios; conferir arquivo preservado.')

def parse_dca(items):
    liquid=[r for r in items if norm(r.get('coluna'))=='despesas liquidadas']
    if not liquid: raise ValueError('Sem despesas liquidadas')
    # O campo conta contém o código funcional; cod_conta é frequentemente TotalDespesas.
    vals={}; totals=[]; subs=[]
    for r in liquid:
        name=str(r.get('conta','')).strip(); label=norm(name); roll=norm(r.get('rotulo',''))
        v=Decimal(str(r['valor']))
        if not v.is_finite(): raise ValueError('Valor não finito')
        if 'despesas exceto intra' in label or 'despesa exceto intra' in label: totals.append(v); continue
        m=re.match(r'^(\d{2})\s*[-–—]\s*',name)
        if m and m[1] in FUN:
            if 'intra' in roll and 'exceto' not in roll: continue
            k=m[1]
            if k in vals and vals[k]!=v: raise ValueError('Duplicidade funcional divergente '+k)
            vals[k]=v
        sub=re.match(r'^(\d{2})\.(\d{3})\s*[-–—]',name)
        if sub: subs.append({'funcao':sub[1],'subfuncao':sub[2],'valor':str(v),'rotulo':r.get('rotulo')})
    if not vals or len(set(totals))!=1: raise ValueError('Funções ou total exceto intra não identificados inequivocamente')
    total=totals[0]
    if abs(sum(vals.values())-total)>Decimal('0.01'): raise ValueError('Somatório das funções não concilia com total exceto intra')
    if any(v<0 for v in vals.values()): raise ValueError('Função negativa: requer revisão')
    return {k:float(vals[k]) if k in vals else (np.nan if k=='01' else 0.) for k in FUN},float(total),subs

def cluster(ano,pc,saida,ref24):
    n,a,b,si,ch,db,salto=REF[ano]; x=pc[USE].to_numpy(float)
    assert len(x)==n and np.isfinite(x).all() and (x>=0).all()
    y=StandardScaler().fit_transform(np.log1p(x)); z=linkage(y,method='ward',metric='euclidean'); labs=cut_tree(z,n_clusters=2).ravel(); gr=np.where(labs==np.argmax(np.bincount(labs)),'A','B'); cut=float((z[-1,2]+z[-2,2])/2)
    diag=[]
    for k in range(2,9):
        l=cut_tree(z,n_clusters=k).ravel(); diag.append(dict(k=k,silhueta=silhouette_score(y,l),calinski_harabasz=calinski_harabasz_score(y,l),davies_bouldin=davies_bouldin_score(y,l),salto_fusao=float(z[-k+1,2]-z[-k,2]) if k>2 else float(z[-1,2]-z[-2,2])))
    d=diag[0]; obtained=[int(sum(gr=='A')),int(sum(gr=='B')),d['silhueta'],d['calinski_harabasz'],d['davies_bouldin'],d['salto_fusao']]; expected=[a,b,si,ch,db,salto]; match=all(abs(v-r)<.00050001 for v,r in zip(obtained,expected)); ari=None; pop_match=None; total_maxdiff=None
    out=pc[['codigo_ibge','populacao','total_pc']].copy(); out['grupo']=gr
    if ano==2024 and ref24 is not None:
        comp=out.merge(ref24,on='codigo_ibge',validate='one_to_one'); ari=float(adjusted_rand_score(comp.grupo,comp.grupo_ref)); pop_match=int((comp.populacao==comp.pop_ref).sum()); total_maxdiff=float((comp.total_pc-comp.total_ref).abs().max()); match=match and len(comp)==n and (comp.grupo==comp.grupo_ref).all() and pop_match==n and total_maxdiff<0.0000011
    dump(saida/f'validacao_{ano}.json',{'referencia':expected,'obtido':obtained,'ordem':['A','B','silhueta','CH','DB','salto'],'compatibilidade_indicadores_e_referencia_disponivel':bool(match),'ARI_2024':ari,'populacoes_iguais_2024':pop_match,'diferenca_maxima_total_pc_2024':total_maxdiff,'corte':cut,'nota':'Compatibilidade numérica não prova identidade da hierarquia histórica.'}); pd.DataFrame(diag).to_csv(saida/f'diagnosticos_{ano}.csv',index=False); out.to_csv(saida/f'grupos_{ano}.csv',index=False); np.save(saida/f'linkage_{ano}.npy',z)
    colors={'A':'#35699C','B':'#B07829'}; groups={i:{gr[i]} for i in range(n)}
    for j,r in enumerate(z): groups[n+j]=groups[int(r[0])]|groups[int(r[1])]
    fig,ax=plt.subplots(figsize=(10,5.4)); dendrogram(z,no_labels=True,link_color_func=lambda i:colors[next(iter(groups[i]))] if len(groups[i])==1 else '#444444',ax=ax); ax.axhline(cut,ls='--',color='#444444'); ax.set(xlabel=f'Municípios (n = {n}; folhas sem rótulos individuais)',ylabel='Altura de fusão (Ward)',title=f'{ano} — reconstrução atualizada' + (' (indicadores compatíveis)' if match else ' (diverge da referência)')); ax.legend(handles=[Line2D([0],[0],color=colors[g],label=f'Grupo {g} (n = {sum(gr==g)})') for g in ['A','B']]+[Line2D([0],[0],color='#444444',ls='--',label='Corte k = 2')],frameon=False); fig.tight_layout()
    for ext in ['png','svg']: fig.savefig(saida/f'dendrograma_{ano}.{ext}',dpi=300,bbox_inches='tight')
    plt.close(fig); return match

def run(root,refpath=None):
    root=Path(root); raw=root/'01_dados_brutos'; treated=root/'02_dados_tratados'; output=root/'03_resultados'; docs=root/'04_documentacao'
    for p in [raw,treated,output,docs]: p.mkdir(parents=True,exist_ok=True)
    dump(docs/'versoes.json',{'numpy':np.__version__,'pandas':pd.__version__,'scipy':scipy.__version__,'sklearn':sklearn.__version__,'matplotlib':matplotlib.__version__}); s=session(); mf=raw/'municipios_MG.json'
    if not mf.exists(): atomic(mf,get(s,MUN).content)
    municipalities={str(x['id']):x['nome'] for x in json.loads(mf.read_text())}; assert len(municipalities)==853 and all(x.startswith('31') for x in municipalities)
    ref24=None
    if refpath and Path(refpath).exists():
        d=pd.read_csv(refpath,sep=';',decimal=',',dtype={'Cod.IBGE':str}); ref24=d.rename(columns={'Cod.IBGE':'codigo_ibge','Grupo_Ward_k2':'grupo_ref','População_IBGE':'pop_ref','Total_exceto_intra_per_capita':'total_ref'})[['codigo_ibge','grupo_ref','pop_ref','total_ref']]; ref24.to_csv(docs/'referencia_2024.csv',index=False)
    statuses={}
    for ano in REF:
        try:
            candidates=[]
            for url in POP[ano]:
                p=raw/url.split('/')[-1]
                try:
                    if not p.exists(): atomic(p,get(s,url).content)
                    pop=parse_pop(p,municipalities)
                    score=None if ano!=2024 or ref24 is None else int((ref24.codigo_ibge.map(pop)==ref24.pop_ref).sum()); candidates.append((url,pop,score)); print('IBGE',ano,p.name,'concordância 2024:',score,flush=True)
                except Exception as e: print('IBGE falha:',url,str(e),flush=True)
            if not candidates: raise ValueError('Nenhuma base populacional legível')
            chosen=max(candidates,key=lambda q:q[2]) if ano==2024 and ref24 is not None else candidates[0]
            pop=chosen[1]; dump(docs/f'populacao_{ano}.json',{'escolhida':chosen[0],'criterio':'Maior concordância com referência 2024' if ano==2024 and ref24 is not None else 'Primeira versão preferencial disponível; identidade histórica não comprovada','candidatas':[(u,sc) for u,_,sc in candidates]}); pop.rename_axis('codigo_ibge').to_csv(treated/f'populacao_{ano}.csv')
            rows=[]; subs=[]; errors=[]
            for i,(code,name) in enumerate(sorted(municipalities.items()),1):
                try:
                    items=fetch_dca(s,ano,code,raw/'DCA'/str(ano)/(code+'.json'))
                    if code in EX[ano].split(): continue
                    f,total,sr=parse_dca(items); rows.append(dict(codigo_ibge=code,municipio=name,populacao=int(pop[code]),total_exceto_intra=total,**f)); subs.extend(dict(codigo_ibge=code,**r) for r in sr)
                except Exception as e: errors.append({'codigo_ibge':code,'excluido_historico':code in EX[ano].split(),'erro':str(e)})
                if i%50==0: print(ano,i,'/ 853; falhas:',len(errors),flush=True)
            dump(docs/f'falhas_{ano}.json',errors)
            if any(not e['excluido_historico'] for e in errors) or len(rows)!=REF[ano][0]: raise ValueError('Cobertura ou conciliação incompleta; nenhuma árvore emitida neste ano')
            df=pd.DataFrame(rows); df.to_csv(treated/f'funcional_reais_{ano}.csv',index=False); pd.DataFrame(subs).to_csv(treated/f'subfuncoes_brutas_liquidadas_{ano}.csv',index=False); pc=df.copy(); pc[FUN]=df[FUN].div(df.populacao,axis=0); pc['total_pc']=df.total_exceto_intra/df.populacao; pc.to_csv(treated/f'matriz_{ano}.csv',index=False); pc[FUN+['total_pc']].describe().T.to_csv(output/f'descritivas_{ano}.csv'); statuses[ano]={'status':'reconstruido','indicadores_compativeis':cluster(ano,pc,output,ref24)}
        except Exception as e: statuses[ano]={'status':'pendente','erro':str(e)}; print(ano,str(e),flush=True)
        dump(docs/'status.json',statuses)
    manifest=[]
    for p in sorted(root.rglob('*')):
        if p.is_file() and p.name!='manifesto.json': manifest.append({'arquivo':str(p.relative_to(root)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size})
    dump(docs/'manifesto.json',manifest); print(json.dumps(statuses,ensure_ascii=False,indent=2)); return statuses

if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--saida',default='ACERVO_TCC_RECONSTRUIDO'); ap.add_argument('--referencia-2024'); args=ap.parse_args(); run(args.saida,args.referencia_2024)
