"""Exporta mapas comparáveis, estatísticas longitudinais e manifesto do acervo."""
import hashlib
import itertools
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.patches import Patch
import pandas as pd
from sklearn.metrics import adjusted_rand_score

from reconstruir_finbra_local import ROOT, RAW, OUT, POP
from reconstruir_acervo_TCC import dump

MESH = RAW / "MG_Municipios_2024.zip"


def main():
    geometry = gpd.read_file(MESH).rename(columns={"CD_MUN": "codigo_ibge"})
    geometry["codigo_ibge"] = geometry["codigo_ibge"].astype(str)
    if len(geometry) != 853 or not geometry["codigo_ibge"].is_unique:
        raise ValueError("Malha municipal incompleta ou duplicada.")
    geometry = geometry.to_crs(31983)
    groups = {}
    values = {}
    for year in POP:
        groups[year] = pd.read_csv(OUT / f"grupos_{year}.csv", dtype={"codigo_ibge": str})
        values[year] = groups[year]["total_pc"]
    upper = max(series.max() for series in values.values())
    group_colors = {"A": "#35699C", "B": "#B07829", "Excluído": "#e3e3e3"}
    for year, frame in groups.items():
        if not set(frame["codigo_ibge"]) <= set(geometry["codigo_ibge"]):
            raise ValueError(f"Município sem geometria em {year}.")
        merged = geometry.merge(frame, on="codigo_ibge", how="left", validate="one_to_one")
        merged["grupo"] = merged["grupo"].fillna("Excluído")
        for metric in ("grupo", "total_pc"):
            fig, ax = plt.subplots(figsize=(9, 8))
            if metric == "grupo":
                merged.plot(ax=ax, color=merged["grupo"].map(group_colors),
                            edgecolor="white", linewidth=.15)
                ax.legend(handles=[Patch(color=color, label=key)
                                   for key, color in group_colors.items()],
                          frameon=False, loc="lower left")
                ax.set_title(f"Grupos de Ward | Minas Gerais, {year}")
            else:
                merged.plot(ax=ax, column="total_pc", cmap="viridis", norm=Normalize(0, upper),
                            legend=True, missing_kwds={"color": "#e3e3e3"},
                            legend_kwds={"label": "R$ nominais por habitante", "shrink": .65},
                            edgecolor="white", linewidth=.15)
                ax.set_title(f"Despesa liquidada exceto intraorçamentária | {year}")
            ax.set_axis_off()
            fig.text(.08, .05, "Fonte: FINBRA/Siconfi e IBGE. Malha IBGE 2024 comum aos três mapas anuais.",
                     fontsize=9)
            fig.savefig(OUT / f"mapa_{metric}_{year}.png", dpi=220, bbox_inches="tight")
            plt.close(fig)

    common = pd.concat([f.set_index("codigo_ibge")["grupo"].rename(str(year))
                        for year, f in groups.items()], axis=1, join="inner")
    common.to_csv(OUT / "grupos_municipios_comuns.csv")
    rows = []
    for first, second in itertools.combinations(sorted(groups), 2):
        a, b = common[str(first)], common[str(second)]
        rows.append({"inicio": first, "fim": second, "municipios_comuns": len(common),
                     "permanencia": (a == b).mean(), "ari": adjusted_rand_score(a, b)})
        pd.crosstab(a, b).to_csv(OUT / f"transicao_{first}_{second}.csv")
    pd.DataFrame(rows).to_csv(OUT / "estabilidade_longitudinal.csv", index=False)
    manifest = [{"arquivo": str(path.relative_to(ROOT)), "bytes": path.stat().st_size,
                 "sha256": hashlib.file_digest(path.open("rb"), "sha256").hexdigest()}
                for path in sorted(ROOT.rglob("*"))
                if path.is_file() and path.name != "manifesto_sha256.json"]
    dump(ROOT / "manifesto_sha256.json", manifest)
    print(pd.DataFrame(rows).to_string(index=False))


if __name__ == "__main__":
    main()

