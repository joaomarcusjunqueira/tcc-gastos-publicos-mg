"""Reproduz Ward a partir das matrizes per capita originais, sem imputação.
Uso: python reproduzir_dendrogramas_TCC.py PASTA_DADOS PASTA_SAIDA
Entrada: matriz_2023.csv, matriz_2024.csv, matriz_2025.csv (UTF-8,
separador vírgula, decimal ponto, cabeçalho codigo_ibge,02,03,...,28 sem 07).
Opcional: grupos_2023.csv etc., cabeçalho codigo_ibge,grupo (A/B).
Não converte ausência em zero; a matriz deve estar tratada e sem arredondamento.
"""
import argparse, json, sys, hashlib
from pathlib import Path
import numpy as np
import pandas as pd
import scipy, sklearn, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.cluster.hierarchy import linkage, cut_tree, dendrogram
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score, calinski_harabasz_score, davies_bouldin_score, adjusted_rand_score

FUNCOES = [f'{i:02}' for i in range(2,29) if i != 7]
REF = {2023:(851,666,185,.110,57.601,3.093,12.660),
       2024:(846,684,162,.102,59.084,2.842,13.603),
       2025:(849,690,159,.154,74.378,2.644,19.553)}
EXCL = {2023:['3170701','3162906'],2024:['3119203','3135076','3157807','3112059','3158201','3164001','3126307'],2025:['3100609','3112406','3112901','3117405']}

def executar(ano, entrada, saida):
    arq = entrada/f'matriz_{ano}.csv'
    df = pd.read_csv(arq, dtype={'codigo_ibge':str}, float_precision='round_trip')
    n,a,b,si,ch,db,salto = REF[ano]
    if len(df)!=n or df.codigo_ibge.nunique()!=n or not df.codigo_ibge.str.fullmatch(r'31\d{5}').fillna(False).all():
        raise ValueError('Quantidade ou códigos municipais incompatíveis')
    if set(df.codigo_ibge)&set(EXCL[ano]):
        raise ValueError('Município excluído ainda consta na matriz')
    x = df[FUNCOES].apply(pd.to_numeric, errors='raise').to_numpy(dtype=float)
    if not np.isfinite(x).all() or (x<0).any():
        raise ValueError('Valores ausentes, infinitos ou negativos; conferir fonte original')
    # Preserva a ordem original das observações. Não ordena nem arredonda.
    y = StandardScaler().fit_transform(np.log1p(x))
    z = linkage(y, method='ward', metric='euclidean')
    labs = cut_tree(z, n_clusters=2).ravel()
    c = np.bincount(labs)
    grupos = np.where(labs==np.argmax(c),'A','B')
    obt = [float(silhouette_score(y,labs)),float(calinski_harabasz_score(y,labs)),float(davies_bouldin_score(y,labs)),float(z[-1,2]-z[-2,2])]
    diverg = [k for k,v,r in zip(['silhueta','Calinski-Harabasz','Davies-Bouldin','salto'],obt,[si,ch,db,salto]) if abs(v-r)>0.00050001]
    if sorted(c.tolist())!=sorted([a,b]): diverg.append('tamanho dos grupos')
    gfile=entrada/f'grupos_{ano}.csv'
    concordancia=None
    if gfile.exists():
        g=pd.read_csv(gfile,dtype={'codigo_ibge':str})
        if len(g)!=n or g.codigo_ibge.nunique()!=n or set(g.codigo_ibge)!=set(df.codigo_ibge) or not g.grupo.isin(['A','B']).all():
            raise ValueError('Arquivo de grupos de referência incompatível')
        g=g.set_index('codigo_ibge').loc[df.codigo_ibge]
        concordancia=float(adjusted_rand_score(g.grupo,grupos))
        if not np.array_equal(g.grupo.to_numpy(),grupos): diverg.append('classificação municipal')
    rel={'ano':ano,'sha256':hashlib.sha256(arq.read_bytes()).hexdigest(),'n':n,'grupo_A':int(sum(grupos=='A')),'grupo_B':int(sum(grupos=='B')),'silhueta':obt[0],'calinski_harabasz':obt[1],'davies_bouldin':obt[2],'salto_fusao':obt[3],'ARI_referencia':concordancia,'divergencias':diverg,'versoes':{'numpy':np.__version__,'pandas':pd.__version__,'scipy':scipy.__version__,'sklearn':sklearn.__version__,'matplotlib':matplotlib.__version__}}
    (saida/f'validacao_{ano}.json').write_text(json.dumps(rel,ensure_ascii=False,indent=2),encoding='utf-8')
    if diverg: raise ValueError('Divergência com o TCC: '+', '.join(diverg))
    corte=(z[-1,2]+z[-2,2])/2
    # Cores por ramo, conforme a partição, e não pela ordem das folhas.
    cores={'A':'#35699C','B':'#B07829'}
    conjuntos={i:{grupos[i]} for i in range(n)}
    for j,row in enumerate(z): conjuntos[n+j]=conjuntos[int(row[0])]|conjuntos[int(row[1])]
    def cor(i):
        s=conjuntos[i]; return cores[next(iter(s))] if len(s)==1 else '#444444'
    fig,ax=plt.subplots(figsize=(10,5.4))
    dendrogram(z,no_labels=True,link_color_func=cor,ax=ax)
    ax.axhline(corte,color='#444444',linestyle='--',linewidth=1,label='Corte k = 2')
    from matplotlib.lines import Line2D
    ax.legend(handles=[Line2D([0],[0],color=cores['A'],label=f'Grupo A (n = {a})'),Line2D([0],[0],color=cores['B'],label=f'Grupo B (n = {b})'),Line2D([0],[0],color='#444444',linestyle='--',label='Corte k = 2')],loc='upper left',frameon=False)
    ax.set(xlabel=f'Municípios (n = {n}; folhas sem rótulos individuais)',ylabel='Altura de fusão (Ward)')
    ax.spines[['top','right']].set_visible(False)
    fig.tight_layout()
    # Só emite figuras após a conferência dos indicadores publicados.
    for ext in ('png','svg'): fig.savefig(saida/f'dendrograma_{ano}.{ext}',dpi=300,bbox_inches='tight')
    plt.close(fig)
    np.save(saida/f'linkage_{ano}.npy',z)
    pd.DataFrame({'codigo_ibge':df.codigo_ibge,'grupo':grupos}).to_csv(saida/f'classificacao_{ano}.csv',index=False)
    print(ano, 'indicadores compatíveis; classificação individual '+('conferida' if concordancia==1 else 'não conferida (referência ausente)'))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('entrada',type=Path);p.add_argument('saida',type=Path);args=p.parse_args();args.saida.mkdir(parents=True,exist_ok=True)
    falhas=[]
    for ano in REF:
        try: executar(ano,args.entrada,args.saida)
        except Exception as e: falhas.append(ano);print(f'{ano}: {e}',file=sys.stderr)
    sys.exit(bool(falhas))
