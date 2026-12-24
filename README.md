# Matriz de interpretações bíblicas

**Navegação** · [Rodar](#rodar) · [Uso](#uso) · [Fontes e exemplos](#fontes-e-exemplos) · [Código e estudo](docs/ENGENHARIA_REVERSA.md)

Agrupe teses de leitura por questão e identifique quais têm apenas uma fonte cadastrada.

## Mapa de arquitetura

<!-- mapa-arquitetura: referencia-2026-12-17 -->

A matriz agrupa as teses e conta fontes a partir das anotações fornecidas. Esses totais ajudam a escolher o que pesquisar, mas não medem a validade de uma interpretação.

```mermaid
flowchart TD
  subgraph APP["Componentes do projeto"]
    I("Anotações de teste<br/>exemplo.json")
    C("Entrada e filtros da CLI<br/>app.py · main")
    R("Teses, questões e fontes<br/>app.py · run")
    S("Relatório e resumos JSON<br/>app.py")
    E("Exportação tabular<br/>relatorio_csv.py")
    I -->|"fornece questões e fontes"| C
    C -->|"valida e aplica os filtros"| R
    R -->|"organiza teses e contagens"| S
    R -->|"fornece linhas para o CSV"| E
  end
  classDef card fill:#f1f3ff,stroke:#8b80ad,color:#222440;
  class I,C,R,S,E card;
  style APP fill:#e4e8fb,stroke:#9b8cba,color:#232642;
```

Código e dados: [`exemplo.json`](exemplo.json) · [`app.py`](app.py) · [`relatorio_csv.py`](relatorio_csv.py).

## Rodar

Python 3.10 ou mais recente. Cada execução lê um JSON local e imprime outro JSON no terminal.

```bash
python app.py exemplo.json
python -m unittest -v
```

## Uso

Informe a questão, a tese em termos próprios, a fonte e o localizador. Use a mesma formulação para anotações sobre uma mesma tese. Compare argumentos e contexto antes de decidir sua leitura.

## Fontes e exemplos

Os exemplos incluem referências bíblicas, perguntas e anotações de demonstração. Consulte o texto e o contexto em uma [tradução publicada pela Sociedade Bíblica do Brasil](https://www.sbb.org.br/traducoes-da-biblia). Para aprofundar, o catálogo da [Nova Bíblia de Estudo Almeida](https://www.sbb.org.br/nova-almeida/biblias-de-estudo/biblia-de-estudo-almeida) e o do [Comentário Bíblico Pentecostal do Novo Testamento, CPAD](https://www.cpad.com.br/comentario-biblico-pentecostal-novo-testamento-/p) ajudam a identificar edições. Registre as páginas verificadas na sua própria consulta.

## Estado do projeto

Versão local 0.1.1 por linha de comando, sem interface web. Usa apenas a biblioteca padrão do Python. Os testes executam os exemplos e verificam as regras do projeto.

A distribuição é de código-fonte para Python 3.10+, sob [MIT](LICENSE),
com exemplo fictício, sem conteúdo de comentários ou traduções bíblicas.
Consulte o [guia de distribuição, privacidade e recuperação](docs/RELEASE.md)
para reconstruir o ZIP, verificar SHA-256, executar o benchmark e reverter
a versão sem alterar suas fichas. Use `python app.py --version` para conferir
a versão. O limite de entrada é 1 MB (1.000.000 bytes), e somente arquivos
regulares ou stdin são aceitos. A CLI não modifica a entrada nem usa a rede.

A contagem considera os nomes de fontes informados; não verifica independência editorial nem valida conclusões teológicas.

## Revisar teses com uma única fonte

Execute `python app.py exemplo.json --fonte-unica` para listar apenas as teses
que precisam de uma segunda referência, com a obra e os localizadores já
anotados. Questões sem teses nessa condição ficam fora da lista. Acentos
equivalentes em textos colados de editores diferentes contam como a mesma
grafia. Edições com nomes diferentes continuam separadas.

## Pesquisar questões e filtrar por número de fontes

Acrescente ao objeto JSON um campo opcional como `"pesquisa": "salvacao"`
para selecionar questões cujo texto contenha o termo, sem diferença de
maiúsculas ou acentos. Nas buscas de questões e teses, quebras de linha e
espaços consecutivos valem como um espaço. A busca não altera o texto registrado. Para buscar
sem editar o JSON, use `python app.py exemplo.json --pesquisa "união com Cristo"`.
Quando informada, a opção da linha de comando prevalece sobre o campo do JSON.
Veja a [especificação da busca na CLI](docs/specs/pesquisa-na-cli.md).
Para pesquisar no texto das teses, use `--busca-tese TERMO`
([especificação](docs/PESQUISA-DE-TESES.md)).

Para priorizar teses a revisar, use `--maximo-fontes 2` para seleção de até duas
fontes distintas. Combine com `--minimo-fontes` para um intervalo inclusivo,
por exemplo `python app.py exemplo.json --minimo-fontes 2 --maximo-fontes 3`.
Os limites são positivos, não combinam com `--fonte-unica` e também se aplicam
a CSV e aos resumos. O número de fontes não indica a qualidade da tese.

Execute `python app.py exemplo.json --minimo-fontes 2` para listar apenas
teses com pelo menos duas fontes distintas cadastradas. Vários localizadores
da mesma fonte não aumentam essa quantidade. É possível combinar a pesquisa
com o mínimo ou com `--fonte-unica`, mas não combinar as duas opções de
quantidade entre si. Todos os filtros também se aplicam à saída `--csv`.

Use `python app.py exemplo.json --cita-fonte "Nome da obra"` para mostrar apenas
as teses que citam essa fonte. Informe o nome cadastrado, inclusive maiúsculas
e acentos. Espaços nas bordas e formas Unicode equivalentes são normalizados.
Cada tese mantém todas as suas fontes e seus localizadores. O filtro também
funciona com pesquisa, limite de fontes e CSV.

Use `--sem-fonte NOME` para encontrar teses que ainda não citam uma obra.
A comparação usa o nome cadastrado, com as mesmas regras de `--cita-fonte`.
Combine os dois filtros para encontrar teses que citam uma obra, mas não outra:

```bash
python app.py exemplo.json --cita-fonte "Ficha fictícia A" --sem-fonte "Ficha fictícia B"
```

Os nomes precisam ser diferentes. O filtro mantém todas as referências das
teses selecionadas e funciona também com `--resumo` e `--csv`.

No JSON, `teses_com_fonte_unica` conta as teses de fonte única após os filtros
de pesquisa e de fonte **antes** do filtro de quantidade de fontes.

## Conferir a seleção sem exibir as fichas

Use `python app.py exemplo.json --resumo` para imprimir só os totais de questões,
teses e fontes distintas. A contagem usa a seleção após os filtros; uma fonte
citada em várias teses conta uma vez. O relatório não inclui a referência nem o
texto das fichas. Não combine `--resumo` com `--csv`.
Veja a [especificação do resumo](docs/specs/resumo-na-cli.md).

Para conferir quais obras sustentam mais teses na seleção, execute
`python app.py exemplo.json --resumo-fontes`. A lista JSON mostra o nome
de cada fonte e quantas teses a citam, sem exibir o texto das fichas nem
os localizadores. Vários localizadores de uma mesma fonte em uma tese contam
uma vez. A ordem é decrescente pela contagem, com desempate pelo nome cadastrado.
Os filtros continuam valendo; sem resultados, a saída é `[]`.
Não combine com `--resumo` ou `--csv`.

## Exportação para planilha

Use `python app.py exemplo.json --csv > relatorio.csv` para exportar as teses com suas fontes e localizadores. Use um caminho de saída distinto da entrada: o shell pode truncar um arquivo antes de iniciar o programa. O CSV usa ponto e vírgula, conserva a ordem do relatório e inclui o cabeçalho mesmo quando a seleção está vazia. O JSON continua sendo a saída padrão.

Também é possível encadear a ferramenta com outro comando usando `-` como entrada. Exemplo em um terminal Bash:

```bash
cat exemplo.json | python app.py -
```

## Código e roteiro de estudo

Como representar fontes independentes para uma mesma tese sem inflar a contagem com duplicatas? O [guia de engenharia reversa](docs/ENGENHARIA_REVERSA.md) reúne o mapa dos módulos e uma pergunta técnica baseada no projeto.

Mantido por [João Junior](https://github.com/juniordev830).
