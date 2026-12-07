# UC02: Gerar plano do dia

**Tipo:** dependente do UC01. **Ator:** Estudante. **Pré-condição:** ter um compromisso pendente
e dentro do prazo.

## Cenário principal

1. O estudante abre **Plano de hoje**, a tela inicial, e escolhe um tempo pronto ou digita os minutos livres (até 480).
2. O sistema calcula a prioridade de cada compromisso.
3. Para cada um, cria três sessões de 35 minutos e uma revisão de 15.
4. A Mochila 0/1 escolhe as sessões de maior valor que cabem no tempo.
5. O sistema ordena as sessões, grava o plano e mostra o motivo de cada uma.

## Regras

- A soma das sessões nunca passa do tempo livre.
- Prioridade = `1000 × (6 / (1 + dias até o prazo) + 1,5 × importância / 10)`.
- A segunda sessão longa do mesmo compromisso vale 60% da primeira, e a terceira, 60% da segunda.
  A revisão vale 30% da prioridade.
- Entram no cálculo até 50 compromissos, os de prazo mais próximo.
- Existe um plano por dia. Gerar de novo substitui o anterior.

## Exceções

| Situação | Resposta |
| --- | --- |
| Menos de 15 minutos | `TempoInsuficienteError`: mensagem na tela, o plano anterior continua |
| Nenhum compromisso válido | `SemCompromissosError`: mensagem pede para adicionar ou sincronizar |
| Falha ao gravar | `transaction.atomic` desfaz a operação |
