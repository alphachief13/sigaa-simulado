"""Importa os compromissos fictícios do SIGAA Simulado (arquivo JSON)."""

import json
from datetime import timedelta
from pathlib import Path

from django.db import transaction
from django.utils import timezone

from .models import Compromisso

ARQUIVO = Path(__file__).parent / "dados" / "sigaa_simulado.json"


class ImportacaoError(Exception):
    """Ativada quando o arquivo do SIGAA Simulado não existe ou tem conteúdo inválido.

    Tratamento: ``ImportarView`` captura a exceção e mostra a mensagem na tela. Nada é gravado.
    """


@transaction.atomic
def importar_compromissos(usuario, arquivo: Path = ARQUIVO) -> int:
    """Grava os itens que o usuário ainda não tem e devolve quantos foram adicionados.

    Estrutura de dados: ``existentes`` é um conjunto (``set``). Foi escolhido porque não guarda
    repetições e responde "já importei este código?" em O(1), em média; numa lista seria O(n).
    Seu papel é impedir compromissos duplicados quando o botão é clicado de novo.
    """
    existentes = set(
        Compromisso.objects.filter(usuario=usuario).values_list("codigo_origem", flat=True)
    )
    hoje = timezone.localdate()
    try:
        itens = json.loads(arquivo.read_text(encoding="utf-8"))
        novos = [
            Compromisso(
                usuario=usuario,
                codigo_origem=item["codigo"],
                disciplina=item["disciplina"],
                titulo=item["titulo"],
                tipo=item["tipo"],
                prazo=hoje + timedelta(days=item["dias"]),
                peso=item["peso"],
            )
            for item in itens
            if item["codigo"] not in existentes
        ]
    except (OSError, ValueError, KeyError, TypeError) as erro:
        raise ImportacaoError("Não foi possível ler os dados do SIGAA Simulado.") from erro
    Compromisso.objects.bulk_create(novos)
    return len(novos)
