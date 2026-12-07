import csv
import io
import json
import subprocess
import sys
import unittest
from pathlib import Path
from unicodedata import normalize

APP = Path(__file__).with_name("app.py")


def ficha(questao, tese, fonte, localizador="p. 1"):
    return dict(questao=questao, tese=tese, fonte=fonte, localizador=localizador)


class FiltrosCLI(unittest.TestCase):
    def executar(self, *opcoes, **campos):
        registros = [
            ficha("A Salvação", "Visão A", "Edição um"),
            ficha("A Salvação", "Visão A", normalize("NFD", "Edição um"), "p. 2"),
            ficha("A Salvação", "Visão B", "Edição um"),
            ficha("A Salvação", "Visão B", "Edição dois"),
            ficha("Outro tema", "Visão C", "Edição três"),
        ]
        return subprocess.run(
            [sys.executable, str(APP), "-", *opcoes],
            input=json.dumps(dict(referencia="Exemplo", registros=registros, **campos)),
            capture_output=True, encoding="utf-8", check=False,
        )

    def resultado(self, *opcoes, **campos):
        saida = self.executar(*opcoes, **campos)
        self.assertEqual(saida.returncode, 0, saida.stderr)
        return json.loads(saida.stdout)

    def test_pesquisa_normalizada_mantem_nomes_e_restringe_contagem(self):
        relatorio = self.resultado(pesquisa="  SALVACAO  ")
        self.assertEqual(list(relatorio["questoes"]), ["A Salvação"])
        self.assertEqual(relatorio["teses_com_fonte_unica"], 1)
        self.assertEqual(self.resultado()["teses_com_fonte_unica"], 2)
        self.assertEqual(self.resultado(pesquisa="ausente")["questoes"], {})

    def test_minimo_conta_fontes_nao_localizadores_e_preserva_indicador(self):
        relatorio = self.resultado("--minimo-fontes", "2", pesquisa="salvação")
        self.assertEqual([t["tese"] for t in relatorio["questoes"]["A Salvação"]], ["Visão B"])
        self.assertEqual(relatorio["teses_com_fonte_unica"], 1)
        self.assertEqual(self.resultado("--minimo-fontes", "3")["questoes"], {})

    def test_minimo_csv_combinado_com_a_pesquisa(self):
        saida = self.executar("--minimo-fontes", "2", "--csv", pesquisa="salvacao")
        self.assertEqual(saida.returncode, 0, saida.stderr)
        linhas = list(csv.DictReader(io.StringIO(saida.stdout), delimiter=";"))
        self.assertEqual([(l["tese"], l["fonte"]) for l in linhas],
                         [("Visão B", "Edição um"), ("Visão B", "Edição dois")])

    def test_fonte_filtra_teses_sem_remover_as_demais_referencias(self):
        saida = self.executar(
            "--cita-fonte", normalize("NFD", "  Edição um  "),
            "--pesquisa", "salvacao", "--minimo-fontes", "2", "--csv",
        )
        self.assertEqual(saida.returncode, 0, saida.stderr)
        linhas = list(csv.DictReader(io.StringIO(saida.stdout), delimiter=";"))
        self.assertEqual([(l["tese"], l["fonte"]) for l in linhas],
                         [("Visão B", "Edição um"), ("Visão B", "Edição dois")])
        relatorio = self.resultado("--cita-fonte", "Edição dois")
        self.assertEqual(list(relatorio["questoes"]), ["A Salvação"])
        self.assertEqual(relatorio["teses_com_fonte_unica"], 0)

    def test_fonte_desconhecida_ou_vazia(self):
        self.assertEqual(self.resultado("--cita-fonte", "Edição inexistente")["questoes"], {})
        saida = self.executar("--cita-fonte", "   ")
        self.assertEqual(saida.returncode, 2, saida.stderr)
        self.assertEqual(saida.stdout, "")

    def test_rejeita_filtros_invalidos_sem_saida_parcial(self):
        for argumentos, dados in [
            (("--minimo-fontes", "0"), {}),
            (("--minimo-fontes", "2", "--fonte-unica"), {}),
            ((), {"pesquisa": ""}),
            ((), {"pesquisa": 42}),
        ]:
            with self.subTest(argumentos=argumentos, dados=dados):
                saida = self.executar(*argumentos, **dados)
                self.assertEqual(saida.returncode, 2)
                self.assertEqual(saida.stdout, "")
