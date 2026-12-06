"""Persistência do UC02: um plano por usuário e por dia."""

from django.conf import settings
from django.db import models

from compromissos.models import Compromisso


class Plano(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    data = models.DateField()
    minutos_livres = models.PositiveSmallIntegerField()

    class Meta:
        constraints = [models.UniqueConstraint(fields=["usuario", "data"], name="um_plano_por_dia")]

    def __str__(self):
        return f"Plano de {self.data:%d/%m/%Y}"

    @property
    def minutos_usados(self) -> int:
        return sum(sessao.minutos for sessao in self.sessoes.all())


class Sessao(models.Model):
    """Bloco de estudo de um compromisso dentro do plano."""

    plano = models.ForeignKey(Plano, on_delete=models.CASCADE, related_name="sessoes")
    compromisso = models.ForeignKey(Compromisso, on_delete=models.CASCADE)
    ordem = models.PositiveSmallIntegerField()
    minutos = models.PositiveSmallIntegerField()
    motivo = models.CharField(max_length=80)

    class Meta:
        ordering = ["ordem"]

    def __str__(self):
        return f"{self.compromisso} ({self.minutos} min)"
