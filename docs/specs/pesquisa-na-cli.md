# Pesquisa de questões pela CLI

- `--pesquisa TERMO` aceita texto com espaços e usa a mesma busca sem distinção de caixa ou acentos.
- Quando presente, a opção prevalece sobre o campo `pesquisa` do JSON, sem modificar o arquivo.
- Funciona com entrada padrão, CSV e filtro por quantidade de fontes. Sem opção, o comportamento não muda.
- A busca por questão ou tese trata separadores de espaço em sequência como um único espaço, sem alterar os dados de saída.
- Um termo vazio após normalização termina com código 2 e não gera relatório.
