# UC01: Manter compromissos

**Tipo:** independente. **Ator:** Estudante. **Pré-condição:** estar logado.

## Cenário principal

1. O estudante abre **Compromissos** e vê os itens em ordem de prazo.
2. Clica em **Adicionar** e informa disciplina, título, tipo, prazo e importância.
3. O sistema valida os dados, grava e volta para a lista.

## Outras ações

- **Importar:** copia os 5 compromissos fictícios do SIGAA Simulado, sem duplicar.
- **Editar:** altera os dados de um item.
- **Concluir ou reabrir:** muda a situação sem apagar o registro.
- **Excluir:** pede confirmação e apaga o item.

## Exceções

| Situação | Resposta |
| --- | --- |
| Prazo novo no passado, campo vazio ou importância fora de 1 a 10 | `ValidationError`: mensagem no campo, nada é gravado |
| Arquivo do SIGAA Simulado ausente ou inválido | `ImportacaoError`: mensagem na tela, nada é gravado |
| Item de outro usuário | página 404 |
