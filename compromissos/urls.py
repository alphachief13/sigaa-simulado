from django.urls import path

from . import views

urlpatterns = [
    path("", views.CompromissoListView.as_view(), name="compromisso_list"),
    path("novo/", views.CompromissoCreateView.as_view(), name="compromisso_create"),
    path("editar/<int:pk>/", views.CompromissoUpdateView.as_view(), name="compromisso_update"),
    path("excluir/<int:pk>/", views.CompromissoDeleteView.as_view(), name="compromisso_delete"),
    path("concluir/<int:pk>/", views.ConcluirView.as_view(), name="compromisso_concluir"),
    path("sincronizar/", views.SincronizarView.as_view(), name="compromisso_sincronizar"),
]
