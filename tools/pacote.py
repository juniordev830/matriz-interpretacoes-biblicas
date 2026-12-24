"""Empacota a distribuição de código-fonte sem incluir fichas do usuário."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
import argparse
import hashlib

ROOT = Path(__file__).resolve().parents[1]
ARQUIVOS = (
    "LICENSE", "README.md", "app.py", "relatorio_csv.py", "exemplo.json",
    "docs/ENGENHARIA_REVERSA.md", "docs/PESQUISA-DE-TESES.md",
    "docs/RELEASE.md", "docs/specs/pesquisa-na-cli.md",
    "docs/specs/resumo-na-cli.md", "docs/specs/texto-unicode-na-cli.md",
    "tools/pacote.py", "tools/benchmark.py",
    ".github/workflows/tests.yml", "test_app.py", "test_filtros.py",
    "test_json_size_limit.py", "test_pesquisa_cli.py", "test_pesquisa_tese.py",
    "test_resumo_cli.py", "test_resumo_fontes.py", "test_revisao.py",
    "test_saida_csv.py", "test_stdin.py", "test_texto_unicode.py",
    "test_privacidade.py", "test_pacote.py",
)


def pacote(destino):
    with ZipFile(destino, "x") as zipado:
        for nome in ARQUIVOS:
            info = ZipInfo(nome, (2026, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            info.compress_type = ZIP_DEFLATED
            zipado.writestr(info, (ROOT / nome).read_bytes())
    return hashlib.sha256(Path(destino).read_bytes()).hexdigest()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destino", type=Path)
    args = parser.parse_args()
    print(pacote(args.destino))
