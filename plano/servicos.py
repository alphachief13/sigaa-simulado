"""Regras de negócio do UC02: transforma compromissos em um plano de estudo."""

import heapq

from django.db import transaction
from django.utils import timezone

from compromissos.models import Compromisso

from .excecoes import SemCompromissosError, TempoInsuficienteError
from .mochila import Item, mochila_01
from .models import Plano, Sessao

BLOCO = 5  # minutos por unidade de peso; reduz o tamanho da tabela da mochila
SESSAO_LONGA = 35
SESSAO_CURTA = 15
MAX_LONGAS = 3  # por compromisso, para o plano não ficar preso a um só assunto
DECAIMENTO = 0.6  # cada sessão longa repetida vale 60% da anterior
FATOR_CURTA = 0.3  # a revisão curta vale 30% da prioridade
MAX_COMPROMISSOS = 50  # limita o custo do cálculo


def compromissos_disponiveis(usuario):
    """Compromissos que podem entrar no plano: pendentes e dentro do prazo."""
    return Compromisso.objects.filter(
        usuario=usuario, concluido=False, prazo__gte=timezone.localdate()
    )


def calcular_prioridade(dias: int, peso: int) -> int:
    """Quanto mais perto o prazo e maior a importância, maior a prioridade."""
    return round(1000 * (6 / (1 + dias) + 1.5 * peso / 10))


def criar_candidatas(compromissos: list[Compromisso]) -> list[Item]:
    """Para cada compromisso, cria três sessões longas e uma revisão curta."""
    itens = []
    for compromisso in compromissos:
        prioridade = calcular_prioridade(compromisso.dias_restantes, compromisso.peso)
        for repeticao in range(MAX_LONGAS):
            valor = round(prioridade * DECAIMENTO**repeticao)
            itens.append(Item(SESSAO_LONGA // BLOCO, valor, compromisso))
        itens.append(Item(SESSAO_CURTA // BLOCO, round(prioridade * FATOR_CURTA), compromisso))
    return itens


def descrever_motivo(item: Item) -> str:
    """Explica ao estudante por que a sessão entrou no plano."""
    compromisso = item.dado
    inicio = "Revisão curta. " if item.peso * BLOCO == SESSAO_CURTA else ""
    return f"{inicio}Vence {compromisso.situacao}. Importância {compromisso.peso} de 10."


def ordenar_por_valor(itens: list[Item]) -> list[Item]:
    """Coloca primeiro as sessões de maior valor.

    Estrutura de dados: heap (fila de prioridade). Foi escolhido porque sempre entrega o item
    mais importante, com inserção e remoção em O(log n). Seu papel é definir a ordem de estudo.
    O ``heapq`` entrega o menor valor primeiro, por isso o sinal negativo; ``posicao`` desempata.
    """
    fila = []
    for posicao, item in enumerate(itens):
        heapq.heappush(fila, (-item.valor, posicao, item))
    return [heapq.heappop(fila)[2] for _ in range(len(fila))]


@transaction.atomic
def gerar_plano(usuario, minutos: int) -> Plano:
    """Gera e grava o plano de hoje, substituindo o anterior.

    Exceções: ``TempoInsuficienteError`` e ``SemCompromissosError`` são ativadas antes de gravar,
    então o plano anterior continua salvo. ``PlanoView`` as captura e mostra a mensagem. Se o
    banco falhar no meio da gravação, ``transaction.atomic`` desfaz tudo.
    """
    if minutos < SESSAO_CURTA:
        raise TempoInsuficienteError(f"Reserve pelo menos {SESSAO_CURTA} minutos para estudar.")

    compromissos = list(compromissos_disponiveis(usuario)[:MAX_COMPROMISSOS])
    if not compromissos:
        raise SemCompromissosError("Adicione ou sincronize um compromisso antes de gerar o plano.")

    escolhidas = mochila_01(criar_candidatas(compromissos), minutos // BLOCO)

    plano, _ = Plano.objects.update_or_create(
        usuario=usuario, data=timezone.localdate(), defaults={"minutos_livres": minutos}
    )
    plano.sessoes.all().delete()
    Sessao.objects.bulk_create(
        Sessao(
            plano=plano,
            compromisso=item.dado,
            ordem=ordem,
            minutos=item.peso * BLOCO,
            motivo=descrever_motivo(item),
        )
        for ordem, item in enumerate(ordenar_por_valor(escolhidas), start=1)
    )
    return plano
