"""Mede agrupamento e resumo em memória com entradas fictícias."""
import json
from pathlib import Path
from statistics import median
import sys
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import run, resumir, MAX_JSON_BYTES


def medir():
    for n in (100, 1000, 5000):
        dados = {"referencia": "Teste", "registros": [
            dict(questao=f"Questão {i // 5}", tese=f"Tese {i // 2}",
                 fonte=f"Fonte {i % 2}", localizador="Nota")
            for i in range(n)
        ]}
        tamanho = len(json.dumps(dados, ensure_ascii=False).encode("utf-8"))
        assert tamanho <= MAX_JSON_BYTES
        tempos = []
        for _ in range(7):
            inicio = perf_counter()
            resumo = resumir(run(dados))
            tempos.append((perf_counter() - inicio) * 1000)
            assert resumo["total_fontes_distintas"] == 2
        print(f"{n} fichas; {tamanho} bytes; mediana {median(tempos):.3f} ms")


if __name__ == "__main__":
    medir()
