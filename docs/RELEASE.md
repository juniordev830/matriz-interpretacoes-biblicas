# Distribuição local — 0.1.1

Objetivo: organizar anotações próprias, por questão e tese, identificar lacunas
de fontes, pesquisar, filtrar e exportar. Não é uma base de comentários
bíblicos, não consulta fontes automaticamente nem avalia doutrinas.

## Instalação e recuperação

Python 3.10+; não há dependências de terceiros nem instalação de pacotes.
O Python não está incluído no ZIP. Execute `python app.py --version` e
`python app.py exemplo.json --resumo`. A distribuição contém apenas arquivos
explicitamente listados em [tools/pacote.py](../tools/pacote.py).
A licença MIT inclui o aviso autoral em [LICENSE](../LICENSE). O exemplo usa
somente fichas fictícias e uma referência bíblica, sem transcrição de tradução
ou comentário. As referências a catálogos editoriais do README são links,
não material redistribuído. Direitos sobre anotações do usuário dependem das
fontes utilizadas; não estão concedidos pela licença do software.

Em uma cópia limpa do código, rode:

```sh
python -m unittest discover -v
python tools/pacote.py matriz-0.1.1.zip
python tools/benchmark.py
```

O empacotador imprime SHA-256 e não sobrescreve arquivo pré-existente.
Os arquivos são ordenados por lista fixa e têm metadados ZIP fixos;
compare dois pacotes produzidos com a mesma versão de Python/zlib.
Extraia em uma pasta separada e rode o exemplo sem depender do checkout.

Para retornar à versão anterior, conserve o ZIP anterior e extraia em
outra pasta, sem substituir suas fichas. Não existe migração de dados:
a CLI somente abre entradas para leitura. Faça backups de suas anotações
e grave relatórios em arquivos separados; o redirecionamento do shell
pode truncar um arquivo antes da execução da CLI.

## Segurança e limites

O limite é 1.000.000 bytes (inclusive), tanto em arquivo quanto em stdin.
Caminhos indicados devem ser arquivos regulares, sem link simbólico final;
verificamos identidade antes/depois da abertura, com no-follow e leitura
não bloqueante quando suportados pelo sistema. Não é um sandbox de
diretório: escolha arquivos confiáveis, sem alterações concorrentes.
A aplicação não envia dados à rede, nem grava fichas. Erros de acesso
não exibem o caminho e erros de chaves JSON duplicadas não exibem a chave.
A saída de ajuda/erro de argumentos pode expor argumentos inválidos;
evite registrar a linha de comando em ambientes compartilhados.
`--resumo` é a opção que omite textos e nomes de fontes. `--resumo-fontes`
mostra nomes das obras; JSON e CSV completos incluem suas anotações.
A proteção de fórmulas no CSV prefixa apóstrofo em células suspeitas,
não é garantia universal para todos os programas de planilha.

## Evidências

O CI testa Python 3.10, 3.12 e 3.13 em Linux. O teste de distribuição
verifica reconstrução, avisos MIT e execução dos principais comandos
a partir de uma extração limpa; consulte o resultado do CI do commit.
O benchmark mede apenas agrupamento e resumo, não latência de terminal
ou disco; resultados variam com a máquina e dados.
