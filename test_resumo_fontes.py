import json
from pathlib import Path
import subprocess
import sys
import unittest

APP = Path(__file__).with_name("app.py")


class ResumoFontesCliTest(unittest.TestCase):
    def executar(self, *flags):
        fichas = [
            ("Questão A", "Tese A", "Fonte Z", "p. 1"),
            ("Questão A", "Tese A", "Fonte Z", "p. 1"),
            ("Questão A", "Tese A", "Fonte Z", "p. 2"),
            ("Questão A", "Tese A", "Fonte B", "p. 9"),
            ("Questão A", "Tese A", "Fonte A", "p. 7"),
            ("Questão B", "Tese B", "Fonte Z", "p. 1"),
        ]
        registros = [dict(zip(("questao", "tese", "fonte", "localizador"), ficha)) for ficha in fichas]
        data = json.dumps({"referencia": "Referência fictícia", "registros": registros})
        return subprocess.run(
            [sys.executable, str(APP), "-", "--resumo-fontes", *flags],
            input=data, text=True, encoding="utf-8", capture_output=True, timeout=5,
        )

    def test_conta_cada_fonte_uma_vez_por_tese_e_ordena_o_resumo(self):
        resultado = self.executar()
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(json.loads(resultado.stdout), [
            {"fonte": "Fonte Z", "total_teses": 2},
            {"fonte": "Fonte A", "total_teses": 1},
            {"fonte": "Fonte B", "total_teses": 1},
        ])

    def test_aplica_filtros_e_rejeita_combinar_formatos(self):
        resultado = self.executar("--fonte-unica", "--pesquisa", "questao b")
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(json.loads(resultado.stdout), [{"fonte": "Fonte Z", "total_teses": 1}])
        vazio = self.executar("--pesquisa", "inexistente")
        self.assertEqual(vazio.returncode, 0, vazio.stderr)
        self.assertEqual(json.loads(vazio.stdout), [])
        for flag in ("--resumo", "--csv"):
            with self.subTest(flag=flag):
                conflito = self.executar(flag)
                self.assertEqual(conflito.returncode, 2, conflito.stderr)
                self.assertEqual(conflito.stdout, "")
