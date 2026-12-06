from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from .forms import LoginForm
from .views import CadastroView

urlpatterns = [
    path(
        "entrar/",
        LoginView.as_view(
            template_name="contas/entrar.html",
            authentication_form=LoginForm,
            redirect_authenticated_user=True,
        ),
        name="entrar",
    ),
    path("sair/", LogoutView.as_view(), name="sair"),
    path("cadastro/", CadastroView.as_view(), name="cadastro"),
]
