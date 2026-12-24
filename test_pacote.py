"""Testa o ZIP da distribuição sem depender do diretório do checkout."""
import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

from tools.pacote import ARQUIVOS, pacote


class PacoteTest(unittest.TestCase):
    def test_pacote_reproduzivel_e_fluxos(self):
        with tempfile.TemporaryDirectory() as pasta:
            root = Path(pasta)
            primeiro, segundo = root / "a.zip", root / "b.zip"
            self.assertEqual(pacote(primeiro), pacote(segundo))
            self.assertEqual(primeiro.read_bytes(), segundo.read_bytes())
            with self.assertRaises(FileExistsError):
                pacote(primeiro)
            with ZipFile(primeiro) as arquivo:
                self.assertEqual(set(arquivo.namelist()), set(ARQUIVOS))
                self.assertIsNone(arquivo.testzip())
                arquivo.extractall(root / "instalacao")
            cwd = root / "instalacao"
            self.assertIn("MIT License", (cwd / "LICENSE").read_text())
            exemplo = cwd / "exemplo.json"
            antes = hashlib.sha256(exemplo.read_bytes()).digest()
            def executar(*args, data=None):
                return subprocess.check_output(
                    [sys.executable, "app.py", *args], cwd=cwd, input=data
                )
            self.assertEqual(executar("--version").strip(), b"0.1.1")
            saida = executar("exemplo.json", "--resumo")
            self.assertEqual(json.loads(saida), dict(total_questoes=1,
                total_teses=2, total_fontes_distintas=2))
            self.assertEqual(saida, executar("-", "--resumo", data=exemplo.read_bytes()))
            relatorio = json.loads(executar("exemplo.json", "--fonte-unica"))
            self.assertEqual(len(next(iter(relatorio["questoes"].values()))), 1)
            linhas = list(csv.reader(io.StringIO(executar("exemplo.json", "--csv").decode()), delimiter=";"))
            self.assertEqual(len(linhas), 4)
            self.assertEqual(antes, hashlib.sha256(exemplo.read_bytes()).digest())
