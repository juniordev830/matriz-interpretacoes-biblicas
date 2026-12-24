'Agrupe teses de leitura por questão e identifique quais têm apenas uma fonte cadastrada.'

from unicodedata import combining, normalize


def texto(value, *, campo="texto"):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Use texto não vazio.")
    normalizado = normalize("NFC", value.strip())
    try:
        normalizado.encode("utf-8")
    except UnicodeEncodeError:
        raise ValueError(f"Texto Unicode inválido em {campo}.") from None
    return normalizado


def chave_pesquisa(valor, *, campo="pesquisa"):
    decomposto = normalize("NFKD", texto(valor, campo=campo).casefold())
    sem_acentos = "".join(c for c in decomposto if not combining(c))
    return " ".join(sem_acentos.split())


def run(
    data, *, apenas_fonte_unica=False, minimo_fontes=None, fonte=None,
    busca_tese=None, sem_fonte=None, maximo_fontes=None,
):
    if not isinstance(data, dict) or not isinstance(data.get("registros"), list):
        raise ValueError("O campo registros deve ser uma lista de fichas.")
    if minimo_fontes is not None and (type(minimo_fontes) is not int or minimo_fontes < 1):
        raise ValueError("O mínimo de fontes deve ser um inteiro positivo.")
    if maximo_fontes is not None and (type(maximo_fontes) is not int or maximo_fontes < 1):
        raise ValueError("O máximo de fontes deve ser um inteiro positivo.")
    if minimo_fontes is not None and maximo_fontes is not None and minimo_fontes > maximo_fontes:
        raise ValueError("O mínimo de fontes não pode exceder o máximo.")
    if apenas_fonte_unica and (minimo_fontes is not None or maximo_fontes is not None):
        raise ValueError("Escolha apenas um filtro de quantidade de fontes.")
    fonte_alvo = texto(fonte, campo="cita-fonte") if fonte is not None else None
    fonte_excluida = texto(sem_fonte, campo="sem-fonte") if sem_fonte is not None else None
    if fonte_excluida is not None and fonte_alvo == fonte_excluida:
        raise ValueError("--cita-fonte e --sem-fonte precisam indicar fontes diferentes.")
    pesquisa = data.get("pesquisa")
    termo = chave_pesquisa(pesquisa) if pesquisa is not None else None
    termo_tese = chave_pesquisa(busca_tese, campo="busca-tese") if busca_tese is not None else None
    if termo == "" or termo_tese == "":
        raise ValueError("Use um termo de pesquisa não vazio.")
    questoes = {}
    for numero, item in enumerate(data["registros"], start=1):
        if not isinstance(item, dict):
            raise ValueError(f"A ficha {numero} deve ser um objeto.")
        questao, tese, fonte, local = (
            texto(item[campo], campo=f"{campo} da ficha {numero}")
            for campo in ("questao", "tese", "fonte", "localizador")
        )
        ficha = questoes.setdefault(questao, {}).setdefault(tese, {})
        ficha.setdefault(fonte, set()).add(local)
    matriz = {}
    unica = 0
    for questao, teses in questoes.items():
        if termo is not None and termo not in chave_pesquisa(questao):
            continue
        for tese, fontes in teses.items():
            if termo_tese is not None and termo_tese not in chave_pesquisa(tese):
                continue
            if fonte_alvo is not None and fonte_alvo not in fontes:
                continue
            if fonte_excluida is not None and fonte_excluida in fontes:
                continue
            quantidade = len(fontes)
            if quantidade == 1:
                unica += 1
            if (
                (apenas_fonte_unica and quantidade != 1)
                or (minimo_fontes is not None and quantidade < minimo_fontes)
                or (maximo_fontes is not None and quantidade > maximo_fontes)
            ):
                continue
            ficha = {"tese": tese, "fontes": {f: sorted(locais) for f, locais in fontes.items()}}
            matriz.setdefault(questao, []).append(ficha)
    return {"referencia": texto(data["referencia"], campo="referencia"), "questoes": matriz,
            "teses_com_fonte_unica": unica}


import argparse
from collections import Counter
import os
import stat
import sys
from relatorio_csv import escrever_csv
import json


def objeto_sem_campos_repetidos(pares):
    objeto = {}
    for chave, valor in pares:
        if chave in objeto:
            raise ValueError("Campo JSON repetido.")
        objeto[chave] = valor
    return objeto


def rejeitar_constante_json(constante):
    raise ValueError(f"Constante numérica inválida em JSON: {constante}.")


