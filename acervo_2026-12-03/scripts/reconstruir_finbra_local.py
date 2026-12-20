"""Reconstrói as matrizes do TCC a partir dos ZIPs FINBRA e das planilhas IBGE."""
import csv
import io
import json
import re
import zipfile
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from xml.etree import ElementTree

import pandas as pd

from reconstruir_acervo_TCC import EX, FUN, REF, cluster, dump

ROOT = Path(__file__).resolve().parent / "acervo_reconstrucao"
RAW = ROOT / "brutos"
OUT = ROOT / "resultados"
POP = {
    2023: "POP_TCU_2023_Municipios_POP2022_Malha2023.ods",
    2024: "POP2024_20241230.ods",
    2025: "POP2025_20260828.ods",
}


def population(path):
    with zipfile.ZipFile(path) as archive:
        xml = ElementTree.fromstring(archive.read("content.xml"))
    result = {}
    for row in xml.findall(".//{*}table-row"):
        cells = [" ".join("".join(p.itertext()) for p in cell.findall("{*}p"))
                 for cell in list(row)[:5]]
        if len(cells) != 5 or cells[:2] != ["MG", "31"]:
            continue
        _, uf, code, name, people = cells
        code = uf + code
        if not re.fullmatch(r"31\d{5}", code) or code in result:
            raise ValueError(f"Identificador IBGE inválido ou duplicado: {code}")
        count = int(re.sub(r"\s|\.", "", people))
        if count <= 0:
            raise ValueError(f"População inválida: {code}")
        result[code] = (name, count)
    if len(result) != 853:
        raise ValueError(f"Cobertura populacional: {len(result)}")
    return result


def fiscal(path):
    with zipfile.ZipFile(path) as archive, archive.open("finbra.csv") as data:
        stream = io.TextIOWrapper(data, encoding="latin-1")
        year = int(stream.readline().split(":")[-1])
        if not stream.readline().strip().endswith(" - MG"):
            raise ValueError("Escopo do FINBRA deve ser Minas Gerais")
        if "Anexo I-E" not in stream.readline():
            raise ValueError("Anexo incorreto")
        municipalities = defaultdict(list)
        for row in csv.DictReader(stream, delimiter=";"):
            if row["Coluna"] != "Despesas Liquidadas":
                continue
            if row["UF"] != "MG" or not re.fullmatch(r"31\d{5}", row["Cod.IBGE"]):
                raise ValueError("Registro fiscal fora de Minas Gerais")
            name = row["Conta"].strip()
            amount = Decimal(row["Valor"].replace(".", "").replace(",", "."))
            if not amount.is_finite():
                raise ValueError("Valor fiscal inválido")
            municipalities[row["Cod.IBGE"]].append((name, amount))
    return year, municipalities


def process(year, municipalities, pop):
    excluded = set(EX[year].split())
    stats = {}
    rows = []
    subrows = []
    for code, (name, people) in sorted(pop.items()):
        entries = municipalities.get(code, [])
        if code in excluded:
            stats[code] = {"status": "exclusao_historica", "linhas_liquidadas": len(entries)}
            continue
        totals = [amount for account, amount in entries
                  if account == "Despesas Exceto Intraorçamentárias"]
        functions = {}
        for account, amount in entries:
            match = re.match(r"^(\d{2}) - ", account)
            if match:
                function = match[1]
                if function in functions:
                    raise ValueError(f"{year}/{code}: função duplicada {function}")
                functions[function] = amount
            if re.match(r"^\d{2}\.\d{3} - |^FU\d{2} - ", account):
                subrows.append({"codigo_ibge": code, "conta": account,
                                "valor_liquidado": str(amount), "valor_pc": float(amount / people)})
        if len(totals) != 1 or not functions or set(functions) - set(FUN):
            stats[code] = {"status": "total_ou_funcoes_invalidos",
                           "totais": [str(x) for x in totals], "funcoes": list(functions)}
            continue
        difference = sum(functions.values()) - totals[0]
        negative = [key for key in functions if functions[key] < 0]
        if abs(difference) > Decimal("0.01") or negative:
            stats[code] = {"status": "divergencia_contabil", "diferenca": str(difference),
                           "funcoes_negativas": negative}
            continue
        rows.append({"codigo_ibge": code, "municipio": name, "populacao": people,
                     "total_exceto_intra": float(totals[0]),
                     **{key: float(functions[key]) if key in functions
                        else (None if key == "01" else 0.) for key in FUN}})

    dump(OUT / f"cobertura_{year}.json", {
        "universo_ibge": len(pop), "municipios_finbra": len(municipalities),
        "matriz_valida": len(rows), "esperado_tcc": REF[year][0], "ocorrencias": stats})
    if set(municipalities) - set(pop) or len(rows) != REF[year][0]:
        raise ValueError(f"Cobertura divergente: {len(rows)} de {REF[year][0]}")
    values = pd.DataFrame(rows)
    values.to_csv(OUT / f"despesas_liquidadas_{year}.csv", index=False)
    pd.DataFrame(subrows).to_csv(OUT / f"subfuncoes_{year}.csv", index=False)
    pc = values.copy()
    pc[FUN] = values[FUN].div(values["populacao"], axis=0)
    pc["total_pc"] = values["total_exceto_intra"] / values["populacao"]
    pc.to_csv(OUT / f"matriz_{year}.csv", index=False)
    pc[FUN + ["total_pc"]].describe().T.to_csv(OUT / f"descritivas_{year}.csv")
    matched = cluster(year, pc, OUT, None)
    return {"municipios_validos": len(pc), "indicadores_compativeis": matched}


def main():
    OUT.mkdir(exist_ok=True)
    statuses = {}
    for path in sorted(RAW.glob("finbra_*.zip")):
        year, municipalities = fiscal(path)
        if year in statuses:
            raise ValueError(f"Mais de um ZIP para {year}")
        try:
            statuses[year] = process(year, municipalities, population(RAW / POP[year]))
        except ValueError as error:
            statuses[year] = {"erro": str(error)}
    dump(OUT / "status_finbra.json", statuses)
    print(json.dumps(statuses, ensure_ascii=False, indent=2))
    return int(set(statuses) != set(POP) or any("erro" in s for s in statuses.values()))


if __name__ == "__main__":
    raise SystemExit(main())

