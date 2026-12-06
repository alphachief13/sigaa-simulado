"""Rotas principais: cada app cuida das suas."""

from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path("", RedirectView.as_view(pattern_name="compromisso_list")),
    path("contas/", include("contas.urls")),
    path("compromissos/", include("compromissos.urls")),
    path("plano/", include("plano.urls")),
]