MAX_JSON_BYTES = 1_000_000
VERSION = "0.1.1"


def ler_entrada(caminho):
    if caminho == "-":
        return sys.stdin.buffer.read(MAX_JSON_BYTES + 1)
    anterior = os.lstat(caminho)
    if not stat.S_ISREG(anterior.st_mode):
        raise ValueError("A entrada deve ser um arquivo regular, sem link simbólico final.")
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0)
    flags |= getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(caminho, flags)
    with os.fdopen(fd, "rb") as source:
        atual = os.fstat(source.fileno())
        if not stat.S_ISREG(atual.st_mode) or not os.path.samestat(anterior, atual):
            raise ValueError("A entrada mudou durante a abertura.")
        return source.read(MAX_JSON_BYTES + 1)



def resumir(relatorio):
    questoes = relatorio["questoes"]
    fontes = set()
    total_teses = 0
    for teses in questoes.values():
        total_teses += len(teses)
        for ficha in teses:
            fontes.update(ficha["fontes"])
    return {
        "total_questoes": len(questoes),
        "total_teses": total_teses,
        "total_fontes_distintas": len(fontes),
    }


def resumir_fontes(relatorio):
    contagens = Counter(
        fonte
        for teses in relatorio["questoes"].values()
        for ficha in teses
        for fonte in ficha["fontes"]
    )
    return [
        {"fonte": fonte, "total_teses": total}
        for fonte, total in sorted(contagens.items(), key=lambda item: (-item[1], item[0]))
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=VERSION)
    parser.add_argument("entrada", help="Arquivo JSON com os dados ou - para a entrada padrão")
    filtros = parser.add_mutually_exclusive_group()
    filtros.add_argument("--minimo-fontes", type=int,
                         help="Mostrar teses com pelo menos N fontes distintas cadastradas")
    filtros.add_argument("--fonte-unica", action="store_true",
                        help="Mostrar apenas as teses com uma única fonte cadastrada")
    parser.add_argument("--maximo-fontes", type=int,
                        help="Mostrar teses com até N fontes distintas cadastradas")
    parser.add_argument("--pesquisa", metavar="TERMO", help="Buscar questões sem distinguir caixa ou acentos")
    parser.add_argument("--busca-tese", metavar="TERMO", help="Buscar no texto das teses sem distinguir caixa ou acentos")
    parser.add_argument("--cita-fonte", dest="fonte", metavar="NOME", help="Mostrar teses que citam a fonte cadastrada")
    parser.add_argument("--sem-fonte", metavar="NOME", help="Mostrar teses que não citam a fonte informada")
    formatos = parser.add_mutually_exclusive_group()
    formatos.add_argument("--csv", action="store_true", help="Exportar as teses com suas fontes e localizadores em CSV")
    formatos.add_argument("--resumo", action="store_true", help="Exportar só as contagens da seleção em JSON")
    formatos.add_argument("--resumo-fontes", action="store_true",
                          help="Contar quantas teses da seleção citam cada fonte")
    args = parser.parse_args()

    try:
        raw = ler_entrada(args.entrada)
        if len(raw) > MAX_JSON_BYTES:
            raise ValueError("JSON excede o limite de 1 MB.")
        data = json.loads(
            raw.decode("utf-8-sig"),
                object_pairs_hook=objeto_sem_campos_repetidos,
                parse_constant=rejeitar_constante_json,
            )
        if not isinstance(data, dict):
            raise ValueError("A entrada deve ser um objeto JSON.")
        if args.pesquisa is not None:
            data = {**data, "pesquisa": args.pesquisa}
        result = run(data, apenas_fonte_unica=args.fonte_unica,
                     minimo_fontes=args.minimo_fontes, fonte=args.fonte,
                     busca_tese=args.busca_tese, sem_fonte=args.sem_fonte,
                     maximo_fontes=args.maximo_fontes)
    except RecursionError:
        parser.exit(2, "O JSON tem níveis de aninhamento demais.\n")
    except OSError:
        parser.exit(2, "Erro ao ler a entrada. Verifique o arquivo e suas permissões.\n")
    except UnicodeError:
        parser.exit(2, "A entrada deve conter UTF-8 válido.\n")
    except (KeyError, TypeError, ValueError) as exc:
        parser.exit(2, f"Erro nos dados ou na execução: {exc}\n")

    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    if args.csv:
        escrever_csv(result, sys.stdout)
    else:
        saida = result
        if args.resumo:
            saida = resumir(result)
        elif args.resumo_fontes:
            saida = resumir_fontes(result)
        print(json.dumps(saida, ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
