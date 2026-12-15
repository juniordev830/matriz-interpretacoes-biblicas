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

    def test_maximo_fontes_conta_fontes_distintas_e_combina_com_minimo(self):
        pequenas = self.resultado("--maximo-fontes", "1", pesquisa="salvacao")
        self.assertEqual([t["tese"] for t in pequenas["questoes"]["A Salvação"]], ["Visão A"])
        intervalo = self.resultado("--minimo-fontes", "2", "--maximo-fontes", "2", "--resumo")
        self.assertEqual(intervalo, dict(total_questoes=1, total_teses=1, total_fontes_distintas=2))

    def test_maximo_rejeita_zero_intervalo_invertido_e_fonte_unica(self):
        for opcoes in (
            ("--maximo-fontes", "0"),
            ("--minimo-fontes", "2", "--maximo-fontes", "1"),
            ("--maximo-fontes", "2", "--fonte-unica"),
        ):
            with self.subTest(opcoes=opcoes):
                saida = self.executar(*opcoes)
                self.assertEqual(saida.returncode, 2)
                self.assertEqual(saida.stdout, "")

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

    def test_sem_fonte_omite_teses_inteiras_e_normaliza_nome(self):
        relatorio = self.resultado("--sem-fonte", normalize("NFD", "  Edição dois  "))
        teses = relatorio["questoes"]
        self.assertEqual(teses["A Salvação"], [
            {"tese": "Visão A", "fontes": {"Edição um": ["p. 1", "p. 2"]}},
        ])
        self.assertEqual(list(teses), ["A Salvação", "Outro tema"])
        self.assertEqual(relatorio["teses_com_fonte_unica"], 2)

    def test_sem_fonte_combina_com_fonte_presente_resumo_e_csv(self):
        opcoes = ("--cita-fonte", "Edição um", "--sem-fonte", "Edição dois",
                  "--pesquisa", "SALVACAO", "--fonte-unica")
        self.assertEqual(self.resultado(*opcoes, "--resumo"),
                         dict(total_questoes=1, total_teses=1, total_fontes_distintas=1))
        saida = self.executar(*opcoes, "--csv")
        self.assertEqual(saida.returncode, 0, saida.stderr)
        linhas = list(csv.DictReader(io.StringIO(saida.stdout), delimiter=";"))
        self.assertEqual([(l["tese"], l["fonte"], l["localizador"]) for l in linhas],
                         [("Visão A", "Edição um", "p. 1"), ("Visão A", "Edição um", "p. 2")])

    def test_sem_fonte_preserva_teses_quando_obra_e_ausente_ou_grafia_difere(self):
        for fonte in ("Edição inexistente", "EDIÇÃO UM"):
            with self.subTest(fonte=fonte):
                self.assertEqual(self.resultado("--sem-fonte", fonte), self.resultado())

    def test_rejeita_filtros_invalidos_sem_saida_parcial(self):
        for argumentos, dados in [
            (("--minimo-fontes", "0"), {}),
            (("--sem-fonte", " "), {}),
            (("--cita-fonte", "Edição um", "--sem-fonte", normalize("NFD", " Edição um ")), {}),
            (("--minimo-fontes", "2", "--fonte-unica"), {}),
            ((), {"pesquisa": ""}),
            ((), {"pesquisa": 42}),
        ]:
            with self.subTest(argumentos=argumentos, dados=dados):
                saida = self.executar(*argumentos, **dados)
                self.assertEqual(saida.returncode, 2)
                self.assertEqual(saida.stdout, "")
