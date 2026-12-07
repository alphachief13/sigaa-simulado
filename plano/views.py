"""Controle do UC02 (Gerar plano do dia)."""

from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import FormView

from .excecoes import ErroDePlano
from .forms import PlanoForm
from .models import Plano
from .servicos import compromissos_disponiveis, gerar_plano


class PlanoView(FormView):
    """Tela inicial. GET mostra o plano salvo de hoje; POST gera um novo."""

    template_name = "plano/plano.html"
    form_class = PlanoForm
    success_url = reverse_lazy("plano")
    extra_context = {"atalhos": ((30, "30 min"), (60, "1 hora"), (90, "1h30"), (120, "2 horas"))}

    def get_context_data(self, **kwargs):
        planos = Plano.objects.prefetch_related("sessoes__compromisso")
        plano = planos.filter(usuario=self.request.user, data=timezone.localdate()).first()
        disponiveis = compromissos_disponiveis(self.request.user).count()
        return super().get_context_data(plano=plano, disponiveis=disponiveis, **kwargs)

    def form_valid(self, form):
        try:
            gerar_plano(self.request.user, form.cleaned_data["minutos"])
        except ErroDePlano as erro:
            messages.error(self.request, str(erro))
        return redirect(self.success_url)
