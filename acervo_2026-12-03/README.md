# Acervo empírico — reconstrução de 03/12/2026

Este diretório disponibiliza os insumos e resultados da reconstrução empírica do TCC de João Marcus Junqueira, CIGOV/UFLA. Os arquivos fonte e os resultados originais preservados foram copiados sem alteração de bytes. Esta não é a versão textual integral do TCC; comentários de revisão, manuscritos e arquivos editoriais internos não foram incluídos.

## Conteúdo

| Diretório | Conteúdo |
|---|---|
| [brutos/](brutos/) | ZIPs FINBRA DCA/Anexo I-E de 2023–2025, planilhas oficiais de população (edições principal e alternativas), malha municipal IBGE 2024 |
| [resultados/](resultados/) | Matrizes, despesas liquidadas, subfunções, descritivas, grupos, cobertura, diagnósticos, validação, transições, mapas e dendrogramas em PNG/SVG/NPY |
| [validacao_cientifica/](validacao_cientifica/) | Diagnósticos de Ward, comparação histórica e municipal de 2024, descritivas, subamostragem, sensibilidade, porte, subfunções e estabilidade |
| [scripts/](scripts/) | Scripts originais do processamento e mapas, reconstrução a partir da API, conferência e notebook |
| [manifesto_sha256.csv](manifesto_sha256.csv) | Inventário de hashes e tamanho de arquivos públicos, relativo a este diretório |

Fontes: [Tesouro Nacional/Siconfi](https://siconfi.tesouro.gov.br/siconfi/) e [IBGE](https://www.ibge.gov.br/). Dados governamentais oficiais preservam suas condições de uso.

## Leitura científica

- [Relatório de reexecução](relatorio_reexecucao.md): resultados da reconstrução.
- [Relatório de validação científica](validacao_cientifica/relatorio_validacao_cientifica.md): comparação histórica, precisão, limitações e sensibilidade.
- [Status FINBRA](resultados/status_finbra.json), [transições](resultados/estabilidade_longitudinal.csv), [diagnósticos Ward](validacao_cientifica/diagnosticos_ward.csv).
- [2023](resultados/validacao_2023.json), [2024](resultados/validacao_2024.json), [2025](resultados/validacao_2025.json): indicadores observados e referências com precisão preservada.

As notas editoriais históricas nos relatórios descrevem a situação registrada em 03/12/2026; não representam publicação do manuscrito nem declaração de defesa.

## Reprodução local

Os scripts originais foram preservados integralmente. Para repetir o processamento FINBRA local em outra pasta, sem sobrescrever o acervo publicado:

```sh
python -m venv .venv
# Ative o ambiente de acordo com seu sistema operacional.
python -m pip install -r acervo_2026-12-03/requirements.txt
python acervo_2026-12-03/replay_local.py --output reconstruida
# Para refazer os mapas (requer geopandas):
python acervo_2026-12-03/replay_local.py --output reconstruida_com_mapas --maps
```

O wrapper conserva a estrutura de pastas esperada pelos scripts originais. Os resultados podem variar com as versões das bibliotecas; confira o arquivo `status_finbra.json` e as saídas preservadas. Os registros históricos de 2023 e 2025 não são tratados como idênticos.

O script `validar_tcc.py` foi mantido como documentação da auditoria original. Algumas comparações editoriais desse script dependem de versões históricas do manuscrito e não são reexecutáveis somente com o repositório público. As respectivas saídas científicas preservadas permanecem disponíveis. O script de conferência estrita `reproduzir_dendrogramas_TCC.py` interrompe por divergência em relação aos indicadores históricos e não deve ser confundido com a reexecução atualizada.

## Verificação de integridade

Com Python 3.10+:

```sh
python acervo_2026-12-03/verificar_acervo.py
```

O manifesto cobre os arquivos públicos do acervo, exceto o próprio manifesto. As referências históricas são material de comparação, não dados fiscais adicionais.

A licença MIT do repositório aplica-se ao código, não constitui relicenciamento dos dados oficiais nem do texto integral do TCC.
