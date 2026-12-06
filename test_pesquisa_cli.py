import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

APP = Path(__file__).with_name("app.py")


class PesquisaCliTests(unittest.TestCase):
    def setUp(self):
        def ficha(questao, tese, fonte):
            return dict(questao=questao, tese=tese, fonte=fonte, localizador="p. 1")

        self.dados = dict(referencia="João 15", pesquisa="fruto", registros=[
            ficha("União com Cristo", "Tese A", "Fonte 1"),
            ficha("União com Cristo", "Tese A", "Fonte 2"),
            ficha("União com Cristo", "Tese B", "Fonte 1"),
            ficha("Fruto", "Tese C", "Fonte 3"),
        ])

    def cli(self, *args, entrada="-"):
        return subprocess.run(
            [sys.executable, str(APP), str(entrada), *args],
            input=json.dumps(self.dados), encoding="utf-8", capture_output=True,
        )

    def test_opcao_prevalece_sem_alterar_arquivo(self):
        with tempfile.TemporaryDirectory() as tmp:
            arquivo = Path(tmp) / "entrada.json"
            original = json.dumps(self.dados).encode("utf-8")
            arquivo.write_bytes(original)
            resultado = self.cli("--pesquisa", "  UNIAO COM CRISTO  ", entrada=arquivo)
            self.assertEqual(resultado.returncode, 0, resultado.stderr)
            self.assertEqual(list(json.loads(resultado.stdout)["questoes"]), ["União com Cristo"])
            self.assertEqual(arquivo.read_bytes(), original)

    def test_combina_com_csv_e_minimo_de_fontes_pelo_stdin(self):
        resultado = self.cli("--pesquisa", "uniao", "--minimo-fontes", "2", "--csv")
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertIn("Tese A", resultado.stdout)
        self.assertNotIn("Tese B", resultado.stdout)
        self.assertNotIn("Tese C", resultado.stdout)

    def test_sem_opcao_preserva_filtro_do_json(self):
        resultado = self.cli()
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(list(json.loads(resultado.stdout)["questoes"]), ["Fruto"])

    def test_nao_encontrado_e_termo_vazio_sao_distintos(self):
        ausente = self.cli("--pesquisa", "inexistente")
        self.assertEqual(ausente.returncode, 0, ausente.stderr)
        self.assertEqual(json.loads(ausente.stdout)["questoes"], {})
        vazio = self.cli("--pesquisa", "   ")
        self.assertEqual(vazio.returncode, 2, vazio.stderr)
        self.assertIn("não vazio", vazio.stderr)
        self.assertEqual(vazio.stdout, "")
