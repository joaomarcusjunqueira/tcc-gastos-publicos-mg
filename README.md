# Alocação de recursos públicos nos municípios mineiros: uma análise por função de governo

Pesquisa de Trabalho de Conclusão de Curso (TCC), Administração Pública — Universidade Federal de Lavras (UFLA), vinculada ao Centro de Inteligência em Governos (CIGOV). A análise examina a composição da despesa municipal em Minas Gerais nos exercícios de 2023, 2024 e 2025.

**Autor:** João Marcus Junqueira. [GitHub](https://github.com/joaomarcusjunqueira) | [LinkedIn](https://www.linkedin.com/in/joaomarcusjunqueira)

**Atualização de dezembro de 2026:** o acervo empírico reconstruído em 03/12/2026 está disponível integralmente quanto às bases, scripts de análise, resultados e validações científicas disponibilizáveis. O manuscrito do TCC, os comentários editoriais e o painel privado não integram este repositório.

## Acesso direto

- [Acervo de reprodutibilidade — bases, resultados e documentação](acervo_2026-12-03/README.md)
- [Resultados por exercício e mapas](acervo_2026-12-03/resultados/)
- [Validação científica e análises de sensibilidade](acervo_2026-12-03/validacao_cientifica/)
- [Scripts da reconstrução de dezembro](acervo_2026-12-03/scripts/)
- [Ferramenta reutilizável em Python e documentação em inglês](reproducibility/README.md)

## Objetivos e dados

Avaliar a caracterização dos gastos públicos conforme sua finalidade e identificar perfis de alocação de recursos municipais pela classificação funcional da despesa.

- **Universo:** 853 municípios de Minas Gerais em cada exercício.
- **Fonte fiscal:** FINBRA/Siconfi, DCA Anexo I-E, despesas por função e subfunção.
- **Estágio da despesa:** liquidada, com total exceto intraorçamentárias.
- **Denominador:** IBGE — população do Censo 2022 ajustada à malha de 2023 e relações/estimativas oficiais de 2024 e 2025, conforme as edições especificadas no acervo.
- **Unidade:** R$ nominais por habitante, sem correção pela inflação. Comparações temporais não devem ser interpretadas como crescimento real.
- **Malha:** IBGE 2024, comum aos mapas dos três exercícios.

A extração reconstruída em dezembro de 2026 é distinta da extração histórica de 05/09/2026. Os quantitativos e diagnósticos abaixo se referem à reconstrução preservada, não a uma identidade presumida com a extração anterior.

## Metodologia atualizada

1. Tratamento das declarações fiscais, conciliação dos totais funcionais e aplicação do protocolo de exclusões por município-ano. Uma declaração ausente não é imputada como zero. Dentro de declarações reconciliadas, ausência operacional de funções recebe zero, exceto Legislativa quando não informada.
2. Cálculo de despesa liquidada nominal por habitante, estatísticas descritivas e comparação por porte populacional.
3. Agrupamento hierárquico por Ward, separadamente por exercício, usando 26 funções, após excluir Legislativa e Relações Exteriores. Transformação `log1p`, padronização por escores z e distância euclidiana. Corte principal em dois grupos.
4. Validação: silhueta, Calinski–Harabasz, Davies–Bouldin, saltos de fusão, candidatos k=2 a 8, 100 subamostras de 80% por exercício, sensibilidade a função adicional, reinclusões e comparação com K-means inicializado nos centroides de Ward. K-means é cenário de sensibilidade, não o agrupamento principal.
5. Análises subfuncionais, perfis por porte, comparabilidade longitudinal e mapas.

## Resultados da reconstrução (03/12/2026)

| Exercício | Universo | Excluídos | Municípios válidos | Grupo A | Grupo B | Silhueta | Calinski–Harabasz | Davies–Bouldin |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2023 | 853 | 2 | 851 | 666 | 185 | 0,110 | 57,599 | 3,093 |
| 2024 | 853 | 7 | 846 | 684 | 162 | 0,102 | 59,084 | 2,842 |
| 2025 | 853 | 4 | 849 | 690 | 159 | 0,154 | 74,384 | 2,644 |

Os três cortes têm separação modesta pela silhueta; os agrupamentos são exploratórios, e não categorias administrativas definitivas. Dos municípios válidos, **840** são comuns aos três exercícios.

A comparação individual com a referência histórica de 2024 encontrou correspondência de classificação e população para 846 municípios, com diferença de despesa total per capita inferior a R$ 0,000001. Em 2023 e 2025, persistiram pequenas diferenças em indicadores de Ward (incluindo Calinski–Harabasz e altura de fusão); a equivalência completa das hierarquias históricas não foi demonstrada.

### Dendrogramas

| 2023 | 2024 | 2025 |
|---|---|---|
| [![Ward 2023](acervo_2026-12-03/resultados/dendrograma_2023.png)](acervo_2026-12-03/resultados/dendrograma_2023.png) | [![Ward 2024](acervo_2026-12-03/resultados/dendrograma_2024.png)](acervo_2026-12-03/resultados/dendrograma_2024.png) | [![Ward 2025](acervo_2026-12-03/resultados/dendrograma_2025.png)](acervo_2026-12-03/resultados/dendrograma_2025.png) |

### Mapas dos agrupamentos

| 2023 | 2024 | 2025 |
|---|---|---|
| [![Grupos 2023](acervo_2026-12-03/resultados/mapa_grupo_2023.png)](acervo_2026-12-03/resultados/mapa_grupo_2023.png) | [![Grupos 2024](acervo_2026-12-03/resultados/mapa_grupo_2024.png)](acervo_2026-12-03/resultados/mapa_grupo_2024.png) | [![Grupos 2025](acervo_2026-12-03/resultados/mapa_grupo_2025.png)](acervo_2026-12-03/resultados/mapa_grupo_2025.png) |

### Despesa total nominal por habitante

| 2023 | 2024 | 2025 |
|---|---|---|
| [![Despesa 2023](acervo_2026-12-03/resultados/mapa_total_pc_2023.png)](acervo_2026-12-03/resultados/mapa_total_pc_2023.png) | [![Despesa 2024](acervo_2026-12-03/resultados/mapa_total_pc_2024.png)](acervo_2026-12-03/resultados/mapa_total_pc_2024.png) | [![Despesa 2025](acervo_2026-12-03/resultados/mapa_total_pc_2025.png)](acervo_2026-12-03/resultados/mapa_total_pc_2025.png) |

As matrizes, classificações municipais, estatísticas, diagnósticos, árvores (NPY/SVG) e resultados complementares estão disponíveis no [acervo científico](acervo_2026-12-03/README.md).

## Estado da pesquisa

- [x] Fundamentação e delineamento do projeto de pesquisa.
- [x] Coleta e reconstrução das bases fiscais e demográficas de 2023–2025.
- [x] Tratamento, conciliação, exclusões e estatísticas descritivas.
- [x] Ward anual (26 funções) e dendrogramas.
- [x] Diagnósticos e sensibilidade (inclusive comparação com K-means).
- [x] Análise complementar por subfunções e porte.
- [x] Comparabilidade longitudinal e mapas.
- [ ] Comprovação de identidade integral das matrizes e hierarquias históricas de 2023 e 2025 e demais verificações históricas indicadas no relatório científico.
- [ ] Conclusão editorial e defesa (não verificadas neste acervo).

## Como reproduzir

Consulte [as instruções da reconstrução](acervo_2026-12-03/README.md). Os arquivos em `python/`, `r/` e `data/raw/` são a estrutura inicial de julho de 2026, preservada como histórico. Para os resultados atuais, priorize o acervo de dezembro. A ferramenta genérica em `reproducibility/` pode ser reutilizada em novas análises, com critérios de exclusão informados pelo usuário; não substitui a execução histórica específica.

## Licensing and research note

Code licensed under MIT; official source data retain their respective terms. This repository publishes the empirical research archive, not the full thesis, private dashboard or editorial records.

**English summary:** municipal public-finance analysis in Minas Gerais, Brazil, for 2023–2025 using FINBRA/Siconfi and IBGE data. The December 2026 archive includes municipal-level matrices, Ward clustering, audit and validation results, maps and reproducibility resources. The analysis uses nominal settled expenditure per capita. Historical equivalence for 2023 and 2025 remains unproven.
