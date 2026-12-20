"""Reproducible municipal fiscal analysis for Minas Gerais, adapted from TCC research."""
import argparse
import csv
import io
import json
import re
import zipfile
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from xml.etree import ElementTree

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import linkage, cut_tree, dendrogram
from sklearn.metrics import silhouette_score, calinski_harabasz_score, davies_bouldin_score
from sklearn.preprocessing import StandardScaler

FUNCTIONS = [f"{i:02}" for i in range(1, 29)]
FEATURES = [f for f in FUNCTIONS if f not in ("01", "07")]


def read_population(path):
    """Read the Minas Gerais rows of an IBGE municipal population ODS file."""
    with zipfile.ZipFile(path) as archive:
        xml = ElementTree.fromstring(archive.read("content.xml"))
    population = {}
    for row in xml.findall(".//{*}table-row"):
        cells = [" ".join("".join(p.itertext()) for p in cell.findall("{*}p"))
                 for cell in list(row)[:5]]
        if len(cells) != 5 or cells[:2] != ["MG", "31"]:
            continue
        _, uf, code, name, people = cells
        code = uf + code
        count = int(re.sub(r"\s|\.", "", people))
        if not re.fullmatch(r"31\d{5}", code) or code in population or count <= 0:
            raise ValueError(f"Invalid/duplicate municipality or population: {code}")
        population[code] = (name, count)
    if len(population) != 853:
        raise ValueError(f"Expected 853 Minas Gerais municipalities, found {len(population)}")
    return population


def read_finbra(path):
    """Read settled expenditure from a FINBRA DCA Annex I-E Minas Gerais export."""
    with zipfile.ZipFile(path) as archive, archive.open("finbra.csv") as data:
        stream = io.TextIOWrapper(data, encoding="latin-1")
        year = int(stream.readline().split(":")[-1])
        if not stream.readline().strip().endswith(" - MG"):
            raise ValueError("FINBRA scope must be Minas Gerais")
        if "Anexo I-E" not in stream.readline():
            raise ValueError("Expected DCA Annex I-E")
        municipalities = defaultdict(list)
        for row in csv.DictReader(stream, delimiter=";"):
            if row["Coluna"] != "Despesas Liquidadas":
                continue
            code = row["Cod.IBGE"]
            if row["UF"] != "MG" or not re.fullmatch(r"31\d{5}", code):
                raise ValueError("Unexpected municipality outside Minas Gerais")
            amount = Decimal(row["Valor"].replace(".", "").replace(",", "."))
            if not amount.is_finite():
                raise ValueError(f"Non-finite fiscal amount: {code}")
            municipalities[code].append((row["Conta"].strip(), amount))
    return year, municipalities


def prepare_matrix(municipalities, population, exclusions=()):
    """Build a per-capita spending matrix with reconciled functional totals."""
    exclusions = set(exclusions)
    if (set(municipalities) | exclusions) - set(population):
        raise ValueError("Municipality or exclusion absent from the population file")
    rows, audit, subfunctions = [], [], []
    for code, (name, people) in sorted(population.items()):
        entries = municipalities.get(code, [])
        if code in exclusions:
            audit.append({"codigo_ibge": code, "status": "excluded_by_user"})
            continue
        totals = [v for account, v in entries if account == "Despesas Exceto Intraorçamentárias"]
        functions = {}
        duplicate = False
        for account, amount in entries:
            match = re.match(r"^(\d{2}) - ", account)
            if match:
                key = match[1]
                duplicate |= key in functions
                functions[key] = amount
        if not entries:
            reason = "missing_declaration"
        elif duplicate or len(totals) != 1 or not functions or set(functions) - set(FUNCTIONS):
            reason = "invalid_total_or_functions"
        elif abs(sum(functions.values()) - totals[0]) > Decimal("0.01") or any(v < 0 for v in functions.values()):
            reason = "accounting_mismatch_or_negative_function"
        else:
            reason = "included"
        audit.append({"codigo_ibge": code, "status": reason})
        if reason != "included":
            continue
        rows.append({"codigo_ibge": code, "municipio": name, "populacao": people,
                     "total_pc": float(totals[0] / people),
                     **{key: float(functions[key] / people) if key in functions
                        else (np.nan if key == "01" else 0.0) for key in FUNCTIONS}})
        for account, amount in entries:
            if re.match(r"^\d{2}\.\d{3} - |^FU\d{2} - ", account):
                subfunctions.append({"codigo_ibge": code, "conta": account,
                                     "valor_liquidado": str(amount), "valor_pc": float(amount / people)})
    if not rows:
        raise ValueError("No municipality passed accounting validation")
    return pd.DataFrame(rows), pd.DataFrame(audit), pd.DataFrame(
        subfunctions, columns=["codigo_ibge", "conta", "valor_liquidado", "valor_pc"])


