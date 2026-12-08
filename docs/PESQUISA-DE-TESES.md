# Pesquisa no texto da tese

A opção `--busca-tese TERMO` seleciona teses que contêm o termo, sem diferenciar caixa ou acentos. Não pesquisa o título da questão, a fonte nem o localizador. Um termo vazio ou composto apenas de marcas combinantes é inválido e não produz saída.

Pode ser usada com pesquisa por questão, fonte e quantidade mínima de fontes. Só teses selecionadas contribuem para o resumo. O filtro não remove fontes das teses mantidas e funciona também no CSV. Sem a opção, todos os resultados anteriores permanecem iguais.

Exemplo com dados fictícios: `python app.py fichas.json --busca-tese revisao --resumo`.
