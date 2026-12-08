# Texto Unicode na exportação da matriz

Campos textuais usados na matriz devem conter somente caracteres Unicode válidos.
O parser JSON pode decodificar um escape substituto isolado mesmo a partir de um
arquivo UTF-8. A CLI deve rejeitá-lo com código 2, indicar o campo (e o número da
ficha, quando aplicável), sem traceback e sem escrever bytes na saída, inclusive
em CSV e quando um filtro excluir a ficha.

Pares de escapes válidos, caracteres fora do BMP e normalização NFC continuam
funcionando. Não se altera o formato de saída, a escolha de fichas, nem se
introduz validação de metadados não usados.
