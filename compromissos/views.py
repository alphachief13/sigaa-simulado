"""Controle do UC01 (Manter compromissos)."""

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from .forms import CompromissoForm
from .importador import ImportacaoError, carregar_cursos, importar_compromissos
from .models import Compromisso


class DoUsuarioMixin:
    """Limita as consultas ao usuário logado: o item de outra pessoa responde 404."""

    model = Compromisso
    success_url = reverse_lazy("compromisso_list")

    def get_queryset(self):
        return super().get_queryset().filter(usuario=self.request.user)


class CompromissoListView(DoUsuarioMixin, ListView):
    context_object_name = "compromissos"

    def get_context_data(self, **kwargs):
        """Acrescenta os números e o próximo prazo mostrados no topo da tela."""
        contexto = super().get_context_data(**kwargs)
        pendentes = [item for item in contexto["compromissos"] if not item.concluido]
        futuros = [item for item in pendentes if item.dias_restantes >= 0]
        contexto["total_pendentes"] = len(pendentes)
        contexto["total_semana"] = sum(item.dias_restantes <= 7 for item in futuros)
        contexto["total_concluidos"] = len(contexto["compromissos"]) - len(pendentes)
        contexto["proximo"] = futuros[0] if futuros else None
        return contexto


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


class SincronizarView(View):
    """GET mostra os cursos do SIGAA Simulado; POST importa os compromissos do escolhido."""

    def get(self, request):
        try:
            cursos = carregar_cursos()
        except ImportacaoError as erro:
            messages.error(request, str(erro))
            return redirect("compromisso_list")
        return render(request, "compromissos/sincronizar.html", {"cursos": cursos})

    def post(self, request):
        try:
            total = importar_compromissos(request.user, request.POST.get("curso", ""))
        except ImportacaoError as erro:
            messages.error(request, str(erro))
        else:
            texto = f"{total} compromissos sincronizados." if total else "Tudo já estava em dia."
            messages.success(request, texto)
        return redirect("compromisso_list")
