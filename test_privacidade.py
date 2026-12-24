"""Contratos de leitura local e diagnósticos sem conteúdo privado."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

APP = Path(__file__).with_name("app.py")
SECRET = "SEGREDO_FICTICIO"


class PrivacidadeCliTest(unittest.TestCase):
    def executar(self, path, payload=None):
        return subprocess.run(
            [sys.executable, str(APP), str(path), "--resumo"],
            input=payload, capture_output=True, timeout=3,
        )

    def confirmar_rejeicao(self, result):
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, b"")
        self.assertNotIn(SECRET.encode(), result.stderr)
        self.assertNotIn(b"Traceback", result.stderr)

    def test_caminho_ausente(self):
        with tempfile.TemporaryDirectory() as pasta:
            self.confirmar_rejeicao(self.executar(Path(pasta) / SECRET))

    def test_chave_repetida_nao_vaza(self):
        payload = ('{"%s": 1, "%s": 2}' % (SECRET, SECRET)).encode()
        self.confirmar_rejeicao(self.executar("-", payload))

    @unittest.skipUnless(hasattr(os, "mkfifo"), "Requer FIFO POSIX")
    def test_fifo_nao_bloqueia(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta) / SECRET
            os.mkfifo(caminho)
            self.confirmar_rejeicao(self.executar(caminho))

    @unittest.skipUnless(os.name == "posix", "Requer links POSIX")
    def test_link_final_recusado(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta) / SECRET
            caminho.symlink_to(APP.with_name("exemplo.json"))
            self.confirmar_rejeicao(self.executar(caminho))

    def test_limites_exatos(self):
        payload = json.dumps({"referencia": "Fixture", "registros": []}).encode()
        for tamanho in (999_999, 1_000_000, 1_000_001):
            with self.subTest(tamanho=tamanho):
                raw = payload.ljust(tamanho, b" ")
                result = self.executar("-", raw)
                if tamanho <= 1_000_000:
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(json.loads(result.stdout)["total_teses"], 0)
                else:
                    self.confirmar_rejeicao(result)
