# Resumo da seleção

Quem prepara uma revisão pode conferir o tamanho da seleção sem imprimir as fichas.

## Critérios de aceitação

- `python app.py entrada.json --resumo` imprime JSON com apenas três contagens inteiras: `total_questoes`, `total_teses` e `total_fontes_distintas`.
- O resumo considera apenas o resultado dos filtros em uso. Uma fonte que aparece em várias teses ou localizadores conta uma vez; uma seleção vazia devolve três zeros.
- Nenhum nome de fonte, referência, questão, tese ou localizador é incluído. O JSON detalhado padrão e o CSV permanecem inalterados. Pedir `--resumo` e `--csv` juntos é erro de uso.
