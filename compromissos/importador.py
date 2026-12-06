"""Simula a sincronização com o SIGAA: lê cursos fictícios de um arquivo JSON."""

import json
from datetime import timedelta
from pathlib import Path

from django.db import transaction
from django.utils import timezone

from .models import Compromisso

ARQUIVO = Path(__file__).parent / "dados" / "sigaa_simulado.json"


class ImportacaoError(Exception):
    """Ativada quando o arquivo não existe, é inválido ou não tem o curso escolhido.

    Tratamento: ``SincronizarView`` captura a exceção e mostra a mensagem. Nada é gravado.
    """


def carregar_cursos(arquivo: Path = ARQUIVO) -> dict[str, dict]:
    """Lê os cursos disponíveis.

    Estrutura de dados: dicionário. Foi escolhido porque encontra o curso pela chave em O(1), em
    média, sem percorrer uma lista. Seu papel é ligar a escolha feita na tela aos compromissos.
    """
    try:
        cursos = json.loads(arquivo.read_text(encoding="utf-8"))
    except (OSError, ValueError) as erro:
        raise ImportacaoError("Não foi possível ler os dados do SIGAA Simulado.") from erro
    if not isinstance(cursos, dict):
        raise ImportacaoError("Os dados do SIGAA Simulado estão em formato inválido.")
    return cursos


@transaction.atomic
def importar_compromissos(usuario, curso: str, arquivo: Path = ARQUIVO) -> int:
    """Grava os itens do curso que o usuário ainda não tem e devolve quantos foram adicionados.

    Estrutura de dados: ``existentes`` é um conjunto (``set``). Foi escolhido porque não guarda
    repetições e responde "já importei este código?" em O(1), em média; numa lista seria O(n).
    Seu papel é impedir compromissos duplicados quando a pessoa sincroniza de novo.
    """
    cursos = carregar_cursos(arquivo)
    if curso not in cursos:
        raise ImportacaoError("Escolha um dos cursos da lista.")
    existentes = set(
        Compromisso.objects.filter(usuario=usuario).values_list("codigo_origem", flat=True)
    )
    hoje = timezone.localdate()
    try:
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
            for item in cursos[curso]["compromissos"]
            if item["codigo"] not in existentes
        ]
    except (KeyError, TypeError) as erro:
        raise ImportacaoError("Os dados do SIGAA Simulado estão em formato inválido.") from erro
    Compromisso.objects.bulk_create(novos)
    return len(novos)
