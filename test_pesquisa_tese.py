import json
from pathlib import Path
import subprocess
import sys
import unittest


APP = Path(__file__).with_name("app.py")
BASE = dict(questao="Oficina de nuvens", tese="Revisão inventada", fonte="Fichário A", localizador="Folha 1")
DATA = dict(referencia="Registro fictício", registros=[
    BASE, dict(BASE, fonte="Fichário B"),
    dict(BASE, tese="Tese paralela"),
    dict(BASE, questao="Revisão de réguas", tese="Apenas um título compatível"),
    dict(BASE, questao="Laboratório de nuvens", tese="Revisão secundária"),
])


def cli(*args):
    return subprocess.run([sys.executable, str(APP), "-", *args],
                          input=json.dumps(DATA), capture_output=True, text=True, encoding="utf-8")


class PesquisaTeseTest(unittest.TestCase):
    def test_pesquisa_na_tese_sem_alterar_as_fontes(self):
        result = cli("--busca-tese", " REVISAO ")
        self.assertEqual(result.returncode, 0, result.stderr)
        out = json.loads(result.stdout)
        self.assertEqual(list(out["questoes"]), ["Oficina de nuvens", "Laboratório de nuvens"])
        self.assertEqual(out["questoes"]["Oficina de nuvens"], [
            {"tese": "Revisão inventada", "fontes": {"Fichário A": ["Folha 1"], "Fichário B": ["Folha 1"]}},
        ])
        self.assertEqual(out["teses_com_fonte_unica"], 1)

    def test_combina_com_os_filtros_e_resumo(self):
        result = cli("--busca-tese", "revisao", "--pes", "oficina",
                     "--cita-fonte", "Fichário B", "--minimo-fontes", "2", "--resumo")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), dict(total_questoes=1, total_teses=1, total_fontes_distintas=2))

    def test_csv_com_filtro_e_sem_alterar_padrao(self):
        result = cli("--busca-tese", "secundaria", "--csv")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Revisão secundária", result.stdout)
        self.assertNotIn("Tese paralela", result.stdout)
        baseline = cli()
        self.assertEqual(baseline.returncode, 0, baseline.stderr)
        self.assertEqual(len(json.loads(baseline.stdout)["questoes"]), 3)

    def test_busca_sem_resultado_ou_termo_invalido(self):
        result = cli("--busca-tese", "inexistente")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["questoes"], {})
        for value in ("", " ", "\u0301"):
            with self.subTest(value=value):
                invalid = cli("--busca-tese", value)
                self.assertEqual(invalid.returncode, 2)
                self.assertIn("texto não vazio" if value != "\u0301" else "termo de pesquisa não vazio", invalid.stderr)
                self.assertEqual(invalid.stdout, "")
