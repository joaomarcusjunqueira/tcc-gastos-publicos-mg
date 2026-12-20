# Reconstrução empírica do TCC — 03/12/2026

Foram processados os ZIPs oficiais FINBRA, Despesas por Função (Anexo I-E), de Minas Gerais para 2023, 2024 e 2025. O filtro corresponde às despesas liquidadas. A despesa total usada é a despesa exceto intraorçamentária. As exclusões municipais por exercício reproduzem o protocolo histórico do TCC. Funções ausentes receberam zero operacional, com exceção de Legislativa, mantida ausente quando não informada. Legislativa e Relações Exteriores ficaram fora da matriz de Ward.

O denominador de 2023 é a planilha POP_TCU_2023_Municipios_POP2022_Malha2023.ods. Para 2024 e 2025 foram usadas POP2024_20241230.ods e POP2025_20260828.ods. São arquivos oficiais do IBGE. Cada planilha apresentou 853 municípios mineiros identificados por código único. As planilhas estão preservadas com os ZIPs fiscais na pasta brutos.

Ward foi executado por ano em 26 despesas nominais por habitante, transformadas com log1p e padronizadas por exercício. O corte principal tem dois grupos. Cada dendrograma preserva a árvore completa, com a hierarquia disponível também em formato NumPy.

| Ano | N | Grupo A | Grupo B | Silhueta | Calinski–Harabasz obtido / publicado | Davies–Bouldin obtido / publicado | Salto de fusão obtido / publicado |
| --- | ---: | ---: | ---: | ---: | --- | --- | --- |
| 2023 | 851 | 666 | 185 | 0,110 | 57,599 / 57,601 | 3,093 / 3,093 | 12,659 / 12,660 |
| 2024 | 846 | 684 | 162 | 0,102 | 59,084 / 59,084 | 2,842 / 2,842 | 13,603 / 13,603 |
| 2025 | 849 | 690 | 159 | 0,154 | 74,384 / 74,378 | 2,644 / 2,644 | 19,556 / 19,553 |

A comparação usa os indicadores publicados, com precisão de três casas decimais. A identidade das partições e das matrizes históricas por município exige os respectivos arquivos da execução original. As causas das pequenas diferenças de 2023 e 2025 permanecem indeterminadas. A data da extração fiscal atual difere da data referida na pesquisa original.


## Comparação individual de 2024

A referência histórica GRUPOS_WARD_K2_DEFINITIVOS_2024(2).csv contém 846 municípios. A junção 1:1 por código encontrou 846 correspondências, sem sobras. Todos os 846 valores de população e rótulos A/B coincidem. A maior diferença absoluta de despesa total por habitante foi R$ 0,000000499742, dentro do arredondamento da referência a seis casas decimais.

## Descritivas e exclusões

O cotejo quantitativo das três tabelas por função da versão parcial abrangeu 672 células. A contagem foi comparada sem tolerância e as estatísticas monetárias foram comparadas com tolerância de meia unidade na segunda casa decimal. As divergências acima da tolerância são registradas por exercício, código funcional e indicador em divergencias_descritivas.csv. Em 2023, Legislativa tem uma observação disponível a mais. Legislativa não entra em Ward e não explica as diferenças da hierarquia. Outras divergências em funções que integram Ward delimitam hipóteses verificáveis para os exercícios com diferenças. As matrizes históricas de despesas por função e município de 2023 e 2025 continuam necessárias para isolar a causa e comprovar identidade das hierarquias.

A verificação de cobertura com os arquivos atuais confirmou 853 municípios em cada planilha IBGE, 26 variáveis em Ward e o conjunto de 13 exclusões históricas. Os testes de reinclusão foram refeitos com as declarações atuais, em 13 cenários individuais e três conjuntos. A conciliação do Anexo I-E para a base principal não substitui a rechecagem documental de cada justificativa histórica contra extratos anteriores e RREO.

## Sensibilidade e comparabilidade

Foram reexecutados os candidatos k=2 a 8, 100 subamostras de 80% sem reposição por exercício com semente 42, K-means inicializado pelos centroides de Ward, o cenário com 27 funções, reinclusões e as transições dos 840 municípios comuns. Os arquivos CSV permitem examinar valores exatos. As subfunções foram agregadas pelo código subfuncional de três dígitos entre funções, com zero para ausência operacional e preservação dos registros residuais no extrato tabular bruto. A harmonização integral por denominação e a validação célula a célula das demais tabelas históricas permanecem pendentes.

Os mapas usam uma única malha oficial de 2024, com escala comum na despesa por habitante. Os dendrogramas mostram altura, linha de corte, exercício e n dos dois grupos. Os PNG foram verificados quanto à integridade e as árvores estão preservadas em SVG e NPY.

## Estado editorial

A cópia Word utiliza a revisão parcial como base. Inclui os três dendrogramas, os seis mapas, a leitura anual dos extremos, a comparação de 2024 e discussão adicional. As tabelas históricas preservadas devem ser distinguidas das novas saídas deste acervo. Sumário e listas ainda necessitam de atualização paginada após a renderização. O controle de alterações e a matriz identificam os pontos com evidência e os pontos pendentes. O Word instalado recusou automação com acesso negado e o ambiente não disponibilizou o renderizador configurado. A exportação e revisão visual do PDF continuam pendentes.

## Edições alternativas de população

Foram calculados novos agrupamentos com as edições oficiais alternativas, preservando o extrato fiscal e as escolhas de Ward. O CSV informa os denominadores modificados, o índice Rand ajustado frente à reexecução e os dois indicadores em investigação. A seleção principal foi preservada.

- 2023 — POP_TCU_2023_Municipios_POP2022_Malha2023.ods: 0 denominadores diferentes, CH 57.598986, salto 12.659015, ARI 1.000000.
- 2023 — POP_DOU_2023_Municipios_POP2022_Malha2023.ods: 0 denominadores diferentes, CH 57.598986, salto 12.659015, ARI 1.000000.
- 2025 — POP2025_20260828.ods: 0 denominadores diferentes, CH 74.384385, salto 19.556144, ARI 1.000000.
- 2025 — POP2025_20260113.ods: 0 denominadores diferentes, CH 74.384385, salto 19.556144, ARI 1.000000.
- 2025 — POP2025_20251031.ods: 0 denominadores diferentes, CH 74.384385, salto 19.556144, ARI 1.000000.
- 2025 — estimativa_dou_2025.ods: 0 denominadores diferentes, CH 74.384385, salto 19.556144, ARI 1.000000.