def ward(matrix, output, k=2):
    """Cluster municipalities using log1p, z-score scaling and Ward linkage."""
    if "codigo_ibge" not in matrix or matrix.codigo_ibge.isna().any() or not matrix.codigo_ibge.is_unique:
        raise ValueError("Municipal identifiers must be nonmissing and unique")
    x = matrix[FEATURES].apply(pd.to_numeric, errors="raise").to_numpy(float)
    if not np.isfinite(x).all() or (x < 0).any():
        raise ValueError("Features must be finite and nonnegative; never impute missing declarations")
    if not 2 <= k < len(x):
        raise ValueError("k must be at least 2 and less than the number of municipalities")
    y = StandardScaler().fit_transform(np.log1p(x))
    tree = linkage(y, method="ward", metric="euclidean")
    labels = cut_tree(tree, n_clusters=k).ravel()
    if len(np.unique(labels)) != k:
        raise ValueError("Requested number of clusters not obtained")
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    pd.DataFrame({"codigo_ibge": matrix.codigo_ibge, "grupo": labels + 1}).to_csv(
        output / "groups.csv", index=False)
    results = {"n": len(x), "k": k, "silhouette": float(silhouette_score(y, labels)),
               "calinski_harabasz": float(calinski_harabasz_score(y, labels)),
               "davies_bouldin": float(davies_bouldin_score(y, labels))}
    (output / "diagnostics.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    np.save(output / "linkage.npy", tree)
    fig, ax = plt.subplots(figsize=(10, 5))
    dendrogram(tree, no_labels=True, ax=ax)
    ax.set(xlabel="Municipalities", ylabel="Ward fusion height")
    fig.tight_layout()
    fig.savefig(output / "dendrogram.png", dpi=180)
    plt.close(fig)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    prepare = commands.add_parser("prepare", help="Validate FINBRA and prepare per-capita data")
    prepare.add_argument("--finbra", type=Path, required=True)
    prepare.add_argument("--population", type=Path, required=True)
    prepare.add_argument("--output", type=Path, required=True)
    prepare.add_argument("--exclude", action="append", default=[], metavar="IBGE_CODE")
    cluster = commands.add_parser("cluster", help="Run Ward clustering on a prepared CSV")
    cluster.add_argument("--matrix", type=Path, required=True)
    cluster.add_argument("--output", type=Path, required=True)
    cluster.add_argument("--k", type=int, default=2)
    args = parser.parse_args()
    if args.command == "prepare":
        year, data = read_finbra(args.finbra)
        matrix, audit, subs = prepare_matrix(data, read_population(args.population), args.exclude)
        args.output.mkdir(parents=True, exist_ok=True)
        matrix.to_csv(args.output / f"matrix_{year}.csv", index=False)
        audit.to_csv(args.output / f"audit_{year}.csv", index=False)
        subs.to_csv(args.output / f"subfunctions_{year}.csv", index=False)
        matrix[FEATURES + ["total_pc"]].describe().T.to_csv(args.output / f"summary_{year}.csv")
        print(audit.status.value_counts().to_string())
    else:
        print(json.dumps(ward(pd.read_csv(args.matrix, dtype={"codigo_ibge": str}), args.output, args.k), indent=2))


if __name__ == "__main__":
    main()
