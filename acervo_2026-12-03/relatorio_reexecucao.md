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

Os mapas comparativos usam a mesma malha municipal IBGE 2024 para os três exercícios. A escala de despesa é comum aos mapas. Cinza indica municípios excluídos da amostra analítica. O documento-base, a revisão parcial e a relação de comentários de 06/10 foram preservados. A revisão textual final, o atendimento individual aos comentários e a reprodução integral dos apêndices permanecem pendentes.
