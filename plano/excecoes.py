"""Exceções do UC02. ``PlanoView`` captura ``ErroDePlano`` e mostra a mensagem na tela."""


class ErroDePlano(Exception):
    """Base dos erros esperados ao gerar o plano. Permite tratar todos num só ``except``."""


class TempoInsuficienteError(ErroDePlano):
    """Ativada quando o tempo livre é menor que a sessão mínima de 15 minutos."""


class SemCompromissosError(ErroDePlano):
    """Ativada quando não há compromisso pendente e dentro do prazo (dependência do UC01)."""
