"""Stage the preserved input files and run the original local FINBRA workflow."""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--maps", action="store_true")
    args = parser.parse_args()
    work = args.output.resolve()
    if work.exists():
        raise FileExistsError(f"Use a new output directory: {work}")
    work.mkdir(parents=True)
    shutil.copytree(ROOT / "brutos", work / "acervo_reconstrucao" / "brutos")
    for name in ("reconstruir_acervo_TCC.py", "reconstruir_finbra_local.py", "reconstruir_mapas_tcc.py"):
        shutil.copy2(ROOT / "scripts" / name, work / name)
    subprocess.run([sys.executable, str(work / "reconstruir_finbra_local.py")], cwd=work, check=True)
    if args.maps:
        subprocess.run([sys.executable, str(work / "reconstruir_mapas_tcc.py")], cwd=work, check=True)
    print(f"Results: {work / 'acervo_reconstrucao' / 'resultados'}")


if __name__ == "__main__":
    main()
