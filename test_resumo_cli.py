import json
from pathlib import Path
import subprocess
import sys
import unittest

APP = Path(__file__).with_name("app.py")


class ResumoCliTests(unittest.TestCase):
    def setUp(self):
        def ficha(questao, tese, fonte, localizador):
            return dict(questao=questao, tese=tese, fonte=fonte, localizador=localizador)

        self.dados = dict(referencia="Referência de teste", registros=[
            ficha("Questão de demonstração", "Tese A", "Fonte Fictícia A", "A-1"),
            ficha("Questão de demonstração", "Tese A", "Fonte Fictícia A", "A-2"),
            ficha("Questão de demonstração", "Tese A", "Fonte Fictícia B", "B-1"),
            ficha("Questão de demonstração", "Tese B", "Fonte Fictícia A", "A-3"),
            ficha("Outra questão", "Tese C", "Fonte Fictícia C", "C-1"),
        ])

    def cli(self, *opcoes):
        return subprocess.run(
            [sys.executable, str(APP), "-", *opcoes],
            input=json.dumps(self.dados), encoding="utf-8", capture_output=True, timeout=10,
        )

    def assertResumo(self, resultado, questoes, teses, fontes):
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(resultado.stderr, "")
        self.assertEqual(json.loads(resultado.stdout), {
            "total_questoes": questoes,
            "total_teses": teses,
            "total_fontes_distintas": fontes,
        })

    def test_resumo_sem_texto_das_fichas_ou_contagem_duplicada(self):
        self.assertResumo(self.cli("--resumo"), 2, 3, 3)

    def test_resumo_considera_somente_teses_exibidas(self):
        self.assertResumo(self.cli(
            "--resumo", "--pesquisa", "DEMONSTRACAO", "--minimo-fontes", "2",
            "--cita-fonte", "Fonte Fictícia A",
        ), 1, 1, 2)

    def test_resumo_sem_resultados_tem_zeros(self):
        self.assertResumo(self.cli("--resumo", "--pesquisa", "Ausente"), 0, 0, 0)

    def test_csv_e_resumo_nao_podem_ser_solicitados_juntos(self):
        resultado = self.cli("--csv", "--resumo")
        self.assertEqual(resultado.returncode, 2)
        self.assertEqual(resultado.stdout, "")
        self.assertIn("--csv", resultado.stderr)
        self.assertIn("--resumo", resultado.stderr)
