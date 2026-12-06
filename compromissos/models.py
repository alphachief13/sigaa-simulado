"""Persistência do UC01: compromissos acadêmicos de cada usuário."""

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone


class Compromisso(models.Model):
    """Prova ou tarefa com prazo. É a entrada do plano de estudo (UC02)."""

    class Tipo(models.TextChoices):
        PROVA = "prova", "Prova"
        TAREFA = "tarefa", "Tarefa"

    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    disciplina = models.CharField(max_length=80)
    titulo = models.CharField("título", max_length=120)
    tipo = models.CharField(max_length=10, choices=Tipo)
    prazo = models.DateField()
    peso = models.PositiveSmallIntegerField(
        "importância (1 a 10)",
        default=5,
        validators=[MinValueValidator(1), MaxValueValidator(10)],
    )
    concluido = models.BooleanField("concluído", default=False)
    # Código do item no SIGAA Simulado; vazio quando o cadastro é manual.
    codigo_origem = models.CharField(max_length=20, blank=True, editable=False)

    class Meta:
        ordering = ["concluido", "prazo", "-peso", "pk"]
        constraints = [
            models.UniqueConstraint(
                fields=["usuario", "codigo_origem"],
                condition=~models.Q(codigo_origem=""),
                name="importacao_unica_por_usuario",
            )
        ]

    def __str__(self):
        return f"{self.disciplina}: {self.titulo}"

    @property
    def dias_restantes(self) -> int:
        return (self.prazo - timezone.localdate()).days

    @property
    def situacao(self) -> str:
        """Texto curto do prazo, exibido na lista e no plano."""
        if self.concluido:
            return "concluído"
        dias = self.dias_restantes
        if dias < 0:
            return "atrasado"
        return {0: "hoje", 1: "amanhã"}.get(dias, f"em {dias} dias")
