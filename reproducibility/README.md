# Municipal Finance Analysis (Minas Gerais, Brazil)

Open-source Python tools for analysing Brazilian municipal public finances.
Developed from undergraduate research by João Marcus Junqueira, affiliated
with the Centre for Government Intelligence (CIGOV) at the Federal University
of Lavras (UFLA), Brazil.

## What it does

- Reads local FINBRA/SICONFI DCA Annex I-E exports and IBGE population tables for Minas Gerais.
- Selects settled expenditures (despesas liquidadas) and reconciles functional totals excluding intra-budgetary spending.
- Builds nominal expenditure per inhabitant, exports subfunctions and records reasons for exclusion.
- Performs hierarchical Ward clustering on 26 functional features after log1p and standardisation.
- Exports cluster membership, validation metrics, a linkage matrix and a dendrogram.

This is an updated public release of reusable analytical code, not the full thesis,
private dashboard or institutional files. The preserved December 2026 empirical archive (data, results and validation) is available separately in [acervo_2026-12-03](../acervo_2026-12-03/README.md).

## Install

Python 3.10+.

```sh
# From the repository root:
cd reproducibility
python -m venv .venv
# Activate the environment for your operating system.
python -m pip install -r requirements.txt
python -m unittest discover -s tests
```

## Data and usage

Obtain the original FINBRA DCA Annex I-E (municipal expenditure by function)
ZIP export for Minas Gerais and the matching municipal population ODS file.
The reader expects the source layouts used by the study; changed formats may
require adaptation. Save data locally under `data/`.

- FINBRA: https://siconfi.tesouro.gov.br/siconfi/
- IBGE population: https://www.ibge.gov.br/estatisticas/sociais/populacao/9103-estimativas-de-populacao.html

```sh
python finance.py prepare --finbra data/finbra.zip --population data/population.ods --output output
python finance.py cluster --matrix output/matrix_2024.csv --output output/clusters --k 2
```

Adjust the year in the matrix filename. For a validated municipality-year
exclusion, pass `--exclude IBGE_CODE` during preparation (repeat as required).
Review the audit CSV before interpreting the results. An absence of an entire
declaration is never converted to a zero value. Within a valid reconciled
declaration, missing functions are treated as zero except function 01, which
is excluded from clustering alongside function 07.

Values are nominal BRL per inhabitant, not inflation-adjusted. Use matching
data years and document source editions; updated public data may differ from
historical extractions. The tool is not a guarantee of exact reproduction of
the original research, nor an official fiscal assessment.

## License

MIT. Source datasets retain their respective terms of use.
Contributions and reproducibility issues are welcome.
