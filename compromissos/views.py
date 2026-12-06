"""Controle do UC01 (Manter compromissos)."""

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from .forms import CompromissoForm
from .importador import ImportacaoError, importar_compromissos
from .models import Compromisso


class DoUsuarioMixin:
    """Limita as consultas ao usuário logado: o item de outra pessoa responde 404."""

    model = Compromisso
    success_url = reverse_lazy("compromisso_list")

    def get_queryset(self):
        return super().get_queryset().filter(usuario=self.request.user)


class CompromissoListView(DoUsuarioMixin, ListView):
    context_object_name = "compromissos"


class CompromissoCreateView(DoUsuarioMixin, CreateView):
    form_class = CompromissoForm

    def form_valid(self, form):
        form.instance.usuario = self.request.user
        return super().form_valid(form)


class CompromissoUpdateView(DoUsuarioMixin, UpdateView):
    form_class = CompromissoForm


class CompromissoDeleteView(DoUsuarioMixin, DeleteView):
    context_object_name = "compromisso"


class ConcluirView(View):
    """Marca como concluído ou reabre, sem apagar o registro."""

    http_method_names = ["post"]

    def post(self, request, pk):
        compromisso = get_object_or_404(Compromisso, pk=pk, usuario=request.user)
        compromisso.concluido = not compromisso.concluido
        compromisso.save(update_fields=["concluido"])
        return redirect("compromisso_list")


class ImportarView(View):
    """Traz os compromissos do SIGAA Simulado."""

    http_method_names = ["post"]

    def post(self, request):
        try:
            total = importar_compromissos(request.user)
        except ImportacaoError as erro:
            messages.error(request, str(erro))
        else:
            texto = f"{total} compromissos importados." if total else "Tudo já estava importado."
            messages.success(request, texto)
        return redirect("compromisso_list")
