"""Cadastro de usuário. Login e logout usam as views prontas do Django."""

from django.contrib.auth import login
from django.contrib.auth.decorators import login_not_required
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views.generic import FormView

from .forms import CadastroForm


@method_decorator(login_not_required, name="dispatch")
class CadastroView(FormView):
    """Cria a conta (a senha é gravada com hash) e já entra no sistema."""

    template_name = "contas/cadastro.html"
    form_class = CadastroForm
    success_url = reverse_lazy("compromisso_list")

    def form_valid(self, form):
        login(self.request, form.save())
        return super().form_valid(form)
