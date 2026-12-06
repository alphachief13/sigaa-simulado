"""Mochila 0/1 por programação dinâmica. Não depende do Django.

Problema: escolher os itens de maior valor total sem passar da capacidade. Cada item entra
inteiro ou fica de fora (0/1). No projeto, o item é uma sessão de estudo, o peso é a duração, o
valor é a prioridade e a capacidade é o tempo livre.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Item:
    """Candidato a entrar na mochila.

    Estrutura de dados: dataclass imutável (``frozen=True``). Foi escolhida para dar nome aos
    campos e garantir que peso e valor não mudem durante o cálculo.
    """

    peso: int
    valor: int
    dado: Any = None


def mochila_01(itens: Sequence[Item], capacidade: int) -> list[Item]:
    """Devolve a combinação ótima de itens, em tempo e memória O(n·W).

    Estrutura de dados: ``tabela`` é uma matriz (lista de listas), em que ``tabela[i][w]`` é o
    maior valor possível com os ``i`` primeiros itens e capacidade ``w``. Foi escolhida porque o
    acesso por índice é O(1) e cada linha depende só da anterior. Seu papel é guardar os
    subproblemas já resolvidos e permitir descobrir, no fim, quais itens foram escolhidos.

    Exceção: ``ValueError`` é ativada por capacidade, peso ou valor negativo. Indica erro de
    programação, pois o formulário e o serviço só enviam números válidos.
    """
    if capacidade < 0 or any(item.peso < 0 or item.valor < 0 for item in itens):
        raise ValueError("Capacidade, pesos e valores não podem ser negativos.")

    tabela = [[0] * (capacidade + 1) for _ in range(len(itens) + 1)]
    for i, item in enumerate(itens, start=1):
        for w in range(capacidade + 1):
            tabela[i][w] = tabela[i - 1][w]  # sem o item
            if item.peso <= w:
                com_item = tabela[i - 1][w - item.peso] + item.valor
                tabela[i][w] = max(tabela[i][w], com_item)

    # Volta da última linha até a primeira: se o valor mudou, o item foi escolhido.
    escolhidos = []
    w = capacidade
    for i in range(len(itens), 0, -1):
        if tabela[i][w] != tabela[i - 1][w]:
            escolhidos.append(itens[i - 1])
            w -= itens[i - 1].peso
    return escolhidos[::-1]
