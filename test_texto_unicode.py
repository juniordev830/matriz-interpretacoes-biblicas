import csv
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest

APP = Path(__file__).with_name("app.py")
FICHA = dict(questao="Questão", tese="Hipótese 📚", fonte="Obra A", localizador="p. 1")


class TextoUnicodeCliTest(unittest.TestCase):
    def executar(self, dados, *flags):
        return subprocess.run(
            [sys.executable, str(APP), "-", *flags],
            input=json.dumps(dados, ensure_ascii=True).encode("ascii"),
            capture_output=True,
            timeout=5,
        )

    def test_rejeita_texto_incompleto_antes_de_escrever(self):
        for campo in ("referencia", "questao", "tese", "fonte", "localizador", "pesquisa"):
            dados = dict(referencia="Referência de teste", registros=[FICHA, dict(FICHA)])
            ficha = campo in FICHA
            alvo = dados["registros"][1] if ficha else dados
            alvo[campo] = "texto " + ("\udfff" if ficha else "\ud800")
            for flags in ((), ("--csv",), ("--resumo", "--cita-fonte", "Outra obra")):
                with self.subTest(campo=campo, flags=flags):
                    resultado = self.executar(dados, *flags)
                    self.assertEqual(resultado.returncode, 2)
                    self.assertEqual(resultado.stdout, b"")
                    mensagem = resultado.stderr.decode("utf-8")
                    self.assertNotIn("Traceback", mensagem)
                    self.assertIn("Unicode", mensagem)
                    self.assertIn(campo, mensagem)
                    if ficha:
                        self.assertIn("ficha 2", mensagem)

    def test_preserva_pares_validos_e_normaliza_nfc(self):
        dados = dict(referencia="Refere\u0302ncia", registros=[FICHA])
        resultado = self.executar(dados)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        relatorio = json.loads(resultado.stdout)
        self.assertEqual(relatorio["referencia"], "Referência")
        self.assertEqual(relatorio["questoes"]["Questão"][0]["tese"], "Hipótese 📚")

        resultado = self.executar(dados, "--csv")
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        linhas = list(csv.reader(io.StringIO(resultado.stdout.decode("utf-8")), delimiter=";"))
        self.assertEqual(linhas[1], ["Referência", *FICHA.values()])
