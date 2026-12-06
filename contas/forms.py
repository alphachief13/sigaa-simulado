"""Formulários de cadastro e de login."""

import hashlib

from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.core.cache import cache
from django.core.exceptions import ValidationError

MAX_TENTATIVAS = 5
ESPERA_SEGUNDOS = 60


class CadastroForm(UserCreationForm):
    """Cadastro do Django com textos de ajuda mais curtos. A validação da senha é a mesma."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].help_text = "Letras e números, sem espaços."
        self.fields["password1"].help_text = "Use pelo menos 8 caracteres, com letras e números."
        self.fields["password2"].help_text = ""


class LoginForm(AuthenticationForm):
    """Bloqueia o login por 1 minuto após 5 senhas erradas, contra ataques de força bruta.

    Estrutura de dados: o cache funciona como um dicionário (tabela hash) que associa cada
    usuário ao número de falhas. Foi escolhido pela consulta O(1) e porque os registros expiram
    sozinhos.
    """

    def clean(self):
        """Valida o login.

        Exceção: ``ValidationError`` é ativada pelo bloqueio ou pela senha errada. Aqui a falha
        é contada e a exceção segue para o Django, que mostra a mensagem no formulário.
        """
        usuario = self.cleaned_data.get("username", "").casefold()
        chave = "login:" + hashlib.sha256(usuario.encode()).hexdigest()
        falhas = cache.get(chave, 0)
        if falhas >= MAX_TENTATIVAS:
            raise ValidationError("Muitas tentativas. Espere 1 minuto e tente de novo.")
        try:
            dados = super().clean()
        except ValidationError:
            cache.set(chave, falhas + 1, ESPERA_SEGUNDOS)
            raise
        cache.delete(chave)
        return dados
